# A-212 — Opposing ACTIVE scenario guard

Decision Review now detects simultaneous ACTIVE BULLISH and BEARISH scenarios and blocks the gate even if a scenario ID is explicitly selected. The selected scenario remains observable, but explicit selection alone does not resolve conflicting directional evidence.

Output adds `directional_conflict`. The guard is deterministic and non-authorizing. Test authored; runtime not executed.

Runtime commit: `a3bd75eaf57b3660eb5e0a4e8f65981d4d3e3f09`
Test commit: `5410057e59c3e0d453107ef9e674ae5cb656a496`
