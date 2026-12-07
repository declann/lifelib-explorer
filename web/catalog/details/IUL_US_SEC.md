---
model: IUL_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: IUL_US_SEC model docstring; docs page libraries/uslib/products/indexed_ul/IUL_US_SEC/IUL_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model IUL_US_SEC (with cell docstrings and comments)
sources_sha: 8aa0e3a4423fe9fe
prompt: prompts/IUL_US_SEC.txt
---

### What it models
An in-force reference liability cash flow model for a US single-life, flexible-premium indexed universal life policy. It uses the universal life chassis: a monthly deduction of policy fee, per-unit and COI charges, Guideline Premium Test death benefit options A and B, and a ten-year surrender charge. Crediting is one AG 49-A Benchmark Index Account:

- a fixed (holding) account at 4.50%
- a monthly ladder of 1-year S&P 500 point-to-point segments credited at `max(0%, min(10%, 100% x r))`

### How it projects
- Monthly steps from a valuation date (`t = 0`) to attained age 121. The sample point has 912 steps in `result_cf`.
- A point may be in force, with up to twelve live segments read from `inforce_segments_sec.csv`. It may also be issued at the valuation date, or issued up to `future_horizon_mth` (120) months later.
- One model point per `Projection` ItemSpace.
- Deterministic, at a level 6.40% index return.

### Key inputs and assumptions
- `model_point_table_sec.csv` has 12 sample points and 35 fields. It includes opening-state columns such as `av_pp_init`, `fa_pp_init`, `sum_assured_init` and `cum_prem_net_init`.
- Six CSVs are shared with `IUL_US_S`: `coi_rates.csv`, `corridor_factors.csv`, `mort_table.csv`, `class_fact
