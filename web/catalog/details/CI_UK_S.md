---
model: CI_UK_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: CI_UK_S model docstring; docs page libraries/uklib/products/critical_illness/CI_UK_S/CI_UK_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model CI_UK_S (with cell docstrings and comments)
sources_sha: fc480df46081573f
prompt: prompts/CI_UK_S.txt
---

### What it models
Gross best-estimate liability cash flows for a single-policy model point of UK critical illness cover. The base design is an **accelerated** life-or-CI contract paying the sum assured on the first of death, terminal illness or CI diagnosis. There is also a **standalone** variant on which death pays nothing. Non-depleting, non-terminating additional-payment and children's-cover benefits run alongside, with optional reviewable premiums and indexation.

### How it projects
- Monthly steps, `t = 0 … proj_len() - 1` with `proj_len() = 12 x term`. That gives 300 rows on the anchor cell.
- Every shipped point is new business projected from issue.
- One model point per projection: `Projection[point_id]`.
- Deterministic, on an expected (probability-weighted) basis.

### Key inputs and assumptions
- Inputs are external CSVs read once by `Data`: `model_point_table.csv`, `ci_rate_table.csv` and `lapse_table.csv`.
- There are 7 sample model points with 18 fields each.
- CI and mortality rates are given at pivot ages 40–65 and interpolated log-linearly by `pivot_interp`. Outside that range the rates are extrapolated.
- The combined decrement is `i_ci + q_d(1 - k)`, with `overlap_k = 0.10`. The standalone survival slippage is 0.03.
- Expenses are £200 initial, £30 p.a. maintenance inflating at 3%, and £250 per claim.

### Outputs
- `result_cf()` gives premiums, main, additional-payment and children's claims, a zero `claims_lapse` column, expenses and income-positive `net_cf`.
- `result_pols()` gives policy counts and decrement rates.
- There are no present values.

### Worth knowing
- This is a mechanics demonstration. All rates and the £55 premium are **[std]** placeholders.
- Builds on the `Term_UK_S` chassis. Cover is level only, and there is no commission line.
- `claim_rate_exit_mth` is a residual, which diverges slightly from the notes. `check_claim_split` bounds the difference.
- Claim-count caps are ignored.
- A standalone joint first-event policy raises an error.
- `net_cf(0)` includes the initial expense.
- The model is not portable without its parent-folder CSVs.
