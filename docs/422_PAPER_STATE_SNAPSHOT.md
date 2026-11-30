# A422 — Paper state snapshot for reconciliation

Adds a read-only canonical snapshot of paper journal rows and their append-only events. It reports OPEN/CLOSED counts and carries per-trade event history, metadata parsing status (malformed metadata becomes null), deterministic hash and authorization flags. SQL failures fail closed. It does not repair or mutate the journal and does not infer a position from missing records.

Regression contract authored; NOT RUN. No runtime, test or replay execution.
