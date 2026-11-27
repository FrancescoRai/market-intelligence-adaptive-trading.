# A311 — Integrated Intelligence Audit CLI

## Delivery
Registered `miat intelligence-audit-suite` to invoke the A310 read-only audit composite from the local CLI. It reads the forecast ledger and Decision Memory from the configured data directory, optionally accepts scenario lifecycle evaluations, and persists a content-addressed report.

## Usage
```bash
miat intelligence-audit-suite --symbol EURUSD
miat intelligence-audit-suite --symbol EURUSD --as-of 2026-11-27T20:00:00Z --scenario-evaluations scenario-evaluations.json
miat intelligence-audit-suite --symbol EURUSD --output audit.json
```

Optional input is either a JSON array or object with an `evaluations` array. Default output is under `data/intelligence_audits/<symbol>/<suite_hash>.json`. Existing content at the same target is never silently overwritten; hash collisions fail closed.

## Safety and limitations
- Read-only audit; it does not fetch market data, mutate ledgers, generate forecasts, or submit orders.
- Missing scenario evaluations remain explicitly NOT_SUPPLIED.
- Live trading, execution authorization, and order submission are false.
- Regression tests authored; runtime and tests not executed in this environment.
