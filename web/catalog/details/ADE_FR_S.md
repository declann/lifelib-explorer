---
model: ADE_FR_S
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: ADE_FR_S model docstring; docs page libraries/frlib/products/assurance_emprunteur/ADE_FR_S/ADE_FR_S.rst; space Data docstring; space Projection docstring; product docs product-spec.md; product docs model.md; product docs technical-notes.md; code: space Data (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model ADE_FR_S (with cell docstrings and comments)
sources_sha: 4385561d68886f3c
prompt: prompts/ADE_FR_S.txt
---

### What it models
Gross best-estimate liability cash flows for French *assurance emprunteur*: Décès, PTIA, ITT and IPT cover for one insured head on one fixed-rate amortising loan. The loan is computed, not read. `echeance()` gives the level instalment and `crd(k)` the *capital restant dû*. Décès/PTIA pay `crd(t + 1) x quotite`, and ITT/IPT pay `echeance x quotite x IR`.

### How it projects
- Monthly steps, 0-based `t`, over `proj_len() = loan_term_months` (240 on the anchor cell).
- One model point per `Projection[point_id]` ItemSpace. Deterministic.
- Four states: healthy, ITT, IPT and dead. ITT is tracked by claim-duration cohort (`itt_cohorts(t)`).
- At the 1 095-day cap (36 months), the surviving cohort is assessed rather than advanced: `ipt_share_at_cap` (0.35) goes to IPT and the rest returns to healthy.
- Starting `status` can be healthy, itt or ipt.

### Key inputs and assumptions
- Seven external CSVs, read once by `Data`:
  - mortality
  - ITT inception
  - ITT termination
  - *franchise* factors
  - lapse (*résiliation*)
  - CRD premium scale
  - model points (12 points)
- Model-point switches: `premium_basis`, `indemnity_basis` and `ipt_benefit_basis`.
- Cover ends at separate ages: Décès, PTIA and ITT/IPT.
- The premium is *nivelé*, paid by healthy lives only, and lapse applies to healthy only.
- Every rate is a **[std]** proxy.

### Outputs
- `result_cf()`: in-force by state, `crd`, premiums, claims by kind, expenses, `liability_cf` and `net_cf`. It is undiscounted.
- `result_states()`: state movements and rates.
- Present values via `pv_premiums()`, `pv_claims()`, `pv_expenses()` and `pv_outgo()` at a flat 2.5 %.
- Checks: `check_crd`, `check_states`, `check_benefit_split` and `check_cover_end`.

### Worth knowing
- This is a mechanics demonstration, not a pricing or reserving result.
- It extends the `IP_UK_S` three-state chassis.
- Unusually for the library, it carries discounting as a companion calculation.
- The model is not portable without its parent-folder CSVs.
- Not modelled: IPP, *perte d'emploi* and multi-head aggregation.
