---
model: WP_UK_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: WP_UK_S model docstring; docs page libraries/uklib/products/with_profits/WP_UK_S/WP_UK_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model WP_UK_S (with cell docstrings and comments)
sources_sha: 1537ef055f5091be
prompt: prompts/WP_UK_S.txt
---

### What it models
Gross best-estimate liability cash flows for UK with-profits business on two chassis: a **unitised with-profits bond** (`UWP_bond`) and a **conventional with-profits endowment** (`CWP_endowment`). The asset share is a shadow state variable, not a cash flow. It drives payouts through annual bonus declarations that harden the guarantee, smoothing (a ±10% year-on-year cap, then an 80–120% corridor), MVR on non-guaranteed exits, and a 90:10 shareholder transfer. The estate absorbs the difference between what is paid and the asset share.

### How it projects
- Monthly steps, with the bonus declaration firing only in the twelfth month of each policy year.
- Covers in-force and new business. An in-force cell starts at `proj_start() = 12 × duration_inforce()`.
- Runs one model point at a time: `Projection[point_id]`.
- Deterministic and single-scenario.

### Key inputs and assumptions
- External CSVs are read once by `Data`: `model_point_table.csv` (7 points), `mort_table.csv` and `lapse_table.csv`.
- Discretionary parameters sit in model-point columns and `Projection` References. These include bonus rates, AMC, guarantee charge and cap, smoothing cap, corridor, and the behavioural overlays (MVR deterrent, guarantee-imminent suppression, guarantee-date encashment).
- All rates are **[std]** standardizations.

### Outputs
- `result_cf()`: per-month premiums, claims by kind, withdrawals, expenses, shareholder transfers, smoothing cost and `net_cf`. `asset_share` is shown alongside but is excluded from `net_cf`.
- `result_payout()`: the payout machinery (asset share, guarantee, smoothed payout, final bonus, MVR).
- No present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The deterministic run understates the cost of guarantees. The stochastic layer is out of scope.
- The smoothed-fund (PruFund-style) chassis is rejected. Paid-up conversion and GAO are also out of scope.
- There is no `av_pp_at`.
- The model is not portable without its parent folder's CSVs.
