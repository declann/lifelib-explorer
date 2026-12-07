---
model: SPIA_US_SEC
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: SPIA_US_SEC model docstring; docs page libraries/uslib/products/immediate_annuity/SPIA_US_SEC/SPIA_US_SEC.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model-sec.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model SPIA_US_SEC (with cell docstrings and comments)
sources_sha: 97b7f4f748a47fc8
prompt: prompts/SPIA_US_SEC.txt
---

### What it models
- US single premium immediate annuities in payment, projected from a **valuation date** rather than the annuity date.
- Covers five payout forms, single or joint lives, and a survivor percentage under an `either` or `primary` reduction trigger.
- Also models a fixed compound COLA, a cash-refund lump sum, optional commutation of the certain portion with a surrender charge, and maintenance expense.
- A point may be already in payment, commencing at the valuation date, or commencing up to `future_horizon_mth` (120) months later.
- There is no premium income, account value or cash surrender value, and no lapse. Mortality is the only decrement.

### How it projects
- Monthly steps on two clocks:
  - `t` counts months from the valuation date.
  - `duration_mth(t)` counts months from the annuity date and drives the contractual schedule.
- The frame stops at the age stop on the youngest life (`omega_age` 120) or the end of the certain period, whichever is later. That is 696 months for the 65/62 anchor cell.
- Deterministic and undiscounted.
- One model point per `Projection[idx]` ItemSpace.
- Each point uses either a generational `table` m
