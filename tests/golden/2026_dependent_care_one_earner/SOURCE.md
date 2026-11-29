# Dependent care credit: one-earner couple

**Covers:** §21(d)(1): expenses limited to the lower-earning spouse's earned income, so a couple with one earner gets no care credit

## Derivation basis

Worked line by line through the 2026 forms with figures from Rev. Proc.
2025-32 §4 and the 2026 IRS forms and draft instructions cited in
`tests/golden_derive/derive.py`, which does not import ouch. Tax on
taxable income below $100,000 is read from the 2026 Tax Table and the
earned income credit from the 2026 EIC Table (draft 2026 Instructions
for Form 1040), not computed by formula; the harness compares money
fields to the dollar (spec §19). **Not** produced by running `ouch`
(spec §16.2).

Regression fixture (rtrimble13/ouch#16): ouch used household earned income and allowed $1,050.

## Computation

### Income (Form 1040 lines 1–11)
- Line 1a wages: 125,025.00
- **Line 9 total income: 125,025.00**
- **Line 11 AGI: 125,025.00**

### Deductions (lines 12–14)
- Standard deduction: 32,200
- **Line 12e: 32,200.00 (standard)**
- **Line 15 taxable income: 92,825.00**

### Tax (line 16)
  - tax on 92,825.00: 2026 Tax Table row 92,800–92,850, married_filing_jointly column = 10,643
- **Line 16: 10,643.00**

### Form 6251 (AMT)
- line 1b = taxable income 92,825.00 = 92,825.00
- line 2a (line 12e standard deduction): 32,200.00
- line 4 AMTI: 125,025.00
- line 5 exemption: 140,200.00
- line 6: 0.00
- line 7: 26% → 0.00
- line 9 TMT 0.00; line 10 regular tax 10,643.00
- **line 11 AMT: 0.00**

### Credits
- Form 2441: expenses 4,000.00, limit 3,000.00 (1 children), lower earner 0.00 → 0.00; 2026 Phaseout Schedule rate at AGI 125,025.00: 0.35 → **0.00**
- Schedule 8812: line 8 = 1 × 2,200 = 2,200.00; line 11 = 0.00; line 12 = 2,200.00; line 13 (Credit Limit Worksheet A) = 10,643.00; **line 14 = 2,200.00**

### Other taxes (Schedule 2)
- none

### Totals
- Line 24 total tax = 10,643.00 + 0.00 − 2,200.00 + 0.00 = 8,443.00
- ouch `federal_total_tax` (line 24 less refundable credits): **8,443.00**
- Payments (withholding): 12,000.00 → balance -3,557.00
