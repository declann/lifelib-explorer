---
model: KLV_DE_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: KLV_DE_S model docstring; docs page libraries/delib/products/kapitallebensversicherung/KLV_DE_S/KLV_DE_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model KLV_DE_S (with cell docstrings and comments)
sources_sha: 8adc10a5dd7dd47c
prompt: prompts/KLV_DE_S.txt
---

### What it models
Gross best-estimate liability cash flows, **undiscounted**, for the classic German endowment (*gemischte Versicherung auf den Todes- und Erlebensfall*). It pays an *Erlebensfallleistung* at *Ablauf* and a *Todesfallleistung* on earlier death, both increased by the *Überschussbeteiligung*. It is the *Überschussbeteiligung* chassis that other delib products reuse.

### How it projects
- Deterministic, one model point per `Projection[point_id]` ItemSpace.
- Monthly steps from `t_start() = 12 × duration_init()` to `proj_len() - 1`, where `proj_len() = 12 × policy_term()`. The anchor cell has 300 months.
- Reserves, surplus and § 169 values stay on an annual policy-year clock `k`.
- Monthly decrements are `1 - (1 - r)^(1/12)`, so the annual layer matches an annual-step model.

### Key inputs and assumptions
- Seven external CSVs are read once by `Data`, including `mort_table.csv`, `lapse_table.csv` and `surplus_rate_table.csv`.
- Mortality is a [std] Makeham proxy for DAV 2008 T:
  - the unisex blend prices and reserves;
  - the sex-specific rates × `mort_be_factor = 0.75` project.
- Surplus scenarios are `base`, `low` and `nil`.
- `zins_ueberschuss_rate = max(0, decl_rate - rechnungszins())` is applied to the closing reserve.
- There are 14 model points.

### Outputs
- `result_cf()`: monthly premiums, death, maturity and lapse claims, expenses, commissions, `net_cf` and `liability_cf`.
- `result_cf_annual()` and `result_surplus()`.
- Ten `check_*()` cells, including `check_net_cf()` and `check_res_roll_fwd()`.

### Worth knowing
- It is a mechanics demonstration, not a pricing result. All behavioural and experience assumptions are standardizations.
- It is not portable without its parent-folder CSVs.
- It has three reserves: `res_zill_pp`, `res_min_pp` and `res_guar_pp`.
- § 165 paid-up elections can fail and become surrenders.
- The docs describe premium-shock and rate-gap lapse modules as switched off. In the code, `beta_shock` and `lapse_gap_a` are never referenced by `lapse_rate`.
- The external-file layout follows `annuallife.TradLife_A`.
