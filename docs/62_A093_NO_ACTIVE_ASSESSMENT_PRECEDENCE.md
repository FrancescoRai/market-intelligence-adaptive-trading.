# A-093 — No-active assessment precedence hardening

Static review found a false-safe classification edge case: when no scenario was ACTIVE, the assessment could return `NO_ACTION` even if the briefing gates or evidence-causality checks had failed.

The bridge now gives unresolved context failures precedence: with no ACTIVE scenario, invalid identity/completeness/gates/causal evidence classify as `ASSESSMENT_BLOCKED`; a clean context with only non-active scenarios remains `NO_ACTION`. Multiple ACTIVE scenarios or malformed/unknown scenario states still require operator review. Active-scenario readiness remains blocked by failed checks.

Two regression tests were added for no-active scenarios with future evidence and unresolved gates. Tests are authored but NOT EXECUTED; no runtime or CLI validation was possible. This is a static code correction, not risk authorization or execution.
