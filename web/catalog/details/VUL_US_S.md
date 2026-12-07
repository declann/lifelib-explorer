---
model: VUL_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: VUL_US_S model docstring; docs page libraries/uslib/products/variable_ul/VUL_US_S/VUL_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model VUL_US_S (with cell docstrings and comments)
sources_sha: fb44e7fbbba6afcb
prompt: prompts/VUL_US_S.txt
---

### What it models
A single-life, flexible-premium US variable universal life policy. The account value is split between two separate-account subaccounts (equity, bond), a general-account fixed option and a loan account. The policy has:
- a front-end premium load
- a monthly deduction of COI, a per-policy charge and a per-$1,000-of-initial-face charge
- an M&E charge collected inside the unit values
- GPT death benefit options A and B
- a fourteen-year surrender charge
- spread policy loans
- no maturity date

### How it projects
- Monthly steps on policy monthiversaries. `t` is 0-based and runs to `proj_len()`, ending with the policy year at attained age 121.
- New business or in force (`duration_mth`). The sample points include in-force cells; 900 rows on the anchor cell.
- One model point per `Projection[point_id]` ItemSpace.
- Deterministic shipped return scenarios (`WE`, `LEVEL6`).
- Cash flows are undiscounted.

### Key inputs and assumptions
- Ten external CSVs read once by the `Data` space, including `model_point_table.csv`, `scenario_table.csv` (gross subaccount returns), `coi_rates.csv` and `mort_table.csv`.
- Four sample model points, all M45 / StdNT / $500,000.
- Most assumptions are standardizations, including illustrative COI and mortality tables standing in for the licensed 2017 CSO and 2015 VBT.

### Outputs
- `result_cf()`: gross (policyholder) view cash flows.
- `result_net()`: general-account strain view.
- `result_av()`: account value roll-forward.
- `result_pols()`: decrements.
- Self-checks: `check_av_roll_fwd()`, `check_margin()`, `check_net_view()`.

### Worth knowing
- Follows `UL_US_S` name for name. It differs in a few ways:
  - net amount at risk has no one-month discount
  - surrender charge steps by policy year
  - expenses do not inflate
- The death claim is the full death benefit less debt, not the net amount at risk.
- The dynamic behavior module is built but switched off (`dyn_behavior_on = False`).
- Not implemented:
  - grace/default cascade (`is_default` is a diagnostic only)
  - new loans and repayments
  - GPT/MEC testing
  - riders and the no-lapse guarantee
  - stochastic scenarios
- The model is not portable without its parent-folder CSVs.
- It is a mechanics demonstration, not a pricing result.
