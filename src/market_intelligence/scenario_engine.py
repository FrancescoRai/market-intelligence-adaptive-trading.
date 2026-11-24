"""Declarative scenario evaluation against point-in-time evidence.

Rules are supplied by reviewed configuration/adapters. This engine evaluates
those rules; it does not invent methodology predicates or probabilities.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


SCENARIO_SCHEMA_VERSION = "scenario-evaluation/0.2.0"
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


def _evaluate_condition(condition: dict, nodes: list[dict]) -> dict:
    timeframe = condition.get("timeframe")
    timeframe = timeframe.upper() if isinstance(timeframe, str) else timeframe
    candidates = [
        node for node in nodes
        if node.get("source_collection") == condition["source_collection"]
        and (timeframe is None or node.get("timeframe") == timeframe)
    ]
    matched = [
        node["node_id"] for node in candidates
        if _matches(_read_field(node, condition["field"]), condition["operator"], condition["value"])
    ]
    minimum = condition.get("min_matches", 1)
    result = {
        "source_collection": condition["source_collection"],
        "field": condition["field"],
        "operator": condition["operator"],
        "required_matches": minimum,
        "observed_matches": len(matched),
        "matched": len(matched) >= minimum,
        "matched_node_ids": matched,
        "candidate_node_count": len(candidates),
    }
    if timeframe is not None:
        result["timeframe"] = timeframe
    return result


def _source_pair(source_collection: str, timeframe: str) -> tuple[str, str]:
    return timeframe, source_collection


def evaluate_scenarios(evidence_graph: dict, scenario_definitions: list[dict]) -> list[dict]:
    """Evaluate explicit single- or multi-timeframe rules without voting or scoring."""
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

    graph_timeframe = evidence_graph.get("timeframe")
    is_multi_timeframe = graph_timeframe == "MULTI"
    available_timeframes: set[str] = set()
    if is_multi_timeframe:
        graph_timeframes = evidence_graph.get("timeframes")
        if (
            not isinstance(graph_timeframes, list)
            or not all(isinstance(item, str) and item.strip() for item in graph_timeframes)
            or len(set(graph_timeframes)) != len(graph_timeframes)
        ):
            raise ValueError("Multi-timeframe evidence graph requires unique timeframes")
        available_timeframes = set(graph_timeframes)
        coverage_by_timeframe = evidence_graph.get("source_coverage_by_timeframe")
        if not isinstance(coverage_by_timeframe, dict):
            raise ValueError("Multi-timeframe graph requires source_coverage_by_timeframe")
        if set(coverage_by_timeframe) != available_timeframes:
            raise ValueError("Multi-timeframe source coverage keys do not match graph timeframes")
        if any(
            not isinstance(sources, dict)
            or not all(isinstance(source, str) and source.strip() for source in sources)
            for sources in coverage_by_timeframe.values()
        ):
            raise ValueError("Invalid multi-timeframe source coverage structure")
    else:
        if not isinstance(graph_timeframe, str) or not graph_timeframe.strip():
            raise ValueError("Evidence graph timeframe is required")
        graph_sources = evidence_graph.get("source_coverage") or {}
        present_sources = set(graph_sources) if isinstance(graph_sources, dict) else {
            node.get("source_collection") for node in nodes
        }

    for node in nodes:
        if not isinstance(node, dict):
            raise ValueError("Every evidence node must be an object")
        timestamp = node.get("available_at")
        if not isinstance(timestamp, str):
            raise ValueError("Every evidence node requires an ISO available_at")
        available = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        available = available.replace(tzinfo=timezone.utc) if available.tzinfo is None else available.astimezone(timezone.utc)
        if available > cutoff:
            raise ValueError("Evidence graph contains future evidence beyond as_of")
        if is_multi_timeframe and node.get("timeframe") not in available_timeframes:
            raise ValueError("Multi-timeframe node has an undeclared timeframe")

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
        if is_multi_timeframe:
            if timeframe != "MULTI":
                raise ValueError(f"{scenario_id} must declare timeframe MULTI for a merged graph")
            scenario_timeframes = definition.get("timeframes")
            if (
                not isinstance(scenario_timeframes, list)
                or not scenario_timeframes
                or not all(isinstance(item, str) and item.strip() for item in scenario_timeframes)
                or len(set(scenario_timeframes)) != len(scenario_timeframes)
            ):
                raise ValueError(f"{scenario_id} requires a unique non-empty timeframes list")
            scenario_timeframes = [item.strip().upper() for item in scenario_timeframes]
            if len(set(scenario_timeframes)) != len(scenario_timeframes):
                raise ValueError(f"{scenario_id} timeframes must be unique")
            missing_timeframes = sorted(set(scenario_timeframes).difference(available_timeframes))
        else:
            if timeframe != graph_timeframe:
                raise ValueError(f"{scenario_id} timeframe does not match evidence graph timeframe")
            if "timeframes" in definition:
                raise ValueError(f"{scenario_id} cannot declare timeframes on a single-timeframe graph")
            scenario_timeframes = [timeframe]
            missing_timeframes = []

        if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon <= 0:
            raise ValueError(f"{scenario_id} horizon_minutes must be positive")
        required_sources = definition.get("required_sources", [])
        triggers = definition.get("triggers", [])
        invalidations = definition.get("invalidations", [])
        if not isinstance(required_sources, list):
            raise ValueError(f"{scenario_id} required_sources must be a list")
        if not isinstance(triggers, list) or not isinstance(invalidations, list):
            raise ValueError(f"{scenario_id} triggers and invalidations must be lists")
        for condition in triggers:
            _validate_condition(condition, scenario_id, "trigger")
        for condition in invalidations:
            _validate_condition(condition, scenario_id, "invalidation")

        if is_multi_timeframe:
            required_pairs = set()
            for item in required_sources:
                if (
                    not isinstance(item, dict)
                    or not isinstance(item.get("source_collection"), str)
                    or not item["source_collection"]
                    or not isinstance(item.get("timeframe"), str)
                    or not item["timeframe"]
                ):
                    raise ValueError(
                        f"{scenario_id} multi-timeframe required_sources entries need source_collection and timeframe"
                    )
                source_tf = item["timeframe"].strip().upper()
                if source_tf not in scenario_timeframes:
                    raise ValueError(f"{scenario_id} required source timeframe is not declared")
                required_pairs.add(_source_pair(item["source_collection"], source_tf))
            for condition in (*triggers, *invalidations):
                condition_tf = condition.get("timeframe")
                if not isinstance(condition_tf, str) or not condition_tf.strip():
                    raise ValueError(
                        f"{scenario_id} multi-timeframe conditions require an explicit timeframe"
                    )
                condition_tf = condition_tf.strip().upper()
                if condition_tf not in scenario_timeframes:
                    raise ValueError(f"{scenario_id} condition timeframe is not declared")
                required_pairs.add(_source_pair(condition["source_collection"], condition_tf))

            present_pairs = {
                _source_pair(source, tf)
                for tf, sources in coverage_by_timeframe.items()
                if isinstance(sources, dict)
                for source in sources
            }
            missing_pairs = sorted(required_pairs.difference(present_pairs))
            trigger_results = [_evaluate_condition(condition, nodes) for condition in triggers]
            invalidation_results = [_evaluate_condition(condition, nodes) for condition in invalidations]
            coverage_required = [
                {"source_collection": source, "timeframe": tf}
                for tf, source in sorted(required_pairs)
            ]
            coverage_present = [
                {"source_collection": source, "timeframe": tf}
                for tf, source in sorted(present_pairs)
            ]
            coverage_missing = [
                {"source_collection": source, "timeframe": tf}
                for tf, source in missing_pairs
            ]
            missing_sources = coverage_missing
        else:
            if not all(isinstance(item, str) and item for item in required_sources):
                raise ValueError(f"{scenario_id} single-timeframe required_sources must be strings")
            for condition in (*triggers, *invalidations):
                condition_tf = condition.get("timeframe")
                if condition_tf is not None and condition_tf != timeframe:
                    raise ValueError(f"{scenario_id} condition timeframe does not match scenario timeframe")
            condition_sources = {
                condition["source_collection"]
                for condition in (*triggers, *invalidations)
            }
            required_sources = sorted(set(required_sources) | condition_sources)
            missing_sources = sorted(set(required_sources).difference(present_sources))
            trigger_results = [_evaluate_condition(condition, nodes) for condition in triggers]
            invalidation_results = [_evaluate_condition(condition, nodes) for condition in invalidations]
            coverage_required = sorted(set(required_sources))
            coverage_present = sorted(present_sources)
            coverage_missing = missing_sources

        matched_triggers = sum(item["matched"] for item in trigger_results)
        invalidated_by = [item for item in invalidation_results if item["matched"]]
        if missing_timeframes or missing_sources:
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

        coverage = {
            "required_sources": coverage_required,
            "present_sources": coverage_present,
            "missing_sources": coverage_missing,
        }
        if is_multi_timeframe:
            coverage.update({
                "required_timeframes": sorted(scenario_timeframes),
                "available_timeframes": sorted(available_timeframes),
                "missing_timeframes": missing_timeframes,
            })

        result = {
            "scenario_id": scenario_id,
            "schema_version": SCENARIO_SCHEMA_VERSION,
            "title": title,
            "hypothesis": hypothesis,
            "instrument": evidence_graph.get("instrument"),
            "timeframe": timeframe,
            "as_of": evidence_graph.get("as_of"),
            "horizon_minutes": horizon,
            "status": status,
            "coverage": coverage,
            "trigger_evaluations": trigger_results,
            "invalidation_evaluations": invalidation_results,
            "limitations": [
                "Scenario rules are explicit configuration, not inferred methodology.",
                "ACTIVE means configured trigger conditions matched; it is not a trade signal or execution approval.",
                "No probability, expected return or confidence score is produced.",
                "horizon_minutes is descriptive metadata; expiry requires an explicit scenario-start policy and is not inferred.",
                "A scenario is evaluated only from nodes already present in the point-in-time evidence graph.",
                "Multi-timeframe conditions require explicit timeframe selectors; no cross-timeframe vote or implicit confirmation is performed.",
            ],
        }
        if is_multi_timeframe:
            result["timeframes"] = sorted(scenario_timeframes)
        results.append(result)
    return results
