---
model: RILA_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: RILA_US_SEC model docstring; docs page libraries/uslib/products/registered_index_linked_annuity/RILA_US_SEC/RILA_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model RILA_US_SEC (with cell docstrings and comments)
sources_sha: 4e7ba9bc666f5b1e
prompt: prompts/RILA_US_SEC.txt
---

### What it models
An in-force version of `RILA_US_S`: a single-premium buffered registered index-linked deferred annuity.
- One purchase payment in one index-linked option, with a 10% buffer.
- Cap / Step / Edge crediting over a 1, 3 or 6 year point-to-point term.
- 7-7-6-5-4-3-0 withdrawal charge above a 10% free amount.
- Return-of-premium GMDB.
- An AG 54 Interim Value, priced with Black-Scholes, at which every mid-term transaction settles.

On a contract issued at the valuation date it reproduces `RILA_US_S` number for number.

### How it projects
- Monthly steps from a valuation date, to the Maturity Date (`proj_len()`), where survivors are force-annuitized via `pols_maturity`.
- Two clocks: `t` (valuation) drives the market and expense inflation; `duration_mth(t)` (policy) drives terms, charges, ages and anniversaries.
- Model points may be in force at any month of any term, issued at the valuation date, or issued up to `future_horizon_mth` (120) months later.
- One model point per `Projection[idx]` ItemSpace.
- Deterministic: the market path is read from a scenario table.

### Key inputs and assumptions
- External CSVs read once in `Data`, including `model_point_table_sec.csv` and `market_scenario_sec.csv`.
- Five assumption tables are shared in place with `RILA_US_S`.
- Opening-state columns carry in-force values: `inv_amt_pp_init`, `av_pp_init`, term-start market and so on.
- Flat market data: 4.00% risk-free rate, 2.00% dividend yield, 20.00% volatility.
- All behaviour and expense assumptions are **[std]**.
- The mortality table is illustrative, not 2012 IAM Basic with G2.

### Outputs
- `result_cf()`: cash flows only, no present values.
- `result_pols()`, `result_av()` and `result_iv()` (interim-value decomposition).
- Checks: `check_av_roll_fwd`, `check_pols_roll_fwd` and `check_term_end_identity`.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The sample has 24 model points with 37 fields each.
- Not implemented: Performance Lock, multi-option contracts, payout phase, stochastic scenarios, volatility surface, RMD withdrawals.
- The code indexes `Projection` by position `idx` (`Projection[0]` is point 1). The model docstring instead describes `Projection[1]` as point 1.
