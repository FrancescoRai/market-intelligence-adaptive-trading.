# A411 — Decision Research Runtime & Causal Source Integrity

**Date:** 28 November 2026  
**Branch:** `main`  
**Status:** implementation committed; tests authored/updated but NOT executed; local PC validation pending.

## Starting point and repository position

The live repository already contains documentation/work through A410. A387 is not the current repository head: A388–A409 add the scenario/decision research utilities, while A410 records the repository-wide completion audit. The prior handoff file had stopped at A375 and was therefore materially stale.

A411 continues from the actual current `main` state rather than treating A387 as the latest source of truth.

## Runtime integration

Added `src/market_intelligence/decision_research_runtime.py` as a read-only composer for the A396–A409 research artefacts. The canonical shadow cycle now computes it after the decision/admission and persistence gates, puts it in the runtime packet, and exposes it to local agent perception.

The composed artefacts include:
- scenario alternative comparison and duplicate detection;
- cross-timeframe directional consistency;
- decision stability and regime transition summaries;
- veto-reason rollup and decision traceability index;
- decision/outcome feedback bridge;
- append-only decision revision history;
- abstention review against subsequent market observations;
- event-window overlap analysis;
- evidence-source degradation incidents;
- deterministic research issue prioritization;
- structured research feedback packet.

These outputs are explicitly descriptive/research-only. They do not feed candidate ranking, classification, risk limits, admission gates, execution or learning updates. The local reasoner may inspect them but remains advisory-only.

## Decision Memory replay revisions

`decision_memory.py` now supports a separate append-only revision ledger:
- a conflict with an existing decision ID does not overwrite the original record;
- the proposed new assessment is captured as a revision event;
- previous and proposed canonical payload hashes are verified against the actual parent and snapshot;
- parent decision, instrument and forecast links are checked;
- duplicate-key and non-standard JSON constants are rejected;
- revisions are read back and integrity-checked after persistence.

The runtime bridge records a revision event when a replay attempts to write different content under an existing decision ID. The original decision remains unchanged.

## Abstention and reference-price causality

Decision Memory can now retain a causal reference for `NO_TRADE`, `WATCH`, `DEFER` and other decisions with no selected scenario, using the latest context bar satisfying:

```
bar_time <= available_at <= information_cutoff <= decision_at
```

The same tuple is required for new decision records whenever a reference price is supplied. Legacy records without `reference_bar_time` remain loadable without rewriting their original payload/timestamp strings.

Selected-scenario evidence follows the same ordering. The reference bar timestamp, its source availability and the reference price are persisted together.

## Market evidence, scenarios and structural pivots

Causal filtering is aligned across:
- market evidence fusion;
- conditional scenario generation;
- selected-scenario reference extraction;
- structure swing classification and break detection;
- OHLC quality and continuity validation.

Feature rows require `bar_time <= available_at <= cutoff`. Swing observations require `pivot_time <= confirmed_at/available_at <= cutoff`. Timestamp-naive bars are rejected at the base OHLC quality/continuity validators, not only by the main runtime preflight.

The market evidence timeframe diagnostics now expose the selected `reference_price`, `reference_bar_time` and `available_at` so consumers can trace the exact observation used.

## Event and duplicate diagnostics

The event overlap detector retains upcoming intervals at the current cutoff, normalizes timezone offsets before comparing them, marks currently-active overlaps and rejects naive/invalid runtime intervals. The event-risk engine supplies explicit interval boundaries.

Scenario duplicate detection now excludes malformed/non-canonical fingerprint inputs with a diagnostic reason instead of crashing the complete research packet.

## Test coverage changes

Authored/updated regression coverage includes:
- revision write/read-back, parent/proposed digest mismatch and JSON envelope integrity;
- immutable parent preservation on replay conflict;
- legacy Decision Memory references and strict new reference tuples;
- abstention price anchor selection and future-bar exclusion;
- A396–A409 telemetry composition and its non-authorizing boundary;
- future/misordered scenario bars and structural pivots;
- timezone-naive OHLC quality/continuity rejection;
- event interval overlap, source provenance and duplicate-scenario malformed input.

**No tests were executed** in this work. This respects the project PC-validation constraint. No Windows runtime, local Ollama model, MT5 terminal, live source provider, replay batch or sustained paper cycle was certified.

## Safety boundary

`execution_authorized=False`, `order_submission_allowed=False` and `live_trading_enabled=False` remain mandatory. Research telemetry is not a strategy signal, forecast calibration, profitability claim, authorization or learning update.

## Next implementation program

The next work should move vertically toward completion:
1. Static source/entrypoint integrity review of the canonical runner and all installed CLI paths.
2. Finish scenario/forecast/outcome lifecycle contracts and multi-horizon attribution.
3. Close the remaining cross-domain input ingestion and source registry-to-runtime path without inventing provider data.
4. Integrate replay/archive/recovery and end-to-end shadow/paper report reconciliation.
5. Produce the PC-validation runbook and wait for actual Windows execution; tests are not to be run remotely in the meantime.
6. Only after the local evidence exists, evaluate whether any controlled paper execution adapter is ready. Live trading remains out of scope and disabled.


## Follow-up hardening after the A411 baseline

- Decision outcome attribution now rejects a decision whose declared information cutoff follows its decision timestamp, requires reference availability, validates optional bar-time ordering, and excludes duplicate OHLC timestamps rather than selecting an arbitrary close.
- Forecast outcome tracker advanced to `forecast-outcomes/0.2.0`: it requires `reference_bar_time <= source_available_at <= issued_at <= available_at <= as_of`; a missing or misordered timestamp cannot mature a forecast.
- Forecast horizons are evaluated only on closed bars. A bar close becomes observable at the next observed bar open, not at an assumed fixed-duration boundary. The forward evaluation window starts at forecast `available_at`, never at the older reference bar; bars formed before publication cannot contribute to the outcome. This preserves session gaps and prevents in-progress bars from being counted. Duplicate OHLC timestamps are excluded and reported.
- Saved forecast rollup uses strict JSON parsing (duplicate keys and non-standard numeric constants rejected); its regression fixtures now include explicit source availability/issuance and a next bar open.
- Structure primitives return stable empty schemas for empty input and validate timezone-aware, ordered pivot/confirmation times. Outcome and forecast tests were updated to reflect the new causal contracts.
- These are code/static changes only. Tests remain authored but NOT executed; no PC validation is claimed.
