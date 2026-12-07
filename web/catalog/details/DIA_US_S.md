---
model: DIA_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: DIA_US_S model docstring; docs page libraries/uslib/products/deferred_income_annuity/DIA_US_S/DIA_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model DIA_US_S (with cell docstrings and comments)
sources_sha: a3be120f6b5d5ed6
prompt: prompts/DIA_US_S.txt
---

### What it models
Gross liability cash flows for a single flexible-premium US deferred income annuity, including the QLAC overlay. Each premium buys a fully guaranteed paid-up income slice at the then-current purchase rate. A return-of-premium death benefit applies during deferral. From the income start date the model runs the `SPIA_US_S` payout chassis: life-contingent instalments with a certain floor, refund guarantees, survivor reduction and COLA. The refund base is cumulative premiums `CP(T)`.

### How it projects
- Monthly steps, with `t` 0-based from issue.
- `proj_len()` runs to age 120 of the youngest life, or to the end of the guarantee if later. That is 720 months on the anchor cell.
- `Projection[point_id]` projects one model point at a time.
- Deterministic, with mortality as the only decrement.
- All cash flows are undiscounted.

### Key inputs and assumptions
- Six external CSVs in the model's parent folder, read once by `Data`. The 17 sample points are in `model_point_table.csv`, and premiums are in `premium_schedule.csv`.
- The pricing kernel is a **[std]** construction:
  - 4.75% pricing rate
  - 6.0% load
  - illustrative mortality, improvement, payout and ROP factor tables
- `factor_basis` selects between tabulated factors and formula factors.
- `mort_basis` selects between the anchor and generational mortality bases.
- Maintenance expense is $50 a year, escalated at 2.5%.

### Outputs
- `result_cf()`: monthly `premiums`, `annuity_payments`, `claims`, `commutations`, `expenses`, `liability_cf` and `net_cf`.
- `result_pols()`: survival probabilities and payment factors.
- `result_annual()`: the technical notes' annual display grid.
- `qlac_flags()`: QLAC compliance failures.
- Several `check_*()` self-checks.

### Worth knowing
- There is no account value and no lapse decrement, by design.
- The start-date adjustment, acceleration and commutation are each exercised deterministically at a month set on the model point. The take-up and selection layer is not implemented.
- No valuation layers (CARVM, AG 33, VM-22) are included.
- The QLAC overlay generates no cash flows of its own.
- The model fails without its CSVs.
- It is a mechanics demonstration, not a pricing or reserving result.
