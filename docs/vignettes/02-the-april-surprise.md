# Vignette 2 — The April surprise, fixed in July

**Ade and Chidi Okonkwo, married filing jointly, Brooklyn.** Two W-2 incomes
($185k and $96k), one child in kindergarten, Ade's $28k consulting sideline,
and a brokerage account. Last April they owed money they hadn't budgeted for. It is
now July and they would like not to repeat that.

**Commands introduced:** `ouch withhold check`, `ouch withhold solve`,
`ouch withhold w4`
**Concepts:** the safe harbor · dual-earner under-withholding · the taxes no
employer withholds · target modes as a cash-flow choice

---

## The profile

<!-- docs: profile default -->
```toml
schema_version = 2
tax_year       = 2026

[taxpayer]
filing_status  = "married_filing_jointly"
birth_date     = "1986-03-02"
state          = "NY"
locality       = "NYC"

[spouse]
birth_date = "1988-11-19"

[[dependents]]
birth_date   = "2019-05-04"
relationship = "child"

[income.wages]
taxpayer_w2       = 185000
spouse_w2         = 96000
taxpayer_ss_wages = 184500
spouse_ss_wages   = 96000

[income.business]
owner          = "taxpayer"
schedule_c_net = 28000

[income.investment]
interest            = 1200
ordinary_dividends  = 9500
qualified_dividends = 8100
long_term_gains     = 14000

[payments.withholding]
federal_ytd          = 34800
state_ytd            = 11500
local_ytd            = 4200
federal_per_period   = 1450
pay_periods_per_year = 24
periods_remaining    = 11

[payments.prior_year]
agi       = 268000
total_tax = 58900
```

Three details that carry weight later:

- **`taxpayer_ss_wages` / `spouse_ss_wages`** are W-2 box 3, which an
  employer caps at the Social Security wage base ($184,500 for 2026) —
  so Ade's box 3 is lower than box 1. **`owner`** says whose business the
  consulting is. `ouch` uses the owner's box 3 to work out how much of *that
  person's* wage base is left for the consulting income.
- **`periods_remaining = 11`** pins the calendar. Leave it at `0` and `ouch`
  derives it from today's date and the pay-period count.
- **`[payments.prior_year]`** is what makes the prior-year safe-harbor test
  possible at all. Skip it and the analysis degrades to a question mark.

---

## 1. Where do we stand?

<!-- docs: run -->
```bash
$ ouch estimate
```

```
╭─── ouch · Tax Year 2026 · Married Filing Jointly · NY / NYC · fidelity: approximate ───╮
│ Total income                                       $ 333,700                           │
│ Adjusted gross income                              $ 333,325                           │
│ Deduction (standard)                              $ (32,200)                           │
│ Taxable income                                     $ 301,125                           │
│                                                                                        │
│ Federal income tax                                  $ 55,477                           │
│   ordinary                                            $ 52,162                         │
│   preferential (QD + LTCG)                             $ 3,315                         │
│ Self-employment tax                                    $ 750                           │
│ Additional Medicare tax                                $ 512                           │
│ Net investment income tax                              $ 939                           │
│ Credits                                            $ (2,200)                           │
│   ──────────────────────────────────────────────────────────                           │
│ Federal total                                       $ 55,477                           │
│ NY state tax                                        $ 17,520                           │
│ NYC local tax                                       $ 11,325                           │
│   ══════════════════════════════════════════════════════════                           │
│ TOTAL TAX BURDEN                                    $ 84,323                           │
│                                                                                        │
│   Effective rate (of AGI)                               25.30%                         │
│   Effective rate (of gross income)                      25.27%                         │
│   Marginal rate on next dollar (combined)               34.45%                         │
│                                                                                        │
│ Withheld + paid (projected through year end)        $ 66,450                           │
│ ▸ PROJECTED BALANCE DUE                             $ 17,873                           │
│                                                                                        │
│   ⚠  itemizing trails the standard deduction by $16,500                                │
│   ⚠  child tax credit assumes each qualifying child, and you (or at least one spouse   │
│ on a joint return), have a Social Security number valid for employment                 │
│   ⚠  EITC: investment income exceeds the $12,200 limit                                 │
│   ⚠  Federal tax data for 2026 is unverified                                           │
╰────────────────────────────────────────────────────────────────────────────────────────╯
  Estimates only. ouch is not tax advice and does not prepare or file returns. Run `ouch
--explain estimate` for detail.
```

$17,873 due in April. Four lines here never appear on a single-W-2 return, and
between them they explain most of the gap.

### The taxes nobody withheld

**Self-employment tax: $750.** On $28,000 of consulting income? That looks far
too low until you read the rule:

<!-- docs: run -->
```bash
$ ouch explain fed.setax
```

```
fed.setax · $ 750 · Self-employment tax
├── Authority: IRC §1401 · Schedule SE
├── Rule: 92.35% of SE net income; SS portion limited to the wage base remaining after the
│   taxpayer's own W-2 social security wages (the wage base is per person)
└── taxdata.federal.2026 (data reference)
```

Ade's W-2 has already used Ade's entire wage base ($184,500 in box 3), so the
consulting income owes **Medicare only** — $28,000 × 92.35% × 2.9% ≈ $750.

The wage base is **per person**, not per household. Chidi's wages don't count
against Ade's base. If the consulting were Chidi's (`owner = "spouse"`),
Chidi's $96,000 would leave $88,500 of base, the full 15.3% would apply, and
SE tax would be **$3,956**. This coordination trips people up in both
directions: a pleasant surprise here, an unpleasant one for a freelancer with
no W-2 (vignette 4, where the full 15.3% applies).

**Additional Medicare tax: $512.**

```
fed.medicare.additional · $ 512 · Additional Medicare tax
├── Authority: IRC §3101(b)(2) · Form 8959
├── Rule: 0.9% of Medicare wages + SE income above the threshold; employers
│   withhold only above $200k per job
```

The rule statement contains the trap. The threshold is $250,000 for a joint
return, but an *employer* only starts withholding it above $200,000 **per
job**. Neither Ade's $185k nor Chidi's $96k crosses $200k alone, so neither
payroll department withheld a cent — and the household is $56,858 over the
joint threshold. 0.9% of that is $512, due at filing.

**Net investment income tax: $939.** 3.8% on the lesser of net investment
income ($1,200 interest + $9,500 dividends + $14,000 gains = $24,700) and the
MAGI overage. No employer ever withholds NIIT. It arrives entirely at filing.

**Dual-earner under-withholding** is the quiet fourth one, and it has no line
of its own because it is not a tax — it is an arithmetic mismatch. Each
employer's withholding tables assume its own wages are the household's only
income, so each withholds as though the family earned $185k or $96k. The family
actually earns $333,700, and marginal dollars are taxed at 34.45%.

---

## 2. Diagnose the payment position

<!-- docs: run -->
```bash
$ ouch withhold check
```

```
Projected total tax                         $ 84,323
Withheld to date (all jurisdictions)        $ 50,500
Projected additional withholding            $ 15,950     (11 periods × $ 1,450)
Projected total payments                    $ 66,450
────────────────────────────────────────────────────────────
Projected balance due                       $ 17,873

Safe harbor analysis (federal):
  90% of current-year tax                   $ 49,929
  110% of prior-year tax                   $ 64,790
  Projected federal payments                $ 50,750
  Status: ✔ safe harbor met
  ⚠ itemizing trails the standard deduction by $16,500
  ⚠ child tax credit assumes each qualifying child, and you (or at least one spouse on a
joint return), have a Social Security number valid for employment
  ⚠ EITC: investment income exceeds the $12,200 limit
  ⚠ Federal tax data for 2026 is unverified

Estimates only. ouch is not tax advice and does not prepare or file returns.
```

Two separate facts, and conflating them is the classic mistake:

1. **They will owe $17,873 in April.** That is a cash-flow event.
2. **They meet the safe harbor, with $821 to spare.** That is the *penalty*
   question, and the answer is no penalty.

The safe harbor is the lesser of 90% of this year's federal tax ($49,929) and the
prior-year requirement ($64,790 — the **110%** variant, because prior-year AGI
of $268,000 exceeds the high-income threshold; under it, the test would be
100%). Pay the lesser of those and the IRS charges no underpayment penalty
regardless of what you owe at filing. Their federal payments, $50,750 by
year end, clear $49,929; the $17,873 they'll owe is still due in April, just
without a penalty on top.

$821 is a thin margin, though: a bonus, a larger gain or one more consulting
job pushes this year's tax up and the margin away. So the household has a
genuine choice, not a problem with one answer.

**If you have no prior-year figures**, only the current-year test can run.
Paying 90% of this year's tax still settles it; short of that, `ouch` can't
tell whether the prior-year test would have passed, and says so rather than
guessing. Here is the same household with `[payments.prior_year]` left out
and $250 less withheld per paycheck:

<!-- docs: shell sed -e '/^\[payments.prior_year\]/,$d' -e 's/^federal_per_period   = 1450/federal_per_period   = 1200/' ~/.config/ouch/profiles/default.toml > ~/.config/ouch/profiles/no-prior.toml -->
<!-- docs: run keep='current-year|Prior-year|Status' -->
```bash
$ ouch --profile no-prior withhold check
```

```
  90% of current-year tax                   $ 49,929
  Prior-year test unavailable (no prior-year figures)
  Status: ? current-year test shortfall $ 1,929 (prior-year data missing)
  ⚠ Prior-year figures missing — prior-year safe-harbor test disabled
```

This is what vignette 3's prior-year 1040 import is for.

---

## 3. Solve for a target

The solver bisects over the full pipeline — it does not invert a formula, it
re-runs the whole computation until the balance lands where you asked.

### Option A: owe nothing in April

<!-- docs: run -->
```bash
$ ouch withhold solve --target zero --w4
```

```
11 pay periods remain in 2026.

To reach a $0 balance:
  Federal withholding per period          $ 3,074.78
  (currently $ 1,450.00; change of $ 1,624.78 per period, $ 17,873 total)
  Resulting April refund: $ 0

Form W-4 entries (give to ONE employer — the higher earner):
  Step 2:  ☑ check the box (multiple jobs / spouse works)
  ⚠ Dual-earner under-withholding is the most common cause of a surprise April bill; claim
dependents on ONE W-4 only.
  Step 3:  dependents as computed on your return (1 dependent(s))
  Step 4(a) other income: $ 28,000 (self-employment)
  Step 4(c) extra withholding per pay period: $ 1,625
  ouch does not fill out or submit a W-4; enter these with your employer.

Estimates only. ouch is not tax advice and does not prepare or file returns.
```

The W-4 block adapts to the profile. The Step 2 box and the dual-earner warning
appear *because* both spouses have W-2 wages. Step 4(a) appears *because* there
is Schedule C income. The warning about claiming dependents on one W-4 only is
there because doing it on both is how households under-withhold twice in a row.

`ouch withhold w4` is shorthand for exactly this command.

Note what the solver does **not** do: it adjusts federal withholding only. NY
and NYC withholding are read from the profile and projected forward unchanged;
the $17,873 above is the all-jurisdiction balance, closed with federal dollars.
If you want to split the fix across IT-2104 as well, model it by editing the
state per-period figure and re-running.

### Option B: avoid the penalty, keep the cash

<!-- docs: run -->
```bash
$ ouch withhold solve --target safe-harbor
```

```
11 pay periods remain in 2026.

To reach meet the federal safe harbor (penalty avoidance only):
  Federal withholding per period          $ 1,450.00
  (currently $ 1,450.00; change of $ 0.00 per period, $ 0 total)
  Resulting April balance due: $ 17,873

Estimates only. ouch is not tax advice and does not prepare or file returns.
```

**Nothing.** They already meet it, so the solver leaves withholding where it
is. They will owe $17,873 in April, but they keep that money for the rest of
the year and the IRS charges nothing for the privilege.

Which option is right depends on whether they can be trusted to have $17,873 in
April, and on how sure they are of that $821 margin. `ouch` will not decide
that for them; it prices both.

### Option C: something in between

<!-- docs: run -->
```bash
$ ouch withhold solve --target owe:5000
```

```
11 pay periods remain in 2026.

To reach owing $ 5,000 in April:
  Federal withholding per period          $ 2,620.23
  (currently $ 1,450.00; change of $ 1,170.23 per period, $ 12,873 total)
  Resulting April balance due: $ 5,000

Estimates only. ouch is not tax advice and does not prepare or file returns.
```

`--target` accepts `zero`, `safe-harbor`, `owe:AMOUNT`, and `refund:AMOUNT`.
Anything else is a usage error with the list:

```
✖ unknown --target 'wat'
  → use zero, refund:AMOUNT, owe:AMOUNT, or safe-harbor
```

### What if they act later?

<!-- docs: run -->
```bash
$ ouch withhold solve --target zero --periods-remaining 5
```

```
5 pay periods remain in 2026.

To reach a $0 balance:
  Federal withholding per period          $ 6,764.51
  (currently $ 1,450.00; change of $ 5,314.51 per period, $ 26,573 total)
  Resulting April refund: $ 0

Estimates only. ouch is not tax advice and does not prepare or file returns.
```

The same balance, squeezed into five paychecks instead of eleven (and six
fewer paychecks at the old rate, so $26,573 to find instead of $17,873). Acting
in July costs $1,625 more per period; acting in November costs $5,315 more. That is the argument
for running `withhold check` in the summer.

---

## 4. Why withholding, and not a quarterly payment?

They could write a Q3 estimated-payment cheque instead. Withholding is usually
the better instrument, for a reason that is pure timing:

**Withholding is treated as paid evenly across the year, no matter when it
actually happened.** A December increase in withholding retroactively counts
toward Q1. An estimated payment counts on the day it is made and cannot cure an
earlier quarter.

If you are behind and it is late in the year, the payroll department is the
faster fix. Vignette 4 shows the estimated-payment path, which is the right tool
when there is no paycheck to adjust.

---

## 5. Confirming the fix

Once the new W-4 is in effect, update `federal_per_period` in the profile to
the new amount (Option A's $3,075) and re-run:

<!-- docs: shell sed -i 's/^federal_per_period   = 1450/federal_per_period   = 3075/' ~/.config/ouch/profiles/default.toml -->
<!-- docs: run lines=1-12 -->
```bash
$ ouch withhold check
```

```
Projected total tax                         $ 84,323
Withheld to date (all jurisdictions)        $ 50,500
Projected additional withholding            $ 33,825     (11 periods × $ 3,075)
Projected total payments                    $ 84,325
────────────────────────────────────────────────────────────
Projected refund                                 $ 2

Safe harbor analysis (federal):
  90% of current-year tax                   $ 49,929
  110% of prior-year tax                   $ 64,790
  Projected federal payments                $ 68,625
  Status: ✔ safe harbor met
```

A balance within a few dollars of zero, and the safe harbor met by a wide
margin now. Set it with `--target refund:AMOUNT` instead if they'd rather have
a cushion.

---

## What the Okonkwos learned

- Three taxes their employers were never going to withhold: Additional
  Medicare (because the threshold is per-job for withholding but per-household
  for liability), NIIT (never withheld at all), and self-employment tax.
- The **safe harbor** is about penalties, not about owing. They cleared it by
  $821 while still $17,873 short on cash.
- `withhold solve` prices each option: $1,625 more a period to owe nothing, or
  nothing more to stay penalty-free.
- Acting in July costs a third of what acting in November costs.

## Try it yourself

```bash
ouch withhold check
ouch withhold solve --target refund:1000
ouch withhold w4
ouch estimate --set income.business.schedule_c_net=0     # what did the sideline cost?
ouch estimate --set income.business.owner=spouse         # if the consulting were Chidi's
ouch explain fed.niit
```

---

**Previous:** [Vignette 1 — What do I actually pay?](01-first-estimate.md) ·
**Next:** [Vignette 3 — Twelve PDFs and a coffee](03-importing-documents.md)
