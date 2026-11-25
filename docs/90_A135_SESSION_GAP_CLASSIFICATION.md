# A-135 — Explicit session gap classification

Added a calendar-evidence-only classifier. Gap labels: UNKNOWN (no evidence), EXPECTED_CLOSED_OVERLAP (overlaps supplied closed interval), UNEXPECTED_CANDIDATE (a supplied expected-open timestamp falls inside the gap). It does not infer broker calendars, holidays, DST or instrument trading hours. A supplied open timestamp is evidence for a candidate, not proof of a feed outage.

Tests authored, NOT EXECUTED.
