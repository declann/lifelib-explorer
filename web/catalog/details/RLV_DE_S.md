---
model: RLV_DE_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: RLV_DE_S model docstring; docs page libraries/delib/products/risikolebensversicherung/RLV_DE_S/RLV_DE_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model RLV_DE_S (with cell docstrings and comments)
sources_sha: 9398cc5b6ba67c03
prompt: prompts/RLV_DE_S.txt
---

### What it models
A German standalone term assurance (*Risikolebensversicherung*). It pays the *Versicherungssumme* on death within the *Versicherungsdauer* and nothing otherwise. Two premium streams are published: the guaranteed *Bruttobeitrag* (`prem_gross`) and the billed *Zahlbeitrag* (`premiums`), with `prem_rebate` between them. The *Beitragsverrechnungssatz* is derived from the MindZV 90 % surplus share rather than assumed. The tariff prices on a 50/50 unisex blend (`mort_rate_tar`), while the projection uses the policy's own sex (`mort_rate`).

### How it projects
- Deterministic, undiscounted, monthly steps.
- `t` is the 0-based policy month, running to `proj_len() = 12 x policy_term`. That is 300 steps on the anchor cell.
- New business starts at `t = 0`. In-force points start at `12 x duration_y`.
- `Projection[point_id]` projects one model point at a time.
- Pricing, the reserve and contractual schedules stay annual.

### Key inputs and assumptions
- Six external CSVs, read once in `Data`:
  - `model_point_table.csv`: 14 points
  - `mort_table.csv`: a Gompertz proxy standing in for DAV 2008 T
  - `benefit_schedule.csv`, `nvg_schedule.csv`, `lapse_table.csv`, `freq_loading_table.csv`
- Parameters include `rechnungszins` 1 %, `sicherheitszuschlag_m` 1.25, `surplus_share` 0.9 and `zillmer_rate` 0.025.
- Every level is a [std] standardization.

### Outputs
- `result_cf()`: monthly cash flows, including `net_cf` (income positive) and `liability_cf`.
- `result_cf_annual()`: the same cash flows summed by policy year.
- `result_pols()`: decrements, rates, premiums and the reserve.
- Five `check_*` identities.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- There is no cash value: `claims(t, "LAPSE")` and `claims(t, "MATURITY")` are always zero.
- `res_pp_at` is a pricing diagnostic and enters no cash flow.
- `expenses` excludes `commissions`, unlike `frlib.TD_FR_S`, which is the sister model.
- Premium-shock and selective-lapse modules exist but are off in the base run.
- The model is not portable without its parent-folder CSVs.
- Some docstrings are stale and still describe an annual grid (e.g. `issue_age`, `prem_freq`). `check_pols_roll_fwd` also quotes a different death/lapse split from the docs. The code projects monthly.
