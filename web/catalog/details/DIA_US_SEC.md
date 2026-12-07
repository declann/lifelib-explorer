---
model: DIA_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: DIA_US_SEC model docstring; docs page libraries/uslib/products/deferred_income_annuity/DIA_US_SEC/DIA_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model DIA_US_SEC (with cell docstrings and comments)
sources_sha: d48535259208c3db
prompt: prompts/DIA_US_SEC.txt
---

### What it models
An in-force version of `DIA_US_S`: a flexible-premium deferred income annuity, including QLACs. Each premium buys a guaranteed paid-up income slice at the then-current purchase rate. During deferral there is a return-of-premium death benefit. From the income start date, the payout follows the `SPIA_US_S` chassis: certain floor, cash or installment refund, survivor reduction and COLA. There is no account value, so mortality is the only decrement.

### How it projects
- Monthly steps, with `t` counted from a valuation date.
- The horizon runs to the stop rule: the youngest life reaches age 120, or the guarantee ends if that is later. That is 720 months on the anchor cell.
- A model point can be already in force (in deferral or payout), issued at the valuation date, or issued up to `future_horizon_mth` (120) months later.
- It projects one model point at a time, via `Projection[idx]`.
- It is deterministic, and all cash flows are undiscounted.

### Key inputs and assumptions
- `model_point_table_sec.csv`, which includes opening-state columns such as `lives_if_init_1`, `cum_premium_pp_init` and `surv_to_payout_init`.
- `premium_schedule_sec.csv`, holding the premiums still due.
- Shared with `DIA_US_S`: `mort_table.csv`, `improvement_scale.csv`, `payout_factor_table.csv` and `rop_factor_table.csv`.
- **[std]** pricing kernel: 4.75% pricing rate, 6.0% load, and a table or formula factor basis.
- $50 maintenance expense inflated at 2.5%, and a $210,000 QLAC limit.

### Outputs
- `result_cf`: `pols_if`, premiums, annuity payments, claims, commutations, expenses, `liability_cf` and `net_cf`.
- `result_pols` and `result_annual`.
- `check_*` self-checks.

### Worth knowing
- It is described as a mechanics demonstration, not a pricing or reserving result.
- Option take-up and selection are not implemented. Start-date adjustment, acceleration and commutation are exercised deterministically at months named on the model point.
- Also not implemented:
  - exact cash-refund pricing;
  - convertible joint pricing;
  - spousal continuation;
  - a reference-rate path (`ref_rate_shift` is a flat scalar);
  - valuation layers (CARVM, AG 33, VM-22).
- Inputs are external CSVs in the parent folder, so the model is not portable on its own.
- Points 1–17 are issued-at-valuation twins of `DIA_US_S`'s points. Points 18–25 are restated in force, and point 26 is future new business.
