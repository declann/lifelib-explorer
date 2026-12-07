---
model: CI_UK_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: CI_UK_SEC model docstring; docs page libraries/uklib/products/critical_illness/CI_UK_SEC/CI_UK_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model CI_UK_SEC (with cell docstrings and comments)
sources_sha: adaf13608c7f229f
prompt: prompts/CI_UK_SEC.txt
---

### What it models
In-force reference liability cash flows for UK critical illness cover, projected from a valuation date rather than from issue. It covers the same product as `CI_UK_S`:
- the **accelerated** contract, paying the sum assured on the first of death, terminal illness or CI diagnosis, and the **standalone** variant, on which death pays nothing;
- non-depleting, non-terminating **additional-payment** and **children's-cover** benefits;
- a 5-yearly **reviewable** premium variant and an optional RPI indexation option.

### How it projects
- Monthly steps. `t = 0` is the valuation month, and the frame runs to the end of cover (`proj_len()`).
- A point may be in force at the valuation date, issued at it, or issued up to 120 months later.
- The contract runs on a policy clock, `duration_mth(t)`. Expense inflation and the morbidity trend run on the valuation clock.
- Deterministic. One model point per projection: `Projection[idx]`, where `idx` is the point's position in the table.

### Key inputs and assumptions
- External CSVs, all read by `Data`:
  - `model_point_table_sec.csv`, the model points, with six opening-state columns (indexation, review and anti-selection history);
  - `ci_rate_table.csv`, pivot rates interpolated log-linearly;
  - `lapse_table.csv`, lapse rates by policy year.
- The combined decrement nets out an overlap factor `overlap_k` (0.10).
- 14 sample model points.

### Outputs
- `result_cf()`: monthly premiums, the four claim kinds, claim expenses, expenses and `net_cf` (income positive). Cash flows only; no present values.
- `result_pols()`: policy counts and decrement rates.
- Checks: `check_pols_roll_fwd`, `check_claim_split`.

### Worth knowing
- **Placeholder basis.** All rates are [std] proxies and the £55 premium is a placeholder. The docs call it a mechanics demonstration, not a pricing or reserving result.
- **Not portable on its own.** The CSVs sit outside the model folder and must travel with it.
- **Compiles under modelx-cython.** It follows the pattern of `basiclife/BasicTerm_SC`.
- **Lineage.** It extends `CI_UK_S` the way `BasicTerm_SE` extends `BasicTerm_S`.
- **Claim-count caps ignored.** The contractual caps on additional-payment and children's claims are not modelled.
