# A347 — Causal evidence momentum and swing ordering

- Short-window momentum now uses the filtered causal feature sequence rather than the raw full feature list, preventing future-row leakage when the evaluation cutoff precedes the last supplied row.
- Swing observations are filtered to cutoff, invalid timestamp entries are ignored and remaining swings sorted by availability timestamp before structure comparison.
- Added regression tests for future-row momentum contamination and malformed swing timestamps. Tests not executed in this remote editing environment.
- Review-only flags remain false.
