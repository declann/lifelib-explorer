---
model: Immediate_KR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Immediate_KR_S model docstring; docs page libraries/krlib/products/immediate_annuity/Immediate_KR_S/Immediate_KR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Immediate_KR_S (with cell docstrings and comments)
sources_sha: c265e94abb1d1dbd
prompt: prompts/Immediate_KR_S.txt
---

### What it models
A gross best-estimate liability cash flow model for the Korean single-premium immediate annuity, 즉시연금. It is krlib's payout-phase chassis. The single premium is split once at inception into commission, expense, 위험보험료 and the opening 계약자적립액. Three payout shapes are set by the `shape` model point column:
- `life`: 종신연금형 with a 보증지급기간.
- `inheritance`: 상속연금형 만기형, interest less the 만기보험금 지급재원.
- `certain`: 확정기간연금형.

### How it projects
- Monthly steps on a 0-based index; annuity paid in arrears.
- Horizon (`proj_len()`):
  - `life`: runs to the table's limiting age (`omega_age = 110`), 612 months for the anchor.
  - Other shapes: the contractual term.
- All shipped points are new business at inception.
- One model point per `Projection[point_id]` ItemSpace.
- Deterministic.

### Key inputs and assumptions
- External CSVs are read once by `Data`: `model_point_table.csv` (10 points), `mort_table.csv`, `charge_table.csv` and `crediting_table.csv`.
- Credited rate is Max[공시이율, 최저보증이율].
- `lapse_rate` is a per-point **[std]** scalar. It is nil on `life` and nil in the final policy year.
- The `retention_basis` switch takes `as_designed` or `as_ordered`, the 2017-17 dispute ruling.
- Ages are 보험나이.

### Outputs
- `result_cf()`: `pols_if`, premiums, annuity payments, `claims_death`, `claims_lapse`, `claims_maturity`, commissions, expenses, `liability_cf` and `net_cf`.
- `result_pols()`: fund, annuity, retention and decrements.
- `retention_shortfall_pp()`.
- Eleven `check_*()` identities.
- There are no present-value results.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- `mort_table.csv` is a constructed Makeham proxy and must never be presented as the 경험생명표.
- `pols_if` means "payment obligation remains", not survival.
- The model folder is not portable without its parent's CSVs.
- Commutation (선지급) is recorded but not exercised.
- The accumulation phase belongs to `Pension_KR_S`.
