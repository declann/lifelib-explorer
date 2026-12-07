---
model: BasicTerm_SC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page libraries/basiclife/BasicTerm_SC.rst; space Data docstring; space Projection docstring; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model BasicTerm_SC (with cell docstrings and comments)
sources_sha: 7edc10eeb59de637
prompt: prompts/BasicTerm_SC.txt
---

### What it models
A basic term life policy, as a variant of `BasicTerm_S` restructured so that it compiles efficiently with Cython via modelx-cython. Death benefit (`claim_pp`) equals `sum_assured`. Monthly premiums are payable for the whole policy term, and there is no surrender value.

### How it projects
- New business: all model points are issued at time 0.
- Monthly time step, with `proj_len` = `12 * policy_term() + 1` months (121 steps for the sample point).
- Deterministic.
- One model point per projection. `Projection` is parameterized by the array index `idx` rather than `point_id`, e.g. `Projection[9999]`.

### Key inputs and assumptions
- The `Data` space reads `model_point_table.xlsx` (10,000 points, 5 fields), `mort_table.xlsx` and `disc_rate_ann.xlsx`, and serves them as NumPy arrays.
- Mortality is by attained age and duration (capped at 5) and converted to monthly rates.
- Annual discount rates are converted to monthly rates.
- Lapse rate is `max(0.1 - 0.02 * duration(t), 0.02)`.
- Expenses: acquisition expense of 300 at `t=0`, plus maintenance of 60 a year inflated at 1%.
- Commissions are 100% of premium in the first policy year.
- `premium_pp` = `(1 + loading_prem) * net_premium_pp`, with a loading of 0.5, rounded to 2 decimals. The net premium equates PV of premiums to PV of claims.

### Outputs
- `result_cf`: monthly Premiums, Claims, Expenses, Commissions and Net Cashflow.
- `result_pv`: present values of those flows and each one as a % of premium PV.
- `check_pv_net_cf` checks that the PV components sum to the PV of net cash flow.

### Worth knowing
- The compiled model runs about 7–8 times faster than its exported nomx model and gives the same results as `BasicTerm_S`.
- The docs show `result_cf` with 8 columns, including policy decrements, but the code returns only the 5 cash flow columns.
- `pols_if_init` is fixed at 1, so `policy_count` is not used. `sex` is not used either.
