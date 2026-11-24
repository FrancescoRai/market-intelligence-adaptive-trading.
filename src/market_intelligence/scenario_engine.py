"""Declarative scenario evaluation against point-in-time evidence.

Rules are supplied by reviewed configuration/adapters. This engine evaluates
those rules; it does not invent methodology predicates or probabilities.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


SCENARIO_SCHEMA_VERSION = "scenario-evaluation/0.1.0"
HYPOTHESES = {"BULLISH", "BEARISH", "NEUTRAL"}
OPERATORS = {"eq", "neq", "in", "gt", "gte", "lt", "lte"}


def _read_field(record: dict, path: str) -> Any:
    current: Any = record
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def _matches(actual: Any, operator: str, expected: Any) -> bool:
    if operator == "eq":
        return actual == expected
    if operator == "neq":
        return actual is not None and actual != expected
    if operator == "in":
        return actual in expected if isinstance(expected, (list, tuple, set)) else False
    if actual is None or isinstance(actual, bool) or isinstance(expected, bool):
        return False
    if operator in {"gt", "gte", "lt", "lte"}:
        try:
            left, right = float(actual), float(expected)
        except (TypeError, ValueError):
            return False
        return {
            "gt": left > right, "gte": left >= right,
            "lt": left < right, "lte": left <= right,
        }[operator]
    return False


def _validate_condition(condition: dict, scenario_id: str, group: str) -> None:
    if not isinstance(condition, dict):
        raise ValueError(f"{scenario_id} {group} conditions must be objects")
    required = {"source_collection", "field", "operator", "value"}
    missing = sorted(required.difference(condition))
    if missing:
        raise ValueError(f"{scenario_id} {group} condition missing: {', '.join(missing)}")
    if not isinstance(condition["operator"], str) or condition["operator"] not in OPERATORS:
        raise ValueError(f"{scenario_id} uses unsupported operator: {condition['operator']}")
    if not isinstance(condition["source_collection"], str) or not condition["source_collection"]:
        raise ValueError(f"{scenario_id} condition source_collection is required")
    if not isinstance(condition["field"], str) or not condition["field"]:
        raise ValueError(f"{scenario_id} condition field is required")
    minimum = condition.get("min_matches", 1)
    if not isinstance(minimum, int) or isinstance(minimum, bool) or minimum < 1:
        raise ValueError(f"{scenario_id} min_matches must be a positive integer")
    if condition["operator"] == "in" and not isinstance(condition["value"], list):
        raise ValueError(f"{scenario_id} operator 'in' requires a list value")


def _evaluate_condition(condition: dict, nodes: list[dict]) -> dict:
    candidates = [
        node for node in nodes
        if node.get("source_collection") == condition["source_collection"]
    ]
    matched = [
        node["node_id"] for node in candidates
        if _matches(_read_field(node, condition["field"]), condition["operator"], condition["value"])
    ]
    minimum = condition.get("min_matches", 1)
    return {
        "source_collection": condition["source_collection"],
        "field": condition["field"],
        "operator": condition["operator"],
        "required_matches": minimum,
        "observed_matches": len(matched),
        "matched": len(matched) >= minimum,
        "matched_node_ids": matched,
        "candidate_node_count": len(candidates),
    }


def evaluate_scenarios(evidence_graph: dict, scenario_definitions: list[dict]) -> list[dict]:
    """Evaluate configured scenarios without scoring or probabilistic claims."""
    if not isinstance(evidence_graph, dict) or not isinstance(evidence_graph.get("nodes"), list):
        raise ValueError("A valid evidence graph is required")
    if not isinstance(scenario_definitions, list):
        raise ValueError("Scenario definitions must be a list")

    nodes = evidence_graph["nodes"]
    as_of = evidence_graph.get("as_of")
    if not isinstance(as_of, str):
        raise ValueError("Evidence graph as_of timestamp is required")
    cutoff = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
    cutoff = cutoff.replace(tzinfo=timezone.utc) if cutoff.tzinfo is None else cutoff.astimezone(timezone.utc)
    for node in nodes:
        timestamp = node.get("available_at")
        if not isinstance(timestamp, str):
            raise ValueError("Every evidence node requires an ISO available_at")
        available = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        available = available.replace(tzinfo=timezone.utc) if available.tzinfo is None else available.astimezone(timezone.utc)
        if available > cutoff:
            raise ValueError("Evidence graph contains future evidence beyond as_of")

    graph_sources = evidence_graph.get("source_coverage") or {}
    present_sources = set(graph_sources) if isinstance(graph_sources, dict) else {
        node.get("source_collection") for node in evidence_graph["nodes"]
    }
    seen_ids = set()
    results = []

    for definition in scenario_definitions:
        if not isinstance(definition, dict):
            raise ValueError("Every scenario definition must be an object")
        scenario_id = definition.get("scenario_id")
        title = definition.get("title")
        hypothesis = definition.get("hypothesis")
        timeframe = definition.get("timeframe")
        horizon = definition.get("horizon_minutes")
        if not isinstance(scenario_id, str) or not scenario_id.strip():
            raise ValueError("Every scenario requires a scenario_id")
        if scenario_id in seen_ids:
            raise ValueError(f"Duplicate scenario_id: {scenario_id}")
        seen_ids.add(scenario_id)
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"{scenario_id} requires a title")
        if hypothesis not in HYPOTHESES:
            raise ValueError(f"{scenario_id} has unsupported hypothesis")
        if not isinstance(timeframe, str) or not timeframe.strip():
            raise ValueError(f"{scenario_id} requires a timeframe")
        if timeframe != evidence_graph.get("timeframe"):
            raise ValueError(f"{scenario_id} timeframe does not match evidence graph timeframe")
        if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon <= 0:
            raise ValueError(f"{scenario_id} horizon_minutes must be positive")
        required_sources = definition.get("required_sources", [])
        triggers = definition.get("triggers", [])
        invalidations = definition.get("invalidations", [])
        if not isinstance(required_sources, list) or not all(isinstance(x, str) for x in required_sources):
            raise ValueError(f"{scenario_id} required_sources must be a list of strings")
        if not isinstance(triggers, list) or not isinstance(invalidations, list):
            raise ValueError(f"{scenario_id} triggers and invalidations must be lists")
        for condition in triggers:
            _validate_condition(condition, scenario_id, "trigger")
        for condition in invalidations:
            _validate_condition(condition, scenario_id, "invalidation")

        condition_sources = {
            condition["source_collection"]
            for condition in (*triggers, *invalidations)
        }
        required_sources = sorted(set(required_sources) | condition_sources)
        missing_sources = sorted(set(required_sources).difference(present_sources))
        trigger_results = [_evaluate_condition(condition, nodes) for condition in triggers]
        invalidation_results = [_evaluate_condition(condition, nodes) for condition in invalidations]
        matched_triggers = sum(item["matched"] for item in trigger_results)
        invalidated_by = [item for item in invalidation_results if item["matched"]]

        if missing_sources:
            status = "INSUFFICIENT_DATA"
        elif not triggers:
            status = "NOT_CONFIGURED"
        elif invalidated_by:
            status = "INVALIDATED"
        elif matched_triggers == len(trigger_results):
            status = "ACTIVE"
        elif matched_triggers:
            status = "WATCH"
        else:
            status = "WAITING"

        results.append({
            "scenario_id": scenario_id,
            "schema_version": SCENARIO_SCHEMA_VERSION,
            "title": title,
            "hypothesis": hypothesis,
            "instrument": evidence_graph.get("instrument"),
            "timeframe": timeframe,
            "as_of": evidence_graph.get("as_of"),
            "horizon_minutes": horizon,
            "status": status,
            "coverage": {
                "required_sources": sorted(set(required_sources)),
                "present_sources": sorted(present_sources),
                "missing_sources": missing_sources,
            },
            "trigger_evaluations": trigger_results,
            "invalidation_evaluations": invalidation_results,
            "limitations": [
                "Scenario rules are explicit configuration, not inferred methodology.",
                "ACTIVE means configured trigger conditions matched; it is not a trade signal or execution approval.",
                "No probability, expected return or confidence score is produced.",
                "horizon_minutes is descriptive metadata; expiry requires an explicit scenario-start policy and is not inferred.",
                "A scenario is evaluated only from nodes already present in the point-in-time evidence graph.",
            ],
        })
    return results
