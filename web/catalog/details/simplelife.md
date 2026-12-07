---
model: simplelife
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page projects/simplelife.rst; space BaseProj docstring; space Economic docstring; space Input docstring; space LifeTable docstring; space PV docstring; space Projection docstring; code: space BaseProj (with cell docstrings and comments); code: space Economic (with cell docstrings and comments); code: space Input (with cell docstrings and comments); code: space LifeTable (with cell docstrings and comments); code: space PV (with cell docstrings and comments); code: space Projection.Assumptions (with cell docstrings and comments); code: space Projection.Policy (with cell docstrings and comments); code: space Projection (with cell docstrings and comments); code: model simplelife (with cell docstrings and comments)
sources_sha: 101ae51f7fb26d0a
prompt: prompts/simplelife.txt
---

### What it models
An annual projection model of basic traditional life policies, represented by model points. It projects life insurance cashflows and their present values:

- Premium income
- Commissions and expenses
- Benefit outgo

Premium rates (`GrossPremRate`) are calculated with commutation functions for the products `TERM`, `WL` and `ENDW`. Cash surrender values are net premium reserves net of surrender charges.

### How it projects
- Annual time step.
- The horizon `last_t` is the lesser of `LastAge` minus issue age and the policy term.
- In the code, `PolicyCount` enters as new business at `t=0`.
- One model point at a time: `Projection[PolicyID, ScenID]`, with `ScenID` defaulting to 1.
- Deterministic, using the interest rates of the selected scenario.
- There is no explicit run command. Values are calculated on the fly when requested.

### Key inputs and assumptions
- Read from *input.xlsx* into the `Input` space:
  - model point data (`PolicyData`)
  - product specs
  - mortality tables
  - assumptions by duration (mortality factors, surrender rates)
  - economic scenarios
- `LifeTable` builds commutation functions for each combination of sex, constant interest rate and mortality table ID.
- `Economic` supplies `DiscRate`. `InvstRetRate` is set equal to `DiscRate`.
- The sample has 300 model points with 13 fields each.

### Outputs
- Cashflow cells such as `PremIncome`, `ExpsTotal`, `BenefitTotal` and `NetInsurCF`.
- Present values from the `PV` space. For example, `simplelife.Projection[1].PV_NetCashflow(0)` returns the present value of net cashflows for Policy 1.

### Worth knowing
- It is superseded by `annuallife` and will be removed in a future release.
- It is designed for traceability rather than speed, and is suited to model validation. For a fast model, the docs point to `fastlife`.
- Cells for investment income, change in reserve and profits exist but are not tested.
- In the code, `SizeBenefitMat` returns 0 for all products, including `ENDW`.
- In the code, premium term is the same as policy term.
