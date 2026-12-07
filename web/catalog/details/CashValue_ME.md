---
model: CashValue_ME
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page libraries/savings/CashValue_ME.rst; space Projection docstring; code: space Projection (with cell docstrings and comments); code: model CashValue_ME (with cell docstrings and comments)
sources_sha: adc50bfe2fa2c8c5
prompt: prompts/CashValue_ME.txt
---

### What it models
A savings/cash value product with an account value, death benefit (greater of `sum_assured` and account value), surrender and maturity benefits. It reproduces `CashValue_SE` results with the same default product specs, assumptions and data. Four sample specs (`A`–`D`) cover single and level premium, with and without surrender charges, and limited-term and whole life.

### How it projects
- Monthly time step, indexed by `t`.
- Runs all model points to `max_proj_len`, the maximum of `proj_len` across model points.
- Vectorised: each formula operates on all model points at once using Numpy/Pandas.
- Investment returns are drawn from `std_norm_rand` for one selected `scen_id`, using a lognormal formula with μ=2% and σ=3%.

### Key inputs and assumptions
- `model_point_table`: 4 sample points by default. `model_point_10000` is an alternative with 10000 new business points.
- `product_spec_table`, joined in `model_point_table_ext`, and `surr_charge_table`.
- `mort_table` by age and duration (capped at 5), plus `disc_rate_ann`.
- Lapse rate `max(0.1 - 0.02*duration, 0.02)`.
- Acquisition expense 5000 and maintenance expense 500 p.a., with 1% inflation.
- Commissions at 5% of premiums.
- COI at 1.1× monthly mortality, and a maintenance fee of 1%/12 of account value.

### Outputs
- `result_cf`: total Premiums, Claims, Expenses, Commissions and Net Cashflow by `t`. The explorer run gave 121 steps; the docs example shows 1141.
- `result_pv`: 9 present-value columns by model point.
- `result_pols`: policy decrements.
- Checks: `check_av_roll_fwd`, `check_margin` and `check_pv_net_cf`.
- Margin cells: `margin_expense` and `margin_mortality`.

### Worth knowing
- Shorter-term points are projected to the full `max_proj_len`. The docs suggest segmenting with `seg_id`.
- The docs call it a new business model, but the code also handles in-force business (`duration_mth`, `av_pp_init`) and future issues.
- Some docstrings differ from the code:
