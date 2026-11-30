# EIC and refundable CTC from self-employment only

**Covers:** earned income is the Schedule C profit less the deductible half of SE tax (EIC Worksheet B lines 1a-1e)

## Derivation basis

Worked line by line through the 2026 forms with figures from Rev. Proc.
2025-32 §4 and the 2026 IRS forms and draft instructions cited in
`tests/golden_derive/derive.py`, which does not import ouch. Tax on
taxable income below $100,000 is read from the 2026 Tax Table and the
earned income credit from the 2026 EIC Table (draft 2026 Instructions
for Form 1040), not computed by formula; the harness compares money
fields to the dollar (spec §19). **Not** produced by running `ouch`
(spec §16.2).

Regression fixture (rtrimble13/ouch#18): ouch counted the whole profit as earned income, without subtracting half the SE tax. The profit puts earned income at $10,024.92, 8 cents from the EIC Table row midpoint.

## Computation

### Income (Form 1040 lines 1–11)
- Schedule SE (taxpayer): net earnings 92.35% × 10,787.00 = 9,961.79
  - Social Security part: room under the $184,500 wage base = 184,500 − taxpayer's W-2 0.00 = 184,500.00; 12.4% × 9,961.79 = 1,235.26
  - Medicare part: 2.9% × 9,961.79 = 288.89
  - SE tax 1,524.15; deductible half (Schedule 1 line 15) 762.08
- Schedule 1 line 3 business income: 10,787.00
- **Line 9 total income: 10,787.00**
- Line 10 adjustments: 762.08 (half of SE tax)
- **Line 11 AGI: 10,024.92**

### Deductions (lines 12–14)
- Standard deduction: 24,150
- **Line 12e: 24,150.00 (standard)**
- QBI: 10,787.00 − deductible SE tax 762.08 = 10,024.92; 20% = 2,004.98
  - taxable income before QBI = 10,024.92 − 24,150.00 = -14,125.08
  - income limit 20% × (-14,125.08 − net capital gain 0.00) = 0.00 → **QBI deduction 0.00** (line 13b)
  - line 15 0.00 is under the line 16 minimum: active QBI 10,024.92 ≥ 1,000 → **line 17 QBI deduction 400.00**
- **Line 15 taxable income: 0.00**

### Tax (line 16)
- **Line 16: 0.00**

### Form 6251 (AMT)
- line 1b = taxable income 0.00 = 0.00
- line 2a (line 12e standard deduction): 24,150.00
- line 4 AMTI: 24,150.00
- line 5 exemption: 90,100.00
- line 6: 0.00
- line 7: 26% → 0.00
- line 9 TMT 0.00; line 10 regular tax 0.00
- **line 11 AMT: 0.00**

### Credits
- Schedule 8812: line 8 = 1 × 2,200 = 2,200.00; line 11 = 0.00; line 12 = 2,200.00; line 13 (Credit Limit Worksheet A) = 0.00; **line 14 = 0.00**
  - line 16a 2,200.00; 16b 1,700.00; 17 1,700.00; line 20 = 15% × (10,024.92 − 2,500) = 1,128.74
  - **line 27 ACTC: 1,128.74**
- EIC (EIC Table, 1 child, other column): earned income 10,024.92 → 3,409; AGI 10,024.92 → **3,409** (line 27a)

### Other taxes (Schedule 2)
- Schedule SE tax: 1,524.15

### Totals
- Line 24 total tax = 0.00 + 0.00 − 0.00 + 1,524.15 = 1,524.15
- Refundable credits (lines 27a + 28): 4,537.74
- ouch `federal_total_tax` (line 24 less refundable credits): **-3,013.58**
- Payments (withholding): 0.00 → balance -3,013.58
