---
model: Rente_FR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Rente_FR_S model docstring; docs page libraries/frlib/products/rente_viagere/Rente_FR_S/Rente_FR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Rente_FR_S (with cell docstrings and comments)
sources_sha: 5d7ad1bb13acc090
prompt: prompts/Rente_FR_S.txt
---

### What it models
Gross best-estimate liability cash flows for a single French *rente viagère immédiate* in payment: *arrérages*, the *prorata d'arrérages* on death, the *réversion* stream, retained *frais d'arrérages* and maintenance expense. The only decrement is death. There are no premiums, no surrender value and no lapse machinery.

### How it projects
- Monthly steps, 0-based `t`, from an effective date on the 1st of a civil month.
- Runs to the last month of age 119 of the youngest covered life, or to the end of the guarantee if that is longer. That gives 708 steps on the worked anchor.
- `Projection[point_id]` projects one model point at a time.
- Deterministic. `mort_basis` selects `table` (expected) or `scenario` (a fixed `death_mth`).

### Key inputs and assumptions
- Three external CSVs, read once by `Data`: `model_point_table.csv` (11 points), `mort_table.csv` and `reversion_coeff_table.csv`.
- Generational mortality keyed on `(sex, birth_year, age)`, with no improvement scale.
- The unisex tariff is struck on `tariff_table_sex = "F"`. The best estimate uses each life's own table, or a `mix` blend at `portfolio_male_share` 0.45.
- Revalorisation `revalo_rate` 1.5% is applied at 31 December, pro-rated in the first year and floored at zero.
- Options:
  - *paliers*;
  - *annuités garanties* as a certain floor;
  - *réversion*, which is exclusive with the guarantee.
- Maintenance expense is €30 a year with 1.5% inflation.

### Outputs
- `result_cf()` gives `pols_if`, `annuity_payments`, `claims_prorata`, `arrerage_charges`, `expenses`, `liability_cf` (outgo-positive) and `net_cf`.
- `result_pols()` gives survival and payment factors.
- Cash flows only: no discounting or reserves.

### Worth knowing
- The mortality table is a [std] proxy, not TGH05/TGF05. The model is a mechanics demonstration, not a pricing or reserving result.
- *Frais sur encours de rentes* are deliberately excluded from all cash flows.
- `pols_if` has an intended one-month expense gap in the month of the annuitant's death.
- The model shares its payout chassis with `PA_UK_S` and `SPIA_US_S`.
