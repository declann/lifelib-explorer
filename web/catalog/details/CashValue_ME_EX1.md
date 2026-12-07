---
model: CashValue_ME_EX1
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: space Projection docstring; library index libraries/savings/index.rst; code: space Projection (with cell docstrings and comments); code: model CashValue_ME_EX1 (with cell docstrings and comments)
sources_sha: 563a24201a73f4d3
prompt: prompts/CashValue_ME_EX1.txt
---

### What it models
`CashValue_ME_EX1` is the example model for *savings_example1.ipynb*. It is a variant of `CashValue_ME`, the savings-library model for products with an account value. Its formula code adds a stochastic investment-return generator and a Black-Scholes put formula (`formula_option_put`). Benefits in the code:
- **Death:** the greater of `sum_assured` and the mid-month account value.
- **Maturity:** the greater of `sum_assured` and the account value before premium.

### How it projects
- Monthly steps. `proj_len` is `12 * policy_term - duration_mth(0) + 1`, and all points run to `max_proj_len` (121 steps in `result_cf` for the sample).
- Covers in-force policies and new business, which is flagged by zero or negative `duration_mth`.
- Vectorised: `model_point` repeats each model point for every scenario, with `scen_size = 10000`.
- Stochastic: `inv_return_table` produces monthly lognormal returns with μ=2% and σ=3% from `std_norm_rand`, using seed 1234 and 242 months per scenario.

### Key inputs and assumptions
- `model_point_table`, set to `model_point_1` (1 sample point, 10 fields). `model_point_moneyness` is also referenced.
- `product_spec_table`, `surr_charge_table`, `disc_rate_ann` and `mort_table`.
- Acquisition expense of 5000 and annual maintenance expense of 500, inflated at 1% a year.
- Commissions of 5% of premiums.

### Outputs
- `result_cf`, `result_pols` and `result_pv`. `result_cf` and `result_pols` are totals over all point/scenario rows.
- Individual `pv_*` cells.
- `formula_option_put`.
- Consistency checks: `check_av_roll_
