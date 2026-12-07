---
model: WP_UK_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: WP_UK_SEC model docstring; docs page libraries/uklib/products/with_profits/WP_UK_SEC/WP_UK_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model WP_UK_SEC (with cell docstrings and comments)
sources_sha: 0f6dc202af5d69a0
prompt: prompts/WP_UK_SEC.txt
---

### What it models
In-force reference liability cash flow model for UK with-profits business: a **unitised with-profits bond** and a **conventional with-profits endowment**. The mechanics are a retrospective asset share, an annually declared bonus that hardens into a guarantee, a smoothed payout inside an 80–120% target corridor, an MVR on non-guaranteed exits, and a 90:10 shareholder transfer. It is `WP_UK_S` projected from a valuation date rather than from issue.

### How it projects
- Monthly steps from the valuation date, `t = 0 … proj_len() - 1`. The frame ends at the endowment's maturity, the bond's limiting age (`omega_age` 120), or the month a withdrawal election exhausts the units.
- Bonus declarations stay annual, in the twelfth month of each policy year on the policy clock (`duration_mth(t)`).
- Points may be in force (any month of the policy year), issued at the valuation date, or issued up to 120 months later.
- One model point per `Projection[idx]` ItemSpace.
- Deterministic, single scenario.

### Key inputs and assumptions
- External CSVs in the parent folder: `model_point_table_sec.csv` (24 sample points), `mort_table.csv` and `lapse_table.csv`, shared with `WP_UK_S`.
- In-force points carry their opening state: asset share, units, unit price, attaching bonus, smoothed payout, bonus rate, cumulative guarantee charges and smoothing account.
- All rates are **[std]** standardizations, such as `mort_be_factor` 0.6, `amc_rate` 1%, `smooth_cap` 10% and `guarantee_exercise_rate` 7.5%.

### Outputs
- `result_cf()`: monthly cash flows, `net_cf`, and `asset_share` shown as a state variable. No present values.
- `result_payout()`: the payout machinery.
- `result_pols()`: policy counts.
- Seven `check_*` cells.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- A deterministic run materially understates the cost of guarantees.
- The model compiles under modelx-cython.
- It is not portable without its parent CSVs.
- The PruFund-style smoothed-fund chassis is out of scope.
