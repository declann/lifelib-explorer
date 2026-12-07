---
model: Euro_FR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Euro_FR_S model docstring; docs page libraries/frlib/products/assurance_vie_euro/Euro_FR_S/Euro_FR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Euro_FR_S (with cell docstrings and comments)
sources_sha: 3aec395bf8928c1a
prompt: prompts/Euro_FR_S.txt
---

### What it models
Gross best-estimate liability cash flows for the euro support (`fonds en euros`) of a French `contrat d'assurance vie`. The product is a standardized composite, not any single insurer's fund. Alongside the flows it carries two state variables, the `épargne acquise` and the PPB. The `taux servi` is an allocation, not an input: the art. A132-11 `compte de participation`, moved by PPB dotations and releases and floored at the TMG.

### How it projects
- Monthly steps, `proj_len() = 480` months (40 years), `t` 0-based.
- Crediting, `frais de gestion` and `prélèvements sociaux` run on an annual layer `y = t // 12` and land whole in the anniversary month (`is_anniv(t)`).
- Deterministic, one model point per `Projection[point_id]` ItemSpace. In-force cells, plus one new-business cell.

### Key inputs and assumptions
- Four external CSVs read once by `Data`: `model_point_table.csv` (11 points), `mort_table.csv`, `lapse_table.csv` and `fin_rate_table.csv` (base, low and high scenarios).
- Mortality is an INSEE-shaped proxy, scaled by `mort_be_factor`.
- Lapse has a duration-8 step plus a one-sided dynamic term on the `ref_rate`–`ts_net` gap, capped.
- PPB vintage ledger with FIFO release and an eight-year forced release.
- TMG 0% on all points.

### Outputs
- `result_cf()`: monthly flows, including `int_credited`, `soc_levy`, `liability_cf` and `net_cf`.
- `result_cf_annual()`: the same frame summed by year.
- `result_pb()`: the annual crediting machinery.
- Cash flows only; no present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result. All rates are standardizations.
- `soc_levy` sits inside the account roll-forward but outside `net_cf`.
- A mid-year exit is paid the account value without the year's `taux servi`.
- Not portable without the parent-folder CSVs.
- Out of scope: positive TMG, the HCSF power, `avances` and the UC compartment (sibling `assurance_vie_uc`).
- Invariant checks are included, e.g. `check_cliquet()` and `check_ppb_clock()`.
