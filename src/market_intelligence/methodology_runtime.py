"""Deterministic applicability evaluation for source-backed methodology rules.

This runtime evaluates reviewed, declarative predicates against point-in-time
market evidence. It does not invent methodology rules, probabilities or trades.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from .methodology import MethodologyRule


METHODOLOGY_RUNTIME_SCHEMA = "methodology-runtime-assessment/0.1.0"
OPERATORS = {"eq", "neq", "in", "gt", "gte", "lt", "lte"}
ROLES = {"SUPPORTS", "CONTRADICTS"}


@dataclass(frozen=True)
class MethodologyPredicate:
    source_collection: str
    field: str
    operator: str
    value: Any
    role: str = "SUPPORTS"
    timeframe: str | None = None
    min_matches: int = 1

    def validate(self) -> None:
        if not self.source_collection or not self.field:
            raise ValueError("Predicate source_collection and field are required")
        if self.operator not in OPERATORS:
            raise ValueError(f"Unsupported methodology predicate operator: {self.operator}")
        if self.role not in ROLES:
            raise ValueError(f"Unsupported methodology predicate role: {self.role}")
        if not isinstance(self.min_matches, int) or isinstance(self.min_matches, bool) or self.min_matches < 1:
            raise ValueError("Predicate min_matches must be a positive integer")
        if self.operator == "in" and not isinstance(self.value, list):
            raise ValueError("Predicate operator 'in' requires a list")


@dataclass(frozen=True)
class MethodologyRuntimeRule:
    rule: MethodologyRule
    predicates: tuple[MethodologyPredicate, ...]
    supported_timeframes: tuple[str, ...] = ()
    supported_instruments: tuple[str, ...] = ()
    source_variant: str | None = None

    def validate(self) -> None:
        self.rule.validate()
        if not self.predicates:
            raise ValueError("A runtime methodology rule requires explicit predicates")
        if any(not isinstance(item, str) or not item.strip() for item in self.supported_timeframes):
            raise ValueError("supported_timeframes must contain non-empty strings")
        if any(not isinstance(item, str) or not item.strip() for item in self.supported_instruments):
            raise ValueError("supported_instruments must contain non-empty strings")
        if self.source_variant is not None and not self.source_variant.strip():
            raise ValueError("source_variant must be non-empty when supplied")
        for predicate in self.predicates:
            predicate.validate()


def _read_field(record: dict, path: str) -> Any:
    current: Any = record
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def _matches(actual: Any, predicate: MethodologyPredicate) -> bool:
    expected = predicate.value
    operator = predicate.operator
    if operator == "eq":
        return actual == expected
    if operator == "neq":
        return actual is not None and actual != expected
    if operator == "in":
        return actual in expected if isinstance(expected, list) else False
    if actual is None or isinstance(actual, bool) or isinstance(expected, bool):
        return False
    try:
        left, right = float(actual), float(expected)
    except (TypeError, ValueError):
        return False
    return {
        "gt": left > right,
        "gte": left >= right,
        "lt": left < right,
        "lte": left <= right,
    }[operator]


def _timestamp(value: str, label: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be an ISO timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)


def evaluate_methodology_rules(
    evidence_graph: dict,
    runtime_rules: list[MethodologyRuntimeRule],
    *,
    instrument: str,
    timeframe: str,
) -> dict:
    """Evaluate each reviewed methodology rule independently, preserving dissent."""
    if not isinstance(evidence_graph, dict) or not isinstance(evidence_graph.get("nodes"), list):
        raise ValueError("A valid evidence graph with nodes is required")
    if not instrument.strip() or not timeframe.strip():
        raise ValueError("Instrument and timeframe are required")

    as_of = evidence_graph.get("as_of")
    cutoff = _timestamp(as_of, "evidence_graph.as_of")
    graph_tf = evidence_graph.get("timeframe")
    is_multi = graph_tf == "MULTI"
    if not is_multi and (timeframe == "MULTI" or graph_tf != timeframe):
        raise ValueError("Requested timeframe does not match evidence graph timeframe")
    declared_timeframes = set(evidence_graph.get("timeframes", [])) if is_multi else {timeframe}
    if is_multi and timeframe != "MULTI" and timeframe not in declared_timeframes:
        raise ValueError("Requested timeframe is not declared by the evidence graph")
    if is_multi and timeframe == "MULTI" and not declared_timeframes:
        raise ValueError("Multi-timeframe evidence graph declares no timeframes")

    nodes = evidence_graph["nodes"]
    for node in nodes:
        if not isinstance(node, dict):
            raise ValueError("Every evidence node must be an object")
        if not isinstance(node.get("node_id"), str) or not node["node_id"].strip():
            raise ValueError("Every evidence node requires a stable node_id")
        if not isinstance(node.get("source_collection"), str) or not node["source_collection"].strip():
            raise ValueError("Every evidence node requires source_collection")
        available_at = _timestamp(node.get("available_at"), "evidence node available_at")
        if available_at > cutoff:
            raise ValueError("Evidence graph contains future evidence beyond as_of")
        node_tf = node.get("timeframe")
        if is_multi and node_tf not in declared_timeframes:
            raise ValueError("Evidence node uses an undeclared timeframe")

    results = []
    for runtime_rule in runtime_rules:
        runtime_rule.validate()
        rule = runtime_rule.rule
        method_id = rule.methodology_id
        missing: list[str] = []
        support_ids: set[str] = set()
        counter_ids: set[str] = set()
        active_conditions: list[str] = []
        failed_supports: list[str] = []
        matched_counter_conditions: list[str] = []

        if runtime_rule.supported_instruments and instrument.upper() not in {
            item.upper() for item in runtime_rule.supported_instruments
        }:
            applicability = "NOT_APPLICABLE"
            missing = []
        elif runtime_rule.supported_timeframes and (
            (
                timeframe.upper() != "MULTI"
                and timeframe.upper() not in {
                    item.upper() for item in runtime_rule.supported_timeframes
                }
            )
            or (
                timeframe.upper() == "MULTI"
                and any(
                    predicate.timeframe is not None
                    and predicate.timeframe.upper() not in {
                        item.upper() for item in runtime_rule.supported_timeframes
                    }
                    for predicate in runtime_rule.predicates
                )
            )
        ):
            applicability = "NOT_APPLICABLE"
        else:
            for predicate in runtime_rule.predicates:
                predicate_tf = (predicate.timeframe or timeframe).upper()
                if predicate_tf == "MULTI":
                    missing.append(f"{predicate.source_collection}:{predicate.field}@explicit-timeframe-required")
                    continue
                if timeframe.upper() != "MULTI" and predicate_tf != timeframe.upper():
                    missing.append(f"{predicate.source_collection}:{predicate.field}@{predicate_tf}")
                    continue
                if is_multi and predicate_tf not in declared_timeframes:
                    missing.append(f"{predicate.source_collection}:{predicate.field}@{predicate_tf}")
                    continue
                candidates = [
                    node for node in nodes
                    if node.get("source_collection") == predicate.source_collection
                    and (not is_multi or node.get("timeframe", "").upper() == predicate_tf)
                ]
                if not candidates:
                    missing.append(f"{predicate.source_collection}:{predicate.field}@{predicate_tf}")
                    continue
                matched = [
                    node for node in candidates
                    if _matches(_read_field(node, predicate.field), predicate)
                ]
                matched_ids = {
                    str(node["node_id"]) for node in matched if node.get("node_id") is not None
                }
                condition_label = (
                    f"{predicate.source_collection}.{predicate.field} "
                    f"{predicate.operator} {predicate.value!r} [{predicate_tf}]"
                )
                if len(matched) >= predicate.min_matches:
                    active_conditions.append(condition_label)
                    if predicate.role == "SUPPORTS":
                        support_ids.update(matched_ids)
                    else:
                        counter_ids.update(matched_ids)
                        matched_counter_conditions.append(condition_label)
                elif predicate.role == "SUPPORTS":
                    failed_supports.append(condition_label)

            if missing:
                applicability = "INSUFFICIENT_DATA"
            elif not any(p.role == "SUPPORTS" for p in runtime_rule.predicates):
                applicability = "UNVALIDATED"
            elif failed_supports and (support_ids or counter_ids):
                applicability = "PARTIALLY_APPLICABLE"
            elif counter_ids and support_ids:
                applicability = "PARTIALLY_APPLICABLE"
            elif counter_ids and not support_ids:
                applicability = "NOT_APPLICABLE"
            elif failed_supports:
                applicability = "NOT_APPLICABLE"
            elif rule.status == "SOURCE_ONLY":
                applicability = "UNVALIDATED"
            else:
                applicability = "APPLICABLE"

        alternatives = []
        if failed_supports:
            alternatives.append("Required supporting conditions were not all observed.")
        if matched_counter_conditions:
            alternatives.append("Counter-evidence conditions were observed.")
        if applicability == "UNVALIDATED":
            alternatives.append("The source-backed rule is not yet formally implemented/reviewed.")
        if applicability == "INSUFFICIENT_DATA":
            alternatives.append("Required market evidence is missing; no negative inference is made.")

        results.append({
            "assessment_id": f"{rule.rule_id}:{instrument.upper()}:{timeframe.upper()}:{cutoff.isoformat()}",
            "methodology_id": method_id,
            "rule_id": rule.rule_id,
            "source_variant": runtime_rule.source_variant,
            "instrument": instrument,
            "timeframe": timeframe,
            "as_of": cutoff.isoformat(),
            "applicability": applicability,
            "rule_source_evidence_ids": list(rule.evidence_ids),
            "supporting_evidence_ids": sorted(support_ids),
            "contradicting_evidence_ids": sorted(counter_ids),
            "missing_inputs": sorted(set(missing)),
            "active_conditions": active_conditions,
            "invalidation_conditions": list(rule.invalidation_conditions),
            "alternative_interpretations": alternatives,
            "rule_status": rule.status,
            "empirical_validation_status": (
                "RESEARCH_VALIDATED" if rule.status == "RESEARCH_VALIDATED" else "NOT_VALIDATED"
            ),
        })

    return {
        "schema_version": METHODOLOGY_RUNTIME_SCHEMA,
        "instrument": instrument,
        "timeframe": timeframe,
        "as_of": cutoff.isoformat(),
        "method": "SOURCE_BACKED_RULES_POINT_IN_TIME_NO_VOTING",
        "assessment_count": len(results),
        "assessments": results,
        "limitations": [
            "Only explicitly supplied source-backed predicates are evaluated.",
            "UNVALIDATED or SOURCE_ONLY rules cannot become APPLICABLE.",
            "Applicability is not a profitability claim, probability or trade signal.",
            "Methodology variants are assessed independently; no majority vote or forced consensus is produced.",
        ],
    }
