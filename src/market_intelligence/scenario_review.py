"""Scenario portfolio review; aggregates explicit configured evaluations only."""
from __future__ import annotations


def review_scenarios(scenarios) -> dict:
    if not isinstance(scenarios, list):
        raise ValueError("scenarios must be a list")
    items = []
    counts = {status: 0 for status in (
        "ACTIVE", "WATCH", "WAITING", "INVALIDATED", "INSUFFICIENT_DATA",
        "NOT_CONFIGURED", "UNKNOWN"
    )}
    for scenario in scenarios:
        if not isinstance(scenario, dict):
            raise ValueError("each scenario must be an object")
        status = scenario.get("status")
        if status not in counts:
            status = "UNKNOWN"
        counts[status] += 1
        coverage = scenario.get("coverage", {})
        items.append({
            "scenario_id": scenario.get("scenario_id"),
            "title": scenario.get("title"),
            "status": status,
            "timeframe": scenario.get("timeframe"),
            "horizon_minutes": scenario.get("horizon_minutes"),
            "missing_sources": coverage.get("missing_sources", []) if isinstance(coverage, dict) else [],
            "missing_timeframes": coverage.get("missing_timeframes", []) if isinstance(coverage, dict) else [],
            "matched_triggers": sum(bool(x.get("matched")) for x in scenario.get("trigger_evaluations", []) if isinstance(x, dict)),
            "trigger_count": len(scenario.get("trigger_evaluations", [])),
            "matched_invalidations": sum(bool(x.get("matched")) for x in scenario.get("invalidation_evaluations", []) if isinstance(x, dict)),
        })
    conflict = counts["ACTIVE"] > 1
    review_required = counts["INSUFFICIENT_DATA"] > 0 or counts["UNKNOWN"] > 0 or counts["NOT_CONFIGURED"] > 0
    if conflict:
        review_required = True
    return {
        "schema_version": "scenario-review/0.1.0",
        "scenario_count": len(items),
        "status_counts": counts,
        "active_scenario_conflict": conflict,
        "review_required": review_required,
        "items": items,
        "interpretation": (
            "Aggregated configured scenario states only. No ranking, probabilities, "
            "forecast confidence, trading signal or execution permission is generated."
        ),
    }
