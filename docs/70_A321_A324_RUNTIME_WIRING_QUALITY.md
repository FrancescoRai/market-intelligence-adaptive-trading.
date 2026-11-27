# A-321 to A-324 — Runtime wiring, pipeline and quality veto

A-321 adds a static wiring inventory. A-322/A-323 add a local Parquet runtime composition that wires integrated context, conditional scenario candidates, thesis and context-only review. A-324 adds a fail-closed data-quality veto over declared timeframe quality and context availability.

This is deliberately incomplete: the pipeline does not yet create calibrated forecasts, integrate the full methodology runtime or compute a complete account-aware risk review. Continuity issues are warnings requiring review; no execution is authorized.

Tests authored, not run.
