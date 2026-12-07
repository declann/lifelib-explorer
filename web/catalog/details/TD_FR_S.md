---
model: TD_FR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: TD_FR_S model docstring; docs page libraries/frlib/products/temporaire_deces/TD_FR_S/TD_FR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model TD_FR_S (with cell docstrings and comments)
sources_sha: 86714059832f696d
prompt: prompts/TD_FR_S.txt
---

### What it models
- A French standalone *assurance temporaire décès* projected per model point. It pays a *capital décès* on death from any cause, and *PTIA* accelerates the same capital. Cover ceases at the *échéance* following `cover_end_age`, with nothing payable there.
- The default `revisable` cotisation is repriced at every annual renewal from the published tariff at attained age. The `constante` level form is a [std] construction derived by actuarial equivalence.
- There is no cash value (art. L. 132-23). `claims_lapse` is published as a zero column.

### How it projects
- Monthly steps, `t = 0 … proj_len() - 1`, where `proj_len() = 12 * (cover_end_age() - issue_age())`. That is 204 months on the anchor cell.
- All points are new business from issue. One model point is projected per `Projection[point_id]` ItemSpace.
- Deterministic, on an expected basis.
- Contractual items stay annual: tariff, suicide year, commission rate and the level-premium equivalence.
- Annual rates are converted to monthly at `1 - (1 - r)^(1/12)`. Death and PTIA are converted together and split proportionally.

### Key inputs and assumptions
- Six external CSVs sit in the parent folder and are read once by `Data`. They include `premium_rate_table.csv` (a real 2019–2021 grid) and `mort_table.csv` (a [std] Gompertz proxy).
- Other [std] assumptions:
  - `ptia_ratio = 0.20`
  - lapse 12/10/8/6 %
  - acquisition, maintenance and claim expenses
  - commissions of 40 %, then 5 %
  - a suicide factor of 0.98
- 12 sample model points with 17 fields each.

### Outputs
- `result_cf()`: monthly cash flows, including `net_cf` (income positive) and `liability_cf`.
- `result_cf_annual()`: the same frame summed into policy years.
- `result_pols()`: policy counts and rates.
- Cash flows only, with no discounting.
- Checks: `check_decrement_closure()`, `check_ptia_gate()` and `check_no_cash_value()`.

### Worth knowing
