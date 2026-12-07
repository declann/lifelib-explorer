---
model: UL_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: UL_US_SEC model docstring; docs page libraries/uslib/products/universal_life/UL_US_SEC/UL_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model UL_US_SEC (with cell docstrings and comments)
sources_sha: d9a792033d4ace57
prompt: prompts/UL_US_SEC.txt
---

### What it models
In-force reference liability cash flows for a U.S. current-assumption universal life policy, the same product as `UL_US_S`. It is a single-life flexible-premium policy with:
- a declared credited rate above a contractual minimum
- monthly per-policy, per-unit and COI deductions
- Guideline Premium Test death benefit Options A and B
- a nine-year surrender charge run-off
- no maturity date

### How it projects
- Monthly steps, counted by `t` from a **valuation date**. The frame runs to `proj_len()`, the last month at attained age 120. That is 1,032 steps for the sample point issued at age 35 at the valuation date.
- Model points may be in force (any month of the policy year), issued at the valuation date, or issued up to 120 months later (`future_horizon_mth`).
- One model point per `Projection[idx]` ItemSpace.
- Deterministic.
- Compiles under modelx-cython.

### Key inputs and assumptions
- External CSVs in the model folder's parent directory: `model_point_table_sec.csv` plus seven assumption tables shared with `UL_US_S`.
- Six opening-state columns for in-force points, e.g. `av_pp_init`, `loan_bal_init`.
- Standardized **[std]** assumptions, including:
  - 2.00% guaranteed and 4.00% current credited rates
  - current COI at 60% of the guaranteed scale
  - a 6% premium load

### Outputs
- `result_cf()`: undiscounted, income-positive columns `premiums`, `claims_death`, `claims_lapse`, `withdrawals`, `expenses`, `premium_taxes` and `net_cf`.
- `result_pols()` and `result_av()`.
- Checks `check_av_roll_fwd()` and `check_margin()`.
- No present values.

### Worth knowing
- A mechanics demonstration, not a pricing or reserving result.
- The grace/lapse-for-insufficiency cascade is not implemented. Points 2 and 7 run into permanent shortfall, and their cash flows past the trigger are not meaningful.
- Not modelled:
  - new loans and repayments
  - withdrawal utilization (every shipped point withdraws nothing)
  - face changes
  - riders
  - NGE revision
- On points issued at `t = 0` it reproduces `UL_US_S`, as `BasicTerm_SE` extends `BasicTerm_S`.
