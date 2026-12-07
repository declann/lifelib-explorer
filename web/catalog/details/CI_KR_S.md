---
model: CI_KR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: CI_KR_S model docstring; docs page libraries/krlib/products/ci_insurance/CI_KR_S/CI_KR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model CI_KR_S (with cell docstrings and comments)
sources_sha: 61fb611295e828e9
prompt: prompts/CI_KR_S.txt
---

### What it models
Gross liability cash flows for a standardized composite Korean CI보험 (중대질병보험): a level-premium 종신보험 with an **acceleration clause**. A CI event pays `accel_rate` × 기본보험금 (선지급) at the CI date. The contract continues with no premium and a residual death benefit of `max(r B(s), c V)`, which includes a 105%-of-account floor. The surrender value becomes unsuppressed after a CI event.

### How it projects
- **Monthly** steps on 보험나이, deterministic.
- `Projection[point_id]` projects one model point at a time.
- Horizon runs to the mortality table's terminal age (ω = 110). Model point 1 has 852 months.
- CI cover ends at the 100세 계약해당일.
- Two in-force states, pre-CI and post-CI. Post-CI cohorts are indexed by the month-end of acceleration.

### Key inputs and assumptions
- Four external CSVs in the model folder's parent, read once by the `Data` space: `model_point_table.csv`, `mort_table.csv`, `ci_incidence_table.csv` and `lapse_table.csv`.
- Annual rates are converted to monthly with `1 - (1 - q)^(1/12)`.
- There is a 90-day 중대한 암 보장개시일.
- Lapse uses either a log-linear 원칙모형 or the table.
- 예정이율 is 2.5%.
- There are 9 sample model points.

### Outputs
- `result_cf()`: undiscounted cash flows, with `net_cf` income-positive. There are no present values.
- `result_pols()`: policy counts and decrements.
- `result_val()`: account value, surrender values and benefit levels.
- `check_*` identities.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result. The decrement tables are [std] constructions built on one disclosed 2011 grid.
- The base run is on the valuation basis, not best estimate.
- `product-spec.md` still describes an annual grid. The code is monthly.
- Not modelled: 중도인출 and 추가납입 (held at zero), 부활, multi-pay CI, and reserves or capital.
