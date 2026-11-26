# Forecast Decision Link Audit (0.1.0)

A read-only exact-reference audit reports unreferenced forecasts, dangling IDs, duplicate references, cross-instrument links and forecast/decision type mismatches. It never repairs records or infers associations. Multiple decisions referencing the same forecast are reported as duplicate-reference volume, not automatically treated as invalid.
