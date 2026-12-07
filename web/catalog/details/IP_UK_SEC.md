---
model: IP_UK_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: IP_UK_SEC model docstring; docs page libraries/uklib/products/income_protection/IP_UK_SEC/IP_UK_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model IP_UK_SEC (with cell docstrings and comments)
sources_sha: 290dd4f162892cb2
prompt: prompts/IP_UK_SEC.txt
---

### What it models
In-force reference liability cash flow model for UK individual income protection: full-term, guaranteed-premium, own-occupation cover paying a monthly benefit in arrears after a deferred period. The benefit escalates in claim and ceases at recovery, death or the policy end date. It is the library's one multiple-state model, with three states: healthy (H), sick in claim payment (S) and dead (D). Lapse exits from H, and recoveries flow back from S to H. Lives in claim are tracked by claim duration, `pols_sick_dur(t, z)`.

### How it projects
- Monthly steps from a valuation date (`t = 0`) to the policy end date, `proj_len()`. The longest `result_cf` has 360 steps.
- Takes policies in force (any month, healthy and in claim), new business at `t = 0`, and policies issued up to 120 months later.
- Projects one model point per `Projection[idx]` ItemSpace.
- Deterministic.
- Compiles under modelx-cython and gives the same numbers.

### Key inputs and assumptions
- `model_point_table_sec.csv`: 19 points. Opening state is `policy_count`, `duration_mth`, `pols_active_init`, `benefit_pp_init` and `premium_pp_init`.
- `inforce_cohorts_sec.csv`: claim cohorts by point and `z`.
- Inception, termination, mortality and lapse tables, shared with `IP_UK_S`.
- All rates are **[std]** proxies shaped like CMI IP11. The premium is a placeholder.

### Outputs
- `result_cf()`: monthly premiums, benefit claims, expenses and `net_cf`.
- `result_states()` and `result_pols()`: state counts and movements.
- `pv_benefits()` and `annuity_dis()`, discounted at a flat 3%.
- `check_*` cells.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- It extends `IP_UK_S` to run in force, as `BasicTerm_SE` extends `BasicTerm_S`.
- Termination rates ignore age.
- The 52-week linked-claim rule is not implemented.
- Benefits are paid in whole months rather than pro-rated daily.
- There is no death benefit or surrender value.
- Input CSVs are external, so the model is not portable without them.
