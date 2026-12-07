---
model: VUL_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: VUL_US_SEC model docstring; docs page libraries/uslib/products/variable_ul/VUL_US_SEC/VUL_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model VUL_US_SEC (with cell docstrings and comments)
sources_sha: 3f1187cb0e165e37
prompt: prompts/VUL_US_SEC.txt
---

### What it models
An in-force reference liability cash flow model for a US single-life, flexible-premium variable universal life policy. It projects the same policy as `VUL_US_S`, but from a valuation date. The policy has:
- two separate-account subaccounts plus a general-account fixed option
- a front-end premium load, and monthly COI, per-policy and per-$1,000 charges
- an M&E charge taken inside unit values
- GPT death benefit options A and B
- a fourteen-year surrender charge and spread loans
- no maturity date

### How it projects
- Monthly steps on policy monthiversaries. `t` counts months from the valuation date, and `duration_mth(t)` is the policy clock.
- Each frame runs to the last month at attained age 121, so `proj_len()` is 900 for point 1.
- Model points may be in force (duration > 0), issued at the valuation date, or issued up to 120 months later.
- One model point per projection, through the parameterized `Projection[idx]`.
- Deterministic. The shipped return scenarios are `WE` and `LEVEL6`, and a stochastic set would be extra scenario rows.

### Key inputs and assumptions
- `model_point_table_sec.csv`: 9 points, all M45 / StdNT / $500,000, carrying opening subaccount, fixed, loan-account, debt and face values.
- Nine assumption CSVs shared with `VUL_US_S`, read once in `Data`: scenarios, COI scale, corridor factors, mortality, lapse, surrender charges and others.
- Sourced contract values include the 6% load ceiling, $10.00 and $0.20 charges, 0.45% M&E, and the $83.34 COI cap.
- Many values are **[std]**, including the 4% load, the 6% gross return, and the illustrative COI and mortality tables.

### Outputs
- `result_cf()`: undiscounted gross-view cash flows. Claims are the full death benefit less debt.
- `result_av()`: the account value roll-forward.
- `result_net()`: the general-account strain view.
- `result_pols()`: policy counts and decrement rates.
- Self-checks: `check_av_roll_fwd()`, `check_margin()`, `check_net_view()`.
- No present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- Not implemented: the grace/default cascade (`is_default` is a diagnostic only), new loans, NLG riders, and GPT/7-pay testing.
- Dynamic behavior is implemented but switched off (`dyn_behavior_on = False`).
- The model compiles under modelx-cython, like `BasicTerm_SC`.
- Input CSVs sit outside the model folder, so the folder is not portable on its own.
