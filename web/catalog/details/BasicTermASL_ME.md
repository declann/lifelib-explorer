---
model: BasicTermASL_ME
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page libraries/basiclife/BasicTermASL_ME.rst; space Base docstring; space Pricing docstring; space Projection docstring; code: space Base (with cell docstrings and comments); code: space Pricing (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model BasicTermASL_ME (with cell docstrings and comments)
sources_sha: ec5280edeb2b7516
prompt: prompts/BasicTermASL_ME.txt
---

### What it models
A basic term life model that projects the cashflows of in-force policies at time 0 and of future new business policies issued after time 0. Premiums are calculated in the `Pricing` space and used by the `Projection` space.

### How it projects
- Adjustable step length (ASL): `offset(i)` sets each step's length, from 1 month to 1 year, as a pandas `DateOffset` that keeps `date_(i)` on end-of-month dates.
- By default, steps 0–59 are monthly and later steps are annual, starting from `date_init` = '2021-12-31'. The sample run produces 66 steps in `result_cf`.
- Issue dates are read from the model points, and policy anniversaries are handled precisely. Steps containing an anniversary split decrements and premiums into 'LAST' and 'NEXT' parts.
- Vectorised over all model points. The projection is deterministic.

### Key inputs and assumptions
- `model_point_table`: 10,000 sample points with columns `age_at_entry`, `sex`, `policy_term`, `policy_count`, `sum_assured`, `issue_date`, `payment_freq` and `payment_term`.
- `mort_table`: mortality by age and duration, with duration capped at 5.
- `disc_rate_ann`: annual discount rates, prorated when a step crosses a year boundary.
- Lapse rate: `max(0.1 - 0.02 * duration_y, 0.02)`.
- Expenses: acquisition expense of 300 and annual maintenance expense of 60, with 1% inflation.
- Commissions: 100% of first-year premiums.
- Premium loading: 0.5.

### Outputs
- `result_cf`: premiums, claims, expenses, commissions and net cashflow by step.
- `result_pols`: policy decrements by step.
- `result_pv`: present values by model point.
- `result_cells`: values of any cell across all steps.

### Worth knowing
- This is the ASL counterpart of `BasicTerm_ME`.
- `Pricing.model_point` resets all issue dates to the day after `date_(0)`. The docstring describes this as adjusting "issue ages", but the code changes the issue dates.
- `sex` and `pv_pols_if` are not used by default.
- `check_pay_count` validates premium payment counts.
