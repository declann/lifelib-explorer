---
model: nestedlife
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page projects/nestedlife.rst; space BaseProj docstring; space Economic docstring; space Input docstring; space LifeTable docstring; space PV docstring; code: space BaseProj.Assumptions (with cell docstrings and comments); code: space BaseProj (with cell docstrings and comments); code: space Economic (with cell docstrings and comments); code: space Input (with cell docstrings and comments); code: space LifeTable (with cell docstrings and comments); code: space OuterProj.Assumptions (with cell docstrings and comments); code: space OuterProj.InnerProj.Assumptions (with cell docstrings and comments); code: space OuterProj.InnerProj (with cell docstrings and comments); code: space OuterProj.Policy (with cell docstrings and comments); code: space OuterProj (with cell docstrings and comments); code: space PV (with cell docstrings and comments); code: model nestedlife (with cell docstrings and comments)
sources_sha: acfe7c4a6f5ddb0c
prompt: prompts/nestedlife.txt
---

### What it models
An annual cashflow projection of basic traditional life policies, the same as `simplelife`. At each step of an outer projection, a nested projection runs forward from that step. The documented purpose is to simulate actual/realistic cashflows in the outer projection and expected future cashflows at each step in the inner projections. Premium formulas cover `TERM`, `WL` and `ENDW` products.

### How it projects
- Annual time step. The horizon is `last_t`, the smaller of (`LastAge` − issue age) and `PolicyTerm`.
- Policies enter as new business at `t=0` via `PolsNewBiz`.
- `OuterProj` is parameterised by `PolicyID` (and `ScenID`, default 1), so it runs one model point at a time.
- `OuterProj.InnerProj[t0]` starts from the outer projection's `PolsIF_End(t0)`.
- Each run uses a single deterministic interest-rate scenario from `Economic`.

### Key inputs and assumptions
- Everything is read from *input.xlsx*: `PolicyData`, `MortalityTables`, `AssumptionTables`, `Scenarios`, `ProductSpec` and `Assumption`.
- Mortality and surrender rates are looked up by product, policy type and generation.
- Commissions, acquisition and maintenance expenses, and inflation are also looked up from these tables.
- `LifeTable` provides the commutation functions used for gross premiums, net premiums and net level premium reserves.
- Investment return equals the scenario discount rate.

### Outputs
- Cashflow cells: `PremIncome`, `BenefitTotal`, `ExpsTotal`, `NetInsurCF`, `ProfitBefTax` and `ReserveTotal_End`.
- Present values from `PV`, e.g. `nestedlife.OuterProj[1].PV_NetCashflow(0)`.
- An explorer run used 300 sample model points (13 fields each) and produced 16 projection steps.

### Worth knowing
- Obsolete: the model is based on `simplelife`, which has been superseded by `annuallife`.
- The docs say inner-projection assumptions can be adjusted to reflect outer experience. In the code, however, both projections inherit the same `BaseProj.Assumptions`, and `SurrRateMult` defaults to 1. No adjustment is implemented by default.
