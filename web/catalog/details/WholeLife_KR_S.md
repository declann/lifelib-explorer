---
model: WholeLife_KR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: WholeLife_KR_S model docstring; docs page libraries/krlib/products/whole_life/WholeLife_KR_S/WholeLife_KR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model WholeLife_KR_S (with cell docstrings and comments)
sources_sha: 868c6e62f7b694fc
prompt: prompts/WholeLife_KR_S.txt
---

### What it models
Gross best-estimate liability cash flows for a single model point of a standardized composite Korean 종신보험: level premium for a stated 납입기간, a level 사망보험금 for life, and no 만기보험금. It is krlib's savings/protection chassis, whose mechanics are inherited by `CI_KR_S` and `Pension_KR_S`:
- 계약자적립액 recursion
- 해약환급금 net of a 해약공제액 capped by the 표준해약공제액 (별표 14)
- 무해지/저해지환급형 suppression factor `k` with a step at 납입완료
- 보험계약대출
- 보험료 납입면제

### How it projects
- Monthly steps on 보험나이, deterministic, in-force from issue.
- One model point at a time via `Projection[point_id]`.
- Runs to the mortality table's terminal age (ω = 115), so the anchor cell has 912 months.
- Annual decrements are converted as `1 - (1 - q)^(1/12)`.
- Values are indexed by month-end `d`.

### Key inputs and assumptions
- External CSVs, read once in `Data`: `model_point_table.csv` (10 points), `mort_table.csv` and `lapse_table.csv`.
- `mort_table.csv` is a [std] construction, not the 제10회 경험생명표.
- Lapse comes on two bases: `loglinear` (the FSS 원칙모형) or `flat`.
- Scalar References set the remaining assumptions, for example `prem_int_rate` 2.50%, `loan_spread` 1.5% and the expense parameters.
- Optional modules, off in the base run: loan, waiver, 유지보너스 with its lapse spike, 금리연동형, 감액 and 부활.

### Outputs
- `result_cf()`: undiscounted, income-positive cash flows by month, from `pols_if` through `net_cf`.
- `result_pols()`: policy counts and decrement rates.
- `result_val()`: account, surrender charge, surrender values, 환급률 and loan balance.
- `check_*` identity cells.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result. No 책임준비금, CSM, K-ICS or 해약환급금준비금 is computed.
- There is no automatic premium loan.
- The inputs live outside the model folder, so the model is not portable on its own.
- The `result_cf` docstring calls `t = 0` the "first policy year", but the code indexes months.
