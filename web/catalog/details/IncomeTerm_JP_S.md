---
model: IncomeTerm_JP_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: IncomeTerm_JP_S model docstring; docs page libraries/jplib/products/income_guarantee/IncomeTerm_JP_S/IncomeTerm_JP_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model IncomeTerm_JP_S (with cell docstrings and comments)
sources_sha: cf43d3d8a48041bb
prompt: prompts/IncomeTerm_JP_S.txt
---

### What it models
Gross best-estimate liability cash flows for Japanese 収入保障保険 (survivor income term). The product pays a level monthly 年金月額 from the insured event to a fixed expiry date, floored by the 最低支払保証期間 (2 or 5 years).

- The insured event is death, or 高度障害 carried inside the same decrement.
- It is not disability income protection like `uklib`'s `IP_UK_S`.
- The contract is 無解約返戻金型 with no 更新.
- Premiums cease on the annuity event.

### How it projects
- Monthly steps on a 0-based policy month `t`. The projection is deterministic.
- New business at issue, one model point per projection: `Projection[point_id]`.
- Horizon is `proj_len() = term_m() + guar_m() - 1`. On the anchor cell that is 443 months against a 420-month term, so guaranteed instalments run past expiry.
- A claim in month `m` pays `max(N - m, G)` instalments.
- The in-payment ledger `annuities_if(t)` is never decremented, because the stream is an annuity-certain. It is kept separate from `pols_if(t)`.

### Key inputs and assumptions
- External CSVs are read once by the `Data` space: `model_point_table.csv`, `mort_table.csv`, `lapse_table.csv` and `rate_class_table.csv`.
- There are 9 sample model points with 13 fields each.
- Mortality comes from a [std] construction anchored on 生保標準生命表2018（死亡保険用）. It is multiplied by `mort_be_factor` (0.80) and a rate-class factor (0.70–1.35).
- The lapse table runs by policy year.
- Expense, commission and commutation (0.65% p.a.) levels are all [std].

### Outputs
- `result_cf()`: monthly cash flows, including `premiums`, `claims_annuity` (a death benefit), `claim_expenses`, `annuity_expenses`, `expenses`, `commissions` and an income-positive `net_cf`.
- `result_pols()`: populations and decrement rates.
- `check_*` cells: reconciliation checks.
- No present values are produced.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- Discounting is out of scope. The undiscounted total on the anchor cell is negative.
- Optional modules are implemented but off in the base run: 一括受取, リビング・ニーズ, 保険料払込免除, 復活 and selective lapsation.
- The ¥300,000,000 年金現価 cap is not implemented.
- The model is not portable without its parent-folder CSVs.
