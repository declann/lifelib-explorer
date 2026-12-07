---
model: LTC_JP_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: LTC_JP_S model docstring; docs page libraries/jplib/products/nursing_care/LTC_JP_S/LTC_JP_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model LTC_JP_S (with cell docstrings and comments)
sources_sha: 7014cd7df47638e3
prompt: prompts/LTC_JP_S.txt
---

### What it models
- Gross best-estimate liability cash flows for a single policy of Japanese private nursing-care insurance (介護保険), on the 公的介護保険連動型 (public-scheme-linked) design.
- Benefits and features:
  - 介護一時金: a once-only lump sum at 要介護2以上.
  - 介護年金: an annuity paid annually in advance from 要介護3以上, capped at `annuity_max()` instalments (ten on the composite).
  - 保険料払込免除: a premium waiver from 要介護1以上.
  - Expenses and commission.
- Structurally it is incidence into an absorbing state: a three-state chain of healthy, in care and dead.

### How it projects
- Monthly steps on a 0-based policy-month index `t`, running to the mortality table's terminal age (116 male, 118 female). The anchor cell has 684 steps.
- Every model point is new business at `t = 0`.
- One model point at a time: `Projection[point_id]` is an ItemSpace.
- Deterministic and expected-value based.
- Care incidence comes from the 認定率 prevalence through a two-term prevalence-to-incidence identity (`inc_rate`).
- Nested ledgers `care_w`, `care_l` and `care_n` sit alongside `pols_act`.

### Key inputs and assumptions
- Five external CSVs, read once by `Data`:
  - `model_point_table.csv` (8 points)
  - `mort_table.csv`
  - `lapse_table.csv`
  - `prevalence_table.csv`
  - `grade_share_table.csv`
- The office premium is a model-point input, not computed.
- `mort_be_factor = 1.25` and care-state multiple `care_mort_mult = 2.75`.
- A sub-65 特定疾病 gate (`f_age`).
- Optional modules:
  - state-tested annuity with recovery
  - anti-selective lapse
  - 認知症一時金特約
  - 1-year 不担保期間

### Outputs
- `result_cf()` gives monthly cash flows, with `net_cf` income-positive:
  - policy counts
  - premiums
  - lump, annuity, dementia and lapse claims
  - expenses, claim expenses and commissions
- `result_pols()` gives decrements and rates.
- Cash flows only; there are no present values.
- Identity checks: `check_pols_roll_fwd`, `check_nesting`, `check_ann_ledger` and `check_net_cf`.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result. All quantitative bases are standardizations.
- `mort_table.csv` is a log-linear construction, not a copy of 第三分野標準生命表2018.
- There is no death benefit, surrender value or maturity, and no 自動振替貸付. `claims_lapse` is published as zeros.
- Premium and lapse apply to `pols_act` only.
- The model is not portable without its parent-folder CSVs.
- Its documentary chassis is `Medical_JP_S`, but it does not inherit from it in modelx.
