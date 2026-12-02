# MIATS — Capability status (2 December 2026)

Checkpoint based on `main` at `4c8117dbe28a74cb2b723e9c5d58befafa474c04`, static inspection and Windows/Python 3.11 verification. This is an engineering status, not a trading-readiness certificate.

## Status scale

- **ABSENT** — no implementation found.
- **PARTIAL** — component exists, but material behavior or inputs are missing.
- **IMPLEMENTED** — capability exists in code but is not connected to an operational flow.
- **INTEGRATED** — connected to a runtime or CLI; realistic end-to-end behavior is not demonstrated.
- **TESTED** — relevant tests pass in this environment.
- **OPERATIONAL** — reproducibly validated with realistic data and recovery/replay evidence.

Statuses are assigned by capability, not file count. Limitations remain part of each status.

## Capability matrix

| Area | Status | Evidence | Limitation / acceptance still needed |
|---|---|---|---|
| Read-only market data, storage and data quality | INTEGRATED | MT5 read adapter, OHLC sync/storage, quality and batch-preflight modules/CLI | Broker-specific Windows smoke run, real feed provenance and interrupted-sync recovery not demonstrated |
| Causal market features, structure, sessions and regime | INTEGRATED | Feature, structure, liquidity, session, MTF and quantitative regime modules; runtime consumers exist | Some features/thresholds are heuristic; full suite has failures in these modules; replay acceptance is outstanding |
| Evidence, market state, scenarios and opportunity review | INTEGRATED | Evidence graph/bundles, scenario ranking, opportunity engine and shadow-cycle wiring | Probabilities are not calibrated; runtime failures and realistic multi-symbol replay remain |
| Forecast, decision/no-trade and memory | INTEGRATED | Forecast lifecycle/ledger, decision lifecycle/memory, feedback and review components | Broad forecast/decision test failures; no accepted end-to-end outcome/revision replay |
| Local AI supervision and knowledge | PARTIAL | Local model adapters, perception/briefing, PDF registry/index and retrieval modules | No demonstrated complete 86-document OCR/semantic citation workflow; AI remains advisory |
| Deterministic trade risk | INTEGRATED | Candidate risk pipeline, account/position snapshots, guards and risk review | Some risk tests fail; review is not a validated portfolio-wide loss/margin model |
| Cross-asset shortlist and correlation | INTEGRATED | Multi-asset intelligence is wired into multi-instrument review | Return series and stop-risk remain caller-provided; no autonomous PIT return feed; correlation is not causality |
| Currency/contract normalized exposure | INTEGRATED | A408 handles explicit FOREX/LINEAR_CFD models and paper residuals; wired into multi-asset review | Read-only exposure accounting, not stop-risk, margin, VaR, sizing or full asset-class support; metadata must be explicit |
| Decision to durable order intent | INTEGRATED | Decision/order coordinator, append-only SQLite intent store, CLI and idempotent DRAFT creation | DRAFT is administrative; no broker routing, automatic sizing or execution authorization |
| Paper entry simulation | TESTED | Deterministic OHLC entry model, explicit capacity, costs, partial fills, hash journal and recovery; included in a 110-test focused regression group | Entry only; no stop/target exit engine, position ledger integration, realized PnL or calibrated liquidity |
| Paper position and exit lifecycle | PARTIAL | Existing paper trade store and metrics primitives; entry-fill exposure can be projected | Not a complete fill → position → partial/full exit → PnL/reconciliation flow |
| Portfolio-level stress and limits | PARTIAL | Exposure and correlation review primitives | Not one gate combining confirmed/potential/reserved exposures, aggregate stop risk, margin, stress and loss budgets |
| Performance/research/learning | PARTIAL | Forecast outcomes, replay lab, analytics and feedback modules | Broad replay/forecast failures; no end-to-end walk-forward acceptance with costs and out-of-sample results |
| End-to-end shadow-to-paper-to-learning loop | PARTIAL | Shadow runtime, order-intent coordination, paper-entry CLI and memory/analytics are present | No accepted orchestrated flow through exits, portfolio risk and reconciled performance |
| Live trading | ABSENT by design for this phase | Live authorization is disabled | Must remain disabled; broker order submission is out of scope |

## Verification performed

- Verified local `main` and `origin/main` at `4c8117dbe28a74cb2b723e9c5d58befafa474c04`; checkout initially clean.
- Confirmed A407 paper-entry simulation and A408 normalized exposure already exist. The supplied A394–A406 handoff was historical.
- Repaired syntax corruption in 11 Python files, including literal `\\n` fragments and invalid string/bytes literals.
- Fixed paper replay validation so accepted orders cannot continue under a changed cost policy on later bars.
- Separated missing from duplicate durable acceptance evidence during exposure reconciliation.
- Corrected one paper-recovery assertion to match the event-store `event_at` contract.
- Fixed causal replay's named decimal validation, moved duplicate setup detection before replay work, and corrected inconsistent replay fixtures/expectations.
- Closed SQLite connections in `CandidateStore`; avoided a Windows lock-byte read that is denied while another process owns the byte lock; implemented the registered provenance-verification CLI handler.
- Normalized sync failure path serialization and updated two macro source-contract assertions to the current as-of-aware call and output keys.
- AST parsing of all `src/` and `tests/` Python files: **0 syntax errors**.
- Focused regression group covering paper/exposure/multi-asset/order-intent, replay, forecast, macro parsing and runtime-packet audit: **110 passed**.
- Focused Windows stability/CLI group covering candidate lifecycle, run locks, provenance and CLI: **77 passed**.
- Full suite on Windows/Python 3.11 with `PYTHONPATH=src`: **1577 passed, 111 failed, 4 errors**. Failures remain in risk, features, forecasts, persistence and runtime shadow; release gate is not green.
- Ruff unavailable (`No module named ruff`). No MT5 terminal, market feed or historical replay was used.

## Progress measurement

No defensible single completion percentage is assigned. The architecture lacks weighted acceptance gates and the full suite fails. Define one measurable acceptance criterion per capability above, agree weights, and count only capabilities that pass; otherwise a percentage would be invented.

## Next coherent block

Complete the paper position lifecycle around the existing entry journal: reconcile entry fills into positions exactly once; model stop/target and operator exits with explicit OHLC ambiguity rules; persist exit fills and costs append-only; calculate PnL only when currency conversion inputs are verified; then feed positions to normalized exposure and performance reports. Keep the integrated release gate blocked until targeted and full-suite regressions are resolved or explicitly classified.

## Aggiornamento paper exit lifecycle — 2 dicembre 2026
HEAD base locale verificato: `6c5472f588cd241f9f0ed2c3740f16ba97a240c7`. Aggiunte uscite protettive hash-chained, partial exits, net realized PnL nativo, recovery della transizione di chiusura, e sottrazione exit quantity da portfolio paper exposure. Test focalizzati Windows: 38 PASS; full suite 1582 PASS, 111 FAIL, 4 ERROR. Stato della capability paper position/exits: **TESTED** per i contratti mirati, non OPERATIONAL; manca validazione replay realistica, PnL con moltiplicatori FX e collegamento ai report performance. No broker/live.
