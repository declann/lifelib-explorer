---
model: ULB_UK_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: ULB_UK_S model docstring; docs page libraries/uklib/products/unit_linked_bond/ULB_UK_S/ULB_UK_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model ULB_UK_S (with cell docstrings and comments)
sources_sha: 21ac5fcf27c63ffe
prompt: prompts/ULB_UK_S.txt
---

### What it models
A UK onshore, clean-charge, single-premium unit-linked investment bond. Death benefit is 100.1% of the bid value of units. Surrender pays the bid value with no penalty. The product's typical pattern is 5% a year tax-deferred withdrawals. The model separates the **unit fund** from the **non-unit cash flow** that accrues to the insurer.

### How it projects
- Monthly steps, 0-based policy month `t`.
- Runs to the limiting age (`omega_age` = 120), or ends earlier when the unit fund is exhausted (`fund_exhaust_mth`).
- On the anchor cell this gives 353 steps. The no-withdrawal cell (point 2) runs 660.
- New business, one model point per `Projection[point_id]` ItemSpace.
- Deterministic: 5% gross `fund_return`.

### Key inputs and assumptions
- External CSVs in the parent folder, read once by `Data`: `model_point_table.csv` (6 points), `mort_table.csv` and `surr_table.csv`.
- Charge rates are model-point columns: AMC 1%, further costs 0.10%, 20% tax provision, `db_uplift`.
- Mortality is 80% of an ONS-shaped proxy table.
- Surrender rates step 2/3/5/8/10% by policy year, with two multipliers, both inert in the base run:
  - `perf_factor`, a performance multiplier;
  - `allow_factor`, which raises surrenders ×1.5 from policy year 21.
- There is a rolling 7.5% withdrawal cap.
- An optional GMDB rider is available.
- Expenses: £300 acquisition plus £60 a year maintenance, inflating at 2.5%.

### Outputs
- `result_cf()`: the gross flows (claims, withdrawals, `unit_releases`), the pass-throughs `further_costs` and `tax_provisions`, and `net_cf`. `net_cf` is the non-unit stream: AMC + rider charge − expenses − death strain.
- `result_uf()`: the unit fund recursion.
- No present values are produced.

### Worth knowing
- All rates are placeholders. The documentation calls the model a mechanics demonstration, not a pricing or reserving result.
- The model is not portable without its parent folder's CSVs.
- Checks are built in: `check_av_roll_fwd`, `check_pols_roll_fwd` and `check_unit_funding`.
- Out of scope: top-ups, joint lives, segment-level detail and with-profits funds.
