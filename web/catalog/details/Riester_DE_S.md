---
model: Riester_DE_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Riester_DE_S model docstring; docs page libraries/delib/products/riester_rente/Riester_DE_S/Riester_DE_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Riester_DE_S (with cell docstrings and comments)
sources_sha: 37468628c7e35190
prompt: prompts/Riester_DE_S.txt
---

### What it models
Gross best-estimate liability cash flows, undiscounted, for a German klassische Riester-Rentenversicherung, a certified *Altersvorsorgevertrag* under the AltZertG (Schicht 2). It covers the accumulation of a *Deckungskapital* with *Überschussbeteiligung*, the 100 % *Beitragsgarantie* tested once at *Rentenbeginn*, conversion with the *Teilkapitalauszahlung* and *Kleinbetragsrente* test, and the lifelong monthly *Leibrente*.

### How it projects
- Monthly grid from a 1 January 2027 valuation date: `proj_len() = 12 × (omega_age − age(0) + 1)`, with `omega_age = 110`. This gives 732 steps for the sample run.
- Contractual quantities run on an annual clock `k = t // 12`. These are the contributions, Zulage, charges, account balances and guarantee.
- Applies to in-force and at-inception points, one model point per `Projection[point_id]`.
- Deterministic, on one declared-rate path per point.

### Key inputs and assumptions
- Eight external CSVs read once by `Data`: `model_point_table.csv` (13 sample points), mortality tables, lapse and transfer rates, the Zulage and income schedules, `surplus_scenario.csv` (`base` 2,30 % and `low` 0,50 %), and `freq_loading.csv`.
- Statutory Zulage and § 86 parameters are cited.
- Every carrier parameter is `[std]`.
- The mortality tables are proxies for DAV 2008 T and a generational DAV 2004 R.

### Outputs
- `result_cf()`: monthly cash flows, with `zulagen` kept separate from `premiums`, six `claims_*` columns, `net_cf` and `liability_cf`.
- `result_cf_annual()`: the same flows summed into projection years.
- `result_acct()`: annual account and guarantee state, including `int_credited`.
- `garantieluecke_conv_pp()`: the guarantee shortfall at *Rentenbeginn*.
- Six `check_*` identities.
- Cash flows only; there are no present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The model is not portable without its parent folder's CSVs.
- *Kleinbetragsrente* known errors, recorded but not fixed:
  - the threshold is 39,55 € against the statutory 1,5 % (59,33 €);
  - the test is applied after the lump sum.
- The `is_kleinbetrag` docstring describes the threshold as 1 %.
- *Beitragsfreistellung* is a per-point switch, not a decrement.
- Related models:
  - shares its chassis with `RV_DE_S`;
  - `Basis_DE_S` is the Schicht-1 sibling
