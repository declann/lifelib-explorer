---
model: BasicTerm_SE
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page libraries/basiclife/BasicTerm_SE.rst; space Projection docstring; code: space Projection (with cell docstrings and comments); code: model BasicTerm_SE (with cell docstrings and comments)
sources_sha: b1ab67fe53f707b5
prompt: prompts/BasicTerm_SE.txt
---

### What it models
A level-premium plain term product with no surrender value, for both policies in force at time 0 and future new business issued at or after time 0. It is a variation of `BasicTerm_S`, which assumes all model points are issued at time 0.

### How it projects
- Monthly time step. `proj_len` runs to maturity: `12 * policy_term() - duration_mth(0) + 1` months, floored at 0.
- Projects one model point at a time, selected by `point_id`. The `Projection` space is parameterised by `point_id`, so it can create dynamic child spaces such as `Projection[1]`.
- Deterministic.
- `duration_mth` is read from the model point file:
  - A positive value means an in-force policy, and `policy_count` sets `pols_if_init`.
  - A negative value means `policy_count` enters through `pols_new_biz` when `duration_mth` reaches 0.

### Key inputs and assumptions
- `model_point_table`: 10,000 sample points with `age_at_entry`, `sex`, `policy_term`, `policy_count`, `sum_assured` and `duration_mth`.
- `premium_table`: premium rates by entry age and policy term, calculated by `BasicTerm_M`.
- `mort_table`: mortality by attained age and duration, with duration capped at 5.
- `disc_rate_ann`: annual discount rates.
- Lapse rate: `max(0.1 - 0.02 * duration(t), 0.02)`.
- Expenses: acquisition expense 300, maintenance expense 60 p.a., inflation 1%.
- Commissions: 100% of premium in the first year.

### Outputs
- `result_cf`: premiums, claims, expenses, commissions and net cashflow.
- `result_pv`: present values of those cashflows.
- `result_pols`: in-force, maturity, new business, death and lapse counts, with timing-specific in-force from `pols_if_at`.
- `check_pv_net_cf`: verifies the present-value summation.

### Worth knowing
- **Premiums:** the overview describes net premium with loadings, but the code takes `premium_pp` from `premium_table`. `net_premium_pp`, `loading_prem` and `pv_pols_if` are unused.
- **Acquisition expense:** the code charges it only on `pols_new_biz`, so already in-force points incur none.
- **`result_pv`:** the docs mention percentages of the premium PV, but the code returns only the PV row.
- **`sex`:** not used in the calculations.
- **Performance:** the docs say runs take over a minute for 1,000 points; `BasicTerm_ME` is the
