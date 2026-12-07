---
model: Term_KR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Term_KR_S model docstring; docs page libraries/krlib/products/term_life/Term_KR_S/Term_KR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Term_KR_S (with cell docstrings and comments)
sources_sha: 442f3b579e5e4097
prompt: prompts/Term_KR_S.txt
---

### What it models
- Gross best-estimate liability cash flows for a single-policy model point of Korean level term life (정기보험). The base form is 개인, 무배당, 순수보장형, 해약환급금 미지급형, written 비갱신형 on a 전기납 basis. 갱신형 (renewable) is a first-class variant.
- It is krlib's **protection chassis**. `CI_KR_S` and `Cancer_KR_S` inherit its decrement recursion, premium recursion and 갱신형 / 비갱신형 split.

### How it projects
- Monthly steps with a 0-based `t`. `proj_len()` is `12 × proj_years()`, so a 20년만기 point gives 240 rows.
- On 갱신형 points the horizon runs to the renewal ceiling (보험나이 80) with `contract_boundary = ceiling`. The alternative `current_term` stops at the end of the cycle in force.
- Shipped points are new business projected from issue. Each `Projection[point_id]` projects one model point, and the projection is deterministic.
- Decrements are applied in this order: death, then ordinary lapse, then renewal decline.

### Key inputs and assumptions
- Five external CSVs, read once in `Data`, cover model points, mortality, rate classes, premium rates and lapse.
- `mort_table.csv` is a [std] Makeham construction, not the unpublished 경험생명표. `mort_be_factor` is 0.85.
- Premiums are published cells (anchor ₩15,080/month). Other cells are a [std] extension off the `is_anchor` row.
- Lapse follows a log-linear curve from 4.6% to 0.1%, then 0.8% after 납입완료.
- `renewal_decline_base` is 20%.

### Outputs
- `result_cf()` gives `pols_if`, `premiums`, five `claims_*` columns, `claim_expenses`, `expenses`,
