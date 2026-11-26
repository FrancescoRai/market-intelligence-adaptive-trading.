# A-214 — Evidence attribution hardening for Decision Memory

- Evidence attribution now scopes trigger/invalidation evidence to the selected scenario when selection exists; unselected competing scenarios no longer contaminate that decision's evidence record.
- For reviews without selected scenario, evidence attribution falls back to the complete evaluated scenario set (typically NO_TRADE/conflict records).
- Stable decision ID seed now includes scenario references and directional-conflict state to reduce immutable-ID collision across materially different review observations.
- Timestamp helper validates string input and whitespace.
- Evidence references deduplicated by ref ID before Decision Memory validation.
- Added test for selected-scenario evidence scope. Tests authored but not executed.
