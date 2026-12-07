---
model: WholeLife_JP_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: WholeLife_JP_S model docstring; docs page libraries/jplib/products/whole_life/WholeLife_JP_S/WholeLife_JP_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model WholeLife_JP_S (with cell docstrings and comments)
sources_sha: bd3c89278a063f6d
prompt: prompts/WholeLife_JP_S.txt
---

### What it models
Gross best-estimate liability cash flows for a standardized composite Japanese whole life assurance (終身保険). It has a level premium for a stated 保険料払込期間 and a level death and 高度障害 benefit for life, with no 満期保険金. It is the library's **savings chassis**: the policy value, 解約返戻金, the 低解約返戻金型 suppression (k = 0.70) with its **cliff** at 払込満了, and the 自動振替貸付 (APL) are specified here and inherited by `Endowment_JP_S` and `FXWholeLife_JP_S`.

### How it projects
- Monthly steps, 0-based `t`, running to the mortality table's terminal age (ω = 109 M / 113 F). `proj_len() = 12(ω − x) + 1` gives 949 rows on the anchor cell.
- One model point per `Projection[point_id]` ItemSpace. Deterministic and expected-value.
- Contractual values (`pol_val_pp`, `cv_pp`, `reserve_pp`, `loan_pp`) stay on an annual anniversary index `d`. `cv_at_m(u)` interpolates between anniversaries linearly **[std]**.
- Mortality and lapse rates are converted to monthly with `1 − (1 − r)^(1/12)`.

### Key inputs and assumptions
- External CSVs in the parent folder, read once by `Data`: `model_point_table.csv` (10 points), `mort_table.csv` and `lapse_table.csv`.
- `mort_table.csv` is a **[std]** construction: ANCHOR rows quoted from 生保標準生命表2018, with the rest log-linearly interpolated.
- Scalar References set the remaining bases: `i_cv` 1.468%, `i_loan` 2.75%, expenses, commissions, and the 15% cliff `lapse_spike`.

### Outputs
- `result_cf()`: monthly premiums, claims, expenses, commissions, dividends and `net_cf` (income positive).
- `result_pols()`: monthly policy counts and decrement rates.
- `result_val()`: values by anniversary.
- Cash flows only. There are no present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result. The quantitative bases are standardizations.
- The base run uses the valuation table (`mort_be_factor` 1.00), not a best estimate.
- Optional modules are off on base points:
  - APL/default
  - 契約者貸付
  - dynamic lapse
  - 払済保険
  - 5年ごと利差配当
- 復活 and 減額 are not implemented.
