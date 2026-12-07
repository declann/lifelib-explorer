---
model: MYGA_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: MYGA_US_SEC model docstring; docs page libraries/uslib/products/fixed_deferred_annuity/MYGA_US_SEC/MYGA_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model MYGA_US_SEC (with cell docstrings and comments)
sources_sha: 5548cd13b1e9a9e2
prompt: prompts/MYGA_US_SEC.txt
---

### What it models
An in-force version of `MYGA_US_S`: a U.S. single-premium, book-value multi-year guaranteed annuity projected from a **valuation date** rather than from issue. The contract has:
- a declared rate guaranteed for a five-year period
- a declining surrender charge
- a 10% free-withdrawal allowance
- a two-sided MVA
- the NAIC Model #805 minimum guaranteed surrender value floor

The documentation calls it the library's deferred annuity base chassis.

### How it projects
- Monthly steps from the valuation date, to the contract anniversary at attained age 100. `result_cf` has 480 rows for a contract issued at age 60.
- Two clocks: `t` counts months from the valuation date, and `duration_mth(t)` drives every contractual feature.
- Model points may be in force at the valuation date, issued at it, or issued up to `future_horizon_mth` (120) months later.
- One model point per projection, through `Projection[idx]`.
- Deterministic: rates come from a scenario table.

### Key inputs and assumptions
- `model_point_table_sec.csv` carries ten opening-state columns for in-force contracts, such as `av_pp_init`, `mgsv_pp_init` and `credit_rate_init`. It is checked as it is read.
- Six assumption CSVs are shared with `MYGA_US_S`: mortality, surrender charges, age cap, rate scenarios, withdrawals and MVA factors.
- Behavioural and expense assumptions are [std] standardizations. These include the VM-22-based lapse rates, 1.0% annuitization take-up, 2% commission and $50 maintenance expense. The mortality table is illustrative.

### Outputs
- `result_cf()`: undiscounted gross cash flows, with no present values.
- `result_pols()`: policy counts.
- `result_av()`: account value, MGSV and the surrender trace.
- `check_av_roll_fwd()` and `check_pols_roll_fwd()`: roll-forward checks.

### Worth knowing
- It is a mechanics demonstration, not a pricing or reserving result.
- Not implemented:
  - RMDs
  - waiver withdrawals
  - the `greatest_of` free-withdrawal rule
  - the net-check gross-up
  - the Model #805 §6 paid-up annuity leg
  - stochastic scenarios
- The input CSVs live in the model folder's parent directory, so the model is not portable on its own.
- It compiles under modelx-cython.
