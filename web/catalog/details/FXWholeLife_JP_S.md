---
model: FXWholeLife_JP_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: FXWholeLife_JP_S model docstring; docs page libraries/jplib/products/fx_whole_life/FXWholeLife_JP_S/FXWholeLife_JP_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model FXWholeLife_JP_S (with cell docstrings and comments)
sources_sha: c679ef4985b5b9a2
prompt: prompts/FXWholeLife_JP_S.txt
---

### What it models
Gross best-estimate liability cash flows for a single policy of 外貨建終身保険 in its 積立利率変動型 form, in two shapes:
- `LEVEL`: level USD premium, monthly-redeclared 積立利率 floored at the 予定利率, 増加死亡保険金額 uplift, no 市場価格調整.
- `SINGLE`: single premium, rate fixed for a 15-year 積立利率適用期間, death benefit `max(積立金, 解約返戻金)`, 市場価格調整 on surrender, optional target-value rider.

Everything is computed in US dollars. Yen columns translate the dollar figures at three rates (`e + s`, `e - s`, `e`).

### How it projects
- Monthly steps on the 月単位の契約応当日, with 0-based `t`.
- New business at `t = 0`.
- The horizon runs to the mortality table's terminal age, `12 (omega - x + 1)` months. That is 840 steps on the anchor cell.
- One model point per projection: `Projection[point_id]`.
- Deterministic.

### Key inputs and assumptions
- Five external CSVs in the parent folder, read once by `Data`:
  - `model_point_table.csv` (8 points, 27 fields)
  - `mort_table.csv`
  - `lapse_table.csv`
  - `charge_table.csv`
  - `fx_path_table.csv`
- Charge stack (`prem_charge_early`, `prem_charge_late`, `maint_rate`) is back-solved from one carrier's published guaranteed surrender-value run.
- Mortality is a **[std]** proxy for 生保標準生命表2018. `mort_be_factor` moves the decrement but not `coi_rate`.
- FX is held flat at `fx_ttm` unless `fx_path` is set.

### Outputs
- `result_cf()`: premiums, death and lapse claims, `conversions`, expenses, commissions, `net_cf`, `net_cf_jpy`, `fx_spread_jpy`, and end-of-month `av_pp`/`cv_pp`.
- `result_pols()` and `result_av()`.
- Cash flows only; no present values.

### Worth knowing
- A mechanics demonstration, not a pricing or reserving result.
- The model folder is not portable without its parent's CSVs.
- Account-value charges are internal transfers and are excluded from `net_cf`.
- Optional modules are off in the base run (APL, 低解約返戻金特則, dynamic lapse, FX path, prospective uplift basis, target rider).
- The target rider is valued at intrinsic only.
