---
model: WholeLife_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: WholeLife_US_SEC model docstring; docs page libraries/uslib/products/whole_life/WholeLife_US_SEC/WholeLife_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model WholeLife_US_SEC (with cell docstrings and comments)
sources_sha: d69425191ccde330
prompt: prompts/WholeLife_US_SEC.txt
---

### What it models
An in-force reference liability cash flow model for U.S. whole life. It projects two standardized composite designs from a **valuation date**:
- `RefWL-Par`: participating level-premium whole life. It has a guaranteed cash value schedule endowing at attained age 100, an annual three-factor dividend, and paid-up additions.
- `RefWL-FE`: non-participating simplified-issue final expense. It has a $36 policy fee and, on the graded plan, a 110%-of-premiums death benefit in policy years 1-2.

A model point may be in force in any month of its policy year, issued at the valuation date, or to be issued up to `future_horizon_mth` (120) months later.

### How it projects
- Monthly steps with `t = 0` at the valuation month, running to maturity at attained age 100 (`proj_len()`). The sample anchor cell has 552 steps.
- Contractual events key off a second clock, `duration_mth(t)`. Dividends, loan-interest capitalization and paid-up-addition purchases land on `is_anniv(t)`.
- `Projection` is parameterized by `idx`, so it runs one model point at a time.
- Deterministic.
- Compiles under modelx-cython (`sample_sec.py`, `spec_sec.py`).

### Key inputs and assumptions
- External CSVs in the parent folder: `model_point_table_sec.csv` plus five tables shared with `WholeLife_US_S` (`cv_table.csv`, `nsp_table.csv`, `np_guar_table.csv`, `mort_table.csv`, `premium_rates.csv`).
- Seven opening-state columns, such as `pua_face_init`, `loan_bal_init` and `prem_cum_init`.
- 22 sample points with 26 fields each.
- 4.00% guarantee rate, 6.00% dividend and loan rates, 0.70 experience factor, and modal factors for both designs.

### Outputs
- `result_cf()`: monthly cash flows, with `net_cf` (income-positive) and `liability_cf` (outgo-positive).
- `result_pols()`, `result_cv()` and `result_cf_annual()`.
- Cash flows only; no present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The guarantee-basis tables are illustrative curves, not 2017 CSO / 4%. They are pinned independently to the worked example's anchors.
- `pua_div_on` ships `False`.
- Not modelled: reduced paid-up, extended term, automatic premium loan, partial PUA surrender, terminal dividends, and state variations.
- `mec_flag()` only flags points that would need a Sect. 7702A test; it does not run one.
- On points issued at the valuation date it reproduces `WholeLife_US_S`.
