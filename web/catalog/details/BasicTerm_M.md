---
model: BasicTerm_M
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page libraries/basiclife/BasicTerm_M.rst; space Projection docstring; code: space Projection (with cell docstrings and comments); code: model BasicTerm_M (with cell docstrings and comments)
sources_sha: 1f83eabcd2b364c0
prompt: prompts/BasicTerm_M.txt
---

### What it models
A basic term life product (generic market) with a death benefit equal to `sum_assured`, monthly level premiums payable for the whole term, and no surrender value. It is a faster reimplementation of `BasicTerm_S`. It uses the same product specs, assumptions and input data and is documented to reproduce the same results.

### How it projects
- New business: all model points are issued at time 0.
- Monthly time step indexed by `t`. Each point's length is `proj_len` (12 × `policy_term` + 1). All points are projected together to `max_proj_len`.
- Vectorised over all model points with NumPy/pandas. Formulas such as `pols_maturity` use boolean multiplication instead of `if` branches.
- Deterministic.

### Key inputs and assumptions
- `model_point_table` (*model_point_table.xlsx*): 10,000 sample points with `age_at_entry`, `sex`, `policy_term`, `policy_count` and `sum_assured`. Rows are selected by editing `model_point`.
- `mort_table` by age and duration. `mort_rate` caps the duration column at 5, and `mort_rate_mth` converts it to a monthly rate.
- `disc_rate_ann`, an annual discount rate curve converted to monthly rates.
- `lapse_rate`: `max(0.1 - 0.02 * duration, 0.02)`.
- Expenses: `expense_acq` 300, `expense_maint` 60 p.a., and `inflation_rate` 1%.
- Commissions are 100% of first-year premiums.
- `premium_pp` = (1 + `loading_prem` 0.5) × `net_premium_pp`, rounded to 2 decimals. The net premium is `pv_claims / pv_pols_if`.

### Outputs
- `result_cf`: total premiums, claims, expenses, commissions and net cashflow for each `t`. In the explorer run this had 121 steps.
- `result_pv`: present values of the same items by model point, from the `pv_` cells.

### Worth knowing
- `sex` and `policy_count` are not used by default. `pols_if_init` is 1 per point.
- The docs say maintenance expenses apply after `t=0`, but `expenses` also charges maintenance at `t=0` (changed in 0.2.0).
- The docs' sample `result_cf` shows 241 rows, but the explorer run produced 121.
- Documented speed: about 580× faster than `BasicTerm_S`.
