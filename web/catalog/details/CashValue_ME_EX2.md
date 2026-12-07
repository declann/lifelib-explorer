---
model: CashValue_ME_EX2
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: space Projection docstring; library index libraries/savings/index.rst; code: space Projection (with cell docstrings and comments); code: space Summary (with cell docstrings and comments); code: model CashValue_ME_EX2 (with cell docstrings and comments)
sources_sha: 7c8eb1b69d341490
prompt: prompts/CashValue_ME_EX2.txt
---

### What it models
The example model for *savings_example2.ipynb*, built on `CashValue_ME`. It projects savings policies with an account value and measures guaranteed benefits in excess of account value. Death benefits are the greater of `sum_assured` and the mid-month account value, and maturity benefits are the greater of `sum_assured` and the account value. Results are reported as GMDB and GMAB costs against fees.

### How it projects
- Monthly steps from 0 up to `max_proj_len`. The sample run gives 121 steps in `result_cf`.
- Covers in-force and new business, depending on `duration_mth`.
- Formulas are vectorised. `model_point` repeats each model point across every scenario. The sample table has one model point.
- Stochastic: 10,000 scenarios (`scen_size`) of monthly lognormal returns (μ=2%, σ=3%) from `std_norm_rand`, using seed 1234.
- `Projection` is parameterised by `sim_id`.

### Key inputs and assumptions
- `model_point_table`, joined with `product_spec_table`.
- `sim_param_table` switches `has_fees`, `has_lapse`, `has_mortality` and `is_lapse_dynamic`.
- Dynamic lapse scales the base rate `max(0.1 - 0.01*duration, 0.02)` by `csv_pp / sum_assured`.
- Other inputs: `mort_table`, `disc_rate_ann` and `surr_charge_table`.
- Maintenance fee is 1%/12 of account value.
- Expenses are 5000 acquisition and 500 a year maintenance, inflated at 1%.

### Outputs
