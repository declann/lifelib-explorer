---
model: ifrs17sim
generated_by: anthropic/claude-opus-5.5 via OpenRouter
llm: anthropic/claude-opus-5.5
generated: 2026-12-07
lifelib: lifelib 0.17.6 (5de8cd6)
sources: docs page projects/ifrs17sim.rst; space BaseProj docstring; space Economic docstring; space IFRS docstring; space Input docstring; space LifeTable docstring; code: space BaseProj.Assumptions (with cell docstrings and comments); code: space BaseProj (with cell docstrings and comments); code: space Economic (with cell docstrings and comments); code: space IFRS (with cell docstrings and comments); code: space Input (with cell docstrings and comments); code: space LifeTable (with cell docstrings and comments); code: space OuterProj.Assumptions (with cell docstrings and comments); code: space OuterProj.InnerProj.Assumptions (with cell docstrings and comments); code: space OuterProj.InnerProj.PV (with cell docstrings and comments); code: space OuterProj.InnerProj (with cell docstrings and comments); code: space OuterProj.Policy (with cell docstrings and comments); code: space OuterProj (with cell docstrings and comments); code: model ifrs17sim (with cell docstrings and comments)
sources_sha: bc495455490075fa
prompt: prompts/ifrs17sim.txt
---

### What it models
IFRS 17 financial statements simulated on sample insurance contracts. It covers CSM amortization, loss component, insurance revenue, insurance service expenses, insurance finance income or expenses, and IFRS profit before tax. Products in the premium formulas are `TERM`, `WL` and `ENDW`.

### How it projects
- Annual steps from issue. `PolsNewBiz(0)` equals the policy count.
- The horizon is `last_t`, which is the minimum of the policy term and the years to the mortality table's last age. A run measured 16 steps in `result_cf`.
- `OuterProj[PolicyID, ScenID]` projects one model point at a time.
- At each `t0`, `InnerProj(t0)` re-projects future cashflows. Its child space `PV(t_rate)` discounts them at rates from a chosen time.
- Deterministic, using one interest rate scenario per `ScenID`.

### Key inputs and assumptions
- Ranges in *input.xlsx*: `PolicyData`, `MortalityTables`, `AsmpByDuration`, `Scenarios`, `ProductSpecTable` and `AssumptionTable`.
- The sample data has 300 model points with 13 fields each.
- Assumptions cover:
  - mortality factors and surrender rates by duration
  - commissions
  - acquisition and maintenance expenses
  - inflation
  - consumption tax
- Gross premiums and net level premium reserves are calculated from `LifeTable` commutation functions.

### Outputs
- Cashflow cells, such as `PremIncome`, `BenefitTotal` and `ExpsTotal`.
- Present values in `PV`.
- IFRS cells:
  - `CSM`, `CSM_Unfloored` and `LossComp`
