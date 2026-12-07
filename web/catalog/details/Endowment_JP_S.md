---
model: Endowment_JP_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Endowment_JP_S model docstring; docs page libraries/jplib/products/endowment/Endowment_JP_S/Endowment_JP_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Endowment_JP_S (with cell docstrings and comments)
sources_sha: 392fee2e4292b1fc
prompt: prompts/Endowment_JP_S.txt
---

### What it models
Gross best-estimate liability cash flows for a single policy of a standardized Japanese composite with two cells:
- **endowment** (養老保険): finite term, 満期保険金 equal to the death benefit.
- **education** (学資保険): staged 学資金 schedule read from a table, a return-of-premiums death benefit floored at the policy value, and 保険料払込免除 on the 契約者, a second decrement on a life who is not the insured.

### How it projects
- Monthly steps over exactly the term. `proj_len()` is `12 × policy_term()` (360 rows for the 30-year anchor cell), with no tail and no terminal age.
- Every model point is new business at issue.
- One model point per `Projection[point_id]` ItemSpace. The projection is deterministic.
- Contractual values (`pol_val_pp`, `cv_pp`, `reserve_pp`, …) stay annual, indexed by anniversary `k`. Between anniversaries they are linearly interpolated (`cv_at_m`, `pol_val_pre_at_m`).

### Key inputs and assumptions
- External CSVs read once in `Data`:
  - `model_point_table.csv`: 9 points, 21 fields
  - `mort_table.csv`: a [std] construction anchored to 生保標準生命表2018, not a copy
  - `lapse_table.csv`
  - `benefit_schedule_table.csv`
- Annual rates are converted to monthly as `1 - (1 - r)^(1/12)`.
- 予定利率 `i_cv` = 1.00%. Expenses, commissions, lapse rates and `alpha` = 0.25 are [std].
- Optional modules are off in the base run: APL, policy loan, refused waiver, dynamic surrender, and mortality margins.

### Outputs
- `result_cf()`: monthly in-force counts, premiums, claims by kind, expenses, commissions and `net_cf`, which is income-positive. Cash flows only, with no present values.
- `result_pols()`: in-force counts and decrement rates.
- `result_val()`: the value construction, indexed by `k`.
- `check_*()` cells for roll-forward identities.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- Not portable without its parent folder's CSVs.
- Dividends (`five_year` is rejected), 復活 and 減額 are not modelled.
- `product-spec.md` footnote 7 calls the model annual-step, but the code projects monthly.
