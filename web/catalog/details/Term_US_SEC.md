---
model: Term_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Term_US_SEC model docstring; docs page libraries/uslib/products/term_life/Term_US_SEC/Term_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Term_US_SEC (with cell docstrings and comments)
sources_sha: b0ae3ccf66c23ceb
prompt: prompts/Term_US_SEC.txt
---

### What it models
An in-force cash flow model for a US single-life, fully underwritten level premium term policy. Premiums are level for the level period, then Jump-to-ART renewal at unchanged face to expiry at attained age 95. The policy is convertible before `min(end of level period, attained age 70)` and has no cash value. It is `Term_US_S` projected from a valuation date rather than from issue.

### How it projects
- Monthly steps from the valuation date (`t = 0`) to expiry at age 95. The sample point issued at the valuation date projects 720 steps.
- Model points may be in force, issued at the valuation date, or future new business up to `future_horizon_mth` (120 months).
- One model point per projection: `Projection[idx]`.
- Deterministic.
- Contractual items run on the policy clock `duration_mth(t)`. Expense inflation runs on `t`.

### Key inputs and assumptions
- Input CSVs:
  - `model_point_table_sec.csv`, including the in-force columns `policy_count` and `duration_mth`.
  - `premium_rates.csv`, `mort_table.csv`, `class_factor_table.csv` and `shock_lapse_table.csv`, all shared with `Term_US_S`.
- Annual mortality and lapse rates are converted to monthly rates as `1 - (1 - q)^(1/12)`.
- The shock lapse, keyed by jump ratio, falls in full at policy month `12n - 1`.
- Post-level-term mortality deterioration follows `M(d)`.
- Expenses:
  - Acquisition is $300 per policy issued.
  - Maintenance is $30 a year, inflated 2%.
  - Commission is 80% / 5% / 2%.
  - Premium tax is 2%.

### Outputs
- `result_cf()`: monthly `pols_if`, premiums, claims, commissions, expenses, premium taxes, conversion credits and `net_cf`.
- `result_cf_annual()`: the same, summed by policy year.
- `result_pols()`: policy counts and decrements.
- Cash flows only; no present values.

### Worth knowing
- A mechanics demonstration, not a pricing or reserving result: behavioural and expense assumptions are standardizations.
- Premium rates cover only the anchor cell T10 / M / StdNT / band 1. All 6 sample points use it.
- Claims pay face only; the pro-rata premium refund is not modelled.
- In the code, `conv_rate_base` and `conv_rate_final` ship at 0. The technical notes give 1% a year (2% in the final eligible year).
- Inputs are external, so the model folder is not portable on its own.
-
