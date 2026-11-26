# Forecast Decision Link Audit (0.1.0)

A read-only exact-reference audit reports unreferenced forecasts, dangling IDs, duplicate references, cross-instrument links and forecast/decision type mismatches. It never repairs records or infers associations. Multiple decisions referencing the same forecast are reported as duplicate-reference volume, not automatically treated as invalid.


## Coverage metric update

The audit also reports `link_coverage` (referenced forecasts / selected forecasts) and `unreferenced_count`. Coverage is `null` when the selected forecast set is empty. Coverage is scoped to the filters and records available to the audit and should not be interpreted as system-wide linkage completeness without matching scope.
