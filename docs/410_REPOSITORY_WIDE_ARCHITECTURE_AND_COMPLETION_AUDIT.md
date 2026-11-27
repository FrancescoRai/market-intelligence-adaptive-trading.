# A410 — Repository-wide architecture and completion status audit

Date: 2026-11-28
Scope: static GitHub tree inventory and targeted readback of README, Master Architecture, completion blueprint/work program, acceptance framework, prior A335 gap audit, continuity roadmap, runtime completion/wiring audits, offline/shadow cycle and selected central contracts. No local runtime, tests, replay, MT5 or paper execution was performed. This is a repository-wide structural review, not a line-by-line review of all 309 runtime modules or 320 test files.

## Executive status

MIATS is a large research/runtime codebase with many implemented foundations and standalone or partially integrated capabilities. It is not yet a demonstrated end-to-end operational trading system. The central constraint remains integration, real data/source coverage, repeatable local operation and evidence—not a shortage of modules.

Repository inventory at this snapshot:
- 964 blob entries in recursive tree.
- 629 Python files overall; 309 runtime modules in `src/market_intelligence/`.
- 320 Python test files under `tests/`.
- 322 Markdown files.
- Current tree SHA: `32875771e5b446e9dbd5453bf6de5335f3b0ac96`.

## Intended system shape

1. Acquisition & identity: MT5 read-only data plus explicit instrument/broker/source capability, closed-bar and historical coverage.
2. Data normalization, integrity and temporal gates: quality, gaps, freshness, provenance, PIT cutoff, lineage and reproducible snapshots.
3. Market intelligence: multi-timeframe state, technical/quantitative/structure/liquidity/session/volatility/profile/VWAP evidence, macro/intermarket/positioning/sentiment/news where grounded and available.
4. Evidence fusion: source reliability, conflict-aware synthesis, degradation, coverage and causal traceability.
5. Methodology knowledge: source-grounded, methodology-neutral rules and references; Pine indicator observations only through gated evidence adapters, not autonomous signals.
6. Scenario engine: alternatives, conditional paths, trigger/invalidation/expiry, lifecycle, ranking and selection audit.
7. Forecast: frozen forecast envelope, issue/availability/cutoff, horizon, outcome rules, lifecycle, ledger and calibration/analytics.
8. Decision: opportunity/no-trade/abstention, evidence and scenario reconciliation, traceability, decision memory.
9. Deterministic risk: independent candidate review, instrument/account/position/exposure/margin/cost limits, portfolio stress, vetoes and recovery.
10. Validation: causal replay, chronological splits, realistic cost assumptions, out-of-sample and regime-stratified evaluation.
11. Shadow/paper: sustained simulated cycle, position/fill reconciliation, journaling, monitoring, recovery and alerts.
12. Operations: Windows install/launcher/config/diagnostics/backup; local AI opt-in, grounded and unable to authorize risk or execution.
13. Live: intentionally outside present acceptance and disabled.

## What is substantially represented in code

- MT5 read-only acquisition, OHLC storage/Parquet, quality checks, sync and data-review tooling.
- Market primitives: features, structure, regimes, sessions, liquidity, MTF, VWAP/profile, initial balance, FVG/IPDA and other context.
- Market context/vision/thesis/outlook/hypothesis review and offline intelligence composition.
- Macro/event registries, event risk/reaction studies, cross-domain/intermarket and horizon-coverage scaffolding.
- Evidence graph/ledger/conflict/reliability/degradation and source capability/readiness utilities.
- Methodology catalog/runtime/rule cards, research registry and PDF corpus ingestion/retrieval scaffolding.
- Scenario candidates, ranking/prioritization, lifecycle/trigger monitor, selection/duplicate audits and outcome/cohort attribution.
- Forecast generation, lifecycle controller, archive/ledger, outcome evaluation/review/calibration/analytics and linkage utilities.
- Decision memory, traceability, feedback, attribution, error taxonomy, stability/abstention review.
- Deterministic risk primitives and multiple portfolio, exposure, stress, daily-loss and snapshot gates.
- Dataset assembly/integrity/manifest/lineage, replay/replay lab, cost model, chronological splits and paper stores/metrics.
- Local-model/Ollama adapter contracts, perception and learning-context/retrieval pipelines.
- Numerous runtime audits, CLIs and review packets.

Presence of modules/tests is not proof of correct import, runtime wiring, real-data coverage, effective gate consumption, or acceptance.

## Highest-impact gaps and risks

### P0 — Make one authoritative end-to-end cycle work
The repository contains multiple overlapping workflows (offline review, runtime shadow, integrated shadow, unified review, forecast orchestrator, decision/risk bridge and several CLI entry points). The next work should select and make one canonical cycle authoritative, define its packet contract and map all critical components into it. Other workflows should be explicitly auxiliary or deprecated—not competing pipelines.

### P0 — Wiring, not further module proliferation
Confirm every critical gate is actually invoked and its result consumed downstream: input preflight, quality, freshness, event-risk, source capability, evidence conflicts, scenario lifecycle/selection, forecast lifecycle/linkage, candidate risk, portfolio/stress, decision packet validator, memory persistence and archive integrity. Fail closed when unavailable. The A335 audit and A352 roadmap already call this the primary bottleneck.

### P0 — Runtime and tests remain unverified
No tests are executed under current user directive (deferred to PC-validation). The repo needs a reproducible Windows/local installation and validation protocol, import/package checks, integration fixtures and eventually a controlled test-run phase. Authored tests cannot establish acceptance until executed.

### P1 — Broker/data semantics and coverage
XAUUSD/Nasdaq CFD identity, contract specifications, tick/point/lot/margin/currency semantics, session calendars, historical gaps, freshness and feed limitations must be confirmed from the actual broker/runtime. Current snapshots/gates are not evidence of full broker-specific risk correctness.

### P1 — Risk semantics and independent veto
Risk primitives are numerous but must be composed into one review contract using verified account, instrument, open position/order and exposure snapshots, normalized units, stop distance, costs, margin and portfolio/correlation/concentration constraints. No AI or scenario ranking may bypass this.

### P1 — Scenario/forecast/decision lifecycle
Unify selection, lifecycle, forecast associations, decision reference consistency, outcome evaluation and immutable causal records. Avoid multiple incompatible representations or scores being treated as probability. Outcome data must be matured and cutoff-valid.

### P1 — Replay and paper/shadow acceptance
Replay, cost model, split validation, paper store and metrics exist, but sustained realistic workflow and results are not proven. Need reproducible run manifests, closed-bar eligibility, spread/slippage/commission/swap, gaps, held-out samples, stratification, selection bias and reconciliation.

### P2 — Source and research coverage
Macro, intermarket, news, sentiment, positioning and derivatives remain capability-dependent. Registry entries or scaffolds do not prove feeds are acquired, point-in-time reliable or integrated. The 86-PDF inventory is not evidence that the corpus is fully ingested/reviewed.

### P2 — Three TradingView references
TrendSurfer Pro, AMD and Contrarian Level Strength remain gated. Avoid indefinitely postponing them, but close the pre-adapter gate with source availability, observable-output contracts, fixtures, cross-source conflict handling and causality tests; then implement evidence adapters only, not signal/order automation.

### P2 — Local AI and Windows operations
Local model integration and knowledge retrieval are scaffolds/contracts, not a demonstrated operational installation. Need PC installation, offline behavior, model compatibility, bounded validated output, citations/grounding, diagnostics, recovery and user-facing launcher.

## Status assessment (qualitative, not measured)
- Architecture and planning: extensive, but several status documents/handoff checkpoints are stale.
- Data foundation: meaningful code, not locally verified.
- Market intelligence/evidence: broad primitive coverage; source capability and canonical wiring remain incomplete.
- Methodology/knowledge: broad design and scaffolding; corpus assimilation/grounding coverage unproven.
- Scenarios/forecast/memory: numerous lifecycle/analytics components; unified acceptance remains incomplete.
- Deterministic risk: extensive gates, but end-to-end broker-semantic risk review is not demonstrated.
- Replay: tools exist, results and runtime reproducibility unverified.
- Paper/shadow: architecture and code exist, sustained simulation/reconciliation unproven.
- Windows/local AI: operational acceptance pending.
- Live: 0 readiness; remains disabled by policy.

## Recommended completion sequence (consolidated, not micro-phases)
1. Canonical cycle and packet: establish one authoritative path from verified inputs through context/evidence, scenario, forecast, decision, risk, memory and persisted output; map/delete/mark secondary pipelines.
2. Integration gate matrix: executable-style static/integration fixtures for each gate and its downstream consumer; write tests only now, execute later on PC.
3. Broker/data foundation: actual symbol identity, metadata, history coverage, snapshot contract, freshness and causal integrity.
4. Risk contract integration: verified inputs, units, costs, sizing and portfolio constraints; independent fail-closed review.
5. Scenario/forecast lifecycle: unify IDs/timeframes/availability, lifecycle, frozen forecasts, decision references, outcome attribution and reconciliation.
6. Replay acceptance: reproducible datasets/manifests, cost model, chronological splits, held-out results and limitations.
7. Shadow/paper operational loop: state/recovery, reconciliation, monitoring, alerts and repeated cycles.
8. Source/methodology coverage: research registry and PDF ingestion metrics; macro/intermarket/sentiment/positioning capability; close indicator pre-adapter gate and then evidence adapters.
9. Windows installation and local AI: setup, launcher, offline mode, diagnostics, grounded local model and knowledge workflow.
10. Final acceptance dashboard: status derived from independent evidence, not generated self-approval. Live stays separately disabled.

## Audit limitations
This review did not read every module/test/document line-by-line, did not execute tests, did not inspect a local checkout, did not refresh market data or MT5, and did not verify external source availability, profitability, runtime persistence, paper fills or live readiness. It is grounded in repository inventory, selected architecture/status docs and targeted central code readbacks.
