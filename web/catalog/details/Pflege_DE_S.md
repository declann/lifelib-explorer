---
model: Pflege_DE_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: Pflege_DE_S model docstring; docs page libraries/delib/products/pflegerentenversicherung/Pflege_DE_S/Pflege_DE_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model Pflege_DE_S (with cell docstrings and comments)
sources_sha: 302d579636544645
prompt: prompts/Pflege_DE_S.txt
---

### What it models
Gross best-estimate liability cash flows, undiscounted, for a German private long-term-care annuity (*Pflegerente*). The benefit is graded by the five *Pflegegrade* of §§ 14, 15 SGB XI, with full *Beitragsbefreiung im Leistungsfall*. The state space is {aktiv, PG1 … PG5, storno, tot}. A paying state can be left by death, by deterioration, or by a *Herabstufung*. A downgrade out of the insured grades stops the annuity and revives the premium.

### How it projects
- Monthly steps, terminal age 110. `proj_len() = 12 * (omega_age - age_at_entry)`, which gives 780 months on the anchor point.
- The frame opens at `duration_mth_init()`, so it handles new business and in-force points, including a point already in claim.
- One model point per `Projection[point_id]` ItemSpace.
- Deterministic.
- Transitions use constant forces over the month, allocated proportionally.

### Key inputs and assumptions
- Nine external CSVs, read once in `Data`, for example `mort_table.csv`, `incidence_table.csv` and `care_table.csv`.
- In-care mortality is `mort_mult` (1.5 to 9.0) times the active **force** of mortality.
- Where `premium_mth` is 0.0, the premium is struck by equivalence in the `tar_*` engine. That engine uses first-order margined rates, a 50/50 unisex blend, no lapse, and the 1,00 % *Rechnungszins*.
- Acquisition cost is 25 ‰ of the *Beitragssumme*.
- 14 model points, 17 fields each.

### Outputs
- `result_cf()`: policy counts, premiums, claims split into annuity, lapse and death, expenses, claim expenses, `net_cf` (income positive) and `liability_cf`.
- `result_states()`: the grade ledgers.
- No present values.
- Identity checks such as `check_states()` and `check_prem_equiv()`.

### Worth knowing
- This is a mechanics demonstration. All rates and charges are `[std]` proxies, not DAV 2008 P.
- Not implemented: *Überschussbeteiligung*, *Beitragsdynamik*, *Beitragsfreistellung* and § 163 VVG re-rating.
- The model is not portable without its parent-folder CSVs.
- It shares a multi-state chassis with `BU_DE_S`.
