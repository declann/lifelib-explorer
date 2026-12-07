---
model: CashValue_ME_EX4
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: space Projection docstring; library index libraries/savings/index.rst; code: space Projection (with cell docstrings and comments); code: model CashValue_ME_EX4 (with cell docstrings and comments)
sources_sha: 1a9555b75c34c451
prompt: prompts/CashValue_ME_EX4.txt
---

### What it models
`CashValue_ME_EX4` is the example model for *savings_example4.ipynb*, built on the `CashValue_ME` savings model, which covers savings products with an account value. Its code sets the maturity benefit to the greater of `sum_assured` and the account value. It also adds `formula_option_put`, a Black-Scholes put formula with `sigma` 0.03 and `r` 0.02, applied to single-premium policies maturing at `t`.

### How it projects
- Monthly time steps. `result_cf` has 121 steps, running to `max_proj_len`.
- Covers in-force and new business, with new business identified by `duration_mth` ≤ 0.
- Vectorised: each model point is repeated for every scenario in `scen_index`, with `scen_size` = 1000.
- Stochastic. Monthly investment returns in `inv_return_table` are lognormal with μ=2% and σ=3%, driven by `std_norm_rand` (seed 1234).

### Key inputs and assumptions
- `model_point_table`, with 9 sample points and 10 fields, joined to `product_spec_table` (premium type, surrender charge, `load_prem_rate`, `is_wl`).
- `disc_rate_ann` for discounting, and `surr_charge_table`.
- Expenses: acquisition 5000; maintenance 500 a year, inflated at 1%.
- Commissions are 5% of premiums.

### Outputs
- `result_cf`: premiums, claims, expenses, commissions and net cashflow, summed over all points and scenarios.
- `result_pols`: policy counts and decrements.
- `result_pv`: present values for each model point and scenario.
- Consistency checks: `check_av_roll_fwd`, `check_margin` and `check_pv_net_cf`.

### Worth knowing
- In the code, `mort_rate`, `lapse_rate`, `coi_rate` and `maint_fee_rate` all return zero. Their docstrings describe non-zero defaults.
- The `commissions` docstring says 100% of first-year premiums, but the code uses 5%.
- `net_cf` also includes investment income and change in account value, which its docstring omits.
- `scen_id` is not used: `inv_return_mth` uses all scenarios at once.
- The documentation mentions 4 default model points; the sample has 9.
