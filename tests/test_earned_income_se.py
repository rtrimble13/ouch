"""Earned income for the EIC and the additional child tax credit when there
is self-employment income (rtrimble13/ouch#18).

Form 1040 instructions (2025), EIC Worksheet B: Part 1 line 1a is Schedule
SE line 3 (the Schedule C profit or loss), line 1d the deductible half of SE
tax, line 1e = 1c − 1d; Part 2 line 2b is the Schedule C "net profit or
(loss)" when no Schedule SE is filed; Part 4 line 4b *combines* them with
wages, and there is no credit if it is zero or less. Schedule 8812
instructions (2025), Earned Income Worksheet: line 3 combines wages and the
Schedule C profit or (loss), line 5 subtracts Schedule 1 line 15. So a loss
nets against wages, and a profit counts net of half the SE tax.

2025 figures (Rev. Proc. 2024-40 §2.05–2.06): EITC with one child 34% of
earned income up to 12,730 (maximum 4,328), phase-out from AGI 23,350
(30,470 joint); refundable CTC 15% of earned income over 2,500, at most
1,700 a child. Every case has AGI under the standard deduction, so no tax
and the whole 2,200 CTC is left for the refundable part.
"""

from ouch.engine import pipeline
from ouch.model.money import Money, ZERO
from tests.conftest import make_input

CHILD = {"name": "a", "birth_date": "2018-03-01", "relationship": "child"}


def _run(data, status="single", spouse=None, **income):
    raw = {"taxpayer": {"filing_status": status, "state": ""},
           "dependents": [CHILD], "income": income}
    if status == "married_filing_jointly":
        raw["spouse"] = spouse or {}
    return pipeline.run(make_input(**raw), data, compute_marginals=False)


def _credit(r, id) -> Money:
    return r.trace.get(id).amount if r.trace.has(id) else ZERO


def test_schedule_c_loss_nets_against_wages(data_federal_only):
    """The issue's case: wages 20,000, Schedule C −8,000 → earned income
    12,000 (not 20,000). EITC 34% × 12,000 = 4,080 (was the 4,328 maximum);
    ACTC 15% × (12,000 − 2,500) = 1,425 (was the 1,700 cap); refundable
    total 5,505 (was 6,028)."""
    r = _run(data_federal_only, wages={"taxpayer_w2": "20000"},
             business={"schedule_c_net": "-8000"})
    assert r.agi == Money(12_000)
    assert _credit(r, "fed.credits.eitc") == Money(4_080)
    assert _credit(r, "fed.credits.actc") == Money(1_425)
    assert r.credits_refundable == Money(5_505)


def test_profit_counts_net_of_half_the_se_tax(data_federal_only):
    """Schedule C 10,000, no wages: SE tax 15.3% × 92.35% × 10,000 =
    1,412.955, half 706.4775 → earned income 9,293.5225. EITC 34% =
    3,159.79765 (was 3,400); ACTC 15% × 6,793.5225 = 1,019.028375.
    To the cent: 3,159.80 and 1,019.03."""
    r = _run(data_federal_only, business={"schedule_c_net": "10000"})
    assert _credit(r, "fed.credits.eitc").round_cent() == Money("3159.80")
    assert _credit(r, "fed.credits.actc").round_cent() == Money("1019.03")


def test_loss_larger_than_wages_leaves_no_earned_income(data_federal_only):
    """Wages 5,000, Schedule C −8,000, 12,000 of other income (AGI 9,000):
    earned income −3,000 → no EITC and no refundable CTC (they were 1,700
    and 375 with the loss ignored)."""
    r = _run(data_federal_only, wages={"taxpayer_w2": "5000"},
             business={"schedule_c_net": "-8000"},
             other={"other_income": "12000"})
    assert r.agi == Money(9_000)
    assert _credit(r, "fed.credits.eitc") == ZERO
    assert _credit(r, "fed.credits.actc") == ZERO
    assert r.credits_refundable == ZERO


def test_spouse_loss_nets_against_taxpayer_wages(data_federal_only):
    """Joint: the worksheets include the spouse's amounts. Taxpayer wages
    15,000, spouse's Schedule C −5,000 → earned income 10,000. EITC 3,400;
    ACTC 15% × 7,500 = 1,125; total 4,525."""
    r = _run(data_federal_only, status="married_filing_jointly",
             wages={"taxpayer_w2": "15000"},
             spouse_business={"schedule_c_net": "-5000"})
    assert _credit(r, "fed.credits.eitc") == Money(3_400)
    assert _credit(r, "fed.credits.actc") == Money(1_125)
    assert r.credits_refundable == Money(4_525)
