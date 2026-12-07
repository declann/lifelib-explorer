---
model: SPIA_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: SPIA_US_S model docstring; docs page libraries/uslib/products/immediate_annuity/SPIA_US_S/SPIA_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model SPIA_US_S (with cell docstrings and comments)
sources_sha: 6fd2cd8f07f3f3a3
prompt: prompts/SPIA_US_S.txt
---

### What it models
Gross liability cash flows for a single U.S. single premium immediate annuity already in payment. Covered elements:
- scheduled instalments, with a survivor percentage on joint contracts under an `either` or `primary` reduction trigger
- five payout forms: life only, life certain, cash refund, installment refund, certain only
- fixed compound COLA
- cash-refund lump sum on death
- optional commutation of the certain portion, with a surrender charge
- maintenance expense

There is no premium income, no account value and no lapse decrement. Mortality is the only decrement. The docs call it the library's "payout chassis".

### How it projects
- Monthly steps, 0-based `t` from the annuity date. There is no deferral period.
- `proj_len()` runs to the age stop rule on the youngest life (ω = 120), or to the end of the certain period if later. That is 696 months on the anchor 65/62 pair.
- One model point per `Projection[point_id]` ItemSpace, not vectorised.
- Deterministic and undiscounted. Each point runs on either a probability-weighted `table` basis or a deterministic `scenario` death path (`mort_basis`).

### Key inputs and assumptions
- Four external CSVs, read once in `Data`:
  - `model_point_table.csv`: 15 points
  - `mort_table.csv`
  - `improvement_scale.csv`
  - `surr_charge_table.csv`
- Initial income `B(1)` is exogenous ($6,000 on $100,000 premium).
- Generational mortality with an A/E factor of 1.084 and joint-life independence.
- Maintenance expense of $60 p.a., inflating at 2.5%.
- Commutation discount rate of 4.00% plus `cmt10_shift`. Commutation utilization is 0 by default.

### Outputs
- `result_cf()`: `pols_if`, `annuity_payments`, `claims`, `commutations`, `expenses`, outgo-positive `liability_cf` and income-positive `net_cf`. Cash flows only, no present values.
- `result_pols()`: survival probabilities and payment factors.

### Worth knowing
- The documentation describes it as a mechanics demonstration, not a pricing or reserving result. The shipped mortality and improvement tables are illustrative **[std]** stand-ins.
- `payment_factor = max(certain_floor, payment_factor_life)` makes the certain period a floor rather than an additional stream.
- `pols_if` is an end-of-month measure. On `certain_only` it deliberately departs from the notes' expense formula.
- The model is not portable without its parent folder's CSVs.
- Not implemented:
  - qualified/RMD overlay
  - dynamic commutation take-up
  - CMT path
  - valuation layers (CARVM, VM-22)
