# MIATS — Capability acceptance gates and weighted progress

Status as of 2 December 2026. This is a product-capability measure, not a financial-performance or trading-readiness claim.

## Scoring rule

MIATS completion is measured against the intended product domains in `docs/00_MASTER_ARCHITECTURE.md`, `docs/110_SYSTEM_COMPLETION_BUILD_PROGRAM.md`, `docs/111_END_TO_END_ACCEPTANCE_AND_RESEARCH_SPRINTS.md`, and `docs/116_SYSTEM_CAPABILITY_COMPLETION_BLUEPRINT.md`. The weights represent product scope and safety-critical importance, not code volume or estimated effort.

For each gate, score only evidence available in the repository and this Windows environment:

| State | Credit | Minimum evidence |
|---|---:|---|
| ABSENT | 0% | No usable implementation |
| PARTIAL | 25% | Some behavior exists; material contract or input is missing |
| IMPLEMENTED | 40% | Capability has a contract and implementation, but is not in the intended workflow |
| INTEGRATED | 55% | Connected to the intended runtime/CLI, but representative validation is missing |
| TESTED | 75% | Contract and negative-path tests pass in the available runtime |
| OPERATIONAL | 100% | Reproducible, representative, point-in-time run with source lineage, recovery and reviewed acceptance evidence |

Unexecuted authored tests do not earn TESTED credit. A failing full suite can still permit TESTED for an isolated gate only when its focused suite is green and the remaining failures are outside that gate and explicitly documented. A system-wide gate remains open while the full release acceptance suite is red.

## Weighted gates

| Gate | Weight | Acceptance boundary | Current state | Credit |
|---|---:|---|---|---:|
| Data acquisition, quality and PIT provenance | 14 | Read-only feed/snapshot, freshness, revisions, normalized instruments, reproducible as-of reconstruction | TESTED | 10.50 |
| Core Market Intelligence | 13 | Causal multi-timeframe state, features, regimes, evidence and competing market explanations in canonical runtime | TESTED | 9.75 |
| Knowledge source ingestion and evidence grounding | 10 | Source identity/hash, page coverage/OCR, reviewed knowledge records with page citations and retrieval | TESTED | 7.50 |
| Methodology coverage and pre-adapter governance | 10 | Source-backed formal definitions, dependency/overlap control, transferability and causal evidence before adapters | PARTIAL | 2.50 |
| Scenario, forecast, decision and no-trade lifecycle | 12 | Frozen alternatives, explicit outcome rules, revisions/invalidations and point-in-time quality results | TESTED | 9.00 |
| Deterministic portfolio risk and admission | 12 | Complete exposure, pending risk, stop-risk, policy, margin/loss limits and portfolio veto with verified inputs | TESTED | 9.00 |
| Paper execution and position lifecycle | 10 | Intent→fill→position→partial/full exit→costs→recovery→exposure reconciliation in causal replay | TESTED | 7.50 |
| Causal replay and out-of-sample research | 8 | Versioned datasets, costs, chronological splits, leakage tests, held-out report and robustness review | TESTED | 6.00 |
| Performance, forecast feedback and learning | 5 | Reconciled outcomes feed per-instrument analytics and immutable memory; monetary valuation and R denominators verified | TESTED | 3.75 |
| Runtime operations, monitoring and recovery | 4 | Scheduled/restartable cycles, alerts/incidents, durable state and operational runbook | TESTED | 3.00 |
| Governance and safety boundaries | 2 | AI advisory boundary, deterministic veto, audit lineage, no live routing and explicit future authorization gate | TESTED | 1.50 |
| **Total** | **100** |  |  | **70.00%** |

Current points: sum(weight × state credit), using the scoring rule above. A gate counts only once at its current acceptance state. The prior 54.15% table assigned 50% credit to a PARTIAL performance gate despite the defined 25% PARTIAL credit; that arithmetic was first corrected to 52.90%. The paper outcome journal, exact immutable-decision linkage, cutoff/hash reconciliation and per-instrument analytics moved the performance gate to INTEGRATED (55%). The focused paper execution/performance/feedback contract group now passes positive and negative-path tests, so it advances to TESTED (75%), adding 1 weighted point. No representative source-backed paper run is available, so OPERATIONAL credit is not claimed. No points are awarded for duplicate modules, document count, authored-but-unrun tests, or live trading being absent by design. The 70% capability target is now met at the TESTED-contract level; source-backed operational acceptance remains open and this is not trading readiness.

The score is intentionally conservative and provisional: weights are derived from the accepted architecture/work-package domains, while state assignment can change as new test/runtime evidence is reviewed. Revisions must be explained in this document with evidence and date; never change weights merely to make the percentage cross a target.

## Scoring update — Knowledge ingestion and retrieval contracts (2 December 2026)

- The PDF registry/ingestion, coverage audit, OCR queue, local page index, citation-bearing search, and cutoff-aware retrieval contracts pass **28 focused tests**. End-to-end synthetic PDF fixtures exercise extraction through page/hash citation and preserve `UNREVIEWED` state; negative paths cover OCR gaps, incomplete/altered manifests, duplicate hashes, missing provenance, missing availability and future evidence.
- Knowledge ingestion advances from PARTIAL to TESTED, moving the weighted score from **63.00% to 68.00%**. This verifies the pipeline contract on synthetic fixtures only. The user's 86 PDFs were not available to this workspace and have not been ingested, OCR-processed, or reviewed; methodology content remains PARTIAL and no source claim is treated as an operational rule.

## Scoring update — Restartable runtime scheduler contracts (2 December 2026)

- Added `runtime-scheduler run` to launch periodic review-only batches, with a durable hash-chained cycle journal, scheduler lock, same-cutoff checkpoint resume after process interruption, per-cycle immutable reports, incident reconciliation and a local alert journal. `runtime-scheduler verify` audits journal integrity and pending cycles. No task was installed on the user's machine and no external alert channel was configured.
- Tests cover interruption/restart, cutoff and cycle identity reuse, failed-cycle alert persistence, journal tampering, CLI wiring and read-only safety flags. Focused operations group: **20 passed**; full Windows/Python 3.11 suite: **1791 passed, 0 failed, 0 errors**, two existing pandas fixture warnings.
- Runtime Operations advances from PARTIAL to TESTED (75%), moving the total from **68.00% to 70.00%**. No OPERATIONAL credit is claimed: a representative feed-backed scheduled run, external alert delivery and service installation remain unverified.

## Scoring update — Risk and replay contract suites (2 December 2026)

- The risk acceptance contracts now cover cutoff-coherent candidate and account inputs, supported pending LIMIT-order stop-risk, exact candidate stop-risk binding, cumulative portfolio stop-risk, projected-margin and daily-loss reservations, portfolio vetoes, and fail-closed handling for unsupported or inconsistent evidence. The combined focused risk/replay regression run passed **102 tests**.
- Replay contracts cover as-of evidence exclusion, deterministic content identity, immutable report writes, dataset fingerprint binding, cost integration, chronological partition isolation, freshness preflight and held-out diagnostic boundaries. The same focused run passed; full-suite release evidence remains **1786 passed, 0 failed, 0 errors** from the preceding code checkpoint.
- Risk and Replay advance from INTEGRATED to TESTED, moving the weighted score from **59.00% to 63.00%**. TESTED is contract evidence only: non-LIMIT pending orders still fail closed, account evidence is not independently authenticated, and no representative historical dataset or broker-calibrated held-out robustness result was produced. Those operational gaps remain open.

## Scoring update — Performance contract tests (2 December 2026)

- The acceptance scale defines TESTED as a capability whose contract and negative-path tests pass; representative source-backed operation is the separate OPERATIONAL threshold. The Performance gate was being held at INTEGRATED solely because that representative run was absent, which did not match the published scale.
- The focused paper execution/performance/feedback group passes **41 tests**, covering PIT valuation, FX/currency separation, R completeness, exact decision/scenario linkage, hash/source binding, tampering, duplicate intents and cutoff exclusions. Full suite: **1782 passed, 0 failed, 0 errors**, two pandas fixture warnings.
- Performance advances from INTEGRATED to TESTED (75%). Weighted progress is **59.00%**. Source-verified broker costs and representative paper/replay outcomes remain necessary for OPERATIONAL acceptance; this score change does not claim edge or readiness to trade.

## Runtime batch incident lifecycle integration (2 December 2026)

- `runtime-shadow-batch --incident-ledger` now records hash-chained per-symbol cycle failures and resolves them after a later successful cycle. Repeating the same batch is idempotent; portfolio risk vetoes are not treated as infrastructure incidents. `runtime-incidents verify` reports ledger integrity and active incidents.
- Added failure→retry recovery, duplicate reconciliation, ledger tampering, batch tampering and CLI coverage. Focused ops group: **11 passed**. Full suite: **1786 passed, 0 failed, 0 errors**, two existing pandas fixture warnings.
- Runtime Operations remains **PARTIAL** and score remains **59.00%**: persistent incident/recovery handling is now integrated, but an installed schedule/periodic runner and external alert delivery have not been implemented or exercised. No scheduler was installed on the user's machine.

## Evidence update — 2 December 2026

The original Windows/Python 3.11 checkpoint passed **1700 tests**; later tranche results below supersede its score and count. Two pandas fixture `FutureWarning`s remain and do not affect results. No realistic MT5/feed run, imported source-PDF corpus, representative historical market replay, or live trading was performed.

Follow-on paper valuation adds 3 tests and the suite was **1703 passed, 0 failed, 0 errors**. An additional tested extension computes per-instrument/side net R only when explicit protective-stop risk and cutoff-valid FX are available. Valuation remains an optional, operator-supplied review artifact; it does not change the weighted score because the performance/feedback gate also requires reconciled outcome feedback and independently verified inputs.

Runtime candidate-risk JSON now reconstructs typed snapshots and controls through the existing hash-verifying loaders, rather than passing plain mappings to a typed validator. Four contract tests were added. Unsupported optional controls and incomplete risk components remain fail-closed; risk capability score is unchanged. Current full suite: **1708 passed, 0 failed, 0 errors**.

Candidate risk runtime now binds quote freshness and identity to the decision cutoff, reads breaker state as of that cutoff, and excludes later daily-baseline/high-water records after verifying the persistent ledger. Added regression tests for future/stale quotes and post-cutoff ledger entries. Full suite: **1713 passed, 0 failed, 0 errors**. The risk gate remains PARTIAL because stop-risk admission still requires verified handling of pending-order risk, among other broker-operational evidence; no score increase is warranted.

The risk runtime now also requires a complete, fresh, identity-matched broker pending-order snapshot. At this checkpoint, non-empty pending-order stop-risk was unsupported and blocked; this limitation is superseded by the follow-on implementation below. Persistent risk ledgers also reject out-of-order appends to prevent historical reviews from contaminating current state. Latest full suite at that checkpoint: **1718 passed, 0 failed, 0 errors**.

Final completion auditing now recomputes packet hashes and detects content changes; the packet-to-risk-review workflow reseals its enriched output before audit. A complete workflow and tampering regression were added. Latest full suite: **1720 passed, 0 failed, 0 errors**. The weighted score remains **51.75%** because this improves evidence integrity, not a new product capability or representative operational validation.

NO-TRADE episode recording is now a verifiable append-only hash-chain journal with strict episode/review validation, cutoff-aware reconstruction, duplicate suppression and a local CLI. Closed-period counterfactual reviews must match the session and finish by the review timestamp; labels remain descriptive and cannot create hypothetical trades or update strategy rules. Tests cover tampering, temporal visibility and CLI use. Full suite: **1724 passed, 0 failed, 0 errors**. Weighted progress remains **51.75%**; actual paper/fill outcome linkage and retrospective research evidence are still absent.

Paper performance can now be supplied to the shadow runtime through explicit order-store and execution-journal paths. Both files are opened read-only/query-only, reconstructed at the cycle cutoff, and included in the packet and advisory context; missing, one-sided or inconsistent inputs are surfaced as NOT_CONFIGURED/BLOCKED. Full suite: **1725 passed, 0 failed, 0 errors**. The score remains **51.75%** because empirical paper replay, broker-calibrated costs and integration of paper outcomes into immutable decision feedback still require evidence.

## Follow-on — pending LIMIT-order risk and snapshot coherence (2 December 2026)

- Candidate-risk admission now computes aggregate stop-risk for explicitly evidenced BUY/SELL LIMIT orders using limit-to-protective-stop distance, remaining quantity, verified instrument tick-loss in account currency, unique order identity, source/snapshot provenance, and cutoff-valid timestamps. The pending-order amount is included with open-position and candidate risk against the aggregate cap.
- Non-limit order types remain fail-closed because gap and fill-price uncertainty are not bounded. Runtime controls now require numeric maximum age and observation-time skew across account, instrument, exposure, quote, and pending-order evidence; freshness labels alone are insufficient.
- Added negative coverage for unsupported order types and incoherent point-in-time snapshots. Focused risk/runtime tests: **26 passed**. Full Windows/Python 3.11 suite: **1727 passed, 0 failed, 0 errors** (`PYTHONPATH=.;src pytest -q`). Two pandas fixture `FutureWarning`s remain.
- Weighted progress remains **51.75%**. The deterministic risk gate is still PARTIAL: non-limit pending orders, verified broker-calibrated margin behavior, and representative operational evidence remain open. No execution authorization or live trading was added.

## Follow-on — paper outcome lineage through decision bridge (2 December 2026)

- Paper performance now preserves the immutable intent's `decision_id` and `scenario_id` on open/closed trade rows and monetary valuation results, enabling explicit downstream attribution without nearest-time inference.
- Protective-stop risk reads either the direct explicit `protective_stop_price` metadata or that same field inside the decision bridge's `operator_supplied_metadata`. It does not interpret `stop_price`/entry triggers as protective risk.
- Added end-to-end coverage from bridge-shaped nested metadata through paper fills, closed outcome reconstruction, monetary valuation and R, including exact decision/scenario lineage. Focused integration tests: **17 passed**. Full suite: **1728 passed, 0 failed, 0 errors** (`PYTHONPATH=.;src pytest -q`). Two pandas fixture `FutureWarning`s remain.
- Weighted progress remains **51.75%**: this repairs a traceability/data-path gap but does not yet constitute representative paper cycles, source-verified contract valuation, independent reconciliation, or feedback-driven learning.

## Follow-on — candidate margin evidence binding (2 December 2026)

- Runtime candidate margin input now uses versioned `broker-margin-estimate/0.1.0` evidence rather than a free-standing number. It binds amount/currency, instrument, side, quantity, account/broker/server identity, provenance, quality/freshness and observation/receipt timestamps to the candidate and decision cutoff.
- The estimate quantity must equal deterministically sized candidate volume. Runtime output retains the source and snapshot ID; stale, future, mismatched, invalid or differently sized estimates fail closed. Wrapper contract advanced to `runtime-candidate-risk-input/0.2.0`.
- Focused risk/runtime regressions: **30 passed**. Full suite: **1730 passed, 0 failed, 0 errors** (`PYTHONPATH=.;src pytest -q`). Two pandas fixture `FutureWarning`s remain.
- Weighted progress remains **51.75%**: the evidence contract and binding are tested, but the system cannot independently authenticate a broker source or validate its margin formula without representative broker evidence. Non-limit pending orders and operational acceptance also remain open.

## Follow-on — provider-neutral indicator evidence in shadow packet (2 December 2026)

- Added `--indicator-evidence-json` to the canonical shadow runner and attached validated, raw-preserving observations to the runtime packet. The gate checks closed-bar status, availability cutoff, symbol and requested timeframe; missing sources show INCOMPLETE, invalid records BLOCKED.
- Output remains evidence-only and does not flow into proprietary predicates, scenario ranking, candidate decisions, risk or execution. This is infrastructure permitted while the methodology pre-adapter gate remains closed.
- Indicator wrapper/contract and CLI tests: **79 passed** across the focused group. Full suite: **1736 passed, 0 failed, 0 errors** (`PYTHONPATH=.;src pytest -q`). Two pandas fixture warnings remain. Progress remains **51.75%**: no real TradingView exports or parity evidence were available.

## Follow-on — chronological replay split isolation (2 December 2026)

- Replay Lab 0.5 now requires a hash-valid split manifest bound to an exact fingerprint of setups, candles and dataset metadata; roles must include TRAIN and TEST, with optional VALIDATION, and periods must remain ordered and disjoint.
- Replay candles are truncated at the assigned split end. An earlier-period position can no longer consume future-period bars to close. Metrics are reported separately by split role; the report continues to state `validation_claim=NOT_ESTABLISHED`.
- Added leakage regression and manifest tamper/dataset mismatch checks. Focused replay suite: **15 passed**. Full suite: **1738 passed, 0 failed, 0 errors**. Score remains **51.75%** because no representative historical data, cost calibration or reviewed out-of-sample result was run.

## Follow-on — reproducible Replay Lab CLI (2 December 2026)

- Added `miat-replay-lab` for strict local setup/candle/metadata inputs, optional split manifest, atomic report output and report hash. The command invokes Replay Lab 0.5, including dataset binding and split-period candle truncation.
- CLI fixture executes an end-to-end train/test report; duplicate JSON keys are rejected and report hash is independently checked. Focused replay/CLI tests: **17 passed**. Full suite: **1740 passed, 0 failed, 0 errors**; two pandas fixture warnings remain.
- Replay gate moves from PARTIAL to INTEGRATED (55%) because the repeatable CLI workflow now connects dataset, cost, split, and report capabilities. Weighted progress is **54.15%**. It remains short of TESTED/OPERATIONAL acceptance: no representative historical dataset, broker-calibrated costs, or reviewed held-out robustness result has been supplied.

## Follow-on — paper trade to immutable decision feedback (2 December 2026)

- Runtime now joins cutoff-visible closed paper trades to immutable Decision Memory by exact `decision_id` and `scenario_id`, checks source performance report hash and instrument identity, and optionally links a monetary/R valuation only when its hash and source report hash match.
- Native price×quantity, account-currency PnL and R remain separate fields. Missing IDs, scenario/instrument conflicts, duplicate decisions, after-cutoff trades or tampered reports are not silently joined. The output is embedded in the shadow packet and advisory perception; no memory records, methodology, risk settings or learning are mutated.
- Added exact-link, conflict, duplicate-intent, tamper, cutoff and runner-input tests. Focused suite: **24 passed**. Full suite: **1746 passed, 0 failed, 0 errors**; two pandas fixture warnings remain. Performance gate remains PARTIAL because this does not append outcome feedback into durable immutable memory or demonstrate representative paper cycles.
- Scoring audit: PARTIAL performance credit corrected from 2.50 to 1.25 per the documented 25% state rule; weighted total is **52.90%** after the replay gate moved to INTEGRATED.

## Scoring update — paper outcomes integrated in runtime (2 December 2026)

- Source inspection confirms the reconciled paper outcomes are already stored in the separate append-only, hash-chained paper execution journal. They now link to immutable decision/scenario IDs and feed per-instrument analytics in the runtime packet.
- At this historical checkpoint Performance was INTEGRATED (55%) and total was 54.40%. The later contract-test scoring correction is recorded above: Performance is now TESTED; a representative source-backed paper run remains necessary for OPERATIONAL.

## Current evidence and limitations

## Runtime cross-asset review integration (2 December 2026)

- `runtime-shadow-batch` now retains bounded, cutoff-checked close observations per timeframe in each runtime packet, then builds an aligned-return correlation review across instruments.
- Only instruments whose market decision is `TRADE_CANDIDATE`, whose candidate risk review is `PASS_FOR_SHADOW_REVIEW`, and whose opportunity/risk evidence matches the exact batch cutoff enter the review universe. Correlation uses exact shared bar timestamps; missing/short/constant or tampered series defer selection.
- The persisted batch hash is verified before enrichment and resealed after the review is attached. The CLI reports cross-asset review status and eligible candidate count. The output is a review shortlist only; it does not calculate complete portfolio admission, authorize orders, or enable live trading.
- Added positive and fail-closed tests for aligned return evidence, post-cutoff/invalid closes, risk rejection, cutoff and instrument identity mismatch, series tampering, batch tampering, CLI controls and content-addressed persistence. Focused bridge/batch suite: **8 passed**. Full suite: **1760 passed, 0 failed, 0 errors**, two existing pandas fixture `FutureWarning`s.
- The cross-asset capability is now runtime-integrated, but the weighted deterministic portfolio risk/admission gate remains **PARTIAL** and the total remains **54.40%**. Verified broker/account exposure, pending/reserved risk aggregation, margin/loss limits and representative operational evidence are still required; this integration is not evidence to raise that gate.

## Restartable shadow batch operations (2 December 2026)

- `runtime-shadow-batch --checkpoint <file>` now writes an atomic hash-verified checkpoint after each instrument. `--resume` requires the same explicit cutoff, ordered symbol list and timeframe list; completed packet content is hash-checked and reused, failed symbols are retried, and the CLI holds a persistent OS lock for that checkpoint.
- Added recovery, tamper/request-mismatch and end-to-end CLI resume tests plus a local operations runbook. The CLI test confirms completed cycles are reused and the final content hash remains identical. Focused batch/CLI/review suite: **15 passed**. Full suite: **1764 passed, 0 failed, 0 errors**, two existing pandas fixture warnings.
- Runtime operations remains **PARTIAL** and the weighted total **54.40%**: this establishes restartable batch execution, but automated scheduling and an integrated incident/alert lifecycle have not yet passed acceptance. A crash between a symbol cycle and checkpoint replacement can cause that shadow cycle to run again; the checkpoint is progress state, not the immutable final report.

## Runtime portfolio stop-risk integration (2 December 2026)

- The runtime batch accepts a cutoff-bound portfolio-risk review envelope and connects risk-passed candidate packets to the existing portfolio shortlist/budget pipeline. Candidate proposed risk must equal that packet's deterministic `estimated_loss_at_candidate`; account currency and account snapshot ID must match the candidate sizing record. The account scope, source/time/age, equity, existing risk and total limit must be coherent across selected candidates.
- Selected stop-risk is reserved in shortlist order. A candidate that breaches the remaining aggregate budget is blocked and does not reserve risk. Optional contract exposure evidence gates pending paper/broker orders, open positions, marks, contract specs and FX; an absent account gate leaves results `REVIEW_ONLY`.
- Added runtime CLI path coverage, full account-exposure gate coverage, cumulative-budget regression, stale/mixed-snapshot rejection, JSON duplicate-key rejection and stop-risk understatement rejection. Focused portfolio/runtime group: **29 passed**. Full suite: **1775 passed, 0 failed, 0 errors**, two existing pandas fixture warnings.
- The deterministic portfolio risk gate moves from PARTIAL to INTEGRATED (55%) because the shortlist, stop-risk budget and optional account exposure veto are now connected through the shadow-batch CLI. Weighted progress is **58.00%**. This does not claim complete admission: aggregate projected margin and daily-loss reservations across the full candidate set, independently authenticated inputs, and representative source-backed runs remain open. No orders are created or submitted.

## Runtime aggregate projected-margin reservation (2 December 2026)

- Candidate risk packets now preserve their projected-margin policy. The runtime shortlist binds each candidate's passing estimate to the portfolio snapshot and checks shared account currency, current-margin/free-margin baseline, evidence source and calculation basis before aggregation.
- Candidate margin is reserved in shortlist order together with stop-risk. Each subsequent candidate is checked against the remaining free-margin and margin-level policy. Missing, inconsistent or tampered margin evidence fails closed; blocked candidates reserve neither resource. Output remains review-only.
- Added cumulative margin and missing-evidence regressions; full Windows/Python 3.11 suite: **1777 passed, 0 failed, 0 errors**, two existing pandas fixture `FutureWarning`s.
- Weighted progress remains **58.00%**. This closes the projected-margin aggregation gap for configured candidate estimates but does not authenticate caller-supplied evidence. Representative source-backed operation, broad account-state validation and other PARTIAL gates remain open. No live trading or order submission.

## Runtime daily-loss reservation across the shortlist (2 December 2026)

- Candidate risk packets retain the configured daily-loss policy. For selected candidates, baseline/current equity, session date, current snapshot, account currency, policy and the exact candidate stop-risk are checked before aggregation.
- The pipeline computes existing session loss from the common baseline and sequentially reserves proposed stop-risk against the lower of the fractional and absolute daily-loss caps. A candidate that breaches the cap is blocked and consumes neither daily-loss, stop-risk, nor projected-margin reservation. Mixed baselines, missing evidence and inconsistent policy fail closed.
- Added cumulative daily-loss and mixed-baseline regressions; full suite evidence is recorded in the capability status and handoff.
- Weighted progress remains **58.00%**. These controls still depend on caller-provided, unauthenticated account evidence; no representative source-backed paper/replay operation is available. Other partial gates remain. No live trading or order submission.

## NO-TRADE retrospective grounding hardening (2 December 2026)

- Aligned the no-trade episode validator and alternative-methodology matrix with the documented rule that a descriptive positive/mixed conclusion needs a frozen rule card, unique evidence references and observations. Without these, only `NOT_TESTABLE` can be recorded.
- Added negative tests for unsupported positive outcomes and a positive test for a properly grounded closed review. Focused no-trade/methodology group: **15 passed**.
- Weighted progress remains **58.00%**: identifiers and observations are still caller-supplied, the cited source content is not authenticated, and no market-data-derived counterfactual review was run. No hypothetical P&L or strategy learning is inferred.

- Paper lifecycle includes deterministic entry/exit fills, partial exits, explicit OHLC ambiguity behavior, append-only event hashes, recovery and exposure subtraction. No historical market replay or broker-calibrated liquidity test has passed.
- Paper performance reconstructs as-of outcomes in `native_price_times_quantity`. An optional CLI section accepts explicit P&L currency/multiplier specs and FX snapshots, values each exit leg at its own timestamp, and withholds account-currency aggregates when any required conversion is missing/stale. Optional per-instrument/side net R uses gross protective-stop distance as its denominator and is blocked when stop risk or entry-time FX is missing. It is not edge evidence.
- The full test suite passes in this environment; this is contract regression evidence, not a representative live-data or strategy acceptance run.
- The 86 source PDFs are indexed by filename only until their bytes can be imported into the local ingestion path; ChatGPT project attachments are not automatically accessible to repository code.
- No live trading or broker order submission contributes to completion credit in the current project phase.

## Review process for future tranches

For each tranche: identify the architectural gate and source contract; inspect existing implementations/call sites; implement integrated behavior; add and execute focused causal/negative tests; run the full suite when practical; inspect the diff; update the affected gate's evidence/state; then commit directly to `main` as the repository workflow requires. Any change to a contract or score must be traceable to code, a passing test, or a reproducible runtime artifact.
