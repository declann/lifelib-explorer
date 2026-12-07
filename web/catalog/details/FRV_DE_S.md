---
model: FRV_DE_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: FRV_DE_S model docstring; docs page libraries/delib/products/fondsgebundene_rentenversicherung/FRV_DE_S/FRV_DE_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model FRV_DE_S (with cell docstrings and comments)
sources_sha: 8838b68f9901b7ef
prompt: prompts/FRV_DE_S.txt
---

### What it models
- A German **unit-linked deferred private annuity** (*fondsgebundene Rentenversicherung*): Schicht 3, single life, one fund, no *Beitragsgarantie*.
- The *Aufschubzeit* only. At *Rentenbeginn* the *Fondsguthaben* is converted at `max(guaranteed, current)` *Rentenfaktor*. The payout phase belongs to `products/sofortrente/`.

### How it projects
- Monthly, on 0-based policy months from inception. The frame is `range(proj_start(), proj_len())` with `proj_len() = 12 × (annuity_age − entry_age)`, which gives 360 rows on the anchor cell.
- Handles new business and in-force (one point opens at `t = 96`).
- Projects one model point at a time: each `Projection[point_id]` is a separate ItemSpace.
- Deterministic fund paths.
- The state variable is `units_pp`. Charges are either withheld from the premium or levied by cancelling units.

### Key inputs and assumptions
- Six external CSVs, read once in `Data`: `model_point_table.csv` (13 points), `mort_table.csv`, `lapse_table.csv`, `charge_table.csv`, `fund_scenario_table.csv`, `rentenfaktor_table.csv`.
- Two mortality bases:
  - the *Risikobeitrag* uses a first-order DAV 2008 T proxy;
  - decrements use `mort_be_factor = 0.75` times that proxy.
- The *Rentenfaktor* uses a derived [std] proxy standing in for DAV 2004 R.
