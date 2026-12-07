---
model: CashValue_ME_LMM
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: CashValue_ME_LMM model docstring; space ESG docstring; space Projection docstring; library index libraries/economic/index.md; code: space ESG (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model CashValue_ME_LMM (with cell docstrings and comments)
sources_sha: 78a126dfbfe01643
prompt: prompts/CashValue_ME_LMM.txt
---

### What it models
lifelib's savings model CashValue_ME_EX4 driven by LIBOR market model (LMM) interest rate scenarios, used to calculate the time value of options and guarantees (TVOG) of savings policies: the GMAB, the GMDB and net cash flows. Apart from its ESG and its closed form, it is CashValue_ME_G2PP.

### How it projects
- Monthly steps. The sample run has 121 steps in `result_cf`, and the length is set by policy terms (`max_proj_len`).
- Vectorised: `model_point` repeats every model point for each scenario, 0 to N.
- Stochastic. Scenario 0 is the certainty-equivalent (CE) scenario, which follows the initial forward curve. Scenarios 1 to N are shifted-lognormal LMM paths from the `ESG` space, which is a copy of BasicLMM's `LMM` space.

### Key inputs and assumptions
- `lmm_input.xlsx`, next to the model folder, has four sheets:
  - `Params`: shift, tenor and run settings
  - `Curve`: initial spot rates
  - `Vol`: forward-rate volatilities by factor
  - `Fund`: bond-fund shares
- `inv_return_table` holds the market-value returns of the chosen fund.
- `disc_factors` holds the ESG deflators.
- `model_point_moneyness` has 9 points, with premiums from 500,000 down to 300,000. Products A–D are defined in `product_spec_table`.

### Outputs
- `result_cf`, `result_pols` and `result_pv`.
- `result_tvog`, by model point, for GMAB, GMDB and net cash flow. It gives CE, mean, TVOG (mean − CE) and SE.
- `formula_gmab_floorlet` gives a closed-form GMAB cost to check against. It applies to single-premium policies maturing at the second tenor date with an all-cash fund.

### Worth knowing
- Code and docstrings disagree on several assumptions:
  - `mort_rate`, `lapse_rate`, `coi_rate` and `maint_fee_rate` all return 0 in the code.
  - `commissions` is 5% of premiums, although its docstring says 100% in the first year.
- `check_margin` returns `False`, because the margins leave out GMAB claims.
- The curve and volatility table are not extrapolated.
- The projection cannot be longer than the
