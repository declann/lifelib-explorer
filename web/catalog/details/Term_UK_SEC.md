---
model: Term_UK_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Term_UK_SEC model docstring; docs page libraries/uklib/products/term_assurance/Term_UK_SEC/Term_UK_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Term_UK_SEC (with cell docstrings and comments)
sources_sha: 3cb881eadd7d8bc8
prompt: prompts/Term_UK_SEC.txt
---

### What it models
In-force reference liability cash flow model for UK guaranteed-premium term assurance: **level**, **decreasing** (client-selected schedule rate) and **family income benefit** shapes, single life or joint life first death. Terminal illness sits inside the death decrement as a 100% acceleration. An RPI indexation option and waiver of premium are optional. Cover ceases at the end of the term, with no surrender, maturity, renewal or conversion value.

### How it projects
- Monthly steps from a **valuation date**, `t = 0 … proj_len() - 1`, to the end of the term. For example, 300 months for the anchor cell issued at `t = 0`.
- Two clocks:
  - `t` drives expense inflation only.
  - `duration_mth(t)` drives everything contractual.
- Points may be in force (any policy month), issued at `t = 0`, or issued up to `future_horizon_mth` (120) months later.
- Deterministic. One model point per `Projection[idx]` ItemSpace.

### Key inputs and assumptions
- External CSVs in the parent folder:
  - `model_point_table_sec.csv`, which carries opening-state columns such as `lapse_cum_init`, `fib_streams_init` and `idx_factor_init`.
  - `wop_pipeline_sec.csv`.
  - `mort_table.csv`, `select_factor_table.csv` and `lapse_table.csv`, which are shared with `Term_UK_S`.
- Annual rates are converted with `1 - (1 - r)^(1/12)`.
- Two mortality bases, applied and select.
- All quantitative assumptions are constructed standardizations.

### Outputs
- `result_cf()`: `pols_if`, `premiums`, `claims_death`, `claims_fib`, `claims_lapse`, `claim_expenses`, `expenses`, `commissions` and `net_cf` (income positive).
- `result_pols()`: policy counts and decrements.
- Cash flows only, no present values.
- Checks: `check_pols_roll_fwd`, `check_fib_ledger`.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- It is `Term_UK_S` run in force, as `BasicTerm_SE` extends `BasicTerm_S`, and it compiles under modelx-cython like `BasicTerm_SC`.
- Selective lapsation, rebroking and clawback are switched off in the base run.
- The model folder holds no data, so it is not portable without its CSVs.
