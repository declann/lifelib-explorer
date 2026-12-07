---
model: IUL_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: IUL_US_S model docstring; docs page libraries/uslib/products/indexed_ul/IUL_US_S/IUL_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model IUL_US_S (with cell docstrings and comments)
sources_sha: 74f7bca03512b17b
prompt: prompts/IUL_US_S.txt
---

### What it models
Gross liability cash flows for a single-life, flexible-premium U.S. indexed universal life policy. It uses the universal life chassis from `UL_US_S` and swaps in one AG 49-A Benchmark Index Account. That account has two parts:
- a fixed (holding) account credited at 4.50%
- a ladder of monthly 1-year S&P 500 point-to-point segments credited at `max(0%, min(10%, 100% x r))`

### How it projects
- Monthly steps run to attained age 121. For the issue-age-45 sample points that is 912 months (`t = 0 … 911`).
- Supports new business and in-force points via `duration_mth_init()`.
- One model point per `Projection[point_id]` ItemSpace.
- Deterministic: `index_level` grows at a level 6.40% a year.

### Key inputs and assumptions
- Seven external CSVs (`model_point_table.csv`, `coi_rates.csv`, `mort_table.csv`, `lapse_table.csv`, and others) sit in the parent folder and are read once by `Data`.
- Sourced contract terms include the caps, the floor, fixed rates, the $10 policy fee, corridor factors and a 10-year surrender charge.
- Most assumptions are **[std]** placeholders, including the COI scale, mortality, lapse and expenses.
- Setting `basis = "GUARANTEED"` switches to the guaranteed elements.
- The five sample points all share the M45 / Non-Tobacco / $250,000 / GPT cell.

### Outputs
- `result_cf()`: undiscounted, income-positive cash flows summing to `net_cf`. There are no present values.
- `result_av()`: account value roll-forward.
- `result_seg()`: the segment ladder.
- `result_pols()`: decrements.

### Worth knowing
- The documentation calls it a mechanics demonstration, not a pricing or reserving result.
- Not implemented: stochastic scenarios (override `index_level`), cap re-declaration, the grace/lapse-for-insufficiency cascade, the $500 withdrawal limits, riders and the Overloan Protection Rider.
- Model point 5's account value runs away negative from month 604, so its `result_av()` is not meaningful from then on. Its cash flows stay bounded.
- The model is not portable without its CSVs.
