# MIATS — Capability status (2 December 2026)

Latest checkpoint: **2 December 2026**, after the MIATS regression-repair tranche. The earlier `4c8117d...` figures below are historical and superseded by the verification update at the end of this file. This is an engineering status, not a trading-readiness certificate.

## Status scale

- **ABSENT** — no implementation found.
- **PARTIAL** — component exists, but material behavior or inputs are missing.
- **IMPLEMENTED** — capability exists in code but is not connected to an operational flow.
- **INTEGRATED** — connected to a runtime or CLI; realistic end-to-end behavior is not demonstrated.
- **TESTED** — relevant tests pass in this environment.
- **OPERATIONAL** — reproducibly validated with realistic data and recovery/replay evidence.

Statuses are assigned by capability, not file count. Limitations remain part of each status.

Current weighted progress and criteria are in [MIATS_ACCEPTANCE_GATES.md](MIATS_ACCEPTANCE_GATES.md). Latest provisional score: **70.00%**. This is not readiness to trade.

## Capability matrix

| Area | Status | Evidence | Limitation / acceptance still needed |
|---|---|---|---|
| Read-only market data, storage and data quality | TESTED | MT5 read adapter, OHLC sync/storage, quality, provenance and batch-preflight modules; full contract suite passes | Broker-specific Windows smoke run, real feed provenance and interrupted-sync recovery not demonstrated |
| Causal market features, structure, sessions and regime | TESTED | Feature, structure, liquidity, session, MTF and quantitative regime modules; runtime consumers and full suite pass | Some features/thresholds are heuristic; realistic multi-symbol replay remains |
| Evidence, market state, scenarios and opportunity review | TESTED | Evidence graph/bundles, scenario ranking, opportunity engine and shadow-cycle wiring; full suite passes | Probabilities are not calibrated; realistic multi-symbol replay remains |
| Forecast, decision/no-trade and memory | TESTED | Forecast lifecycle/ledger, decision lifecycle/memory, feedback and review components; full suite passes | No accepted end-to-end historical outcome/revision replay |
| Causal replay and out-of-sample research | TESTED | Replay Lab 0.5 and `miat-replay-lab` CLI bind manifests to exact dataset fingerprints and isolate chronological split outcomes; focused replay contract group passes | No representative historical dataset, broker-calibrated costs or reviewed held-out robustness report |
| Local AI runtime and output boundary | TESTED | Ollama 0.40.19 + Qwen2.5 7B completed a synthetic `operational_review_cycle` and a source-bearing pass over one persisted BEA claim; exact NEWS evidence ID validated and all authorization flags stayed false; adapter, negative-path and full-suite tests pass | Single source-bearing item plus synthetic smoke; multi-cycle/schema consistency, broader source quality, and semantic market analysis remain unverified |
| PDF corpus coverage and methodology learning | PARTIAL | PDF registry/index/retrieval modules and synthetic end-to-end citation contracts | The actual 86-document corpus has not been ingested/reviewed; source-grounded methodology coverage and semantic citation quality remain unverified |
| Deterministic trade risk | TESTED | Candidate risk pipeline, supported LIMIT pending-order stop-risk, cutoff-coherent snapshots, candidate-bound margin evidence, portfolio stop-risk and sequential margin/daily-loss reservations; focused risk contract group passes | Non-limit pending orders, independent broker-source/formula verification, and representative operations remain open; not operational admission |
| Cross-asset shortlist and correlation | INTEGRATED | `runtime-shadow-batch` builds cutoff-checked close-return evidence from each runtime cycle, aligns exact common timestamps, and passes risk-approved candidates into multi-asset review; immutable batch hash is resealed after enrichment | Candidate stop-risk still depends on an independently PASSed candidate risk review; correlation is descriptive, not causality, portfolio admission, sizing or execution authorization |
| Currency/contract normalized exposure | INTEGRATED | A408 handles explicit FOREX/LINEAR_CFD models and paper residuals; wired into multi-asset review | Read-only exposure accounting, not stop-risk, margin, VaR, sizing or full asset-class support; metadata must be explicit |
| Decision to durable order intent | INTEGRATED | Decision/order coordinator, append-only SQLite intent store, CLI and idempotent DRAFT creation | DRAFT is administrative; no broker routing, automatic sizing or execution authorization |
| Paper entry simulation | TESTED | Deterministic OHLC entry model, explicit capacity, costs, partial fills, hash journal and recovery; focused paper suite passes | No broker-calibrated liquidity; simulated fills remain estimates |
| Paper position and exit lifecycle | TESTED | Entry/exit events, stop/target, partial exits, native realized PnL, recovery and normalized exposure subtraction; optional PIT contract-value/account-currency valuation exists | Valuation depends on operator-supplied instrument/FX evidence; no manual/trailing exits or broker-calibrated fills |
| Portfolio-level stress and limits | INTEGRATED | Runtime batch connects multi-asset shortlist, candidate stop-risk exact-linking, sequential stop-risk, projected-margin and daily-loss reservations, and optional account contract-exposure veto | Account evidence is operator-supplied and not independently authenticated; no representative source-backed admission run; not execution admission |
| Performance/research/learning | TESTED | Cutoff-aware paper report links outcomes to immutable decisions by explicit IDs; a separate hash-chained paper journal persists outcomes; optional PIT monetary/R valuation is preserved; descriptive per-instrument feedback enters the runtime packet; focused positive/negative contract group passes | Outcome context is not copied into the separate Decision Memory; source/cost validation and representative paper cycles remain; learning disabled |
| NO-TRADE and missed-opportunity review | INTEGRATED | Closed-session and episode records use immutable hash-chained journals, cutoff-aware reconstruction, and an explicitly retrospective review schema | Reviews do not derive counterfactual opportunities from OHLC or external event/news evidence automatically; source-backed learning remains open |
| End-to-end shadow-to-paper-to-learning loop | PARTIAL | Shadow runtime, order-intent coordination, paper lifecycle, reconciliation and decision/scenario-linked outcome reports are present | Outcomes are durable in the paper journal but not yet projected into Decision Memory as learning context; representative paper cycles and validated portfolio admission remain open |
| Runtime operations, monitoring and recovery | TESTED | Periodic review-only scheduler CLI; hash-chained cycle journal; same-cutoff checkpoint recovery; OS locks; per-symbol incident ledger; durable local alerts; audit CLI and runbook. Focused and full suites pass | Scheduler process is not installed as a Windows service/task; no external alert delivery or representative feed-backed scheduled run |
| Live trading | ABSENT by design for this phase | Live authorization is disabled | Must remain disabled; broker order submission is out of scope |

## Verification performed

This section records the earlier checkpoint and is superseded where its counts conflict with the latest verification below.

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
- At this historical checkpoint the full suite on Windows/Python 3.11 had **1613 passed, 87 failed, 0 errors**. This result was superseded by subsequent regression repair and the latest full-suite verification recorded below.
- Ruff unavailable (`No module named ruff`). No MT5 terminal, market feed or historical replay was used.

## Progress measurement

## Runtime cross-asset integration update (2 December 2026)

The batch shadow path now carries bounded OHLC close evidence at each instrument's exact cycle cutoff and calculates shared-timestamp close-to-close returns. Only risk-passed trade candidates with matching instrument/cutoff and valid opportunity evidence are considered. Missing or altered return data, insufficient candidate count, and cutoff mismatches fail closed. CLI controls select the common timeframe and minimum observations. Test evidence: **1760 passed, 0 failed, 0 errors** (two existing pandas fixture warnings). The weighted score remains **54.40%** because this adds a connected review workflow but does not complete the broader deterministic portfolio risk/admission acceptance boundary or provide representative market-data runs.

## Runtime portfolio risk-budget integration update (2 December 2026)

`runtime-shadow-batch --portfolio-risk-input-json` now connects candidate packets to the deterministic portfolio budget pipeline. Supplied stop-risk is bound to the packet's exact candidate sizing result; portfolio snapshot ID, scope and currency are checked. Candidate stop-risk is reserved sequentially, and optional complete contract-exposure evidence gates open and pending exposure. Missing account exposure remains review-only. The portfolio gate advances to INTEGRATED; weighted progress is **58.00%**. Focused portfolio/runtime group: **29 passed**; full suite **1775 passed, 0 failed, 0 errors**, with two existing pandas fixture warnings. Aggregate projected margin/daily-loss across proposed candidates, source authentication and representative source-backed runs remain open.

The weighted gate method is defined in `docs/MIATS_ACCEPTANCE_GATES.md`. The 43.95% figure and red-suite statement above are historical checkpoints. At the point of the portfolio integrations the score was 58.00%; subsequent Performance, Risk/Replay, Knowledge, and Runtime Operations contract evidence-state corrections bring the current provisional score to **70.00%**. The latest full suite on current code is green. This is not readiness certification; representative source-backed acceptance remains necessary.

## Runtime aggregate projected-margin reservation (2 December 2026)

Candidate risk packets now retain the configured projected-margin policy. The portfolio bridge validates estimate arithmetic, evidence provenance and shared account baseline, then reserves candidate margin sequentially alongside stop-risk. A candidate that breaches the cumulative free-margin or margin-level threshold is blocked and consumes neither reservation. Missing or inconsistent evidence blocks aggregate margin review. Focused portfolio/runtime group: **31 passed**; full Windows/Python 3.11 suite: **1777 passed, 0 failed, 0 errors**, two existing pandas fixture warnings. The weighted score remains **58.00%**: evidence is still caller-supplied and unauthenticated, daily-loss is not reserved across candidate baskets, and there is no representative source-backed operational run. This does not certify readiness to trade.

## Runtime daily-loss reservation across the shortlist (2 December 2026)

The candidate risk pipeline now retains the daily-loss policy. When configured on any selected candidate, all shortlisted candidates must have passing reviews tied to one current account snapshot and one session baseline. The bridge verifies the loss arithmetic and common policy, then reserves each candidate's bound stop-risk against the remaining daily cap together with portfolio stop-risk and projected margin. Failed candidates reserve nothing. Tests cover cumulative cap breach and mixed session baselines; portfolio/runtime focused group: **33 passed**. Full Windows/Python 3.11 suite: **1779 passed, 0 failed, 0 errors**, two existing pandas fixture warnings. Weighted score remains **58.00%** because source authentication and representative operational evidence remain absent. No live trading.

## NO-TRADE retrospective grounding hardening (2 December 2026)

The no-trade episode validator and alternative-methodology matrix now reject any positive/mixed retrospective label without a frozen rule-card ID, unique evidence references and observations. `NOT_TESTABLE` remains available for insufficiently grounded cases. This closes a contract inconsistency in which arbitrary free-text observations could previously be labeled `SUPPORTED` without referenced evidence. Focused no-trade/methodology group: **15 passed**; full Windows/Python 3.11 suite: **1782 passed, 0 failed, 0 errors**, two existing pandas fixture warnings. Weighted score stays **58.00%** because references remain caller-supplied and unauthenticated, and no market-data-derived retrospective analysis ran.

## Performance gate evidence-based state correction (2 December 2026)

The published scale reserves `TESTED` for passing contract and negative-path tests, and `OPERATIONAL` for representative source-backed runs. Performance's gate row met its stated coded boundary and its focused paper execution/performance/feedback contract group passes **41 tests** (PIT monetary valuation, currency/R completeness, exact-link and cutoff/hash failure cases). It advances from INTEGRATED to TESTED, moving the weighted score to **59.00%**. Full-suite evidence remains **1782 passed, 0 failed, 0 errors**, two pandas fixture warnings. No source-backed operational paper run or strategy edge is claimed.

## Runtime incident lifecycle integration (2 December 2026)

The batch CLI can optionally persist per-symbol failures in a hash-chained incident ledger and resolve them after a successful retry; duplicate batch reconciliation is idempotent and a verify CLI reports active incidents and tampering. Focused ops group: **11 passed**; full Windows/Python 3.11 suite: **1786 passed, 0 failed, 0 errors**, two existing pandas fixture warnings. The Runtime Operations gate remains PARTIAL and weighted progress remains **59.00%** because scheduling/periodic execution and external alert delivery remain absent. No scheduler was installed or run on this machine.

## Follow-up — paper analytics and SQLite lifecycle hardening

- Added as-of paper performance projection over the order-intent and execution journals, grouped by instrument/side and explicitly denominated in native price-times-quantity (not cash PnL or R).
- Protective exits that close a partial entry now cancel the unfilled residual, including recovery after an exit event was persisted; exposure reconciliation accepts a cancelled, fully exited intent with zero remaining position.
- Fixed SQLite connection lifetime in paper trade, order-intent and execution journals. Their contexts now commit/rollback and close deterministically, preventing Windows temp-file locks. The integrity audit now also closes its read connection.
- Corrected a chronology test fixture: its prior offset timestamps were already ordered in UTC and therefore did not exercise rejection.
- Focused Windows paper/order-intent/exposure/metrics run: **61 passed**. Additional cost model, runtime forecast persistence and risk audit integrity regressions: **27 passed**. Full suite: **1613 passed, 87 failed, 0 errors**.
- Weighted progress remains **43.95%**; this tranche hardens existing gates but does not yet satisfy the account-currency valuation and representative replay evidence needed for a score increase.

## Latest verification update — 2 December 2026

- Regression tranche repaired causal cutoff/contract mismatches in forecast timeframe attribution, decision review and memory references, lifecycle ranking/trigger evaluation, macro revision timestamps, and risk audit canonicalization. Fixed opportunity history retries that collided with same-cutoff immutable events, and macro evidence graph dependency validation for monthly changes.
- Updated stale test fixtures/assertions to the current explicit contracts, including closed-bar availability, replay episode cutoff semantics, forecast schema, runtime selected-scenario admission and decision feedback statuses.
- Regression checkpoint: **1700 passed, 0 failed, 0 errors** on Windows/Python 3.11 with `PYTHONPATH=src`; see follow-on valuation update for latest count. Two pandas fixture `FutureWarning`s remain.
- Weighted progress: **51.75%**. Data/PIT, core market intelligence, and scenario/forecast/decision gates moved from INTEGRATED to TESTED based on full-suite evidence. This does not claim operational evidence or profitability.
- No market feed, MT5 terminal, historical data replay, source PDF corpus, or live trading was used. The PDF attachments in ChatGPT's TRADING project remain unavailable in the local repository environment.

## Remaining coherent blocks

Remaining: verify valuation specs against broker source metadata, model commissions in their own currency, add R denominators from accepted risk, and reconcile paper/forecast/decision feedback end-to-end. Continue integrating risk admission and canonical runtime evidence. No live routing.

The latest follow-on verifies R reconstruction when `protective_stop_price` travels through the decision bridge's nested operator metadata and preserves `decision_id`/`scenario_id` through paper valuation. This repairs a path gap only; source-verified contract specifications and operational feedback evidence are still required.

## Follow-on — account-currency paper valuation (2 December 2026)

- `miat-paper-execution performance` now accepts optional `--valuation-input-json` with explicit instrument P&L currency/multiplier specs and FX snapshots. Every realized exit leg is converted at its own event timestamp using the existing cutoff/freshness/quality-aware FX contract.
- When the order intent includes `metadata.protective_stop_price`, entry-fill legs produce a gross planned price-risk denominator; R is computed by instrument/side only when all required stop-risk and entry-time FX inputs are valid. Missing stop evidence blocks R while preserving monetary PnL.
- Invalid, missing, stale, future, or non-finite valuation inputs block monetary totals; native-unit reporting remains available. The feature makes no symbol-based contract inference and does not claim R expectancy.
- Added closed-trade direct/inverse FX, missing-conversion fail-closed, R denominator, missing-stop and CLI integration coverage. Focused paper report tests: **9 passed**; full suite: **1704 passed, 0 failed, 0 errors**.
- Weighted progress remains **51.75%** because monetary valuation is still an optional operator-supplied artifact and the gate also requires R denominator integrity and reconciled outcome feedback.

## Follow-on — runtime candidate-risk JSON loader (2 December 2026)

- The runtime candidate-risk CLI previously passed raw JSON mappings into code requiring typed snapshot/policy dataclasses, so its documented JSON input could never validate. Added `runtime-candidate-risk-input/0.1.0`: a strict wrapper resolves a hash-verified snapshot package plus an explicit controls file, reconstructs the typed core bundle, and validates identity/cutoff before the Risk Engine receives it.
- Loader failures now appear as a blocked candidate-risk gate in the runtime packet instead of aborting the whole review cycle. Unknown keys, duplicate JSON keys, future/stale/invalid snapshots and unsupported non-empty optional controls are rejected.
- Dedicated loader/runtime tests: **45 passed** with cycle tests; full suite **1708 passed, 0 failed, 0 errors**.
- The risk gate remains PARTIAL. The adapter still requires configured account-state, daily-loss, drawdown, transaction-cost, aggregate stop-risk, projected-margin, risk-profile, circuit-breaker and reference-store controls; this tranche does not invent those policies or loosen the fail-closed requirements. Wrapper schema and limitations are in `RUNTIME_CANDIDATE_RISK_INPUT.md`.

## Follow-on — cutoff-bound candidate risk controls (2 December 2026)

- Typed runtime controls now require the quote snapshot to be valid/fresh, identity-matched and within an explicit maximum age at the decision cutoff.
- Circuit-breaker state can be reconstructed at an as-of cutoff after ledger integrity checks. Daily-loss baselines and drawdown high-water references filter out records written after the cutoff; initializing references also rejects account inputs received after the cutoff.
- Added negative tests for future/stale quotes and post-cutoff breaker/reference records. Focused risk/runtime suite: **24 passed**. Full Windows/Python 3.11 suite: **1713 passed, 0 failed, 0 errors** (`PYTHONPATH=.;src pytest -q`). Two pandas test-fixture `FutureWarning`s remain.
- Weighted progress remains **51.75%**. Pending-order stop-risk and verified broker-calibrated margin remain material gaps; no operational or readiness claim is made. The 86 PDFs remain unavailable in this environment, per the user's instruction to continue without them for now.

## Follow-on — pending-order evidence at candidate admission (2 December 2026)

- The complete candidate-risk input now requires a point-in-time broker pending-order snapshot with completeness, freshness, age, provenance and account/broker/server identity checks.
- Aggregate stop-risk admission is fail-closed when pending-order evidence is missing. A complete empty snapshot can pass; any non-empty snapshot returns `PENDING_ORDER_STOP_RISK_UNSUPPORTED` because calculating risk from active pending orders is not implemented. This avoids inferring either order absence or a safe risk value.
- Both persistent reference ledgers now reject out-of-order append timestamps so historical reviews cannot silently append older state into the current ledger.
- Focused risk/runtime regressions: **38 passed** before the final reason-code assertion; latest full-suite verification recorded in acceptance gates.
- Weighted progress remains **51.75%**; the risk gate is still PARTIAL, with active-order stop-risk and broker-verified margin unresolved.

## Follow-on — pending LIMIT-order risk and snapshot coherence (2 December 2026)

- Supersedes the preceding limitation for supported order types: candidate-risk admission now quantifies BUY/SELL LIMIT pending orders from explicit entry limit, protective stop, remaining quantity, verified account-currency tick-loss metadata and cutoff-valid provenance. This pending risk is included in aggregate open-position plus candidate risk.
- Market, stop, stop-limit, and other pending types remain blocked. Numeric maximum age and cross-snapshot observation skew are enforced across core risk snapshots, quote and pending-order evidence.
- Added tests for active LIMIT-order admission, unsupported pending types, and excessive observation skew. Focused risk/runtime tests: **26 passed**; full Windows/Python 3.11 suite: **1727 passed, 0 failed, 0 errors**. Two pandas fixture warnings remain.
- Weighted score remains **51.75%**: verified broker-calibrated margin, non-limit pending risk, and representative broker/replay evidence remain unresolved.

## Follow-on — paper outcome lineage through decision bridge (2 December 2026)

- Paper performance and optional monetary valuation now preserve the source intent's `decision_id` and `scenario_id`. Explicit protective stop metadata is read from the nested operator metadata emitted by the review bridge, while ambiguous entry-trigger fields remain excluded.
- End-to-end bridge-shaped metadata → paper lifecycle → closed trade → monetary/R report tests: **17 passed**. Full suite: **1728 passed, 0 failed, 0 errors**; two pandas fixture warnings remain.
- The score remains **51.75%**. The tranche makes decision attribution possible in a read-only report but does not enable learning or claim source-verified valuation, representative paper operations, or out-of-sample evidence.

## Follow-on — candidate margin evidence binding (2 December 2026)

- Candidate margin input is now a versioned evidence object bound to instrument, side, account identity, currency, cutoff, source/snapshot ID and the sized candidate quantity. The shadow risk result carries evidence source and snapshot identifiers.
- Runtime wrapper is `runtime-candidate-risk-input/0.2.0`; stale, future, mismatched, or differently sized estimates fail closed. Focused risk/runtime tests: **30 passed**; full suite: **1730 passed, 0 failed, 0 errors**.
- Score remains **51.75%**: this validates structural binding but cannot independently authenticate broker origin or margin methodology. Broker/read-only operational evidence remains necessary.

## Follow-on — provider-neutral indicator evidence in shadow packet (2 December 2026)

- The canonical shadow CLI now accepts externally observed indicator evidence and preserves validated raw observations in the runtime packet. Cutoff, closed-bar, symbol and requested-timeframe mismatches fail closed; absent source coverage is INCOMPLETE.
- No proprietary output interpretation, adapter, scenario vote or decision/risk influence was introduced. Tests cover record validation, duplicate handling, rejected-payload preservation and runner JSON-to-runtime wiring. Focused group: **79 passed**; full suite: **1736 passed, 0 failed, 0 errors**.
- Weighted progress remains **51.75%**. Real exports, Pine/Python parity, and approval required by docs/17 §32.4 remain outstanding.

## Follow-on — chronological replay split isolation (2 December 2026)

- Replay Lab 0.5 validates manifest integrity and exact dataset binding, isolates each trade's replay to its assigned period end, and publishes metrics by declared TRAIN/VALIDATION/TEST role rather than one mixed metric.
- Tests demonstrate that a later-period target touch cannot close a TRAIN position and that tampered/mismatched split manifests are rejected. Focused suite: **15 passed**; full suite: **1738 passed, 0 failed, 0 errors**.
- Score remains **51.75%**; data-derived held-out validation and reviewed robustness evidence are still absent.

## Follow-on — reproducible Replay Lab CLI (2 December 2026)

- `miat-replay-lab` executes the complete local JSON workflow for versioned setups, candles, dataset metadata and optional bound split manifest; report writes atomically with a verifiable hash.
- CLI fixture runs a TRAIN/TEST report end-to-end and rejects duplicate-key JSON. Focused replay/CLI tests: **17 passed**; full suite **1740 passed, 0 failed, 0 errors**.
- Replay capability is now INTEGRATED. Updated weighted score: **54.15%**. No representative historical dataset or cost/research review was supplied, so the gate does not earn TESTED/OPERATIONAL credit.

## Follow-on — paper trade to immutable decision feedback (2 December 2026)

- Runtime packet and advisory perception include exact-ID paper-to-decision outcome linkage. Report and optional valuation hashes, source-report linkage, timestamps, instrument and required exact scenario ID are checked; native, monetary and R measures remain separate. Per-instrument analytics keep account currencies separate and suppress mean R when any linked trade is unvalued. The packet omission found in final integration review was fixed before publication.
- Focused bridge/performance/runtime tests: **62 passed**; full suite **1749 passed, 0 failed, 0 errors**, two pandas fixture warnings. No adaptive learning or durable decision-memory mutation occurs.
- At the pre-linkage checkpoint, the performance gate was PARTIAL. The then-current 52.90% score also corrected the former arithmetic inconsistency where PARTIAL performance had been credited at 50% despite the published state rule of 25%; the later score update below supersedes it.

## Follow-on — PDF manifest integrity audit (2 December 2026)

- `pdf-corpus-audit` now validates the canonical manifest digest, duplicate JSON keys, document IDs/content hashes, document/page counts, extraction/OCR status consistency and the planned corpus count. Altered or malformed manifests return BLOCKED; valid but incomplete coverage remains an explicit report.
- The CLI can save a machine-readable audit report. Focused PDF/CLI tests: **77 passed**; full suite **1752 passed, 0 failed, 0 errors**, two pandas fixture warnings. No PDF documents were present or ingested; the knowledge gate and score remain unchanged.

## Follow-on — offline PDF batch-ingestion CLI (2 December 2026)

- Added `miat-ingest-pdf-corpus` as the supported entry point for the existing offline extractor. It produces the manifest, page chunks and explicit OCR queue, and exits nonzero when the batch has gaps.
- A synthetic PDF reader test covers CLI-to-ingestion-to-audit wiring. Focused PDF tests: **11 passed**; full suite **1753 passed, 0 failed, 0 errors**, two pandas fixture warnings. The optional `pypdf` package and real 86-document corpus are absent; no real extraction is claimed and the knowledge gate remains PARTIAL.

## Follow-on — page-cited search over ingested PDF chunks (2 December 2026)

- Added `miat-search-pdf-corpus` over the exact `chunks.jsonl` output from batch ingestion. Results preserve page range, document hash and `UNREVIEWED` status; lexical matches are not interpreted as reviewed knowledge or signals.
- Tested the synthetic corpus end-to-end from ingestion through search and citation. Focused PDF/retrieval tests: **9 passed**; full suite **1754 passed, 0 failed, 0 errors**, two pandas fixture warnings. Real PDF/OCR/review remains unverified; weighted progress remains **52.90%**.

## Scoring update — paper performance gate (2 December 2026)

- Re-read the execution and order-intent event stores, performance reconstruction and runtime call sites. Closed paper outcomes already reside in immutable hash-chain journals; exact decision/scenario linkage, cutoff/hash reconciliation and per-instrument feedback analytics now connect that record to the shadow runtime.
- Performance advances from PARTIAL to INTEGRATED (55%). The 5-point gate adds 1.50 weighted points; total is **54.40%**. No representative source-backed paper run exists, so the gate does not receive TESTED or OPERATIONAL credit.

## Follow-on — final packet integrity verification (2 December 2026)

- Final completion audit now recomputes the canonical packet hash and compares it with the claim instead of accepting any 64-character string. The packet-to-risk-review workflow reseals the enriched packet after attaching its risk result.
- Added tamper detection and a complete shadow-review workflow regression that reaches archive verification with a valid resealed packet.
- Full Windows/Python 3.11 suite: **1720 passed, 0 failed, 0 errors** (`PYTHONPATH=.;src pytest -q`). Two pandas test-fixture `FutureWarning`s remain. Progress remains **51.75%**; this strengthens audit integrity without claiming real market or operational evidence.

## Follow-on — NO-TRADE and missed-opportunity journal (2 December 2026)

- Replaced the identity-only append record with schema validation, closed-window retrospective review validation, session linkage, append sequence and a hash chain. Reads verify integrity and can reconstruct only episodes both observed and persisted by a specified cutoff.
- Added `miat-no-trade-episodes` record/list/verify commands. Unknown/duplicate JSON keys, nonfinite constants, tampered rows, duplicate IDs and regressive ledger timestamps are rejected.
- Full suite: **1724 passed, 0 failed, 0 errors**. The ledger supports retrospective no-trade review without inferring trades, calculating hypothetical P&L or changing methodology rules. Progress remains **51.75%** because the system still lacks empirical counterfactual data and verified linkage to paper outcomes.

## Follow-on — paper performance in the shadow runtime (2 December 2026)

- Added optional `--paper-orders-db` and `--paper-execution-journal-db` inputs to the shadow runner. The existing paper performance builder now reconstructs at the cycle cutoff using existing SQLite files in read-only/query-only mode and places the result in the runtime packet and local advisory evidence.
- Missing databases, half-configured pairs, absent tables and reconstruction/reconciliation errors are visible as BLOCKED or NOT_CONFIGURED; partial metrics are never presented as a completed report.
- Focused runtime/paper integration tests passed (**77**, then **52** across overlapping groups). Full suite: **1725 passed, 0 failed, 0 errors**. Progress remains **51.75%**: this wires paper results into runtime review, but no real historical paper replay, broker-calibrated simulation or feedback-driven learning has passed acceptance.

## Aggiornamento paper exit lifecycle — 2 dicembre 2026
HEAD di base per la tranche successiva: `80a463a8da2c299280aa2d97d9b2a5ffff3932fe`. Paper exits sono hash-chained, parziali/totali, recovery-aware e sottratti dall'exposure. Il report cutoff-aware è stato integrato in `miat-paper-execution performance`; resta denominato in prezzo×quantità nativi. Full suite aggiornata dopo le correzioni di questa tranche: 1613 PASS, 87 FAIL, 0 ERROR. No broker/live.

## Risk and replay evidence-state update (2 December 2026)

- Ran a combined focused risk/replay regression group: **102 passed**. Risk coverage includes cutoff/evidence binding, candidate and portfolio stop-risk, pending LIMIT orders, cumulative margin and daily-loss reservations, portfolio vetoes, and fail-closed invalid evidence. Replay coverage includes point-in-time exclusion, exact dataset fingerprints, costs, chronological split isolation, preflight freshness, deterministic reports and held-out diagnostic contracts.
- The documented scoring scale places passing contracts/negative paths at TESTED; source-backed representative operation is OPERATIONAL. Risk and Replay advance from INTEGRATED to TESTED, moving the weighted score to **63.00%**.
- This does not resolve risk evidence authentication, unsupported non-LIMIT pending orders, broker-cost calibration, or the absence of a representative historical dataset and reviewed robustness report. Latest full-suite evidence from the prior code checkpoint is **1786 passed, 0 failed, 0 errors**; this tranche changed documentation only.

## Knowledge ingestion and retrieval evidence-state update (2 December 2026)

- Ran the focused PDF/knowledge group: **28 passed** across registry, ingestion, OCR queue, manifest coverage/hash audit, local page indexing, cited retrieval and cutoff-aware knowledge filtering. A synthetic PDF fixture is exercised end-to-end from extraction to page/document-hash citation; unreviewed content remains explicitly labeled `UNREVIEWED`.
- The Knowledge source ingestion and evidence grounding gate advances from PARTIAL to TESTED, moving the score to **68.00%**. The wider Local AI supervision and knowledge capability remains PARTIAL because these tests do not establish semantic citation quality or content coverage of the actual corpus.
- The user's 86 PDFs were not accessible in this workspace and were not processed. No source claim, methodology definition, or strategy rule was inferred from fixtures. Methodology coverage remains PARTIAL.

## Runtime scheduler and operations evidence-state update (2 December 2026)

- Added `runtime-scheduler run` to launch periodic shadow batches with a minimum interval, scheduler-wide process lock, append-only hash-chained cycle journal, per-cycle checkpoint/report directories and `runtime-scheduler verify`. If the supervisor process is interrupted after a cycle starts, its next launch reuses the same cycle ID and cutoff and resumes the same batch checkpoint when present.
- Cycle failures write a durable local alert and flow through the existing per-symbol incident ledger. The scheduler calls `runtime-shadow-batch` via a separate Python process; all emitted artifacts preserve `execution_authorized=false`, `order_submission_allowed=false`, and `live_trading_enabled=false`.
- Focused operations group: **20 passed**. Full Windows/Python 3.11 suite: **1791 passed, 0 failed, 0 errors**, two existing pandas fixture warnings. Operations advances to TESTED, bringing weighted progress to **70.00%**.
- This validates contract behavior, not an installed service or external notification. No Windows task was installed; no representative broker/feed-backed periodic run occurred. The user can start it explicitly with the runbook command and stop/restart it to exercise recovery.

## Local AI transport hardening update (3 December 2026)

- The second Ollama-compatible adapter used by `operational_review_cycle` now rejects non-loopback hosts/paths, bypasses environment proxies, disables redirects, enforces finite positive timeouts, caps response reads at 8 MiB, and rejects duplicate-key/non-standard JSON. Evidence references must be present in the request's allowed evidence-ID set.
- Focused adapter/output/operational review tests: **25 passed**; latest full Windows/Python 3.11 suite after output-contract alignment and deduplicated context: **1821 passed, 0 failed, 0 errors**, two existing pandas fixture warnings. No weighted credit is added: local model transport is TESTED, while the combined PDF grounding/methodology capability remains PARTIAL until source-grounded corpus review, semantic citation quality and representative repeated-cycle performance are demonstrated.
- Ollama 0.40.19 was installed through Ollama's official PowerShell installer after verifying its Authenticode signature (Ollama Inc.); its loopback API returned version 0.40.19. `qwen2.5:7b` was downloaded and loaded successfully.
- Actual `operational_review_cycle` smoke with a deliberately empty synthetic market evidence pack returned `RESPONSE_RECEIVED` and `VALIDATED_REVIEW_ONLY`; the model listed missing information and a no-trade condition, cited no nonexistent source, and all execution/order/live flags stayed false. The cycle classified the input `LIMITED`.
- The runtime smoke proves installation and schema transport on one synthetic prompt, not semantic quality across real evidence, stable CPU performance, PDF corpus coverage, or research/replay skill. The 86 PDFs remain unavailable; no weighted gate credit is added.
- Fed/BEA snapshots were persisted locally (15/51 articles); BLS remains HTTP 403. Qwen cited one real BEA story with its point-in-time first-seen ID in an isolated review-only pass. A broader cycle initially omitted required fields and was rejected; after removing duplicate conflicting brief structures, a Qwen cycle citing three news IDs passed the same validator. Schema reliability across other prompts and repeated cycles remains an open target.
