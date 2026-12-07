---
model: RV_DE_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: RV_DE_S model docstring; docs page libraries/delib/products/klassische_rentenversicherung/RV_DE_S/RV_DE_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model RV_DE_S (with cell docstrings and comments)
sources_sha: a9f1cf2a402e27f9
prompt: prompts/RV_DE_S.txt
---

### What it models
- The German *klassische aufgeschobene private Rentenversicherung* (Schicht 3, general account). Premiums accumulate in the *Deckungskapital* at the contract's own *Rechnungszins*. Declared surplus goes to a parallel *Ansammlungsguthaben*, with `bonus_rate(k) = max(0, decl_rate(k) - int_rate_guar())`.
- At *Rentenbeginn* the capital converts at `max(garantierter, aktueller)` *Rentenfaktor* into a monthly *Leibrente*, or is commuted under the *Kapitalwahlrecht*.
- The *Rentengarantiezeit* is paid on the annuitised count.
- Also covers the § 169 Abs. 3 surrender floor, § 165 *Beitragsfreistellung* (conversion or cash-out) and three death-benefit forms.

### How it projects
- Monthly steps `t` for decrements, claims, annuity and expenses. Annual accounts are kept by policy year `k`.
- The horizon runs to `omega_age()`: 852 steps on the anchor cell.
- Handles new business and in-force points via `duration_init`.
- One model point per `Projection[point_id]`. Deterministic, gross and undiscounted.

### Key inputs and assumptions
- Eight external CSVs read once by `Data`: `model_point_table.csv` (14 points), `mort_table.csv`, `decl_rate_table.csv`, `rentenfaktor_
