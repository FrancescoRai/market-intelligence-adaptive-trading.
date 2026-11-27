# A337 — Hardening coverage requirements in offline intelligence gates

## Changes beyond A336
- Freshness now requires the complete default review set M15/H1/H4/D1, rather than silently treating only discovered timeframes as required.
- Missing default timeframe explicitly adds REQUIRED_TIMEFRAME_MISSING.
- Malformed scenario payloads fail closed rather than throwing during candidate construction.
- Quality gate requires provenance, timestamp quality, schema validity and adequate coverage for each assessed timeframe.
- Independent-source checkbox remains false for local Parquet and is not misrepresented as external confirmation.
- Added tests for absent D1, malformed scenarios and inadequate feature coverage.

## Safety and limitations
Risk remains NOT_ASSESSED and is a blocker. This offline review is not a signal, forecast probability, backtest or execution pathway. The thresholds and coverage requirements are preliminary engineering checks and need validated market-calendar/bar-completion semantics.

## Verification
Tests authored but not run. Runtime verification remains pending.
