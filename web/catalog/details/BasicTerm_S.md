---
model: BasicTerm_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page libraries/basiclife/BasicTerm_S.rst; space Projection docstring; code: space Projection (with cell docstrings and comments); code: model BasicTerm_S (with cell docstrings and comments)
sources_sha: 40fc8b0c9513ed84
prompt: prompts/BasicTerm_S.txt
---

### What it models
The most basic cashflow model in lifelib. It covers a level-premium plain term product with no surrender value. It projects premiums, claims, expenses and commissions for a selected model point and calculates their present values.

### How it projects
- Monthly time step, new business: all model points are issued at `t=0`.
- Horizon is `proj_len` = `12 * policy_term() + 1` months. For a 10-year term this gives 121 steps in `result_cf`.
- Deterministic, one model point at a time. The point is selected by `point_id` (default `1`).
- The `Projection` space is parameterised by `point_id`, so dynamic child spaces (`Projection[1]`, `Projection[2]`, …) can hold several points.

### Key inputs and assumptions
- `model_point_table` (`model_point_table.xlsx`) holds 10,000 sample points with `age_at_entry`, `sex`, `policy_term`, `policy_count` and `sum_assured`.
- `mort_table` (`mort_table.xlsx`) gives annual rates by age and duration, with duration capped at 5. These are converted to monthly rates.
- `disc_rate_ann` (`disc_rate_ann.xlsx`) gives annual rates by year, converted to monthly.
- Lapse rate is `max(0.1 - 0.02 * duration(t), 0.02)`.
- Expenses: acquisition expense of 300 at `t=0`, and maintenance expense of 60 per annum inflated at 1%.
- Commission is 100% of premium in the first year and 0 afterwards.
- Monthly premium is `(1 + loading_prem)` × `net_premium_pp`, with a loading of 0.5, rounded to 2 decimals.
- `net_premium_pp` = `pv_claims() / pv_pols_if()`.

### Outputs
- `result_cf`: monthly Premiums, Claims, Expenses, Commissions and Net Cashflow as a DataFrame.
- `result_pv`: present values of these cashflows and each as a percentage of PV premiums.
- `check_pv_net_cf` verifies the PV summation.

### Worth knowing
- `sex` and `policy_count` are not used by default. The death benefit equals `sum_assured`.
- The documented `result_cf` example shows 8 columns, including policy counts. The code produces only the 5 cashflow columns.
- Running many points is slow: more than a minute for 1,000 points. For larger volumes the documentation suggests `BasicTerm_M`.
