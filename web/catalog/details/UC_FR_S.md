---
model: UC_FR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: UC_FR_S model docstring; docs page libraries/frlib/products/assurance_vie_uc/UC_FR_S/UC_FR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model UC_FR_S (with cell docstrings and comments)
sources_sha: ccc3e8453dc15c73
prompt: prompts/UC_FR_S.txt
---

### What it models
The UC leg of a standardized French `contrat d'assurance vie multisupport`. A single premium is split between one composite `unités de compte` support and one `fonds en euros`. The UC management charge is levied monthly by cancelling units, and an optional age-rated `garantie plancher` (floor death benefit) is charged on the `capital sous risque`. The euro leg is only a pointer: an allocation share with a net credited rate.

### How it projects
- Monthly steps, 0-based `t`, over the model point's own `proj_len` months. The anchor has 12 months; the base run (point 2) has 360. The contract is whole of life.
- Each projection starts at issue and covers one model point: `Projection[point_id]`.
- Deterministic, on exogenous UC return paths: `stress_yr1`, `base_490` and `bear_5pct`.

### Key inputs and assumptions
- Five external CSVs, read once by `Data`:
  - `model_point_table.csv`, with 11 points
  - `mort_table.csv`
  - `lapse_table.csv`, which has a year-8 spike
  - `plancher_rate_table.csv`, Spirica's tariff for ages 12–74
  - `uc_scenario_table.csv`
- Charge rates and rider options are model point columns. Rider options include `plancher_basis` (`simple`/`indexee`/`cliquet`), the cap, the levy source and `lapse_dynamic`.

### Outputs
- `result_cf()` gives cash flows only, with no present values. Columns include `pols_if`, charges, `plancher_strain`, `expenses`, gross claims, `withdrawals`, `av_releases`, `social_levy_uc` and `net_cf`.
- `net_cf` is the income-positive non-unit cash flow.
- `result_av()` gives the account-value recursion.
- Checks include `check_av_roll_fwd`, `check_unit_roll_fwd`, `check_nar_bounds`, `check_floor_base` and `check_benefit_funding`.

### Worth knowing
- `net_cf` is not the contract's total margin. The euro leg's margin comes from `Euro_FR_S`.
- This is a mechanics demonstration: mortality, lapse, charge and return rates are placeholders.
- A deterministic run understates the plancher cost.
- `plancher_rate` raises rather than extrapolating past age 74.
- The model folder is not portable without its parent's CSVs.
