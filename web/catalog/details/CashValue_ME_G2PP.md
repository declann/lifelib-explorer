---
model: CashValue_ME_G2PP
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: CashValue_ME_G2PP model docstring; space ESG docstring; space Projection docstring; library index libraries/economic/index.md; code: space ESG (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model CashValue_ME_G2PP (with cell docstrings and comments)
sources_sha: 9211f1140f56b58a
prompt: prompts/CashValue_ME_G2PP.txt
---

### What it models
lifelib's savings model CashValue_ME_EX4, driven by G2++ interest rate scenarios, to calculate the time value of options and guarantees (TVOG) of savings policies with GMAB and GMDB benefits.

### How it projects
- Monthly steps. The sample run gives 121 steps in `result_cf`.
- Vectorised over all model points, and each point is repeated for every scenario.
- Stochastic. The `ESG` space draws two-factor G2++ paths under the risk-neutral measure, fitted exactly to an initial curve.
- Scenario 0 is the certainty-equivalent (CE) scenario and scenarios 1 to N are stochastic, so one run gives both terms of TVOG.

### Key inputs and assumptions
- `g2pp_input.xlsx`, next to the model folder, with three sheets:
  - `Params`: G2++ parameters `a`, `b`, `sigma`, `eta` and `rho`, plus `scen_size`, `step_size`, `seed`, `antithetic`, `curve_id`, `compounding` and `fund_id`.
  - `Curve`: initial spot rates.
  - `Fund`: bond fund shares by years to maturity.
- `model_point_table`, which defaults to `model_point_moneyness`. It has 9 points with premiums per policy from 500,000 down to 300,000. `model_point_1` is an alternative table with one point.
- `product_spec_table`, `surr_charge_table` and `mort_table`.
- Account values earn the market-value return of the selected bond fund (`inv_return_table`).
- Cash flows are discounted with the ESG deflators (`disc_factors`).

### Outputs
- `result_tvog`: CE, mean, TVOG and SE for the GMAB, the GMDB and the net cash flow, by model point.
- `result_cf`, `result_pv` and `result_pols`.
- `formula_gmab_g2pp`: a closed-form GMAB cost to check against.
- `check_pv_net_cf`.

### Worth knowing
- **Code disagrees with the documentation:** in the code, `mort_rate`, `lapse_rate`, `coi_rate` and `maint_fee_rate` all return 0. Commissions are 5% of premiums, not the 100% first-year rate the docstring states.
- `check_margin` returns `False` because the margins leave out GMAB claims.
- The initial curve is not extrapolated. The projection cannot be longer than the ESG `step_size`.
- `formula_gmab_g2pp` works only for all-cash or single-maturity funds.
- Related models: the companion model `CashValue_ME_LMM` does the same calculation under LMM scenarios, and `ESG` is a copy of BasicG2PP's `G2PP` space.
