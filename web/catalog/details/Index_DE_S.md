---
model: Index_DE_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Index_DE_S model docstring; docs page libraries/delib/products/indexpolice/Index_DE_S/Index_DE_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Index_DE_S (with cell docstrings and comments)
sources_sha: dd42c767715ee362
prompt: prompts/Index_DE_S.txt
---

### What it models
A German *Indexpolice* (*indexgebundene Rentenversicherung*). The capital sits in the *Sicherungsvermögen* (general account), and the annually declared *Überschuss* is spent as an option budget buying one year of index participation. There is no unit account. Credits are locked in by the *Höchststandsicherung*. The model covers the accumulation phase only, up to *Rentenbeginn*.

### How it projects
- Monthly steps (`t`), running from inception, or from `t_start() = 12 × dur_init` for in-force points, to `proj_len() = 12 × (ann_start_age − entry_age)`.
- The anchor point has 324 steps.
- The product mechanics stay annual and take a policy year `k`: premium, account, *Indexjahr*, credit and ledger.
- Decrements are geometric monthly twelfths of annual rates.
- One model point at a time (`Projection[point_id]`), deterministic.

### Key inputs and assumptions
- Eight external CSVs are read once by the `Data` space. They cover model points (13 shipped), index returns (`eqidx_vol17`, `houseidx_vol5`, `zero_path`), Cap/quote, surplus rate, election path `w`, mortality, lapse and frequency load.
- The Cap payoff sums capped monthly returns and floors the sum at zero. A `quote` variant is also available.
- All levels are **[std]**. Mortality is a Gompertz proxy, not DAV tables.

### Outputs
- `result_cf()`: monthly premiums, claims (death, lapse, maturity), expenses, `net_cf` and `liability_cf`. These are undiscounted cash flows only.
- `result_cf_annual()`: the same cash flows summed by policy year.
- `result_index()`: the annual state, including *Indexjahr*, credits, account, ledger and guaranteed capital.
- Six `check_*()` identity cells.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The model is not portable without its parent-folder CSVs.
- The MindZV feedback loop is not modelled, and neither are dynamic surrender, pro-rata exit credits, *Beitragsfreistellung*, *Dynamik* or discounting.
- The *Rentenphase* is a separate product (`products/sofortrente/`).
- Model point 11 reproduces `RV_DE_S`.
- Some docstrings still reflect the earlier annual-step model, for example `dur_init` describing `t_start() = dur_init()`. The code multiplies by 12.
