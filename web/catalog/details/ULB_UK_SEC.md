---
model: ULB_UK_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: ULB_UK_SEC model docstring; docs page libraries/uklib/products/unit_linked_bond/ULB_UK_SEC/ULB_UK_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model ULB_UK_SEC (with cell docstrings and comments)
sources_sha: ac379aed3f923bef
prompt: prompts/ULB_UK_SEC.txt
---

### What it models
An in-force version of `ULB_UK_S`: a clean-charge onshore UK unit-linked investment bond, projected from a valuation date. The product has a single premium, a death benefit of 100.1% of the bid value of units, and no surrender penalty. It has a 5% a year tax-deferred withdrawal pattern, an optional ongoing adviser charge and an optional return-of-premium GMDB. Results split into the unit fund and the non-unit cash flow: AMC plus any rider charge, less expenses and death strain.

### How it projects
- Monthly steps on two clocks:
  - `t` counts months from the valuation date.
  - `duration_mth(t)` counts policy months, and drives the contract.
- Points may be:
  - in force (any month of a policy year),
  - issued at the valuation date,
  - or issued up to 120 months later.
- The frame ends at the limiting age (`omega_age` 120) or when the fund falls to `depletion_threshold` (half a pence), whichever comes first. On the default point, `result_cf` has 353 rows.
- One model point per projection: `Projection[idx]`.
- Deterministic. Compiles under modelx-cython.

### Key inputs and assumptions
- External CSVs, read once in `Data`:
  - `model_point_table_sec.csv`: 12 sample points, including in-force ones.
  - `mort_table.csv` and `surr_table.csv`, shared with `ULB_UK_S`.
- In-force state columns: `policy_count`, `duration_mth`, `av_pp_init`, `wd_cum_pp_init` and `allowance_cum_pp_init`.
- References include:
  - `fund_return` 5%, `mort_be_factor` 0.8 and `wd_cap_rate` 7.5%.
  - Acquisition £300 and maintenance £60 inflating at 2.5% from the valuation date.
- Performance and allowance-exhaustion lapse overlays.

### Outputs
- `result_cf()`: monthly cash flows ending in `net_cf`, the non-unit cash flow.
- `result_uf()`: the unit fund recursion, per policy.
- `result_pols()`: policy counts.
- Checks: `check_av_roll_fwd`, `check_pols_roll_fwd` and `check_unit_funding`.
- No present values.

### Worth knowing
- Every rate is a placeholder. The docs describe it as "a mechanics demonstration, not a pricing or reserving result."
- The depletion threshold departs from `ULB_UK_S`'s test against 0. S's point 3 therefore runs 323 months here instead of 324.
- The model folder holds no data, so it is not portable without its parent's CSVs.
