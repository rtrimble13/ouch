# EIC and refundable CTC with a Schedule C loss

**Covers:** a business loss nets against wages in earned income (EIC Worksheet B line 4b; Schedule 8812 Earned Income Worksheet line 3)

## Derivation basis

Worked line by line through the 2026 forms with figures from Rev. Proc.
2025-32 §4 and the 2026 IRS forms and draft instructions cited in
`tests/golden_derive/derive.py`, which does not import ouch. Tax on
taxable income below $100,000 is read from the 2026 Tax Table and the
earned income credit from the 2026 EIC Table (draft 2026 Instructions
for Form 1040), not computed by formula; the harness compares money
fields to the dollar (spec §19). **Not** produced by running `ouch`
(spec §16.2).

Regression fixture (rtrimble13/ouch#18): ouch floored the loss at zero, counting earned income as the full $20,025 of wages.

## Computation

### Income (Form 1040 lines 1–11)
- Line 1a wages: 20,025.00
- Schedule C loss -8,000.00: no SE tax (net earnings below $400)
- Schedule 1 line 3 business income: -8,000.00
- **Line 9 total income: 12,025.00**
- **Line 11 AGI: 12,025.00**

### Deductions (lines 12–14)
- Standard deduction: 16,100
- **Line 12e: 16,100.00 (standard)**
- QBI: a -8,000.00 business loss → deduction 0; the loss carries forward as a qualified business loss
- **Line 15 taxable income: 0.00**

### Tax (line 16)
- **Line 16: 0.00**

### Form 6251 (AMT)
- line 1b = taxable income 0.00 = 0.00
- line 2a (line 12e standard deduction): 16,100.00
- line 4 AMTI: 16,100.00
- line 5 exemption: 90,100.00
- line 6: 0.00
- line 7: 26% → 0.00
- line 9 TMT 0.00; line 10 regular tax 0.00
- **line 11 AMT: 0.00**

### Credits
- Schedule 8812: line 8 = 1 × 2,200 = 2,200.00; line 11 = 0.00; line 12 = 2,200.00; line 13 (Credit Limit Worksheet A) = 0.00; **line 14 = 0.00**
  - line 16a 2,200.00; 16b 1,700.00; 17 1,700.00; line 20 = 15% × (12,025.00 − 2,500) = 1,428.75
  - **line 27 ACTC: 1,428.75**
- EIC (EIC Table, 1 child, other column): earned income 12,025.00 → 4,089; AGI 12,025.00 → **4,089** (line 27a)

### Other taxes (Schedule 2)
- none

### Totals
- Line 24 total tax = 0.00 + 0.00 − 0.00 + 0.00 = 0.00
- Refundable credits (lines 27a + 28): 5,517.75
- ouch `federal_total_tax` (line 24 less refundable credits): **-5,517.75**
- Payments (withholding): 500.00 → balance -6,017.75
