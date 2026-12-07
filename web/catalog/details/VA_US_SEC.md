---
model: VA_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: VA_US_SEC model docstring; docs page libraries/uslib/products/variable_annuity/VA_US_SEC/VA_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model VA_US_SEC (with cell docstrings and comments)
sources_sha: 06efa98a2628d0ff
prompt: prompts/VA_US_SEC.txt
---

### What it models
In-force version of `VA_US_S`: an individual deferred U.S. variable annuity with a guaranteed lifetime withdrawal benefit (GLWB) and a guaranteed minimum death benefit (GMDB). The GLWB is tracked on a Guaranteed Withdrawal Balance with a bonus and step-up. The GMDB is tracked on a roll-up Benefit Base. Model-point switches select ratchet or `basic` GMDB, highest-quarterly step-up, a VIX-squared fee reset and a CMT-linked roll-up.

### How it projects
- Monthly steps, `t` counted from the valuation date, to attained age `omega_age` = 120. For example, `proj_len()` is 720 for an age-60 contract issued at `t = 0`.
- A point may be in force at the valuation date, issued at it, or issued up to `future_horizon_mth` (120) months later.
- One model point per `Projection[idx]` ItemSpace.
- Deterministic scenario tables only.

### Key inputs and assumptions
- External CSVs in the model folder's parent directory. The model's own are `model_point_table_sec.csv` (23 points, 44 fields, including a 20-column opening state), `return_scenario_sec.csv` and `rate_scenario_sec.csv`.
- Five tables are shared with `VA_US_S`: `mort_table.csv` (an illustrative annuitant curve), `fund_table.csv`, `gawa_pct_table.csv`, `cdsc_table.csv` and `transaction_table.csv`.
- Contract charges: 1.30% asset charge, GLWB charge 1.25% of GWB, GMDB charge 0.90%.
- Benefit parameters: 6% bonus and 6%/5% roll-up.
- VM-21 d
