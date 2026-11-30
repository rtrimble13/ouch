# Both spouses self-employed

**Covers:** two Schedule SEs, each with its own Social Security wage base; QBI per business; Additional Medicare on the combined SE income

## Derivation basis

Worked line by line through the 2026 forms with figures from Rev. Proc.
2025-32 §4 and the 2026 IRS forms and draft instructions cited in
`tests/golden_derive/derive.py`, which does not import ouch. Tax on
taxable income below $100,000 is read from the 2026 Tax Table and the
earned income credit from the 2026 EIC Table (draft 2026 Instructions
for Form 1040), not computed by formula; the harness compares money
fields to the dollar (spec §19). **Not** produced by running `ouch`
(spec §16.2).

Regression fixture (rtrimble13/ouch#17): ouch could hold only one business, so two had to be lumped into one Schedule C with one wage base.

## Computation

### Income (Form 1040 lines 1–11)
- Schedule SE (taxpayer): net earnings 92.35% × 150,000.00 = 138,525.00
  - Social Security part: room under the $184,500 wage base = 184,500 − taxpayer's W-2 0.00 = 184,500.00; 12.4% × 138,525.00 = 17,177.10
  - Medicare part: 2.9% × 138,525.00 = 4,017.23
  - SE tax 21,194.33; deductible half (Schedule 1 line 15) 10,597.16
- Schedule SE (spouse): net earnings 92.35% × 150,000.00 = 138,525.00
  - Social Security part: room under the $184,500 wage base = 184,500 − spouse's W-2 0.00 = 184,500.00; 12.4% × 138,525.00 = 17,177.10
  - Medicare part: 2.9% × 138,525.00 = 4,017.23
  - SE tax 21,194.33; deductible half (Schedule 1 line 15) 10,597.16
- Both Schedule SEs: SE tax 42,388.65; deductible half 21,194.33
- Schedule 1 line 3 business income: 300,000.00
- **Line 9 total income: 300,000.00**
- Line 10 adjustments: 21,194.33 (half of SE tax)
- **Line 11 AGI: 278,805.68**

### Deductions (lines 12–14)
- Standard deduction: 32,200
- **Line 12e: 32,200.00 (standard)**
- QBI (taxpayer's business): 150,000.00 − deductible SE tax 10,597.16 = 139,402.84; 20% = 27,880.57
- QBI (spouse's business): 150,000.00 − deductible SE tax 10,597.16 = 139,402.84; 20% = 27,880.57
  - taxable income before QBI = 246,605.68 (under the 403,500.00 threshold); components 55,761.14; income limit 20% × (246,605.68 − net capital gain 0.00) = 49,321.14 → **QBI deduction 49,321.14** (line 13b)
- **Line 15 taxable income: 197,284.54**

### Tax (line 16)
  - tax on 197,284.54 (Tax Computation Worksheet, married_filing_jointly) = 32,826.60
- **Line 16: 32,826.60**

### Form 6251 (AMT)
- line 1b = taxable income 197,284.54 = 197,284.54
- line 2a (line 12e standard deduction): 32,200.00
- line 4 AMTI: 229,484.54
- line 5 exemption: 140,200.00
- line 6: 89,284.54
- line 7: 26% → 23,213.98
- line 9 TMT 23,213.98; line 10 regular tax 32,826.60
- **line 11 AMT: 0.00**

### Credits
- none

### Other taxes (Schedule 2)
- Form 8959: Part I 0.9% × (0.00 − 250,000.00) = 0.00; Part II 0.9% × (277,050.00 − max(0, 250,000.00 − 0.00)) = 243.45 → **243.45**
- Schedule SE tax: 42,388.65

### Totals
- Line 24 total tax = 32,826.60 + 0.00 − 0.00 + 42,632.10 = 75,458.70
- ouch `federal_total_tax` (line 24 less refundable credits): **75,458.70**
- Payments (withholding): 60,000.00 → balance 15,458.70
