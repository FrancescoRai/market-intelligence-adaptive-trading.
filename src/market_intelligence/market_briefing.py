"""Human-readable, deterministic market briefing assembled from existing context.

This layer summarizes evidence already produced by MIE. It never adds signals,
votes, probabilities, directional inference, or execution permissions.
"""
from __future__ import annotations


def build_market_briefing(context: dict) -> dict:
    if not isinstance(context, dict):
        raise ValueError("context must be an object")
    instrument = context.get("instrument")
    as_of = context.get("as_of")
    if not instrument or not as_of:
        raise ValueError("context requires instrument and as_of")

    timeframes = context.get("timeframes", {})
    available = []
    unavailable = []
    directions = []
    regimes = []
    for tf, state in sorted(timeframes.items()):
        if not isinstance(state, dict):
            unavailable.append({"timeframe": tf, "status": "INVALID_STATE"})
            continue
        if state.get("status") == "AVAILABLE":
            available.append(tf)
            direction = state.get("structure_direction", "UNKNOWN")
            directions.append({"timeframe": tf, "direction": direction,
                               "direction_status": state.get("direction_status", "UNKNOWN")})
            regimes.append({"timeframe": tf, "regime": state.get("regime", "UNKNOWN")})
        else:
            unavailable.append({"timeframe": tf, "status": state.get("status", "UNKNOWN"),
                                "reason": state.get("reason")})

    scenarios = context.get("scenarios", [])
    from .scenario_review import review_scenarios
    scenario_review = review_scenarios(scenarios)
    scenario_statuses = [
        {"scenario_id": item.get("scenario_id"), "status": item.get("status")}
        for item in scenarios if isinstance(item, dict)
    ]
    direction_counts = {"BULLISH": 0, "BEARISH": 0, "NEUTRAL": 0, "UNKNOWN": 0}
    for item in directions:
        label = item.get("direction")
        if label not in {"BULLISH", "BEARISH", "NEUTRAL"} or item.get("direction_status") not in {"AVAILABLE", "CONFIRMED"}:
            direction_counts["UNKNOWN"] += 1
        else:
            direction_counts[label] += 1
    structural_conflict = direction_counts["BULLISH"] > 0 and direction_counts["BEARISH"] > 0
    methodology = context.get("methodology_assessments", [])
    method_statuses = [
        {"methodology_id": item.get("methodology_id", item.get("rule_id")),
         "applicability": item.get("applicability", item.get("status", "UNKNOWN"))}
        for item in methodology if isinstance(item, dict)
    ]
    history = context.get("historical_context", {})
    history_status = {
        tf: {"status": item.get("status"), "closed_bar_count": item.get("closed_bar_count")}
        for tf, item in sorted(history.get("timeframes", {}).items())
        if isinstance(item, dict)
    }
    graph = context.get("evidence_graph", {})
    coverage_missing = context.get("missing_timeframes", [])
    missing_graphs = context.get("missing_evidence_graph_timeframes", [])
    review_gates = []
    if unavailable or coverage_missing:
        review_gates.append({"id": "TIMEFRAME_COVERAGE", "status": "INCOMPLETE"})
    else:
        review_gates.append({"id": "TIMEFRAME_COVERAGE", "status": "AVAILABLE"})
    if missing_graphs:
        review_gates.append({"id": "EVIDENCE_GRAPH_COVERAGE", "status": "INCOMPLETE"})
    else:
        review_gates.append({"id": "EVIDENCE_GRAPH_COVERAGE", "status": "AVAILABLE"})
    alignment = context.get("alignment", "UNKNOWN")
    review_gates.append({"id": "STRUCTURAL_ALIGNMENT", "status": alignment})
    review_gates.append({"id": "TIMEFRAME_DIRECTION_CONFLICT", "status": "REVIEW_REQUIRED" if structural_conflict else "NO_CONFLICT"})
    review_gates.append({"id": "SCENARIOS", "status": context.get("scenario_evaluation_status", "UNKNOWN")})
    review_gates.append({"id": "SCENARIO_PORTFOLIO", "status": "REVIEW_REQUIRED" if scenario_review["review_required"] else "NO_REVIEW_FLAGS", "active_conflict": scenario_review["active_scenario_conflict"]})
    review_gates.append({"id": "METHODOLOGIES", "status": context.get("methodology_evaluation_status", "UNKNOWN")})
    completeness = "CONTEXT_REVIEWABLE" if available and not unavailable and not coverage_missing and not missing_graphs and alignment == "CONSISTENT_DIRECTIONAL_EVIDENCE" and context.get("scenario_evaluation_status") == "CONFIGURED" and not scenario_review["review_required"] and not structural_conflict else "CONTEXT_REQUIRES_REVIEW"

    return {
        "schema_version": "market-briefing/0.1.0",
        "instrument": instrument,
        "as_of": as_of,
        "status": "AVAILABLE" if available else "INSUFFICIENT_DATA",
        "context_completeness": completeness,
        "review_gates": review_gates,
        "coverage": {"available_timeframes": available, "unavailable_timeframes": unavailable,
                     "missing_feature_timeframes": coverage_missing,
                     "missing_evidence_graph_timeframes": missing_graphs},
                "structure": {
            "timeframe_directions": directions,
            "alignment": context.get("alignment", "UNKNOWN"),
            "direction_counts": direction_counts,
            "conflicting_directional_timeframes": structural_conflict,
            "regimes": regimes,
            "interpretation": "Descriptive; counts expose disagreement and never select a majority direction.",
        },
        "historical_context": history_status,
        "evidence": {"node_count": graph.get("node_count", 0),
                     "edge_count": graph.get("edge_count", 0)},
        "scenarios": {"evaluation_status": context.get("scenario_evaluation_status", "UNKNOWN"),
                      "items": scenario_statuses, "portfolio_review": scenario_review},
        "methodologies": {"evaluation_status": context.get("methodology_evaluation_status", "UNKNOWN"),
                          "items": method_statuses},
        "limitations": [
            "This briefing reorganizes existing data and does not create new evidence.",
            "Timeframe agreement is descriptive, not a trade direction or signal.",
            "Scenario statuses depend on explicit configured conditions.",
            "Methodology applicability is not proof of predictive edge.",
            "No probability, trade recommendation, risk authorization or order is produced.",
        ],
    }
