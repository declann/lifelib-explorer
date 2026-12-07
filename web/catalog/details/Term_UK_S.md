---
model: Term_UK_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Term_UK_S model docstring; docs page libraries/uklib/products/term_assurance/Term_UK_S/Term_UK_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Term_UK_S (with cell docstrings and comments)
sources_sha: 0f5955930362be8c
prompt: prompts/Term_UK_S.txt
---

### What it models
Gross best-estimate liability cash flows for a single-policy model point of UK guaranteed-premium term assurance. It covers three benefit shapes (**level**, **decreasing** at a schedule rate, and **family income benefit**), with terminal illness inside the death decrement and an optional RPI indexation option. Cover simply ceases at the end of the term, with no maturity value, renewal or conversion.

### How it projects
- Monthly steps, `t = 0 … proj_len() - 1`, where `proj_len() = term_mths() = 12 x policy_term()`.
- Covers new business and in-force points. An in-force point opens at `t = 12 x duration_inforce()`.
- Projects one model point at a time via `Projection[point_id]`, deterministically.

### Key inputs and assumptions
- Four external CSVs are read once by `Data`: `model_point_table.csv` (8 points), `mort_table.csv`, `select_factor_table.csv` and `lapse_table.csv`.
- Annual table rates are converted with `1 - (1 - r)^(1/12)`.
- Two mortality bases are available: `applied` and `select`. The `select` basis applies select factors and a 75% `mort_scale`.
- Optional modules are off by default except where noted:
  - selective lapsation
  - rebroking
  - commission clawback
  - waiver of premium (on for point 7)
  - FIB commutation (exercised by point 4)

### Outputs
- `result_cf()` gives monthly `pols_if`, `premiums`, `claims_death`, `claims_fib`, `claims_lapse` (always zero), `claim_expenses`, `expenses`, `commissions` and `net_cf` (income positive). There are no present values.
- `result_pols()` gives policy counts and monthly decrement rates.
- Checks: `check_pols_roll_fwd()` and `check_fib_ledger()`.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result. The premium, mortality and other quantitative bases are constructed standardizations.
- The model is not portable without its parent-folder CSVs.
- Unlike `Term_US_S`, it has no post-level-term tail.
- Indexation always accepts, so the three-declines removal rule is not implemented.
