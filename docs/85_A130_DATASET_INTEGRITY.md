# A-130 — Dataset integrity and coverage diagnostics

Added a timeframe-aware, calendar-neutral coverage inspector.

- Validates timestamps, chronological order and duplicates.
- Reports gaps with elapsed and expected durations; deliberately does not label gaps as missing bars because weekends, holidays, broker sessions and CFD calendars are not yet modeled.
- Optional freshness measurement requires an explicit timezone-aware reference timestamp.
- Supported gap intervals currently include intraday minute/hour and D1. W1/MN1 are deliberately excluded pending proper calendar semantics.
- Regression tests authored, NOT EXECUTED. Not integrated at every pipeline boundary and not runtime verified.

Files: `src/market_intelligence/dataset_integrity.py`, `tests/test_dataset_integrity.py`.
