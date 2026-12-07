---
model: Pension_KR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Pension_KR_S model docstring; docs page libraries/krlib/products/pension_savings/Pension_KR_S/Pension_KR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Pension_KR_S (with cell docstrings and comments)
sources_sha: f5a72927d67c7c57
prompt: prompts/Pension_KR_S.txt
---

### What it models
- 연금저축보험 (tax-qualified pension savings) in its deferral phase: a level monthly 기본보험료, net of 계약체결비용 and 계약관리비용, accumulates in the 계약자적립액 at the greater of the 공시이율 and a stepped 최저보증이율.
- Annuitisation at the 연금개시일 with a 100.1%-of-premiums minimum fund.
- A payout phase as either 종신연금형 (with a guarantee period) or 확정기간연금형.
- The fund is a plain account with no survivorship release. On the composite, death and surrender pay the same amount, the fund.

### How it projects
- Monthly steps. `t` counts completed policy months, 0-based.
- `proj_len()` = 12 × `proj_years()`. For the life form the horizon runs to the table's terminal age (ω = 120), giving 972 rows for point 1.
- One model point per `Projection[point_id]` ItemSpace.
- Deterministic expected values. Annual rates are converted to monthly (`credit_rate_mth`, `mort_rate_mth`, `lapse_rate_mth`).

### Key inputs and assumptions
- Nine external CSVs, read once by the `Data` space from the model folder's parent directory.
- 9 sample model points with 20 fields each.
- `mort_table.csv`: a **[std]** Makeham annuitant construction, with a `mort_be_factor` of 1.15.
- **[std]** `pension`/`savings` lapse bases.
- 공시이율 scenarios `base`, `floor` and `hybrid`.
- The 0.5% annuity-phase charge.

### Outputs
- `result_cf()`: premiums, annuity/death/lapse claims, expenses, claim expenses, commissions, policy loans and `net_cf`. All are undiscounted and income-positive.
- `result_pols()`: in-force counts and per-polic
