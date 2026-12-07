---
model: PA_UK_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: PA_UK_SEC model docstring; docs page libraries/uklib/products/pension_annuity/PA_UK_SEC/PA_UK_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model PA_UK_SEC (with cell docstrings and comments)
sources_sha: 57473495c8fc74d6
prompt: prompts/PA_UK_SEC.txt
---

### What it models
An in-force reference liability cash flow model for UK pension annuities in payment. It projects the same contract as `PA_UK_S`: instalments to the annuitant and a dependant, guarantee-period payments, value-protection lump sums and maintenance expense. It projects from a valuation date rather than from the annuity's start. There are no premiums, surrender values or policyholder options, and deaths are the only decrement.

### How it projects
- Monthly steps on two clocks:
  - `t` counts months from the valuation date.
  - `duration_mth(t)` counts policy months, and drives escalation, ages, payment months, the guarantee and the overlap gate.
- The frame runs `t = 0 … proj_len() - 1` and stops one month before the youngest covered life reaches age 115, or at the guarantee's end if later. That is 636 months for the worked configuration.
- Model points may be:
  - already in payment, in any month of the policy year,
  - starting at the valuation date, or
  - starting up to 120 months later.
- `Projection[idx]` projects one model point at a time.
- Deterministic, with a `table` or `scenario` mortality basis per point.

### Key inputs and assumptions
- External CSVs are read once by `Data`:
  - `model_point_table_sec.csv`: 23 sample points, including derived in-force points and one future start.
  - `mort_table.csv`, shared with `PA_UK_S`.
- Opening state columns carry history, for example `lives_if_init_1`, `cum_annuity_all_init`, `annual_income_init` and `rpi_peak_init`.
- References include `rpi_rate` (0.03, applied from the valuation date on), `annuitant_adj`, `improve_rate_base`, `expense_maint` and `inflation_rate`.

### Outputs
- `result_cf()`: `pols_if`, `annuity_payments`, `claims_vp`, `claims_prop`, `expenses`, `liability_cf`, `net_cf`.
- `result_pols()`: counts, survival, payment factors and balances.
- Cash flows only; no present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result. The mortality basis is a **[std]** proxy standing in for the restricted CMI tables.
- The model compiles under modelx-cython.
- It is not portable without its parent folder's CSVs.
- Points starting at the valuation date reproduce `PA_UK_S`.
