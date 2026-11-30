# A420 — Paper journal integrity diagnostics

Added a read-only structural auditor for the existing append-only paper trade journal. It inspects persisted trade/event tables, detects missing or mismatched lifecycle events, status/close-field inconsistencies, unexpected event counts and orphan events, and emits a deterministic diagnostic hash. It never mutates the journal or authorizes execution.

Regression specifications authored; NOT RUN. No runtime, simulation or broker interaction.
