"""Dependent care credit: the earned-income limit (rtrimble13/ouch#16).

IRC §21(d)(1): expenses can't exceed the taxpayer's earned income, or on a
joint return the lesser of the two spouses'. §21(d)(2): a spouse who was a
full-time student or not able to care for themselves is treated as earning
at least $250 a month ($500 for two or more qualifying persons). §21(e)(2):
married filing separately can't claim it (the living-apart exception isn't
modeled). Form 2441 lines 4–5 and their instructions (2025 and draft 2026):
earned income is W-2 box 1 plus Schedule SE line 3 less the deductible half
of SE tax, reduced by any self-employment loss.

2025 rate: 35% less 1 point per $2,000 (or part) of AGI over $15,000, to a
20% floor from AGI $43,001. Every case below is past it, so 20%.
"""

import pytest

from ouch.engine import pipeline
from ouch.model.money import Money, ZERO
from tests.conftest import make_input

CHILD = {"name": "a", "birth_date": "2020-03-01", "relationship": "child"}
CHILD2 = {"name": "b", "birth_date": "2018-03-01", "relationship": "child"}


def _run(data, status="married_filing_jointly", kids=(CHILD,), expenses="3000",
         spouse=None, taxpayer=None, **income):
    raw = {"taxpayer": {"filing_status": status, "state": "", **(taxpayer or {})},
           "dependents": list(kids), "income": income,
           "expenses": {"dependent_care": expenses}}
    if status in ("married_filing_jointly", "married_filing_separately"):
        raw["spouse"] = spouse or {}
    return pipeline.run(make_input(**raw), data, compute_marginals=False)


def _care(r) -> Money:
    return r.trace.get("fed.credits.care").amount if r.trace.has("fed.credits.care") else ZERO


def test_one_earner_couple_gets_nothing(data_federal_only):
    """Issue row 1: MFJ, taxpayer 100,000, spouse no earned income → $0."""
    r = _run(data_federal_only, wages={"taxpayer_w2": "100000"})
    assert _care(r) == ZERO
    assert any("your spouse has no earned income" in w for w in r.warnings)


def test_lower_earner_caps_the_expenses(data_federal_only):
    """Issue row 2: spouse earned 2,000 → 2,000 × 20% = 400."""
    r = _run(data_federal_only, wages={"taxpayer_w2": "100000", "spouse_w2": "2000"})
    assert _care(r) == Money(400)


def test_student_spouse_is_deemed_to_earn_250_a_month(data_federal_only):
    """Spouse a full-time student for 9 months, no wages, one child:
    9 × 250 = 2,250 → 2,250 × 20% = 450."""
    r = _run(data_federal_only, wages={"taxpayer_w2": "100000"},
             spouse={"student_or_disabled_months": 9})
    assert _care(r) == Money(450)


def test_disabled_spouse_500_a_month_with_two_children(data_federal_only):
    """Two qualifying children, spouse unable to care for themselves all
    year: 12 × 500 = 6,000, the full two-child cap → 6,000 × 20% = 1,200."""
    r = _run(data_federal_only, kids=(CHILD, CHILD2), expenses="7000",
             wages={"taxpayer_w2": "100000"},
             spouse={"student_or_disabled_months": 12})
    assert _care(r) == Money(1_200)


def test_deemed_income_or_actual_whichever_is_higher_each_month(data_federal_only):
    """Spouse earned 1,200 (taken as 100 a month) and was a student for
    6 months: 6 × 100 + 6 × max(100, 250) = 2,100 → 2,100 × 20% = 420."""
    r = _run(data_federal_only, wages={"taxpayer_w2": "100000", "spouse_w2": "1200"},
             spouse={"student_or_disabled_months": 6})
    assert _care(r) == Money(420)


def test_both_spouses_students_deems_only_one(data_federal_only):
    """Neither spouse has wages and both were students all year: only one
    can be treated as earning in a month, so the other's $0 is the limit."""
    r = _run(data_federal_only, wages={}, taxpayer={"student_or_disabled_months": 12},
             spouse={"student_or_disabled_months": 12},
             other={"other_income": "60000"})
    assert _care(r) == ZERO
    assert any("only one can be treated as earning" in w for w in r.warnings)


def test_spouse_owned_business_counts_for_the_spouse(data_federal_only):
    """Spouse's Schedule C 3,000: SE tax 15.3% × 92.35% × 3,000 = 423.8865,
    half 211.94325 → spouse earned 2,788.05675 → × 20% = 557.61135."""
    r = _run(data_federal_only, wages={"taxpayer_w2": "100000"},
             business={"owner": "spouse", "schedule_c_net": "3000"})
    assert _care(r).round_cent() == Money("557.61")


def test_self_employment_loss_reduces_earned_income(data_federal_only):
    """Single, W-2 5,000 and a Schedule C loss of 8,000 (other income keeps
    AGI positive): earned income 5,000 − 8,000 < 0 → $0."""
    r = _run(data_federal_only, status="single", wages={"taxpayer_w2": "5000"},
             business={"schedule_c_net": "-8000"}, other={"other_income": "40000"})
    assert _care(r) == ZERO


def test_unmarried_uses_own_earned_income(data_federal_only):
    """Head of household, wages 2,500 and 50,000 of other income:
    expenses limited to 2,500 → × 20% = 500."""
    r = _run(data_federal_only, status="head_of_household",
             wages={"taxpayer_w2": "2500"}, other={"other_income": "50000"})
    assert _care(r) == Money(500)


def test_married_filing_separately_gets_no_credit(data_federal_only):
    r = _run(data_federal_only, status="married_filing_separately",
             wages={"taxpayer_w2": "60000"})
    assert _care(r) == ZERO
    assert any("married filing separately can't claim it" in w for w in r.warnings)


@pytest.mark.parametrize("months", [-1, 13])
def test_months_are_bounded(months):
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        make_input(spouse={"student_or_disabled_months": months})
