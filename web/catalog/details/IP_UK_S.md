---
model: IP_UK_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: IP_UK_S model docstring; docs page libraries/uklib/products/income_protection/IP_UK_S/IP_UK_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model IP_UK_S (with cell docstrings and comments)
sources_sha: 75b43651c0ca57df
prompt: prompts/IP_UK_S.txt
---

### What it models
- Gross best-estimate liability cash flows for one model point of UK full-term, guaranteed-premium, own-occupation income protection.
- The benefit is a monthly income paid in arrears after a deferred period. It escalates in claim (RPI capped at 10%, premium ×1.5) and ceases at recovery, death or the policy end date.
- It is the only multiple-state model in the library. It uses three states, healthy (H), sick in payment (S) and dead (D), with lapse out of H and recovery from S back to H.

### How it projects
- Monthly steps, `t = 0 … proj_len() - 1`, where `proj_len() = 12 x (expiry_age - entry_age)`. The sample run has 360 steps.
- One model point per projection via `Projection[point_id]`, on a deterministic expected basis.
- The in-claim population is tracked cohort by cohort on claim duration `z` in `sick_cohorts(t)`.
- Model points are either `active` or `in_claim`. The `recovery_basis` column (`return_to_h` or `exit`) sets where recoveries go.

### Key inputs and assumptions
- Five external CSVs, read once by `Data`:
  - `model_point_table.csv` (7 points, 15 fields)
  - `inception_table.csv`
  - `termination_table.csv`
  - `mort_table.csv`
  - `lapse_table.csv`
- Every rate is a **[std]** proxy shaped like CMI IP11, not IP11 values. The premium is a placeholder.
- `ap_ratio` and `claim_severity` are set to 1. `disc_rate` is a flat 3%.

### Outputs
- `result_cf()` gives undiscounted `pols_if`, `pols_active`, `pols_sick`, premiums, claims by kind, expenses and `net_cf`.
- `result_states()` gives state movements and rates.
- `pv_benefits()` and `annuity_dis()` are discounted companions.
- Checks: `check_
