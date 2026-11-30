# Massachusetts: joint return, two children

**Covers:** MA 5% tax with status-based personal and dependent exemptions

## Derivation basis

Worked line by line through the 2026 forms with figures from Rev. Proc.
2025-32 §4 and the 2026 IRS forms and draft instructions cited in
`tests/golden_derive/derive.py`, which does not import ouch. Tax on
taxable income below $100,000 is read from the 2026 Tax Table and the
earned income credit from the 2026 EIC Table (draft 2026 Instructions
for Form 1040), not computed by formula; the harness compares money
fields to the dollar (spec §19). **Not** produced by running `ouch`
(spec §16.2).

State figures: MA DOR 2026 Form 1-ES and the DRAFT 2026 Form 1 (line 2 exemptions). ouch's 2026 MA file carries these figures; the derivation types them from the source, not the file.

## Computation

### Income (Form 1040 lines 1–11)
- Line 1a wages: 180,000.00 (taxpayer 120,000.00, spouse 60,000.00)
- **Line 9 total income: 180,000.00**
- **Line 11 AGI: 180,000.00**

### Deductions (lines 12–14)
- Standard deduction: 32,200
- **Line 12e: 32,200.00 (standard)**
- **Line 15 taxable income: 147,800.00**

### Tax (line 16)
  - tax on 147,800.00 (Tax Computation Worksheet, married_filing_jointly) = 21,940.00
- **Line 16: 21,940.00**

### Form 6251 (AMT)
- line 1b = taxable income 147,800.00 = 147,800.00
- line 2a (line 12e standard deduction): 32,200.00
- line 4 AMTI: 180,000.00
- line 5 exemption: 140,200.00
- line 6: 39,800.00
- line 7: 26% → 10,348.00
- line 9 TMT 10,348.00; line 10 regular tax 21,940.00
- **line 11 AMT: 0.00**

### Credits
- Schedule 8812: line 8 = 2 × 2,200 = 4,400.00; line 11 = 0.00; line 12 = 4,400.00; line 13 (Credit Limit Worksheet A) = 21,940.00; **line 14 = 4,400.00**

### Other taxes (Schedule 2)
- none

### Totals
- Line 24 total tax = 21,940.00 + 0.00 − 4,400.00 + 0.00 = 17,540.00
- ouch `federal_total_tax` (line 24 less refundable credits): **17,540.00**
- Payments (withholding): 20,000.00 → balance -2,460.00

### Massachusetts (Form 1)
- Massachusetts AGI taken as federal AGI 180,000.00 (wages only)
- Line 2 exemptions: personal 8,800 + 2 × 1,000 dependents = 10,800.00
- Taxable 169,200.00; line 22 tax at 5% (no surtax under $1,107,750): **8,460.00**
- **Total tax, all jurisdictions: 26,000.00**; balance 6,000.00
