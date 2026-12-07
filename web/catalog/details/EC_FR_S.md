---
model: EC_FR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: EC_FR_S model docstring; docs page libraries/frlib/products/eurocroissance/EC_FR_S/EC_FR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model EC_FR_S (with cell docstrings and comments)
sources_sha: d9ce7ef1d8620c3b
prompt: prompts/EC_FR_S.txt
---

### What it models
Gross best-estimate liability cash flows for French eurocroissance single-policy model points on two chassis. **Chassis A** is the 1° engagement, with a *provision mathématique* plus *parts de provision de diversification*. **Chassis B** is the 2° engagement: parts only, with a capital guarantee that applies only at the *échéance*. The PM is re-struck every month at 90% of the TEC (floored at zero), never accumulated. Chassis B surrender value is `parts × part value`, with no guarantee.

### How it projects
- Monthly steps, `t` 0-based in policy months, over `range(proj_start(), proj_len())` with `proj_len() = 12 × policy_term()`. This gives 120 months on the 10-year worked example.
- Handles new business and in-force; in-force starts at `proj_start() = 12 × duration_ifo`.
- One model point per `Projection[point_id]` ItemSpace.
- Deterministic, single scenario.
- Assumptions are annual and converted to monthly rates geometrically. Contractual events (levies, *versements*, participation-account striking) stay on policy-year boundaries.

### Key inputs and assumptions
- Five external CSVs read once by `Data`: `model_point_table.csv`, `mort_table.csv`, `lapse_table.csv`, `scenario_table.csv` and `tec_curve.csv`.
- 11 sample model points with 33 fields each.
- Every rate is a [std] standardization, including the mortality proxy, the lapse levels and the three lapse overlays.

### Outputs
- `result_cf()`: monthly cash flows, including `liability_cf` (outgo positive) and `net_cf`. Cash flows only, with no present values.
- `result_cf_annual()`: the same cash flows summed into policy years.
- `result_provisions()`: assets, both provisions, parts, part value, `insurer_contribution`, `pgt` and `pcdd`.

### Worth knowing
- Described as a mechanics demonstration, not a pricing or reserving result.
- The deterministic single scenario understates the cost of the guarantee.
- `pgt` applies no survival factor.
- Out of scope: the PCDD piloting rule, parts-to-PM conversion, guarantee revaluation and the *rente viagère* option.
- Account-level quantities are only approximated in this single-policy model.
- The model folder is not portable without its parent directory's CSVs.
