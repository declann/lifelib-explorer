---
model: Annuity_JP_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Annuity_JP_S model docstring; docs page libraries/jplib/products/individual_annuity/Annuity_JP_S/Annuity_JP_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Annuity_JP_S (with cell docstrings and comments)
sources_sha: 800376cde91438a7
prompt: prompts/Annuity_JP_S.txt
---

### What it models
Gross best-estimate liability cash flows for a Japanese 定額個人年金保険 (fixed individual annuity) with the 税制適格特約 attached. A deferral phase accumulates a level annual premium into the 保険料積立金. The 年金原資 is annuitised at the 年金支払開始日, and the payout phase pays 確定年金 instalments, or 保証期間付終身年金 when that module is on.

### How it projects
- Monthly steps, 0-based policy month `t`, deterministic, from issue.
- One model point per projection: `Projection[point_id]`.
- `proj_len()` is `12 (n_y + k)` on the certain form (540 rows at the anchor). On the life form it runs to the payout table's terminal age.
- Contractual values (`av_pp`, `db_pp`, `cv_pp`, …) stay on an annual anniversary index `s`. `av_at_m`, `db_at_m` and `cv_at_m` give the monthly readings between anniversaries.

### Key inputs and assumptions
- Seven external CSVs read once by `Data`, including `model_point_table.csv`, `mort_table.csv`, `lapse_table.csv` and `pricing_table.csv`.
- 予定利率 is 1.00% in deferral and 0.65% in payout.
- Loadings are β = 6.5% and θ = 1.0%, both [std].
- Mortality is a [std] construction, not the IAJ tables. Best-estimate factors are 0.85 in deferral and 1.10 in payout.

### Outputs
- `result_cf()`: monthly cash flows, `net_cf` income positive, no present values.
- `result_pols()`: in-force counts, decrements and values.
- Seven `check_*()` identity cells.

### Worth knowing
- The documentation calls it a mechanics demonstration, not a pricing or reserving result.
- It is not portable without its parent folder's CSVs.
- There are nine model points. Optional modules (life annuity, commutation, 自動振替貸付, 契約者貸付, dividend, dynamic lapse) are off at the anchor point.
- 減額, 払済 and 復活 are not implemented.
- `net_cf` is income positive, so the sign must be flipped when comparing with `SPIA_US_S`.
