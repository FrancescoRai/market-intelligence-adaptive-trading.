# A-161 — Build-program DAG validation

The completion program is now graph-validated rather than relying on a manually curated dependency path.

- Deterministic topological order is emitted.
- Unknown dependency IDs, duplicate IDs, self-dependencies and cycles are rejected.
- The longest dependency chain is calculated from the graph.
- Package statuses remain PLANNED_NOT_VERIFIED.
- Execution authorization remains false.

Tests were authored for ordering, cycles and the empty registry. They have not been executed in the local runtime.

Code commit: 388f5d2e53aa4ad5347d40f4ddf115eff454869d
Test commit: eb0406ddf4bfdd9f8c8c8ccc8f3475290d00ffd3
