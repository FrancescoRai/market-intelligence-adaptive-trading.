# Functional tranche — causal feature expansion and scenario contracts

## Feature foundation
Expanded the quantitative feature pipeline with explicit next-observed-bar availability metadata, feature versioning, positive finite OHLC validation, candle anatomy (body/range, wick lengths, close location), returns, normalized range, directional efficiency, gap descriptors, and optional volume SMA/ratio. Swing events now expose availability metadata and feature version alongside confirmation.

## Scenario Engine
Added a reusable validator and scenario-set builder. It requires caller-provided hypothesis, trigger, invalidation, creation and expiration, validates evidence availability against an as-of cutoff, prevents duplicate IDs and instrument mismatch, normalizes timestamps, generates content hashes, preserves competing alternatives and explicitly sets execution_authorized=false. It does not invent levels, targets, probabilities or expiries.

## Regression tests
Tests authored for feature availability/warmup, bounds, validation, optional volume, scenario competing hypotheses, duplicate IDs, instrument mismatch, expiry, trigger/invalidation and future evidence. Not executed in a runtime during this session.

## Known limitations
- Feature availability is next-observed-bar rather than a universal exchange calendar model.
- Zero-range candle ratios are null.
- Directional efficiency is descriptive, not a regime classifier or prediction.
- Scenario hash is an integrity fingerprint for normalized scenario content, not a signed provenance guarantee.
- Risk and execution are intentionally not connected to scenario generation.
