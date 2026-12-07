---
model: Cancer_KR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Cancer_KR_S model docstring; docs page libraries/krlib/products/cancer/Cancer_KR_S/Cancer_KR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Cancer_KR_S (with cell docstrings and comments)
sources_sha: 3eff1e80a7c5b729
prompt: prompts/Cancer_KR_S.txt
---

### What it models
Gross best-estimate liability cash flows for a Korean 암보험: a 무배당, 정액 제3보험 질병보험 written 비갱신형 to the 100세 계약해당일, 20년납, on the 해약환급금 미지급형 form. It pays a four-tier diagnosis ladder (고액암 top-up / 일반암 / 특정소액암 / 유사암 at 100 / 100 / 60 / 20 per cent), with switchable inpatient, surgery and 항암약물·방사선 modules. The premium is waived on a first 일반암 or 고액암, and the 계약자적립액 is paid on death.

### How it projects
- Monthly steps, deterministic, one model point per `Projection[point_id]` ItemSpace.
- Horizon is `proj_len() = 12 × (100 − issue_age) + 1`, which gives 721 rows on the anchor cell.
- Three in-force states (`pols_healthy`, `pols_minor`, `pols_waived`). Each diagnosed state has six select-duration cohorts.
- Invasive cover starts at `t = 3`. The 유사암 tier starts at `t = 0`.

### Key inputs and assumptions
Eight CSVs are read once by the `Data` space:
- `incidence_table.csv` is the published 보험개발원 rate grid.
- `mort_table.csv` is a Makeham construction, not a published table.
- The [std] files are `tier_share_table.csv`, `survival_table.csv` (excess hazard calibrated to 5년 상대생존율), `care_table.csv` and `lapse_table.csv`.
- `tier_table.csv` holds the benefit ladder.
- `model_point_table.csv` holds 10 model points.

### Outputs
- `result_cf()` gives counts, premiums, ten `claims_*` lines, `expenses`, `claim_expenses`, `commissions` and `net_cf` (income positive).
- `result_pols()` gives decrements, ledgers, `av_pp`, `cv_pp` and `cv_std_pp`.
- Results are undiscounted cash flows only, with ten `check_*` identities.

### Worth knowing
- This is a mechanics demonstration, not a pricing result.
- Ages are on 만나이, not 보험나이.
- The 장해 waiver limb, 재진단암, 부활 and 유사암 care benefits are not modelled.
- The model sits on the chassis inherited by `LTC_KR_S` and `Child_KR_S`.
- Inputs live in the parent folder, so the model is not portable on its own.
