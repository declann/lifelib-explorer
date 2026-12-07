---
model: LTC_KR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: LTC_KR_S model docstring; docs page libraries/krlib/products/long_term_care/LTC_KR_S/LTC_KR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model LTC_KR_S (with cell docstrings and comments)
sources_sha: b9fe4a0dd979fa4d
prompt: prompts/LTC_KR_S.txt
---

### What it models
Gross best-estimate liability cash flows for Korean 간병보험 (long-term-care insurance) on the 공적기준 design, triggered by the public 장기요양등급. Benefits covered:
- a 최초 1회한 장기요양진단급여금 (lump sum) on first award at or above the contractual threshold;
- a 간병연금 (care annuity) with a 12-month guarantee and a 120-month cap;
- 납입면제 (premium waiver) on the same award;
- the 계약자적립액 on non-covered death and the 해약환급금;
- an optional 치매진단급여금 rider, plus expenses and commission.

It is a three-state model (healthy, in care, dead), with an extra light-grade compartment below the threshold.

### How it projects
- Monthly steps on 만나이, from new business (`pols_if_init() = 1`).
- Runs to the 만기: `proj_len() = 12 × (term_age − issue_age) + 1`, which is 601 rows on model point 1.
- Deterministic, expected-value basis.
- One model point per `Projection[point_id]` ItemSpace.

### Key inputs and assumptions
- Eight external CSVs read once in `Data`, including `mort_table.csv`, `prevalence_table.csv`, `grade_share_table.csv`, `incidence_table.csv` and `av_table.csv`.
- Mortality is a [std] Makeham-Gompertz construction.
- Incidence is converted from 인정률 prevalence by a compartment identity, using `direct_entry_share = 0.20` and `care_mort_mult = 3.0`.
- 예정이율 is 2.0%.
- Nine model points, with the premium as an input.

### Outputs
- `result_cf()`: 17 columns of undiscounted cash flows, with income-positive `net_cf`.
- `result_pols()`: policy counts, decrement rates, `av_pp` and `cv_pp`.
- Six `check_*()` identities.
- No present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The model's incidence is about 0.24 of the one disclosed 예정위험률.
- The annuity is truncated at maturity.
- The model is not portable without its parent folder's CSVs.
- Its relationship to `Cancer_KR_S` is documentary only: `_bases` is empty.
