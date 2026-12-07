---
model: Term_JP_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Term_JP_S model docstring; docs page libraries/jplib/products/term_life/Term_JP_S/Term_JP_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Term_JP_S (with cell docstrings and comments)
sources_sha: 57f7b3eb8f5be4e8
prompt: prompts/Term_JP_S.txt
---

### What it models
Gross best-estimate liability cash flows for a single-policy model point of Japanese level term life (定期保険). It covers both term shapes: 年満了, which renews automatically at attained-age rates up to a ceiling of attained age 80, and 歳満了, which never renews. Death and 高度障害 are one decrement paying one sum assured. There is no maturity benefit, surrender value or paid-up value.

### How it projects
- Monthly steps with a 0-based `t`. The horizon is `proj_len()` months, 600 on the anchor cell.
- 年満了 points run to the renewal ceiling, repricing at each 更新. 歳満了 points run for the term only.
- Projects from issue (new business), one model point per `Projection[point_id]` ItemSpace.
- Deterministic.

### Key inputs and assumptions
- Four external CSVs, read once in `Data`: `model_point_table.csv` (9 points), `mort_table.csv`, `lapse_table.csv` and `prem_rate_table.csv`.
- The premium comes from a published rate card (¥974 on the anchor cell) and is extended beyond the published cells by a mortality ratio.
- Assumptions marked [std]:
  - `mort_be_factor = 0.80`
  - a lapse curve by policy year
  - a 15% renewal decline at each boundary
  - expense and commission levels
- Optional modules are off on the anchor cell and switched on for some model points: リビング・ニーズ特約, waiver, 復活, `contract_boundary`, selective lapsation, decline elasticity, age shift and renewal commission.

### Outputs
- `result_cf()`: premiums, claims by kind (including a zero `claims_lapse` column), expenses, commissions and income-positive `net_cf`.
- `result_pols()`: counts, rates, term index and premium.
- Undiscounted only; there are no present values.

### Worth knowing
- `mort_table.csv` is a proxy for 標準生命表2018, not the published table.
- The model is described as a mechanics demonstration, not a pricing or reserving result.
- The model docstring places the first boundary at "`t = 9`" with an annual-grid exit split. The code is monthly, with the boundary at `t = 119`.
- It is the protection chassis inherited by `IncomeTerm_JP_S`.
- The model is not portable without its parent-folder CSVs.
