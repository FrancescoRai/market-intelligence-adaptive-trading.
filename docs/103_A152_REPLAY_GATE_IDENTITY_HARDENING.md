# A-152 — Replay gate identity hardening

Date: 2026-11-26

## Scope
Static implementation via GitHub API. The gated replay entrypoint now checks identity metadata before running preflight:
- When dataset frames carry timeframe metadata, it must be homogeneous and match the requested gate timeframe.
- If setup timeframe is declared, it must match the gate timeframe.
- If setup symbol is declared, dataset must carry symbol metadata and be homogeneous and match it.
- Missing or mismatched identity is fail-closed.

## Regression tests
Added tests for setup symbol mismatch, frame timeframe mismatch, and setup timeframe mismatch in tests/test_replay_gate.py.

## Status
IMPLEMENTED; tests authored. NOT EXECUTED. Runtime, Windows, MT5 and backtest are NOT VERIFIED. The check is conditional on setup symbol/timeframe fields where those setup identity declarations are optional in existing contracts.

## Commit
Code: 801c17fc70625f71fb0fb06c3332c137be36d60f
Tests: 43256435ca64c8791e52814a42db59da4a0961e
