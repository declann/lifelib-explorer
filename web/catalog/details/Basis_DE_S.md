---
model: Basis_DE_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Basis_DE_S model docstring; docs page libraries/delib/products/basisrente/Basis_DE_S/Basis_DE_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Basis_DE_S (with cell docstrings and comments)
sources_sha: ebc728f614416df1
prompt: prompts/Basis_DE_S.txt
---

### What it models
- Gross best-estimate liability cash flows, **undiscounted**, for the German *Basisrentenvertrag* (§ 10 Abs. 1 Nr. 2 Buchst. b EStG): a general-account deferred lifelong annuity whose *Deckungskapital* converts at *Rentenbeginn* through a *Rentenfaktor*.
- There is no surrender value, *Kapitalwahlrecht*, lapse or loan. *Beitragsfreistellung* is the only behavioural exit.

### How it projects
- Monthly steps (`t`) to the end of the mortality table. The anchor point runs 924 months.
- Contractual annual items (premium, *Zuzahlung*, charges, crediting, conversion) run on a projection-year clock `k = t // 12`.
- New business and in-force points (accumulating, *beitragsfrei*, in payment).
- One model point at a time via `Projection[point_id]`. Deterministic.

### Key inputs and assumptions
- Seven external CSVs in the model's parent folder, read once by `Data`: `model_point_table.csv` (13 points, 25 fields), `mort_table.csv`, `surplus_table.csv`, `rentenfaktor_table.csv`, `charge_table.csv`, `behaviour_table.csv` and `option_table.csv`.
- The credited rate is `max(gtd_rate, decl_rate(k))`.
- The conversion factor is `max(rentenfaktor_gtd, rentenfaktor_curr())` times an option factor.
- Best-estimate mortality is `mort_be_factor` (0.85) times a generational first-order proxy table.

### Outputs
- `result_cf()`: monthly premiums, *Zuzahlungen*, death, annuity and survivor claims, expenses, commissions, `net_cf` and `liability_cf`.
- `result_cf_annual()` and `result_pols()`: the annual views.
- Six `check_*` identities, such as `check_no_capital` and `check_av_roll_fwd`.

### Worth knowing
- Every level is **[std]**: a mechanics demonstration, not a pricing or reserving result. `mort_table.csv` is a proxy, not DAV 2004 R.
- *Kleinbetragsrenten-Abfindung*, *Wiederinkraftsetzung* and the BUZ cash flows are not modelled; the BUZ belongs to `BU_DE_S`.
- Survivor single premiums are booked, but the survivor's annuity itself is not projected.
- The model does not run if copied without its parent folder's CSVs.
