---
model: Cancer_JP_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Cancer_JP_S model docstring; docs page libraries/jplib/products/cancer/Cancer_JP_S/Cancer_JP_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Cancer_JP_S (with cell docstrings and comments)
sources_sha: f092588af1f48002
prompt: prompts/Cancer_JP_S.txt
---

### What it models
Gross best-estimate liability cash flows for a standardised Japanese がん保険 composite: whole-of-life, 無配当・無解約払戻金型, paying a repeating がん診断一時金 on a 24-month cycle, a once-only 上皮内新生物 tier, unlimited-day inpatient, surgery, a monthly treatment benefit with a 60-month cap, outpatient and 先進医療 benefits. Premiums are waived from the first invasive diagnosis.

### How it projects
- Monthly steps, 0-based `t`, running to the terminal age (116 male, 118 female). The anchor cell projects 924 months.
- One model point per projection: `Projection[point_id]`.
- Deterministic, expected-value basis with three states: `pols_healthy`, `pols_locked` and `pols_open`.
- There is a hard-zero 90-day waiting period (`t` < 3).

### Key inputs and assumptions
- Seven external CSVs, read once in `Data`, including `model_point_table.csv` (8 points), `mort_table.csv`, `incidence_table.csv` and `survival_table.csv`.
- Incidence comes from 全国がん登録 rates by band, with an interpolated sex split.
- Post-diagnosis survival is an excess hazard derived from 5年相対生存率.
- Mortality is scaled by `mort_be_factor` = 1.25.

### Outputs
- `result_cf()`: premiums, nine `claims_*` lines, `expenses`, `claim_expenses`, `commissions` and income-positive `net_cf`.
- `result_pols()`: counts, rates and ledgers.
- Cash flows only, with no present values.
- Seven `check_*` identities.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- `mort_table.csv` is a [std] construction, not a copy of 第三分野標準生命表2018.
- The model is not portable without its parent-folder CSVs.
- It differs from `Medical_JP_S`: there are no day ledgers and no benefit-driven termination.
- Eight optional modules are inert in the base run, for example `void_adjust`.
- The がん退院一時金 formula is a [std] addition not defined in the technical notes.
