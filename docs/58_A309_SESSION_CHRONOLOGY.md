# A-309 — Shadow session chronology hardening

Timestamp parsing is now timezone-aware and sorting uses parsed instants, rather than lexicographic ISO text. Chronological ordering is checked against recorded_at. This closes a cross-offset ambiguity in the standalone lifecycle component. Tests authored; not executed.
