---
model: UL_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: UL_US_S model docstring; docs page libraries/uslib/products/universal_life/UL_US_S/UL_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model UL_US_S (with cell docstrings and comments)
sources_sha: 1763c385778c8f33
prompt: prompts/UL_US_S.txt
---

### What it models
Gross liability cash flows for a single-life, flexible-premium current-assumption universal life policy:
- a declared credited rate above a contractual minimum
- monthly per-policy, per-unit and COI deductions
- Guideline Premium Test death benefit options A and B
- a nine-year surrender-charge run-off
- no maturity date; charges and premiums cease at attained age 121

### How it projects
- Monthly steps, `t = 0 … proj_len() - 1`, running to the last month at attained age 120 (`omega_age`). That is 1,032 months for the issue-age-35 anchor point.
- Projects new business or in-force points. `duration_mth_init()` offsets the start, and one sample point is in force at 120 months.
- One model point per `Projection[point_id]` ItemSpace, deterministic.
- Each month follows the monthiversary order: premium, withdrawal, death benefit and corridor, NAAR, deduction, then end-of-month interest, loan accrual and decrements (death before lapse).

### Key inputs and assumptions
- Eight external CSVs, read once by `Data`, including `model_point_table.csv`, `coi_rates.csv`, `mort_table.csv` and `lapse_table.csv`.
- Standardized **[std]** assumptions:
  - 2.00% guaranteed and 4.00% current credited rates
  - current COI at 60% of the guaranteed scale
  - 6% premium load
  - illustrative mortality table
  - lapse with a surrender-charge-expiry shock

### Outputs
- `result_cf()`: undiscounted, income-positive cash flows (`premiums`, `claims_death`, `claims_lapse`, `withdrawals`, `expenses`, `premium_taxes`, `net_cf`). No present values.
- `result_av()`: the account-value roll-forward.
- `result_pols()`: the decrements.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The grace and lapse-for-insufficiency cascade is diagnostic only. Point 2 is in shortfall from `t = 676`, and its cash flows past that month are not meaningful.
- The following are not implemented:
  - reinstatement
  - NGE revision
  - new loans and repayments
  - face changes
  - riders
  - CVAT
- `coi_rates.csv` covers only M/StdNT/35.
- The model is not portable without its parent-folder CSVs.
