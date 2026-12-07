---
model: FIA_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: FIA_US_S model docstring; docs page libraries/uslib/products/fixed_indexed_annuity/FIA_US_S/FIA_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model FIA_US_S (with cell docstrings and comments)
sources_sha: edf1c042b3d7c16b
prompt: prompts/FIA_US_S.txt
---

### What it models
A single-premium US fixed indexed annuity with a guaranteed lifetime withdrawal benefit (GLWB):
- a 7% premium bonus vesting over ten years, with a `b/(1+b)` clawback;
- one annual point-to-point indexed account credited at `max(0%, min(cap, index return))`;
- a benefit base growing by a guaranteed simple rollup plus 150% of realised credits;
- a 0.95% rider charge on the benefit base;
- lifetime income that survives account-value exhaustion.

The base contract sits on the `MYGA_US_S` deferred annuity chassis.

### How it projects
- Monthly steps, `t` 0-based, running to the contract year entered at attained age 120.
- All contractual events (crediting, rider charge, benefit base update, withdrawals) land in the anniversary month `is_anniv(t)`. Decrements, fixed-account and Model #805 floor accrual, and maintenance expense are monthly.
- One model point per `Projection[point_id]`, deterministic.
- Model points can be new business or entered in force at `entry_year()`.

### Key inputs and assumptions
- Seven external CSVs are read once by `Data`, including `model_point_table.csv` (9 points), `mort_table.csv` (illustrative Makeham curve), `rate_scenario.csv` and `withdrawal_table.csv`.
- Lapses use a base surrender vector, a 33%/10%/5% shock and a moneyness multiplier.
- Expenses are 6.0% acquisition plus $80 per contract per year inflating at 2.5%.
- Behavioural and expense assumptions are all standardizations.

### Outputs
- `result_cf()`: monthly cash flows (624 rows for point 1), aggregated by `result_cf_annual()`.
- `result_pols()`, `result_av()` and `result_glwb()`.
- Results are undiscounted gross liability cash flows only.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- Not implemented: monthly-sum crediting, interim values, cap re-declaration, stochastic GLWB activation (`activation_rate` is reported only), Scale G2 generational mortality and joint-life survivorship.
- Summing every `result_cf()` column double-counts withdrawals.
- The model folder is not portable without its parent-directory CSVs.
