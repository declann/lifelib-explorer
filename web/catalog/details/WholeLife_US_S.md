---
model: WholeLife_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: WholeLife_US_S model docstring; docs page libraries/uslib/products/whole_life/WholeLife_US_S/WholeLife_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model WholeLife_US_S (with cell docstrings and comments)
sources_sha: 283dc060d0c4a177
prompt: prompts/WholeLife_US_S.txt
---

### What it models
Gross liability cash flows for U.S. whole life, in two standardized composite designs:
- `RefWL-Par`: participating level-premium whole life with a guaranteed cash value schedule endowing at attained age 100, an annual three-factor dividend and paid-up additions.
- `RefWL-FE`: non-participating simplified-issue final expense, with a $36 policy fee and, on the graded plan, 110% of premiums as the death benefit in policy years 1-2.

### How it projects
- Monthly steps from `proj_start()` to `proj_len() - 1`, where `proj_len() = 12 * (100 - age_at_entry())`.
- Covers new business and in-force points. Point 1 starts at `t = 108`, giving 552 rows in `result_cf`.
- One model point per `Projection[point_id]` ItemSpace.
- The documentation describes a base deterministic run.
- Annual events (dividends, loan interest, paid-up additions purchases) land on `is_anniv(t)`. Modal premiums are collected when due.

### Key inputs and assumptions
- Six external CSVs, read once by the `Data` space: `model_point_table.csv` (15 points), `cv_table.csv`, `nsp_table.csv`, `np_guar_table.csv`, `mort_table.csv` and `premium_rates.csv`.
- Sourced elements: 4.00% guarantee interest and a fixed 6.00% loan rate.
- Standardizations: 6.00% dividend interest rate, a 0.70 experience factor, lapse schedules, expenses and 2% premium tax.

### Outputs
- `result_cf()` gives monthly cash flows with both `net_cf` (income positive) and `liability_cf` (outgo positive).
- `result_cf_annual()` sums these into policy years.
- `result_pols()` and `result_cv()` give the decrement and value rolls.
- Cash flows only; no present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The four guarantee-basis tables are illustrative curves pinned to worked-example anchors independently, not 2017 CSO / 4%.
- `pua_div_on` is `False` by default, so the worked example reproduces.
- Not implemented: reduced paid-up, extended term, automatic premium loan, terminal dividends, the age 100-121 tail and §7702 testing. `mec_flag()` only flags points that would need the test.
- The model folder is not portable without its parent's CSVs.
