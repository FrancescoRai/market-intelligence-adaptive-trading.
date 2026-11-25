# A-120 — Replay Lab ordering integrity and duplicate protection

Date: 2026-11-25

## Change
- Replay Lab now rejects repeated setup identifiers in one batch, avoiding duplicate evaluation of the same keyed setup and ambiguous result identity.
- Closed replay outcomes are ordered by parsed timezone-aware timestamps normalized to UTC before aggregate metrics are calculated. This avoids lexical ordering errors when timestamps use different UTC offsets.
- Replay schema version advances to `replay-lab/0.3`.

## Validation
- Regression test added for duplicate setup IDs.
- Existing replay-batch regression updated for schema v0.3.
- Tests authored, NOT EXECUTED. Runtime, backtest, broker and MT5 verification remain NOT VERIFIED.
- This change does not modify stop-first OHLC ambiguity handling, cost assumptions, or trading authorization (false).
