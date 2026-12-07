---
model: PER_FR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: PER_FR_S model docstring; docs page libraries/frlib/products/per_assurance/PER_FR_S/PER_FR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model PER_FR_S (with cell docstrings and comments)
sources_sha: 10ec9cdf02ed74ed
prompt: prompts/PER_FR_S.txt
---

### What it models
Gross best-estimate liability cash flows for a French PER individuel assurantiel. The modelled plan is a compartment-1 contract with a *fonds en euros* support and a *unités de compte* bucket, run on the *gestion pilotée par horizon* glide path. Its features are:
- an entry loading, separate euro and UC management charges, and an arbitrage charge on the annual rebalancing;
- a *garantie plancher* death floor;
- a settlement at the declared horizon, split between *capital* and *rente viagère*.

The plan is blocked until maturity, so there is no `lapse_rate`. Members leave by *déblocage anticipé* (pays the whole account value, no charge) or by transfer out (1% indemnity while `plan_year(t) < 5`).

### How it projects
- Monthly steps, `t = 0 … proj_len() - 1`, where `proj_len() = 12 × (retirement_age − age_init())`. The sample run has 144 steps.
- In-force cells: history is carried in `duration_ifo`.
- One model point per `Projection[point_id]` ItemSpace, deterministic.
- Annual events stay on their own months:
  - the *versement* and rebalancing fall at `t % 12 == 0`;
  - the management charge and the final settlement fall at `t % 12 == 11`.
- Annual decrement rates and returns are converted geometrically to monthly rates.

### Key inputs and assumptions
- Five external CSVs, read once by `Data`: `model_point_table.csv` (12 points), `allocation_grid.csv`, `mort_table.csv`, `exit_table.csv` and `annuity_factor.csv`.
- The glide path is a table edit, keyed by (`allocation_profile`, `years_to_horizon`).
- Charge levels are `Projection` References, not table columns.
- Every rate is a [std] standardization.

### Outputs
- `result_cf()`: monthly cash flows (claims by kind, `annuity_conversion`, expenses, `liability_cf`, `net_cf`).
- `result_cf_annual()`: the monthly cash flows summed into plan years.
- `result_state()` and `result_state_annual()`: glide path and support balances.
- `result_settlement()`: the settlement at the horizon.
- Cash flows only; no present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The model folder holds no data and fails without its parent's CSVs.
- Annuities that are not commuted are handed to `Rente_FR_S`.
- Not modelled:
  - a PPB stock (see `Euro_FR_S`);
  - tax;
  - partial releases;
  - the 15% transfer-value reduction;
  - profile or horizon changes during the projection.
- Staged capital is recorded whole at the horizon.
