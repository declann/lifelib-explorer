---
model: MYGA_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: MYGA_US_S model docstring; docs page libraries/uslib/products/fixed_deferred_annuity/MYGA_US_S/MYGA_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model MYGA_US_S (with cell docstrings and comments)
sources_sha: 974bdc51ce0a2bcd
prompt: prompts/MYGA_US_S.txt
---

### What it models
Gross liability cash flows for a single-contract model point of a US single-premium, book-value multi-year guaranteed annuity. Its features are:
- a 4.45% declared rate guaranteed for five years
- a 9/8/7/6/5 surrender charge
- a 10% free-withdrawal allowance
- a two-sided MVA
- the NAIC Model #805 floor (`mgsv_pp`)

It is the library's deferred annuity base chassis. The FIA, VA and RILA notes reference its surrender-benefit composition order and Model #805 floor construction.

### How it projects
- Monthly steps over policy months `t = 0 … proj_len() - 1`. `proj_len()` is `12 × (maturity_age − age_at_entry())`, running to attained age 100, which gives 480 steps on the samples.
- New business, one model point per projection via `Projection[point_id]`.
- Deterministic: reference yield and competitor rate come from `rate_scenario.csv`.

### Key inputs and assumptions
- Seven external CSVs in the model's parent folder, read once by `Data`. These include `model_point_table.csv`, `mort_table.csv`, `surr_charge_table.csv` and `withdrawal_table.csv`.
- Model-point switches:
  - `renewal_architecture` (`rollover` / `annual_redeclare`)
  - `mva_family`
  - `mva_cap_rule`
  - `free_wd_rule`
  - `free_wd_mva_exempt`
  - `mgsv_wd_convention`
- Behavioural and expense assumptions are [std]:
  - VM-22 base and dynamic lapse
  - illustrative Makeham mortality
  - 1% annuitization take-up at windows
  - 2% commission
  - $50 maintenance expense inflating at 2.5%

### Outputs
- `result_cf()`: in-force, premiums, withdrawals, claims by kind, commissions, expenses, premium taxes and `net_cf`. Cash flows only, undiscounted.
- `result_av()` and `result_pols()` give account value and in-force detail.
- `check_av_
