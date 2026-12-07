---
model: ULSG_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: ULSG_US_S model docstring; docs page libraries/uslib/products/guaranteed_ul/ULSG_US_S/ULSG_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model ULSG_US_S (with cell docstrings and comments)
sources_sha: c2a999824a20d43f
prompt: prompts/ULSG_US_S.txt
---

### What it models
A single-life, flexible-premium US guaranteed universal life policy with a **single shadow-account secondary guarantee** (AG 38 8E Design #1). It has a level death benefit only. The in-force test `SG - L > 0` keeps the contract alive after the real account value is exhausted. The contract also carries a built-in return-of-premium endorsement at anniversaries 20 and 25, a 15-year surrender charge, and no maturity date.

### How it projects
- Monthly steps on policy monthiversaries, running to attained age 121.
- `proj_len() = 12 * (121 - age_at_entry()) - duration_mth_init()`. That is 432 steps for the in-force anchor point.
- Handles new business and in-force points (opening `av_init`, `sg_init`, loan and cumulative premium).
- `Projection[point_id]` projects one model point at a time.
- Deterministic and undiscounted.

### Key inputs and assumptions
- Eight external CSVs read once by `Data`, including:
  - `model_point_table.csv` (4 points, all male 60 ANB / NT Standard / $500,000)
  - `coi_rates.csv`
  - `mort_table.csv`
  - `lapse_table.csv`
  - `rop_table.csv`
- Sourced contract elements:
  - 25% premium load
  - $5.50 monthly charge
  - 2.0% guaranteed rate
  - 61-day grace period
- Standardizations:
  - all shadow-account parameters
  - 65% current COI factor
  - dynamic lapse
  - 98% premium persistency
  - all expenses
- The COI curve is an illustrative Perks fit, not 2017 CSO.

### Outputs
- `result_cf()`: liability cash flows.
- `result_pols()`: decrements.
- `result_av()`: both account values.
- `result_guar()`: guarantee diagnostics.
- `no_lapse_premium()`: side solve for the no-lapse premium.

### Worth knowing
- Built on the `UL_US_S` chassis. The net amount at risk is measured after expense charges and before COI.
- Deliberate deviation from the notes: the account value is floored at zero unconditionally, including in grace and after a lapse.
- The model produces cash flows only; reserves are not included.
- Not implemented:
  - catch-up payment
  - grace cure
  - loan and withdrawal utilisation
  - the cumulative-premium design
  - 7702 testing
- The model is a mechanics demonstration, not a pricing or reserving result.
- It is not portable without its parent-folder CSVs.
