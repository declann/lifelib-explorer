---
model: PA_UK_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: PA_UK_S model docstring; docs page libraries/uklib/products/pension_annuity/PA_UK_S/PA_UK_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model PA_UK_S (with cell docstrings and comments)
sources_sha: a56b2aa354a996cf
prompt: prompts/PA_UK_S.txt
---

### What it models
Gross best-estimate liability cash flows for a single UK pension annuity in payment: instalments to the annuitant and to a dependant, guarantee-period payments, value-protection lump sums, an optional proportionate final payment and maintenance expense. There are no premiums, no surrender value, no lapses and no policyholder options. Deaths are the only decrement.

### How it projects
- Monthly steps from the annuity start date, `t = 0 … proj_len() - 1`.
- The horizon is `max(horizon_mths(), guarantee_mths())`, where `horizon_mths()` is `12 × (115 − youngest entry age)`. That gives 636 steps on the worked point.
- One model point per `Projection[point_id]` ItemSpace.
- Deterministic. `mort_basis` is either `table`, an expected generational recursion, or `scenario`, a step-function death month used to reproduce the worked example.

### Key inputs and assumptions
- External CSVs `model_point_table.csv` and `mort_table.csv`, read once in `Data`. There are 10 sample points with 25 fields each.
- Escalation bases: `level`, `fixed`, `lpi5` and `rpi_catchup`, a running-peak ratchet. RPI is a flat 3% **[std]**.
- Dependant percentage with an `overlap_gate`, and the guarantee applied as a `max` floor.
- Value protection on a `first_death` or `last_survivor` basis.
- **[std]** mortality proxy: an ONS-shaped table × `annuitant_adj` 0.8, a 1.25% improvement scale tapering to zero at 110, and a rating multiplier θ.
- Maintenance expense of £30 p.a., inflating at 3%.
- The starting income is an input; it is not derived from the price.

### Outputs
- `result_cf()`: `pols_if`, `annuity_payments`, `claims_vp`, `claims_prop`, `expenses`, `liability_cf` (outgo-positive) and `net_cf` (income-positive).
- `result_pols()`: survival and payment factors.
- Cash flows only; there is no discounting or present value.

### Worth knowing
- The model is a mechanics demonstration, not a pricing or reserving result. Replace the basis with licensed CMI tables before drawing conclusions.
- Under deterministic RPI, `rpi_catchup` and `lpi5` degenerate to fixed 3%.
- The notes' `IF(t) < 1e-6` stopping test is not implemented; only the age rule is used.
- The `last_survivor` value-protection balance is an approximation on a probability-weighted run.
- The model folder is not portable without its parent's CSVs.
- `SPIA_US_S` is the U.S. counterpart and shares the same payout chassis.
