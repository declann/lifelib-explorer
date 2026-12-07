---
model: RILA_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: RILA_US_S model docstring; docs page libraries/uslib/products/registered_index_linked_annuity/RILA_US_S/RILA_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model RILA_US_S (with cell docstrings and comments)
sources_sha: e3f89307aa943347
prompt: prompts/RILA_US_S.txt
---

### What it models
- A single-premium buffered index-linked deferred annuity (RILA). One purchase payment goes into one index-linked option with a 10% buffer, credited by Cap, Step or Edge over a 1, 3 or 6 year point-to-point term.
- Contract features: a 7-7-6-5-4-3-0 withdrawal charge above a 10% free amount and a return-of-premium GMDB.
- Every mid-term transaction settles at an AG 54 Interim Value. This is priced by a Black-Scholes replicating portfolio in `iv_factor`; crediting is in `credit_rate_term`.

### How it projects
- Monthly steps with `t` 0-based. Each month is valued at its end.
- The horizon runs to the Maturity Date: `policy_term()` = max(90 − issue age, 10) years. That is 360 months on the anchor cell, at which point survivors are force-annuitized via `pols_maturity`.
- New business only, issued at the opening of month 0.
- One model point per `Projection[point_id]` ItemSpace.
- Deterministic market scenarios.

### Key inputs and assumptions
- Seven external CSVs, read once in `Data`: `model_point_table.csv` (15 points), `mort_table.csv`, `market_scenario.csv`, `surr_charge_table.csv`, `guar_min_rate_table.csv`, `lapse_table.csv` and `withdrawal_table.csv`.
- **[std]** market assumptions: a flat 4.00% risk-free rate, 2.00% dividend yield and 20.00% implied volatility.
- **[std]** product assumptions: snapshot declared rates and an illustrative mortality curve (not 2012 IAM Basic).
