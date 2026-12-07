---
model: Child_KR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Child_KR_S model docstring; docs page libraries/krlib/products/child/Child_KR_S/Child_KR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Child_KR_S (with cell docstrings and comments)
sources_sha: ed28aea819eaf1d9
prompt: prompts/Child_KR_S.txt
---

### What it models
Gross best-estimate liability cash flows for a single 어린이보험 policy: a fixed-benefit (정액) 제3보험 contract, often written before birth (태아가입), running to a 100세 만기. Cash flows cover a 상해후유장해 기본계약 paying 보험가입금액 × 장해지급률, a rider stack (diagnosis, surgery, hospital cash, fracture, burn, 가족일상생활배상책임), a 태아 module, two premium waivers, the 계약자적립액 paid on death, 해약환급금, expenses and commission.

### How it projects
- Monthly steps, 0-based `t`. The anchor cell has `proj_len()` = 1,201 rows, ending on the terminal 100세 계약해당일. Premium is paid over the first 240 months.
- Deterministic and expected-value. `Projection[point_id]` projects one model point at a time.
- Before `birth_month()` there is only premium, a void decrement (premium refund) and 태아 module limbs. `born(t)` gates every cover on the child.
- Decrements are applied in the order void, waiver, mortality, lapse. A second decrement life, the 계약자, drives the waiver.

### Key inputs and assumptions
- Seven external CSVs read once in `Data`: `model_point_table.csv`, `mort_table.csv`, `incidence_table.csv`, `basis_table.csv`, `neonatal_table.csv`, `lapse_table.csv` and `av_table.csv`.
- Ten model points, 34 fields each.
- Three lapse bases: `loglinear`, `disclosed` and `flat`.
- The model carries 보험나이 (`age`) and 만나이 (`age_man`) side by side.

### Outputs
- `result_cf()`: premiums, eleven `claims_*` columns, expenses and `net_cf` (income positive), undiscounted.
- `result_pols()` and `result_val()`.
- Pricing diagnostics discounted at 2.75%: `epv_outgo_pp()` and `equiv_premium_mth_pp()`.
- Thirteen `check_*` identities.

### Worth knowing
- This is a mechanics demonstration. The mortality table and all incidence rates are [std] constructions, except one published 상해 후유장해 rate.
- It is built as a set of deltas against `Cancer_KR_S`.
- Not modelled: the full 갱신형 chassis, the parent and mother rider stacks, 부활 and the 공시이율 reset.
- The model folder is not portable without its parent directory's CSVs.
