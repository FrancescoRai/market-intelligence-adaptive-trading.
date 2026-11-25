# A-090 — CLI Decision Assessment integration

The `analyze-mtf` pipeline now assembles a normalized decision envelope from the instrument/cutoff, its frozen market briefing, evaluated scenario records and evidence-graph nodes (`node_id`/`available_at`) and invokes A-089. It writes `decision_assessment.json` beside the MTF outputs using temporary-file replacement and strict JSON; the CLI summary exposes classification and path.

The integration is fail-closed: missing/invalid graph lineage or unresolved briefing gates prevent readiness. This is still context assessment only, not risk approval, trade recommendation or execution. No methodology adapters are introduced; pre-adapter gate remains open.

A static CLI wiring test was added. Test suite NOT EXECUTED. No runtime, CLI, replay, backtest or MT5 validation.

Static integration review caveat: input envelope is sourced from the merged Evidence Graph. The graph's node field names and briefing-gate statuses are relied on as upstream contracts and require execution-level verification before use operationally.
