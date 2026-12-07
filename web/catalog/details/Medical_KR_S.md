---
model: Medical_KR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Medical_KR_S model docstring; docs page libraries/krlib/products/indemnity_medical/Medical_KR_S/Medical_KR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Medical_KR_S (with cell docstrings and comments)
sources_sha: f494d5bd1040d88b
prompt: prompts/Medical_KR_S.txt
---

### What it models
- Gross best-estimate liability cash flows for a single policy of 4세대 실손의료보험. The 급여 main contract and the 비급여 rider are two separately re-rated priced units, and the three 3대비급여 classes carry their own sub-limits.
- The benefit reimburses incurred cost (실손해) through co-payments, kinked deductibles, per-visit and per-act caps and annual limits. It is not a sum assured.
- Rider claims feed back into the rider's renewal premium through a five-band 요율 상대도. Its band-1 discount is solved from revenue neutrality and capped at 5%.

### How it projects
- Monthly steps over 120 policy months: two five-year 재가입 cycles, or to `max_cover_age` if earlier.
- Benefits and premiums are computed per policy year and spread evenly over its twelve months.
- Deterministic, with one model point per `Projection[point_id]` ItemSpace.
- Renewal follows `base(y) = base(y-1) × 1.04 × (1 + b(y))`. Each unit's `b(y)` is its own claim trend, clipped to ±25%.

### Key inputs and assumptions
- Seven external CSVs, read once in `Data`, with 10 sample model points of 17 fields.
- Mortality, lapse, utilisation, severity and claim-shape tables are all [std]. `oop_ceiling_table.csv` is a transcription of the 2026 본인부담상한제 scale.
- First-year premium is an input (₩11,982 anchor), with a 60% 비급여 share and expenses of 6% / 7% / 3%.

### Outputs
- `result_cf()`: premiums, five `claims_*` limbs, expenses, claim expenses, commissions and income-positive `net_cf`. Cash flows only, no present values.
- `result
