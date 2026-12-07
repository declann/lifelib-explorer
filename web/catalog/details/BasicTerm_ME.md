---
model: BasicTerm_ME
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page libraries/basiclife/BasicTerm_ME.rst; space Projection docstring; code: space Projection (with cell docstrings and comments); code: model BasicTerm_ME (with cell docstrings and comments)
sources_sha: 0d085869d7304a1a
prompt: prompts/BasicTerm_ME.txt
---

### What it models
A basic term life product with level monthly premiums, death benefit equal to `sum_assured` and no surrender value. It is a faster, vectorised reimplementation of `BasicTerm_SE` and is documented to reproduce the same results.

### How it projects
- Monthly time step, deterministic. All model points are projected at once as pandas/NumPy vectors in the single space `Projection`.
- Each point's length is `proj_len` (`12 * policy_term - duration_mth(0) + 1`). All points run to `max_proj_len`; the sample gives 120 steps in `result_cf`.
- `duration_mth` sets the start position:
  - Positive values are in-force policies.
  - Zero means new business at t=0.
  - Negative values are future new business.

### Key inputs and assumptions
- `model_point_table` (10,000 sample points) has columns `age_at_entry`, `sex`, `policy_term`, `policy_count`, `sum_assured` and `duration_mth`.
- `premium_table` holds premium rates by entry age and policy term, calculated outside the model with `BasicTerm_M`.
- `mort_table` gives mortality by age and duration, with duration capped at 5. `sex` is not used.
- Lapse rate is `max(0.1 - 0.02 * duration, 0.02)`.
- `disc_rate_ann` provides annual discount rates, converted to monthly rates.
- Expenses are 300 acquisition per new policy, plus 60 p.a. maintenance inflated at 1%.
- Commission is 100% of premium in the first policy year.

### Outputs
- `result_cf`: total cashflows by month (premiums, claims, expenses, commissions, net).
- `result_pv`: present values by model point.
- `result_pols`: policy counts in force, maturities, new business, deaths and lapses.

### Worth knowing
- The docs call this a new business model with all points issued at t=0. The code also projects in-force and future new business.
- The docs describe premiums as loaded net premiums and set initial policies at 1 per point. The code instead uses `premium_table` rates × `sum_assured` and the `policy_count` column. `net_premium_pp` and `loading_prem` are unused
