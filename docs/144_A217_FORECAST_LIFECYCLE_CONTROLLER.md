# A-217 — Forecast Lifecycle Controller

A controller coordinates explicit outcome jobs across the forecast lifecycle:
- input validation and duplicate prevention;
- mature-horizon and evaluation cutoff guards;
- immutable outcome batch persistence;
- resumable local controller state, keyed by normalized input fingerprint;
- post-run lifecycle and Decision/Forecast reconciliation views.

The controller is local-input driven (CSV) and does not acquire market data, execute trades, calculate P&L, or authorize execution. State checkpoints do not form a transaction with the immutable ledger. Test authored, not executed.
