---
model: VA_US_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: VA_US_S model docstring; docs page libraries/uslib/products/variable_annuity/VA_US_S/VA_US_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model VA_US_S (with cell docstrings and comments)
sources_sha: 9ec5bf475d6f7a45
prompt: prompts/VA_US_S.txt
---

### What it models
A single-contract US individual deferred variable annuity with two guarantees:
- a **GLWB**, tracked on a Guaranteed Withdrawal Balance with bonus, step-up and GWB Adjustment;
- a **GMDB**, tracked on a roll-up Benefit Base (`rollup`, `ratchet` and `basic` elections are all implemented).

Contract value follows separate-account fund performance through a unit ledger.

### How it projects
- Monthly steps, 0-based `t`, running to attained age `omega_age` = 120. That is 720 months on the anchor cell.
- Supports at-issue and in-force cells, set by `duration_mth_init`.
- `Projection[point_id]` projects one model point at a time.
- Deterministic: returns come from `return_scenario.csv`.

### Key inputs and assumptions
- Eight external CSVs read by the `Data` space, including `model_point_table.csv` (9 points), `mort_table.csv`, `fund_table.csv`, `gawa_pct_table.csv` and `cdsc_table.csv`.
- Charges: 1.30% asset charge, $35 contract fee, GLWB charge 1.25% on the GWB and GMDB charge 0.90% on the Benefit Base, both quarterly.
- 8.5%→0% CDSC scale.
- VM-21 dynamic lapses and maintenance expense.
- The mortality table is illustrative and is not a published basis.

### Outputs
- `result_cf()`: undiscounted gross liability cash flows, including premiums, charges, withdrawals, post-depletion `glwb_payments`, claims, expenses and `net_cf`.
- `result_av()`, `result_bases()` and `result_pols()`.
- Roll-forward checks: `check_av_roll_fwd()`, `check_pols_roll_fwd()` and `check_charge_split()`.

### Worth knowing
- It is a mechanics demonstration, not a pricing or reserving result. A deterministic run cannot value the guarantees.
- It produces no present values, reserves or stochastic CTE layers.
- It follows `MYGA_US_S` for structure, but has no MGSV, MVA or credited rate.
- `wd_excess_pp` means the guarantee excess here, not the charge base it denotes in `MYGA_US_S`.
- Not implemented: RMD, the combination GMDB, premium-tranche CDSC aging, Withdrawal Delay Cohorts, and the highest-quarterly step-up adjustment.
- The model is not portable without its parent-folder CSVs.
