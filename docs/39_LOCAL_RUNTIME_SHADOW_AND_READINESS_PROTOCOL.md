# MIATS Local Runtime, End-to-End, Shadow & Readiness Protocol (0.1)

## Policy
- Tests are run only on the user's local Windows environment. GitHub Actions is disabled/removed.
- No live orders or broker order APIs are permitted during this protocol.
- A static read-back or authored test is not evidence of a runtime pass.

## Local environment
From the repository root in PowerShell:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```
Install MT5 optional adapter only when the terminal is available and read-only validation is the purpose:
```powershell
python -m pip install -e ".[dev,mt5]"
```

## Local validation
```powershell
python -m market_intelligence.local_validation
```
The runner is local-only and invokes compileall, package import, CLI help, pytest, Ruff. Report location default `data/validation/local-validation-report.json`. No upload/network/broker action is performed by the runner.

## Manual validation for 7 workstreams
1. **Runtime** — runner report; capture failures, versions, traceback and exact commit.
2. **Integration** — read-only data acquisition to frozen files; inspect data quality, provenance and time boundaries before downstream computations.
3. **Recovery** — create a disposable run state, checkpoint, simulate interrupted/failed state, explicit resume and compare state/config identity; use disposable test data only.
4. **Integrity/causality** — verify manifest hash and file hashes, point-in-time cutoffs, DST/session boundaries, duplicate/missing bars, OHLC bounds, sorting, and revised macro data.
5. **Orchestration** — record a complete offline review from frozen input bundle and ensure failures propagate; no silent fallback or order output.
6. **Shadow** — use paper journals/candidate tracking only; capture fills/cost assumptions, slippage, time-stamped hypotheses, exits and unresolved forecasts. No broker execution.
7. **Readiness** — pass shadow-validation gate only using frozen, out-of-sample evidence, chronological results, costs, integrity, manual review and declared thresholds.

## Shadow gate evidence contract
`shadow_validation_gate.assess_shadow_validation` accepts:
- `closed_paper_observations`
- `resolved_forecasts`
- `forecast_resolution_coverage`
- `expectancy_r`
- `max_drawdown_r`
- booleans `chronological`, `out_of_sample`, `data_integrity`, `point_in_time_verified`, `cost_model_included`, `manual_review_completed`
- optional explicit thresholds

Default thresholds are illustrative screening defaults, not a strategy guarantee: 100 closed observations and resolved forecasts, 90% coverage, drawdown <=10 R, expectancy >=0 R. Freeze threshold values before evaluation and do not tune against the held-out results.

## Explicit blockers
Runtime is not validated in this chat environment; MT5 connection/data retrieval, storage migration/recovery, orchestrator integration and paper metrics remain local evidence tasks. A PASS on any checklist or gate does not certify profitability or authorize live trading.
