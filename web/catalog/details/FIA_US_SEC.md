---
model: FIA_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: FIA_US_SEC model docstring; docs page libraries/uslib/products/fixed_indexed_annuity/FIA_US_SEC/FIA_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model FIA_US_SEC (with cell docstrings and comments)
sources_sha: cf4abf61d195d948
prompt: prompts/FIA_US_SEC.txt
---

### What it models
An in-force version of `FIA_US_S`. It covers a single-premium fixed indexed annuity with a GLWB rider and has these features:
- a 7% premium bonus vesting over ten years, clawed back at `b/(1+b)`;
- one annual point-to-point indexed account credited at `max(0%, min(cap, index return))`, plus a fixed account;
- a benefit base growing by a 5.00%/2.00% simple rollup plus 150% stacking of realised credits;
- a 0.95% rider charge on the benefit base;
- lifetime income that survives account-value exhaustion;
- a ratio-form MVA and the Model #805 floor (`mgsv_pp`).

### How it projects
- Monthly steps from a valuation date (`t = 0`), running to the end of cover at attained age 120. For the in-force anchor point that is 624 rows of `result_cf`.
- A model point can be in force (any month, any phase), issued at `t = 0`, or issued up to `future_horizon_mth` (120) months later.
- All contractual events happen once a year, in the anniversary month (`is_anniv`). Decrements, fixed-account and floor accrual, and maintenance expense run every month.
- One model point per `Projection` ItemSpace. Each run is a single deterministic scenario.

### Key inputs and assumptions
- External CSVs are read once in `Data`: `model_point_table_sec.csv` (18 points, including in-force opening state), `rate_scenario_sec.csv`, and five tables shared with `FIA_US_S`.
- Behavioural and expense items are standardizations:
  - surrender rates of 2–6% with a 33%/10%/5% shock lapse;
  - a moneyness multiplier;
  - 6% acquisition expense and $80 maintenance inflating at 2.5%;
  - an illustrative Makeham mortality table.

### Outputs
- `result_cf()`: undiscounted cash flows. `result_cf_annual()` sums them into contract years.
- `result_pols()`, `result_av()` and `result_glwb()` report in-force movements, the account-value trace and the rider state.

### Worth knowing
- The model produces no reserves or discounting.
- Not implemented:
  - monthly-sum crediting;
  - interim values;
  - cap re-declaration;
  - stochastic activation (income starts at `income_start_age`);
  - Scale G2 mortality;
  - joint-life survivorship.
- The docs describe it as a mechanics demonstration, not a pricing result.
- The docs say `Projection` is keyed by `point_id` (`Projection[1]`), but the code keys it by position `idx`. So `Projection[0]` is point 1.
