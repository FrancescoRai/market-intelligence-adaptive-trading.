# A-301 — Evidence-grounded hypothesis comparison

## Deliverable
`hypothesis_reasoning.py` provides a deterministic comparison of multiple explicit hypotheses using the existing point-in-time evidence graph.

- Each predicate identifies collection, field, operator/value, timeframe and role (support/contradict).
- Evidence nodes are cutoff-checked; duplicate IDs and post-cutoff graph/nodes fail closed.
- Supports/contradicts/unobserved evidence are retained separately, with node references.
- No weighted score, majority vote, probability or automatic thesis selection.
- Missing observations and failed predicates are not silently treated as counter-evidence.
- Content hash output.

## Example
Call `compare_hypotheses(graph, hypotheses, as_of=...)`. Hypothesis configuration is caller-provided and must be reviewed; no source-independent market truth is invented.

## Limitation
Static source implementation only. No tests/runtime/backtest executed. This is a concrete reasoning primitive, not a complete autonomous market analyst.
