---
model: Medical_JP_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Medical_JP_S model docstring; docs page libraries/jplib/products/medical/Medical_JP_S/Medical_JP_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Medical_JP_S (with cell docstrings and comments)
sources_sha: c5343d2a7d68dc98
prompt: prompts/Medical_JP_S.txt
---

### What it models
- Gross best-estimate liability cash flows for one model point of Japanese third-sector 医療保険: office premiums, 入院給付金, 手術給付金, 先進医療給付金, an optional 入院一時金, maintenance and claim expenses, and commission.
- The product is **frequency x severity x limit**, not a sum assured:
  - a per-hospitalization day limit `L1` (60/120);
  - a 通算 limit `LA` (1,095/1,000 days), applied separately to the 疾病 and 災害 limbs;
  - termination when both limbs are exhausted.
- There is no death benefit, and no surrender value under 終身払.

### How it projects
- Monthly steps, with `t` 0-based.
- The 終身 horizon runs to the mortality table's terminal age (116 male, 118 female). The 定期 flag runs to the last ten-year renewal completing by 80.
- `result_cf` has 924 rows.
- All model points are new business, projected one at a time via `Projection[point_id]` on a deterministic expected basis.

### Key inputs and assumptions
- Five external CSVs are read once by `Data`: `model_point_table.csv` (9 points), `mort_table.csv`, `lapse_table.csv`, `incidence_table.csv` and `los_table.csv`.
- `mort_table.csv` is a proxy for 第三分野標準生命表2018, scaled up by `mort_be_factor` = 1.25.
- Incidence converts 患者調査 入院受療率 using `(juryoritsu / 100,000) x 365 / alos`.
- The length-of-stay shape, sex factors, lapse curve, expenses and commission are **[std]**.
- The office premium is a model-point input.

### Outputs
- `result_cf()` gives premiums, claims by kind, `expenses`, `claim_expenses`, `commissions` and income-positive `net_cf`.
- `result_pols()` and `result_days()` (the 通算
