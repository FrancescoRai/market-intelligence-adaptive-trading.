# A378 — Source-balanced evidence conflict resolver

## Delivered
- Added `evidence_conflict_resolution.py`, a reusable cutoff-aware resolver for normalized evidence.
- Uses equal source weighting (mean per source) so repeated records from one adapter cannot overwhelm other sources through volume alone.
- Separately reports source-level and methodology-level directional voting, evidence diversity, directional/non-directional counts, conflict ratio, excluded future records, malformed records and duplicate evidence IDs.
- Evidence records outside the cutoff are excluded; malformed inputs are reported rather than silently influencing synthesis.
- Consensus labels and bounded score are descriptive, not probability or strategy output. Execution flags remain disabled.

## Contract
Input records require `source`, `score` in [-1,1], and timezone-aware `available_at`. Optional fields include methodology, timeframe, evidence_id and directional. Methodology is metadata supplied by upstream source and is not independently certified.

## Status
Tests authored but not executed (PC/runtime verification is deferred until final readiness).
