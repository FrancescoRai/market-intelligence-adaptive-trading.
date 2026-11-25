# A-099 — Risk review envelope

- Added a fail-closed composition step consuming assessment classification, candidate sizing status, portfolio risk status and daily loss guard status.
- All four gates must pass to return `RISK_REVIEW_READY`; otherwise the result is `BLOCKED` with reason codes.
- Output carries candidate volume/risk and risk diagnostics as strings, but explicitly `execution=NOT_AUTHORIZED`.
- The envelope is an integration primitive only: it does not obtain snapshots, enforce persistent kill switches, authorize orders, or call MT5.
- Tests authored, NOT EXECUTED.
