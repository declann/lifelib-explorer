---
model: VA_KR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: VA_KR_S model docstring; docs page libraries/krlib/products/variable_annuity/VA_KR_S/VA_KR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model VA_KR_S (with cell docstrings and comments)
sources_sha: 33bcdd32e005559c
prompt: prompts/VA_KR_S.txt
---

### What it models
A gross liability cash flow model for a single contract of a Korean individual deferred 변액연금보험 written on a 특별계정. It has two periods. Before annuitisation the premium, net of front-end charges, buys units. At the 연금개시나이 계약해당일 the 계약자적립액 moves to the 일반계정 and pays a 종신연금형 10년 보증기간부 annuity. The model carries a compulsory GMDB and an elective GMAB (`gmab_flag()`), both struck on 이미 납입한 보험료. The 해약환급금 has no guarantee.

### How it projects
- Monthly steps on 보험나이, from `t = 0` to `proj_len() - 1`. The horizon is attained age `omega_age` = 120, giving 960 months on the anchor point.
- Projects one model point at a time through `Projection[point_id]`.
- Deterministic: one constant return path per fund.

### Key inputs and assumptions
- Eight external CSVs are read once by `Data` from the model folder's parent directory, including `model_point_table.csv`, `charge_table.csv` and `return_scenario.csv`.
- The fee stack is sourced: 계약체결비용 5.17%, GMAB 0.25% of the account plus 0.30% of 보험료총액 for at most seven years, and others.
- Several assumptions are [std]:
  - returns
  - Makeham mortality
  - static lapse
  - unit expenses
- There are 10 sample model points. Points 4 and 5 run returns of −1.00% and 3.75%.

### Outputs
- `result_cf()`: income-positive `net_cf` with its components.
- `result_pols()`, `result_av()` and `result_charges()`.
- `net_cf_gen` and `net_cf_sep`, the two account ledgers, reconciled by `check_net_cf()`.
- Cash flows only, with no present values.

### Worth knowing
- Guarantee costs are single-path intrinsic values. The model produces no reserve.
- The following are not modelled:
  - dynamic lapse
  - 고도재해장해급여금 payments (charged for but never paid)
  - roll-up, step-up and ratchet GMAB bases
  - GLWB
  - daily unit ledger
- The model is not portable without its parent folder's CSVs. It follows the `annuallife.TradLife_A` layout.
