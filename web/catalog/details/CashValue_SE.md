---
model: CashValue_SE
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page libraries/savings/CashValue_SE.rst; space Projection docstring; code: space Projection (with cell docstrings and comments); code: model CashValue_SE (with cell docstrings and comments)
sources_sha: 4329e44657335b52
prompt: prompts/CashValue_SE.txt
---

### What it models
A generic hypothetical savings product with an account value. Four product specs ship by default: A and B are single-premium, limited-term products simulating variable annuities. C and D are level-premium whole life products simulating variable life. The model pays these benefits:
- **Death:** the greater of sum assured and account value.
- **Surrender:** account value less any surrender charge.
- **Maturity:** remaining account value, for A and B.

### How it projects
- Monthly steps. The horizon is `proj_len` = `12 * policy_term() - duration_mth(0) + 1` months, which gives 121 steps for the default point 1.
- Projects one model point at a time, selected by `point_id`. The `Projection` space can also create dynamic child spaces such as `Projection[1]`, `Projection[2]`.
- Handles new business, in-force (positive `duration_mth`) and future new business (negative `duration_mth`).
- Investment returns are lognormal monthly returns (μ=2%, σ=3%) built from `std_norm_rand`. Each run uses a single scenario selected by `scen_id`.

### Key inputs and assumptions
- `model_point_table`: 4 sample points, joined to `product_spec_table` (premium type, surrender charge flag/ID, premium load, whole life flag).
- `mort_table`: select mortality by age and duration, capped at duration 5.
- `disc_rate_ann` for discounting and `surr_charge_table` for surrender charge rates.
- Lapse rate is `max(0.1 - 0.02 * duration(t), 0.02)`.
- Expenses: acquisition 5000, maintenance 500 p.a., inflation 1%.
- Commissions: 5% of premiums.
- Charges on the account value:
  - Maintenance fee: 1%/12 of account value per month.
  - Cost of insurance: rate is 1.1 × monthly mortality, applied to net amount at risk.

### Outputs
- `result_cf`: monthly cashflows.
- `result_pv`: present values of cashflows.
- `result_pols`: policy decrements.
- `margin_expense` and `margin_mortality`: margin analysis.
- Consistency checks: `check_av_roll_fwd`, `check_margin` and `check_pv_net_cf`.

### Worth knowing
- Running many model points is slow; the docs point to `CashValue_ME` instead.
- The docs say `claim_pp` defaults to sum assured. The code pays the greater of sum assured and mid-month account value on death.
- The code pays maturity benefits from the account value before premium (`"BEF_PREM
