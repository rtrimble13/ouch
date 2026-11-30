# Vignette 7 — The refund that isn't a refund

**Kim Nguyen, 36, head of household, California.** Two children — one in
primary school, one starting community college — $52,000 of wages, daycare
costs, and a small IRA contribution. She has had $2,600 withheld so far and is
bracing for a bill.

**Commands introduced:** none new — this vignette is about reading `estimate
--breakdown` properly
**Concepts:** the ordered credit cascade · nonrefundable vs refundable · the
liability limit · phase-outs and one genuine cliff · negative tax

---

## The profile

<!-- docs: profile default -->
```toml
schema_version = 2
tax_year       = 2026

[taxpayer]
filing_status = "head_of_household"
birth_date    = "1990-08-12"
state         = "CA"

[[dependents]]
name         = "child 1"
birth_date   = "2019-03-08"
relationship = "child"

[[dependents]]
name         = "child 2"
birth_date   = "2007-10-02"
relationship = "child"
student      = true

[income.wages]
taxpayer_w2       = 52000
taxpayer_ss_wages = 52000

[income.investment]
interest = 300

[adjustments]
traditional_ira = 2500

[expenses]
dependent_care = 6000
education_aotc = 4000

[payments.withholding]
federal_ytd          = 2600
state_ytd            = 700
federal_per_period   = 110
pay_periods_per_year = 24
periods_remaining    = 12

[payments.prior_year]
agi       = 49000
total_tax = 2100
```

Two things `ouch` needs and people routinely omit:

- **`birth_date` on every dependent.** Age drives everything here: the child tax
  credit tests age ≤ 16, the dependent-care credit tests age ≤ 12, the EITC
  tests under 19 (or under 24 with `student = true`). Without a birth date those
  tests cannot run.
- **`[expenses]`.** Credit-qualifying expenditure lives in its own section
  because it is not a deduction — `dependent_care`, `education_aotc`, and
  `education_llc` feed credits, not AGI.

---

## 1. The headline

<!-- docs: run -->
```bash
$ ouch estimate
```

```
╭──────── ouch · Tax Year 2026 · Head of Household · CA · fidelity: approximate ─────────╮
│ Total income                                        $ 52,300                           │
│ Adjusted gross income                               $ 49,800                           │
│ Deduction (standard)                              $ (24,150)                           │
│ Taxable income                                      $ 25,650                           │
│                                                                                        │
│ Federal income tax                                   $ 2,724                           │
│   ordinary                                             $ 2,724                         │
│ Credits                                            $ (6,820)                           │
│   ──────────────────────────────────────────────────────────                           │
│ Federal total                                      $ (4,096)                           │
│   ══════════════════════════════════════════════════════════                           │
│ TOTAL TAX BURDEN                                   $ (4,096)                           │
│                                                                                        │
│   Effective rate (of AGI)                               -8.22%                         │
│   Effective rate (of gross income)                      -7.83%                         │
│   Marginal rate on next dollar (combined)               21.06%                         │
│                                                                                        │
│ Withheld + paid (projected through year end)         $ 4,620                           │
│ ▸ PROJECTED REFUND                                   $ 8,716                           │
│                                                                                        │
│   ⚠  itemizing trails the standard deduction by $23,450                                │
│   ⚠  $26 of saver's credit lost to the liability limit                                 │
│   ⚠  child tax credit assumes each qualifying child, and you (or at least one spouse   │
│ on a joint return), have a Social Security number valid for employment                 │
│   ⚠  $1,000 of child/dependent credit lost to the liability limit                      │
│   ⚠  Federal tax data for 2026 is unverified                                           │
│   ⚠  State tax data (CA 2026) is unverified                                            │
╰────────────────────────────────────────────────────────────────────────────────────────╯
  Estimates only. ouch is not tax advice and does not prepare or file returns. Run `ouch
--explain estimate` for detail.
```

A **negative** federal total and a **-8.22% effective rate**. That is not a
display bug: refundable credits can push liability below zero, and the federal
government pays Kim $4,096 on top of returning her withholding.

Her $8,716 refund is therefore two different things stacked together: $4,620 of
her own money coming back (federal and California withholding; her California
tax is zero once its exemption credits apply), and $4,096 of net transfer. Only
one of those is worth adjusting a W-4 over.

Note also the **21.06% marginal rate** on a $25,650 taxable income. She is
nominally in the 12% bracket, yet the bracket contributes nothing at the
margin: another dollar's 12% of tax is cancelled by child credit that
currently has no liability to offset (section 2). All 21.06 points are the
earned income credit phasing out — the most under-appreciated marginal rate in
the code, and one a bracket table cannot show you.

---

## 2. The cascade, line by line

<!-- docs: run keep='^(?![╭│╰]|  Estimates|--explain)' -->
```bash
$ ouch estimate --breakdown
```

```
fed.income.wages · $ 52,000 · Wages
  sum of W-2 box 1 wages
fed.income.capital · $ 0 · Net capital gain/(loss) in income
  statutory netting: ST vs ST, LT vs LT, cross-net, ordinary offset limited
fed.setax · $ 0 · Self-employment tax
  92.35% of SE net income; SS portion limited to the wage base remaining after the
  taxpayer's own W-2 social security wages (the wage base is per person)
fed.adjustments · $ 2,500 · Above-the-line adjustments
  ½ SE tax + SE health (limited to SE income) + IRA/HSA/retirement and other adjustments
fed.income.total · $ 52,300 · Total income
  sum of all income included in gross income, by rate group
fed.agi · $ 49,800 · Adjusted gross income
  total income less above-the-line adjustments
fed.deduction · $ 24,150 · Deduction (standard)
  max(standard $24,150, itemized $700)
fed.taxable · $ 25,650 · Taxable income
  AGI less deduction less QBI
fed.tax.ordinary · $ 2,724 · Ordinary income tax
  progressive brackets applied to ordinary taxable income, computed as if preferential
  income did not exist
fed.tax.preferential · $ 0 · Tax on qualified dividends and LTCG
  preferential income stacks on top of ordinary income and fills the 0/15/20 brackets from
  that floor
fed.credits.care · $ 1,050 · Child and dependent care credit
  nonrefundable credit, clamped to remaining liability
fed.credits.aotc · $ 1,500 · American opportunity credit (nonrefundable 60%)
  nonrefundable credit, clamped to remaining liability
fed.credits.saver · $ 174 · Saver's credit
  nonrefundable credit, clamped to remaining liability
fed.credits.aotc_refundable · $ 1,000 · American opportunity credit (refundable 40%)
  refundable credit
fed.credits.actc · $ 1,700 · Additional child tax credit
  refundable credit
fed.credits.eitc · $ 1,396 · Earned income credit
  refundable credit
fed.tax.total · $ -4,096 · Federal total tax
  income tax + AMT + SE tax + Additional Medicare + NIIT − credits
ca.agi · $ 49,800 · CA AGI
  federal_agi + additions − subtractions
ca.taxable · $ 38,000 · CA taxable income
  state AGI less deduction and exemptions
ca.tax · $ 0 · CA income tax
  progressive rate schedule less credits
total.tax · $ -4,096 · Total tax, all jurisdictions
  federal + state + local
total.payments · $ 4,620 · Withholding and estimated payments projected through year end
  YTD withholding + per-period × periods remaining + estimates
total.balance · $ -8,716 · Projected balance due / (refund)
  total tax less total payments
```

**The order is the point.** Nonrefundable credits are applied in sequence, each
clamped to what is left of the liability:

| Step | Credit | Amount | Liability left |
|---|---|---|---|
| — | Ordinary income tax | | $2,724 |
| 1 | Child and dependent care | $1,050 | $1,674 |
| 2 | AOTC, nonrefundable 60% | $1,500 | $174 |
| 3 | Saver's credit | **$174** of $200 | **$0** |
| 4 | Child tax credit / ODC | $0 | $0 |

Then refundable credits are applied, and they may drive the total negative:

| | Credit | Amount |
|---|---|---|
| 5 | AOTC, refundable 40% | $1,000 |
| 6 | Additional child tax credit | $1,700 |
| 7 | Earned income credit | $1,396 |
| | **Refundable total** | **$4,096** |

CTC is applied **last** among the nonrefundable credits on purpose: its
refundable spill-over (the ACTC) is computed on whatever residue survives the
liability clamp, so putting it last maximises what can be recovered.

### Where the $1,000 warning comes from

```
⚠ $1,000 of child/dependent credit lost to the liability limit
```

Kim's gross child credit is $2,700 — $2,200 for the seven-year-old plus $500 of
other-dependent credit for the nineteen-year-old, who is over the CTC age limit
of 16 but still a dependent. No liability remained when CTC's turn came, so all
$2,700 was residue. The ACTC recovered $1,700 of that (the 2026 per-child
refundable cap, and only the seven-year-old counts). The last **$1,000 simply
evaporates** — nonrefundable credit with no liability to offset and no
refundable route. (The saver's credit lost $26 the same way, one step earlier.)

`ouch` says so rather than quietly netting it away, because it is exactly the
kind of thing worth planning around: another $1,000 of tax liability this year
would have cost her nothing. That is also why the 12% bracket vanished from her
marginal rate above.

---

## 3. Reading each credit

### Child and dependent care — $1,050 on $6,000 of expenses

Two limits bite. Only the **seven-year-old** counts (the age test is ≤ 12), so
the expense cap is the one-child figure of $3,000, not $6,000. Then the rate:
from 2026 it starts at 50% and falls one point per $2,000 of AGI above $15,000
to 35%, holds there, and only above $75,000 ($150,000 on a joint return) falls
again toward 20%. At $49,800 of AGI it's 35%.

$3,000 × 35% = **$1,050**. The other $3,000 of daycare spending earns nothing.
(Under the 2025 rules this same family got 20%, $600.)

### AOTC — split 60/40 by statute

$4,000 of qualified education expenses gives 100% of the first $2,000 plus 25%
of the next $2,000 = **$2,500**. The American Opportunity credit is 40%
refundable by law, so `ouch` reports it as two lines: $1,500 nonrefundable
(entering the cascade at step 2) and $1,000 refundable (step 5). That split is
why the AOTC is worth having even with no liability left.

Its cousin, the Lifetime Learning credit (`expenses.education_llc`), is 20% of
up to $10,000 and entirely nonrefundable.

### Saver's credit — $174 of $200

$2,500 of IRA contribution, capped at the $2,000 contribution ceiling, times the
rate for her AGI tier. At $49,800 as head of household she is in the **10%**
band; at $39,375 or less it would be 20%, and at $36,375 or less it would be
**50%** (2026 Form 8880). Here the rate barely matters: only $174 of liability
was left for it.

That is a genuine planning lever. Fidelity here is `approximate` — full-time
student and dependent exclusions and recent-distribution offsets are not
modeled.

### Child tax credit — one child, one other dependent

`qualifying_age_max` is 16, so the nineteen-year-old college student is an
"other dependent" worth $500, not a child worth $2,200. Phase-out starts at
$200,000 of AGI for head of household — irrelevant here, but it is why a
high-income household sees this line shrink by $50 per $1,000 of excess AGI.

You can override the engine's test per dependent with
`qualifies_ctc = true` / `false` when you know something it cannot see.

### EITC — a trapezoid, and one real cliff

The EITC phases **in** on earned income, **plateaus**, then phases **out** on
the greater of earned income and AGI. Kim is on the phase-out slope, which is a
whole of that 21.06% marginal rate.

It also carries the sharpest edge in the whole credit suite: an
**investment-income limit** that is a genuine cliff, not a phase-out. Below the
threshold you get the credit; one dollar over, you get nothing.

<!-- docs: run keep='Credits|Federal total|EITC' -->
```bash
$ ouch estimate --set income.wages.taxpayer_w2=22000 --set income.investment.interest=12200
$ ouch estimate --set income.wages.taxpayer_w2=22000 --set income.investment.interest=12300
```

```
│ Credits                                            $ (9,126)                           │
│ Federal total                                      $ (8,371)                           │
│ Credits                                            $ (3,465)                           │
│ Federal total                                      $ (2,700)                           │
│   ⚠  EITC: investment income exceeds the $12,200 limit                                 │
```

**$100 of extra interest costs $5,671.** At $12,200 of interest (exactly the
2026 limit) the earned income credit is $5,671; at $12,300 it is gone, and the
second run says why. An effective marginal rate of 5,671% on that hundred
dollars. `ouch` computes
marginal rates numerically precisely so edges like this are visible instead of
theoretical.

(You may see that EITC warning on a high-income profile too, as the Okonkwos did
in vignette 2. It is stating why the credit is zero, not implying you were close
to qualifying.)

---

## 4. Mapping the phase-out region

Credits make the marginal rate curve strange. Sweep it:

<!-- docs: run -->
```bash
$ ouch scenario sweep --var income.wages.taxpayer_w2 --range 20000:80000:10000 \
                      --metric marginal_rate_combined
```

```
income.wages.taxpayer_w2     Total tax   Δ tax/Δ var     marginal_rate_comb
──────────────────────────────────────────────────────────────
        20,000       -10,016             —                 0.0000
        30,000        -8,729        12.87%                 0.2106
        40,000        -6,623        21.06%                 0.2106   ⚠ cliff
        50,000        -4,517        21.06%                 0.2106
        60,000        -2,700        18.17%                 0.0540
        70,000        -1,366        13.34%                 0.1200
        80,000            78        14.44%                 0.1600

⚠ Cliff detected at income.wages.taxpayer_w2 ≈ 40,000: marginal rate jumps to 21.1% — a
threshold or phase-out sits between the neighboring steps

Estimates only. ouch is not tax advice and does not prepare or file returns.
```

Read the `Δ tax/Δ var` column top to bottom. The cost of each extra $10,000 of
wages **rises** from 12.87% to 21.06%, then **falls** to 18.17% and 13.34%
before climbing again. That is not a bracket doing that — brackets only go up.
It is the earned income credit phasing out through the middle of the range
(it's gone by about $59,000) while income tax is still being cancelled by
unused child credit; after that the ordinary rate schedule takes over, with
the child credit absorbing liability for a while longer.

Total tax stays negative until somewhere between $70,000 and $80,000. A
household in this region can face a higher marginal cost on additional income
than one earning three times as much — which is the single most useful thing
`ouch` can show a family in it.

---

## 5. What to do with it

Kim's $8,716 refund is about half her own withholding. `ouch withhold solve
--target zero` would move her federal withholding into her paychecks, where it is
useful in March rather than the following April.

The planning items the trace surfaces:

- **$1,026 of credit is being lost** to the liability limit: $1,000 of child
  credit and $26 of saver's credit.
- **$3,000 of daycare spending earns nothing**, because only one child passes
  the age-12 test.
- **The saver's credit rate is tiered at 10% / 20% / 50%** by AGI, and she is in
  the lowest band. An above-the-line deduction that lowers AGI could be worth
  far more than its bracket value by moving her a tier.
- **Investment income has a hard EITC cliff.** Worth knowing before moving cash
  into a taxable account.

---

## What Kim learned

- Nonrefundable credits apply **in order** and are clamped to remaining
  liability; refundable ones apply after and can go negative. `--breakdown`
  shows the exact sequence.
- The AOTC's 60/40 split is why it still pays when liability hits zero.
- Her marginal rate is **21.06%**, though her bracket is 12%: the earned
  income credit is phasing out, and the bracket itself is cancelled by unused
  child credit.
- The EITC investment-income limit is a **cliff**: $100 of interest cost $5,671
  in the modelled case.
- Ages on dependents are load-bearing — 12 for care, 16 for CTC, 19/24 for
  EITC.

## Try it yourself

```bash
ouch estimate --breakdown
ouch explain fed.credits.eitc
ouch estimate --set expenses.dependent_care=3000        # identical result: the extra $3k earns nothing
ouch scenario sweep --var adjustments.traditional_ira --range 0:7000:500
ouch estimate --set expenses.education_llc=10000       # add a Lifetime Learning claim
```

> `--set` and scenario patches address **tables**, not list elements.
> `--set dependents.0.birth_date=...` fails with
> `'dependents' is not a table` — edit the dependent in the profile instead.

---

**Previous:** [Vignette 6 — December, and a losing position](06-harvesting-losses.md) ·
**Next:** [Vignette 8 — Half a year in two states](08-moving-states.md)
