---
model: BU_DE_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: BU_DE_S model docstring; docs page libraries/delib/products/berufsunfaehigkeit/BU_DE_S/BU_DE_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model BU_DE_S (with cell docstrings and comments)
sources_sha: d167191891c9207d
prompt: prompts/BU_DE_S.txt
---

### What it models
A German *selbständige Berufsunfähigkeitsversicherung*. It pays a monthly *BU-Rente* while the insured is *berufsunfähig* and grants a *Beitragsbefreiung* for the same period. There is no death, maturity or surrender benefit. The model is a four-ledger multi-state chain: *aktiv* → *leistungspflichtig* → a three-month § 174 VVG run-off → back to *aktiv*.

### How it projects
- Monthly grid, `t = 0 … proj_len() - 1`, where `proj_len() = 12 × (cover_end_age − entry_age) − duration_init_months` (444 months on the anchor cell).
- Handles both new business and in-force points, including a policy already in claim.
- One model point per `Projection[point_id]`, with `pols_if_init() = 1.0`.
- Deterministic, expected-value projection of undiscounted gross best-estimate cash flows.

### Key inputs and assumptions
- Seven external CSVs are read once by `Data`, for example `inception_table.csv`, `claim_duration_table.csv`, `mortality_table.csv` and `lapse_table.csv`. There are 13 model points.
- All biometric, charge and premium levels are `[std]` proxies. DAV tables are not shipped.
- The *Bruttobeitrag* is derived by an equivalence on a first-order shadow projection with no lapse (`prem_gross_level_pp`). This equivalence is the only place present values appear.
- The *Zahlbeitrag* is `beitragsverrechnung` (0.70) times the *Bruttobeitrag*.

### Outputs
- `result_cf()` gives the ledgers, `pols_prem`, `premiums`, `surplus_credit`, claims by kind, `expenses`, `claim_expenses`, `net_cf` and `liability_cf`.
- `result_states()` gives transitions and rates.
- Seven `check_*` identities are published.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The model is not portable without its parent folder's CSVs.
- Several features are not modelled: lapse selection, premium-shock lapse, *Nachversicherungsgarantie*, and re-rating of the *Zahlbeitrag*.
- The `claims_lapse` column is always zero.
- It shares its cohort-vector chassis with frlib's `Dep_FR_S`.
