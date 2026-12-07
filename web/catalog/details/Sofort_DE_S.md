---
model: Sofort_DE_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Sofort_DE_S model docstring; docs page libraries/delib/products/sofortrente/Sofort_DE_S/Sofort_DE_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Sofort_DE_S (with cell docstrings and comments)
sources_sha: df17ab47aebd4358
prompt: prompts/Sofort_DE_S.txt
---

### What it models
- A German *sofortbeginnende private Rentenversicherung*: one *Einmalbeitrag* in, a life annuity out.
- Optional features are a *Rentengarantiezeit*, a *Kapitalrückgewähr*, a *Hinterbliebenenrente* on a second life and an *Aufschubzeit*, plus a declared, non-guaranteed *Überschussrente*.
- Death is the only decrement. There is no lapse, surrender, paid-up state or account value. The docs present this as a statutory fact about the product, not a simplification.

### How it projects
- Monthly, deterministic and undiscounted, one model point at a time via `Projection[point_id]`.
- The frame is `range(t_start(), proj_len())`. `proj_len()` is the latest of the annuitant's horizon (`omega_age` 121), the guarantee's end and the second life's horizon. The anchor point has 672 steps.
- New-business points start at `t = 0`. In-force points start at `duration_mth_init()` and carry a given `annuity_pp_init`.
- The guaranteed instalment is struck by equivalence on the first-order unisex basis. With a refund it is solved by bisection.

### Key inputs and assumptions
- Five external CSVs, read once in `Data`:
  - `model_point_table.csv` (14 points, 20 fields)
  - `mort_table.csv`
  - `improvement_table.csv`
  - `surplus_scale_table.csv`
  - `hoechstrechnungszins
