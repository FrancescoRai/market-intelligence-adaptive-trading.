# A-216 — Decision / Forecast cross-ledger reconciliation

Added a read-only reconciliation report over Decision Memory and Forecast Ledger.

- Lists decisions and explicit forecast references, with linked outcome counts/statuses.
- Detects instrument mismatch, forecast timestamp after decision, and point-in-time cutoff mismatch.
- Reports forecasts not referenced by the selected decision set; this is not treated as an error.
- Missing forecast links are normally blocked at Decision Memory persistence/load validation; this layer preserves those protections rather than weakening them.
- The report does not mutate source records, authorize trades, or imply execution.

Tests authored, not executed.
