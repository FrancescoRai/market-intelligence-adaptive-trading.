# System Capability Completion Blueprint — beyond signal bots

## Intended product
A continuously operated, request-driven and scheduled Market Intelligence and Adaptive Trading System (MIATS), supporting read-only research, deterministic reviews, forecast/outcome measurement, portfolio-risk review and ultimately guarded execution. Its decision logic is methodology-neutral and opportunity-driven; no single pattern, methodology or timeframe is mandatory.

## Operational modes
1. **On-demand market review:** user requests a current assessment; capture a frozen timestamped snapshot, assess coverage/freshness, compose evidence and scenarios, forecast outcomes, risk context, and produce a concise decision report including abstention.
2. **Scheduled daily review:** pre-session and end-of-day report, session/level/context changes, scenario updates, event risk and carryover.
3. **Event surveillance:** monitor a source-verified calendar, track event revisions/cancellations, prepare horizon-specific hypotheses and alternative scenarios, then post-release capture and outcome evaluation. Never treat forecasts of future news as facts.
4. **Long-horizon outlook:** weeks/months, based on verified calendars and series, conditional macro/intermarket scenarios and explicitly bounded uncertainty.
5. **Research/replay:** evaluate methodology hypotheses, scenario definitions and forecast quality with causal splits, costs and regime stratification.
6. **Paper:** live market data but simulated orders, independent position reconciliation, latency/spread/slippage/cost model and append-only journal.
7. **Guarded live (future):** strictly opt-in, broker/account identity checks, kill switches, capped exposure, independent execution/risk gates and rollback. Disabled until evidence and operator authorization.

## Core workflow
Input snapshots -> data/temporal-quality gates -> context synthesis (structure, technical, quantitative, volatility, liquidity, sessions, macro, intermarket, positioning, sentiment, news) -> competing hypotheses -> scenario lifecycle (trigger, invalidation, expiry, dependencies) -> measurable forecast ledger -> decision/abstention -> portfolio admission/risk -> simulation -> outcome attribution -> statistical review.

## Research/methodology intelligence
Knowledge from supplied PDFs and curated sources must be normalized into source/version/page, claims, concepts, method applicability, required data, temporal/causal constraints, evidence, invalidation, known failure modes and causal tests. Treat institutional/IPDA descriptions and methodology narratives as hypotheses/heuristics, not established facts about market participants. Use source-backed evidence; distinguish observation, interpretation, hypothesis, forecast and action.

## Intelligence requirements
- Macro: scheduled events and official source calendars, actual/forecast/previous, revisions, surprise (when data are reliable), central-bank communication and cross-market reaction; maintain source-time and revision history.
- News/geopolitics: source provenance, event entity/topic, reliability, novelty, impact horizon, market transmission hypotheses, and monitoring—not sentiment scores alone.
- Intermarket: instrument-specific relationships, historical stability and causal/out-of-sample tests; avoid fixed correlations.
- Positioning/derivatives: data limitations, delayed publication and point-in-time snapshots; separate data observation from interpretation.
- Technical/structural: methodology-neutral synthesis of price structure, liquidity, profile, VWAP, support/resistance, volatility, sessions and contextual indicator observations.

## Forecast discipline
Every forecast records issued time, information cutoff, instrument, target/horizon, conditional hypothesis, measurable outcome, evaluation rule fixed before horizon, evidence fingerprint and status. Evaluate calibration where probability is justified, directional accuracy, forecast error, R outcome where relevant, coverage, abstention quality, costs, sample sizes and regime. Do not manufacture probability/confidence from evidence counts.

## Decision and portfolio risk
A decision can be ENTER_CANDIDATE, WAIT, NO_TRADE, INVALIDATED or REVIEW_REQUIRED. Candidate admission requires quality/freshness, scenario conditions, forecast evaluation context, costs, instrument/broker constraints, portfolio exposure, correlations, concentration, margin, pending orders and protective risk controls. Incomplete data vetoes admission.

## System-wide completion gates
- G1: local MT5 collection and instrument mapping verified.
- G2: complete timestamped snapshot/context and market-review output demonstrated.
- G3: calendar/news/macro surveillance with point-in-time revision handling.
- G4: multi-methodology evidence integration and source library traceability.
- G5: scenario lifecycle and measurable forecast/outcome ledger.
- G6: portfolio risk admission with independent broker/account/position/order snapshots.
- G7: causal replay, cost model and out-of-sample reports.
- G8: paper loop and reconciliation sustained across operational cycles.
- G9: monitoring, alerting, daily review and request-driven reports.
- G10: controlled execution gate, kill switch, bounded permissions and operator-approved staged deployment.

All gates require artifacts, reproducible tests and runtime evidence. A source file or test authored is not gate completion. Gate status must not be self-approved by generated evidence.
