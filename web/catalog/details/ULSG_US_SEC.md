---
model: ULSG_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: ULSG_US_SEC model docstring; docs page libraries/uslib/products/guaranteed_ul/ULSG_US_SEC/ULSG_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model ULSG_US_SEC (with cell docstrings and comments)
sources_sha: 7d59853e27722c56
prompt: prompts/ULSG_US_SEC.txt
---

### What it models
An in-force reference liability cash flow model for a US guaranteed universal life policy with a **single shadow-account secondary guarantee** (AG 38 8E Design #1). The policy has a level death benefit, an in-force test `SG - L > 0`, a built-in return-of-premium endorsement at anniversaries 20 and 25, a 15-year surrender charge and no maturity date. It is `ULSG_US_S` projected from a valuation date.

### How it projects
- Monthly steps on two clocks: `t` counts months from the valuation date, and `duration_mth(t)` counts months from issue.
- The frame runs to attained age 121, where premiums and charges cease. Its length is `proj_len() = charges_cease_mth() - duration_mth_init()`, which gives 432 steps for sample point 1.
- Points may be in force (in any policy month, including grace), issued at the valuation date, or issued up to 120 months later.
- `Projection` projects one model point per ItemSpace.
- Deterministic and undiscounted.

### Key inputs and assumptions
- Eight external CSVs are read once in `Data`, including `model_point_table_sec.csv`, `coi_rates.csv`, `mort_table.csv`, `lapse_table.csv` and `rop_table.csv`.
- In-force points open from columns such as `av_pp_init`, `sg_pp_init`, `loan_bal_init`, `cum_prem_init` and `grace_mth_init`.
- Every shadow-account parameter is a standardization. So are the illustrative Perks COI curve (not 2017 CSO), the mortality and lapse tables, dynamic lapse and expenses.
- There are 9 sample points, all on the male 60 / NT Standard / $500,000 anchor cell.

### Outputs
- `result_cf()`: cash flows and `net_cf`.
- `result_av()`: account value and shadow account per policy.
- `result_guar()`: guarantee diagnostics.
- `result_pols()`: policy counts.
- Self-checks: `check_av_roll_fwd()`, `check_sg_roll_fwd()` and `check_margin()`.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- Not modelled:
  - the funding-premium solve, which is left to `ULSG_US_S`;
  - catch-up and grace-cure payments;
  - new loans;
  - 7702 testing;
  - reserves.
- The account value is floored at zero unconditionally, which is a documented deviation from the notes.
- The model docstring says `Projection` is parameterized by `point_id`. The code indexes by position, `idx`, so `Projection[4]` is point 5.
