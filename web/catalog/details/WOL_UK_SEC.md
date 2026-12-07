---
model: WOL_UK_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: WOL_UK_SEC model docstring; docs page libraries/uklib/products/whole_of_life/WOL_UK_SEC/WOL_UK_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model WOL_UK_SEC (with cell docstrings and comments)
sources_sha: 57354f148d4bbaca
prompt: prompts/WOL_UK_SEC.txt
---

### What it models
In-force reference liability cash flow model for UK guaranteed whole of life assurance. It covers the same policies as `WOL_UK_S`, in two cells sharing one engine:
- **RefWOL-UW**: underwritten, level premiums for life, with a suicide refund inside twelve months.
- **RefWOL-O50**: over-50s guaranteed acceptance, with a twelve-month moratorium, premiums ceasing at 90 and a crossover.

Neither cell has a surrender value, so a lapse pays nothing. A pro-rata paid-up variant converts late lapses into a second, paid-up strand.

### How it projects
- Monthly steps from a valuation date, `t = 0 .. proj_len() - 1`, truncated at `omega_age` (120).
- A policy clock, `duration_mth(t)`, drives the contractual events.
- Model points may be in force, issued at `t = 0`, or issued up to 120 months later.
- `Projection[idx]` projects one model point at a time.
- Deterministic. It also compiles under modelx-cython.

### Key inputs and assumptions
- External CSVs in the parent folder: `model_point_table_sec.csv` (17 points), `mort_table.csv` and `lapse_table.csv` (both shared with `WOL_UK_S`).
- In-force opening state is read as history. Examples are `pols_pu_init`, `prem_cum_pp_init`, `cover_pp_init` and `crossover_mth_init`.
- Mortality bases are **[std]** proxies, with a 120% anti-selection loading on O50.
- The premium is a model point input.
- Expense inflation and mortality improvement run on the valuation clock.

### Outputs
- `result_cf()`: monthly `pols_if`, `pols_pu`, `premiums`, claims, `expenses`, `commissions` and `net_cf` (income positive). These are cash flows only, with no present values.
- `result_pols()`: counts and decrements on both strands.
- Checks: `check_pols_roll_fwd()` and `check_truncation()`.

### Worth knowing
- It is a mechanics demonstration, not a pricing or reserving result.
- On points issued at `t = 0` it reproduces `WOL_UK_S`.
- It is not portable without the parent folder's CSVs.
