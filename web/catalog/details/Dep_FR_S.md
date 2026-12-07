---
model: Dep_FR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Dep_FR_S model docstring; docs page libraries/frlib/products/dependance/Dep_FR_S/Dep_FR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Dep_FR_S (with cell docstrings and comments)
sources_sha: e23ae9aefe1978cd
prompt: prompts/Dep_FR_S.txt
---

### What it models
- Gross best-estimate liability cash flows for a single-policy model point of French individual *assurance dépendance*.
- Benefits and outgo:
  - a lifetime monthly *rente* paid in arrears; the *partielle* rate is half the *totale* rate;
  - a one-off *capital d'équipement*;
  - premium refunds when dependence arises inside the *carence*;
  - expenses.
- Five ledgers: *autonome*, *partielle*, *totale*, *totale* on a reduced *rente*, and *réduite*. The *réduite* ledger is paid-up and reached by lapse after eight years.
- There is no surrender value, no death benefit and no maturity.

### How it projects
- Monthly steps. `t` is 0-based, and `proj_len() = 12 (terminal_age - age_at_entry())` with `terminal_age` 110. That gives 480 months on the base cell.
- Covers new business (`status = autonomous`) or in-force cells (`partial`, `total`, `reduced`).
- Projects one model point at a time via `Projection[point_id]`, deterministically.
- Dependent cohorts are indexed by months since first recognition and held in `dep_cohorts(t)`.

### Key inputs and assumptions
- Eight external CSVs, read once by the `Data` space. These include `model_point_table.csv` with 11 sample points.
- **[std]** Gompertz healthy mortality. State mortality uses proportional hazards: `mort_partial_mult` 1.75, and `mort_total_mult` 4.27, calibrated with `sojourn_total`.
- Incidence comes from an identity (`inc_rate_partial`, `inc_rate_total`). Its inputs are:
  - a logistic APA prevalence;
  - severity shares;
  - `a
