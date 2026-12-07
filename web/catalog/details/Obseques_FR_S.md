---
model: Obseques_FR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Obseques_FR_S model docstring; docs page libraries/frlib/products/obseques/Obseques_FR_S/Obseques_FR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Obseques_FR_S (with cell docstrings and comments)
sources_sha: 1ab04d94721b47f4
prompt: prompts/Obseques_FR_S.txt
---

### What it models
Gross best-estimate liability cash flows for the French *contrat obsèques* in capital form, a guaranteed-acceptance whole-life funeral contract. Three cells share one engine and differ only in `premium_form`:
- RefOBS-VIA, *primes viagères* (the anchor cell)
- RefOBS-TMP, *primes temporaires*
- RefOBS-UNI, *prime unique*

### How it projects
- Monthly steps, 0-based policy month `t`.
- Horizon `proj_len() = 12 × (omega_age − entry_age + 1)` with `omega_age = 112`. This is 756 months on the anchor cell.
- New business, deterministic, one model point at a time: `Projection[point_id]` is a separate ItemSpace.
- A twelve-month *délai de carence* applies. Inside it, a non-accidental death refunds the premiums collected and an accidental death pays the full capital.

### Key inputs and assumptions
- Six external CSVs, read once by the `Data` space. There are 12 sample model points.
- The capital is uprated annually from the first anniversary (`reval_rate`, 1.00 % on the anchor cell).
- The surrender value comes from published scales (`surr_scale_table.csv`), interpolated linearly.
- A share of premium-stops goes paid-up through *réduction*, set by `reduction_share`.
- Mortality is an INSEE-shaped **[std]** Gompertz proxy with an anti-selection load and select uplifts. It is not TH 00-02 / TF 00-02.
- Lapse, select and expense assumptions are all **[std]**.

### Outputs
- `result_cf()` gives in-force counts, `premiums`, `claims_death`, `claims_death_paid_up`, `claims_lapse`, `expenses`, `liability_cf` and `net_cf`.
- `result_pols()` gives counts, benefits and rates.
- Cash flows only; there are no present values.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- The surrender value is a scale input, not a prospective *provision mathématique*.
- The model folder holds no data, so it is not portable without its parent directory's CSVs.
- It contrasts with `WOL_UK_S`: here lapse pays money, and the capital is a state variable rather than a constant.
- `crossover_mth` reports two premium-overrun months, but the model does not act on them.
