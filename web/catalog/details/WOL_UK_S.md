---
model: WOL_UK_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: WOL_UK_S model docstring; docs page libraries/uklib/products/whole_of_life/WOL_UK_S/WOL_UK_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model WOL_UK_S (with cell docstrings and comments)
sources_sha: b0a52765c29fa18b
prompt: prompts/WOL_UK_S.txt
---

### What it models
Gross best-estimate liability cash flows for UK whole of life assurance, with two cells sharing one engine:
- **RefWOL-UW**: underwritten guaranteed whole of life with level premiums for life and a suicide refund inside 12 months.
- **RefWOL-O50**: over-50s guaranteed acceptance with a 12-month moratorium (non-accidental death returns premiums paid), premiums ceasing at the anniversary on or after age 90, and a reported premium/cash-sum crossover.

Variants cover the accidental 2x benefit, the pro-rata paid-up value, RPI increasing cover and 5% increasing cover.

### How it projects
- Monthly steps from issue (`t = 0`), so every point is new business.
- Horizon is `proj_len() = 12 x (omega_age - entry_age)` with `omega_age` 120. That gives 600 steps on the anchor cell.
- Deterministic, one model point per `Projection[point_id]` ItemSpace.

### Key inputs and assumptions
- Three external CSVs read once by `Data`: `model_point_table.csv` (7 points), `mort_table.csv` and `lapse_table.csv`.
- Mortality is a **[std]** proxy: a population shape ×120% for O50 and an assured shape ×100% for UW. The basis is derived from `cell()`.
- Lapse tables are **[std]** and set to zero after premium cessation.
- The premium is a model point input.
- Other parameters: 3% accidental share, 25% initial commission, and acquisition and maintenance expenses inflating at 3%.

### Outputs
- `result_cf()`: in-force counts, `premiums`, death claims, a zero `claims_lapse` column, `expenses`, `commissions` and `net_cf` (income positive).
- `result_pols()`, `crossover_mth()` and roll-forward/truncation checks.
- No present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- There is no surrender value, so a lapse pays nothing. This contrasts with `WholeLife_US_S`.
- Age is age last birthday.
- Terminal illness acceleration and claims interest are excluded.
- The crossover is reported but not acted on.
- The model folder is not portable without its parent's CSVs.
