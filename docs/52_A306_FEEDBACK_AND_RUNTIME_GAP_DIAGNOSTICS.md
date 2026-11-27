# A306 — Forecast Feedback & Runtime Gap Diagnostics

## Forecast feedback diagnostic
New module `forecast_feedback_diagnostics.py` reads persisted-only review and flags sample insufficiency, unclassified outcome records, forecasts without persisted outcomes, and multiple outcome records per forecast. It intentionally avoids strategy scores and performance inference.

## Runtime gap diagnostics
New module `runtime_gap_diagnostics.py` converts completion-audit failed checks into a deterministic worklist. It separates pre-risk and final gate gaps and never changes the packet or gates.

## Safeguards
- No packet mutation, gate override, probability or performance claims.
- execution_authorized, order_submission_allowed and live_trading_enabled remain false.
- Regression tests authored but not executed in this environment.

## Commits
- Feedback diagnostics: dcfcd9a6acbd89ae1088f2233671b2d41840f54e
- Feedback tests: 8dee68e9370e955addeaaaf1f5d8954b198dbde8
- Runtime gap diagnostics: 6b8928804a20da59c71bf8ecfb46915466eaae41
- Runtime gap tests: 2fab05f9430d3d295d10ce4280b744e57b9c0279

## A307 — Hypothesis comparison input hardening
Hypothesis IDs must be unique within a comparison; predicate minimum matches must be a positive integer (boolean/string values are rejected). Source collection/field strings must be non-empty after trimming. Regression tests authored, not run.
- source: 7eff760edf23d628b62f15f500cbfce586bf3867
- tests: 49121696967ba29dec66ad5a1cb01ca29106941e
