---
model: Term_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Term_US_S model docstring; docs page libraries/uslib/products/term_life/Term_US_S/Term_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Term_US_S (with cell docstrings and comments)
sources_sha: fc03fc6c5d0c383a
prompt: prompts/Term_US_S.txt
---

### What it models
Gross liability cash flows for a single-life, fully underwritten U.S. level premium term policy. Premiums are level for the level period, then Jump-to-ART renewal at unchanged face to expiry at attained age 95. The policy is convertible before `min(end of level period, attained age 70)` and has no cash value.

### How it projects
- Monthly steps on a 0-based index, `t = 0 … proj_len() - 1`, with `proj_len() = 12 * (95 - age_at_entry())`. That is 720 steps for the issue-age-35 anchor cell.
- New business only. Deterministic, with one model point per `Projection[point_id]` ItemSpace.
- Annual rates are converted to monthly at `1 - (1 - q)^(1/12)`.
- The shock lapse is not spread. It falls in full at `t = 12n - 1`.

### Key inputs and assumptions
- Five external CSVs are read once by the `Data` space: `model_point_table.csv`, `premium_rates.csv`, `mort_table.csv`, `class_factor_table.csv` and `shock_lapse_table.csv`.
- The guaranteed premium schedule, $65 fee and modal factors come from a specimen policy.
- Everything else is standardized:
  - mortality and class factors
  - lapse and jump-ratio shock buckets
  - PLT mortality deterioration `M(d)`
  - commission, premium tax and expenses
- Conversion ships switched off (`conv_rate_base = 0`).

### Outputs
- `result_cf()`: monthly `pols_if`, premiums, claims, commissions, expenses, premium taxes, conversion credits and `net_cf`.
- `result_cf_annual()`: the same figures summed by policy year.
- Cash flows only, with no present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The model folder holds no data, so it is not portable without its parent's CSVs.
- `premium_rates.csv` covers only T10 / M / StdNT / band 1.
- Both sample points differ only in the M(1) override (3.50 vs the formula's 3.4514).
- In-force at each anniversary matches an annual-step model exactly. Claims and expenses do not.
- Naming follows `basiclife.BasicTerm_S`.
