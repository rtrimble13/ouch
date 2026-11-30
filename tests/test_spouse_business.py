"""Self-employment income for both spouses (rtrimble13/ouch#17).

Each self-employed person files their own Schedule SE, with their own
Social Security wage base (IRC §1402(b)); the household adds the results.
2025 data: wage base $176,100; SE factor 92.35%; 12.4% + 2.9%.
"""

import pytest
from pydantic import ValidationError

from ouch.engine import pipeline
from ouch.model.money import Money
from tests.conftest import make_input


def _run(data, **income):
    raw = {"taxpayer": {"filing_status": "married_filing_jointly", "state": ""},
           "spouse": {}, "income": income}
    return pipeline.run(make_input(**raw), data, compute_marginals=False)


def test_two_schedule_ses_each_get_a_wage_base(data_federal_only):
    """The issue's case: each spouse nets 150,000, no W-2s.
    Each: 92.35% × 150,000 = 138,525 (under the 176,100 base) × 15.3%
    = 21,194.325; together 42,388.65. Lumped into one Schedule C it was
    29,870.85: the Social Security part capped at one wage base."""
    r = _run(data_federal_only, business={"schedule_c_net": "150000"},
             spouse_business={"schedule_c_net": "150000"})
    assert r.se_tax.round_cent() == Money("42388.65")
    lumped = _run(data_federal_only, business={"schedule_c_net": "300000"})
    assert lumped.se_tax.round_cent() == Money("29870.85")


def test_half_se_tax_adjustment_sums_both(data_federal_only):
    """AGI = 300,000 − ½ × 42,388.65 = 278,805.675."""
    r = _run(data_federal_only, business={"schedule_c_net": "150000"},
             spouse_business={"schedule_c_net": "150000"})
    assert r.agi.round_cent() == Money("278805.68")


def test_each_coordinates_against_their_own_w2(data_federal_only):
    """Taxpayer W-2 176,100 (whole base used) and Schedule C 50,000;
    spouse no W-2 and Schedule C 50,000.
    Taxpayer: Medicare only, 2.9% × 46,175 = 1,339.075.
    Spouse: 15.3% × 46,175 = 7,064.775. Total 8,403.85."""
    r = _run(data_federal_only, wages={"taxpayer_w2": "176100"},
             business={"schedule_c_net": "50000"},
             spouse_business={"schedule_c_net": "50000"})
    assert r.se_tax.round_cent() == Money("8403.85")


def test_health_premiums_limited_by_their_own_business(data_federal_only):
    """Spouse's plan, $9,000 of premiums, but the spouse's business made only
    $4,000: the deduction is 4,000, even though the taxpayer's business made
    more. AGI = 60,000 + 4,000 − ½ SE tax − 4,000.
    SE: taxpayer 15.3% × 55,410 = 8,477.73; spouse 15.3% × 3,694 = 565.182;
    half of 9,042.912 = 4,521.456 → AGI 55,478.544."""
    r = _run(data_federal_only, business={"schedule_c_net": "60000"},
             spouse_business={"schedule_c_net": "4000", "se_health_premiums": "9000"})
    assert r.agi.round_cent() == Money("55478.54")


def test_spouse_business_feeds_the_spouse_care_limit(data_federal_only):
    """Taxpayer W-2 100,000; spouse's own Schedule C 3,000 → the spouse's
    earned income 3,000 − 211.94325 = 2,788.05675, and the dependent care
    credit is 20% of that (2025 rate)."""
    raw = {"taxpayer": {"filing_status": "married_filing_jointly", "state": ""},
           "spouse": {},
           "dependents": [{"name": "a", "birth_date": "2020-03-01",
                           "relationship": "child"}],
           "income": {"wages": {"taxpayer_w2": "100000"},
                      "spouse_business": {"schedule_c_net": "3000"}},
           "expenses": {"dependent_care": "3000"}}
    r = pipeline.run(make_input(**raw), data_federal_only, compute_marginals=False)
    assert r.trace.get("fed.credits.care").amount.round_cent() == Money("557.61")


def test_qbi_per_business_with_sstb(data_federal_only):
    """MFJ 2025: threshold 394,600, phase-in range 100,000 (Rev. Proc.
    2024-40); no W-2 wages paid or UBIA, so each wage cap is 0.
    Taxpayer's business (not an SSTB) 400,000; spouse's SSTB 100,000.
    SE tax: taxpayer 12.4% × 176,100 + 2.9% × 369,400 = 32,549 (half
    16,274.50); spouse 15.3% × 92,350 = 14,129.55 (half 7,064.775).
    AGI 476,660.725; taxable before QBI 445,160.725; phase-in fraction
    0.50560725 (Form 8995-A Part III).
    Taxpayer: 20% × 383,725.50 × (1 − 0.50560725) = 37,942.221
    Spouse (SSTB: QBI also scaled by 1 − fraction, Part II/Schedule A):
    20% × 92,935.225 × (1 − 0.50560725)² = 4,543.123
    Total 42,485.34, under the 20% × 445,160.725 limit."""
    r = _run(data_federal_only, business={"schedule_c_net": "400000",
                                          "qbi_eligible_income": "400000"},
             spouse_business={"schedule_c_net": "100000",
                              "qbi_eligible_income": "100000", "sstb": True})
    assert r.qbi_deduction.round_cent() == Money("42485.34")


def test_qbi_components_add_below_the_threshold(data_federal_only):
    """Each spouse's Schedule C 40,000 (all QBI). Each SE tax 15.3% × 36,940
    = 5,651.82, half 2,825.91. Each QBI 37,174.09; 20% each 7,434.818;
    total 14,869.636. AGI 74,348.18; taxable before QBI 74,348.18 − 31,500
    = 42,848.18 → limit 8,569.636. The limit binds: 8,569.64."""
    r = _run(data_federal_only,
             business={"schedule_c_net": "40000", "qbi_eligible_income": "40000"},
             spouse_business={"schedule_c_net": "40000", "qbi_eligible_income": "40000"})
    assert r.qbi_deduction.round_cent() == Money("8569.64")


def test_spouse_business_needs_a_joint_return():
    with pytest.raises(ValidationError, match="spouse_business is set but filing status"):
        make_input(taxpayer={"filing_status": "single"},
                   income={"spouse_business": {"schedule_c_net": "1000"}})


def test_owner_spouse_and_spouse_business_conflict():
    with pytest.raises(ValidationError, match="put the spouse's business in"):
        make_input(taxpayer={"filing_status": "married_filing_jointly"}, spouse={},
                   income={"business": {"owner": "spouse", "schedule_c_net": "1000"},
                           "spouse_business": {"schedule_c_net": "1000"}})


def test_existing_profiles_compute_as_before(data_federal_only):
    """Only income.business: unchanged (the golden fixtures and vignettes
    cover this broadly; here the issue's lumped figure)."""
    r = _run(data_federal_only, business={"schedule_c_net": "300000"})
    assert r.se_tax.round_cent() == Money("29870.85")


def test_set_can_address_the_spouse_table(data_federal_only):
    from ouch.config import profile as profile_mod
    raw = {"tax_year": 2025, "taxpayer": {"filing_status": "married_filing_jointly"},
           "spouse": {}}
    profile_mod.apply_override(raw, "income.spouse_business.schedule_c_net", "20000")
    assert raw["income"]["spouse_business"]["schedule_c_net"] in ("20000", 20000)
