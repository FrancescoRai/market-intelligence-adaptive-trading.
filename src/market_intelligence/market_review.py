"""End-to-end deterministic market review composition (read-only).

Composes existing analysis primitives; it deliberately adds no scoring, signal,
probability, risk approval, or execution capability.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json

from .scenario_engine import evaluate_scenarios
from .evidence_bundle import build_directional_evidence_bundles
from .market_briefing import build_market_briefing
from .decision_assessment import assess_decision_context
from .hypothesis_reasoning import compare_hypotheses

SCHEMA_VERSION = "market-review/0.1.0"


def _utc(value: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("as_of must be an ISO timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("as_of must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _hash(payload: dict) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                     ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()



def _review_coverage(evidence_graph: dict, context_snapshot: dict) -> dict:
    """Expose objective coverage and integrity flags without inferring edge."""
    nodes = evidence_graph.get("nodes", [])
    if not isinstance(nodes, list):
        raise ValueError("evidence_graph.nodes must be a list")

    collections: dict[str, int] = {}
    timeframes: dict[str, int] = {}
    invalid: list[int] = []
    future: list[str] = []
    duplicate: list[str] = []
    seen: set[str] = set()
    cutoff = _utc(evidence_graph.get("as_of"))

    for index, node in enumerate(nodes):
        if not isinstance(node, dict):
            invalid.append(index)
            continue
        nid = node.get("node_id")
        collection = node.get("source_collection")
        timeframe = node.get("timeframe")
        if not isinstance(nid, str) or not nid.strip():
            invalid.append(index)
        elif nid in seen:
            duplicate.append(nid)
        else:
            seen.add(nid)
        if isinstance(collection, str) and collection:
            collections[collection] = collections.get(collection, 0) + 1
        if isinstance(timeframe, str) and timeframe:
            normalized_tf = timeframe.upper()
            timeframes[normalized_tf] = timeframes.get(normalized_tf, 0) + 1
        try:
            available_at = _utc(node.get("available_at"))
            if available_at > cutoff:
                future.append(str(nid if nid else index))
        except (ValueError, TypeError, AttributeError):
            invalid.append(index)

    malformed_coverage_metadata = False
    missing = context_snapshot.get("missing_timeframes", [])
    missing_graph = context_snapshot.get("missing_evidence_graph_timeframes", [])
    for value in (missing, missing_graph):
        if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
            malformed_coverage_metadata = True
    if malformed_coverage_metadata:
        missing = missing if isinstance(missing, list) else []
        missing_graph = missing_graph if isinstance(missing_graph, list) else []

    flags = []
    if malformed_coverage_metadata:
        flags.append("INVALID_COVERAGE_METADATA")
    if not nodes:
        flags.append("EMPTY_EVIDENCE_GRAPH")
    if invalid:
        flags.append("INVALID_EVIDENCE_NODES")
    if duplicate:
        flags.append("DUPLICATE_NODE_IDS")
    if future:
        flags.append("POST_CUTOFF_EVIDENCE")
    if missing:
        flags.append("MISSING_FEATURE_TIMEFRAMES")
    if missing_graph:
        flags.append("MISSING_GRAPH_TIMEFRAMES")

    blocking = {
        "EMPTY_EVIDENCE_GRAPH", "INVALID_EVIDENCE_NODES", "DUPLICATE_NODE_IDS",
        "POST_CUTOFF_EVIDENCE", "INVALID_COVERAGE_METADATA",
    }
    status = "BLOCKED" if blocking.intersection(flags) else (
        "REQUIRES_REVIEW" if flags else "COVERAGE_REPORTED"
    )
    return {
        "schema_version": "market-review-coverage/0.1.0",
        "node_count": len(nodes),
        "collection_counts": dict(sorted(collections.items())),
        "timeframe_counts": dict(sorted(timeframes.items())),
        "missing_feature_timeframes": list(missing) if isinstance(missing, list) else [],
        "missing_graph_timeframes": list(missing_graph) if isinstance(missing_graph, list) else [],
        "invalid_node_indices": sorted(set(invalid)),
        "duplicate_node_ids": sorted(set(duplicate)),
        "post_cutoff_node_refs": sorted(set(future)),
        "flags": flags,
        "status": status,
        "interpretation": (
            "Inventory/integrity only; no score, directional inference or trading authorization."
        ),
    }

def build_market_review(evidence_graph: dict, scenario_definitions: list[dict],
                       context_snapshot: dict, hypothesis_definitions: list[dict] | None = None) -> dict:
    """Compose scenarios, competing evidence dossiers, briefing and assessment.

    Inputs are frozen caller-supplied snapshots. This function does not fetch data.
    """
    if not isinstance(evidence_graph, dict) or not isinstance(context_snapshot, dict):
        raise ValueError("evidence_graph and context_snapshot must be objects")
    instrument = evidence_graph.get("instrument")
    as_of = evidence_graph.get("as_of")
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("evidence_graph instrument is required")
    cutoff = _utc(as_of)
    if context_snapshot.get("instrument") != instrument or context_snapshot.get("as_of") != as_of:
        raise ValueError("context snapshot instrument/as_of must match evidence graph")

    coverage_report = _review_coverage(evidence_graph, context_snapshot)
    # Do not feed known duplicate/future/invalid evidence into the scenario
    # evaluator. Return a blocked review packet with its integrity findings.
    scenarios = ([] if coverage_report["status"] == "BLOCKED"
                 else evaluate_scenarios(evidence_graph, scenario_definitions))
    hypothesis_report = (compare_hypotheses(evidence_graph, hypothesis_definitions, as_of=as_of)
                        if hypothesis_definitions else None)
    bundles = ([] if coverage_report["status"] == "BLOCKED"
               else build_directional_evidence_bundles(evidence_graph))
    definitions_by_id = {
        definition.get("scenario_id"): definition for definition in scenario_definitions
        if isinstance(definition, dict)
    }
    for scenario in scenarios:
        # Decision assessment consumes a source-neutral definition envelope;
        # the evaluator returns matched trigger/invalidation evaluations.
        scenario.setdefault("trigger_definitions", scenario.get("trigger_evaluations", []))
        scenario.setdefault("invalidation_definitions", scenario.get("invalidation_evaluations", []))
        definition = definitions_by_id.get(scenario.get("scenario_id"), {})
        scenario["horizon_minutes"] = definition.get("horizon_minutes")
    briefing_context = dict(context_snapshot)
    briefing_context["evidence_graph"] = evidence_graph
    briefing_context["scenarios"] = scenarios
    briefing_context["scenario_evaluation_status"] = "CONFIGURED" if scenario_definitions else "NOT_CONFIGURED"
    briefing = build_market_briefing(briefing_context)
    briefing["review_gates"].append({
        "id": "EVIDENCE_INTEGRITY",
        "status": "NO_REVIEW_FLAGS" if coverage_report["status"] == "COVERAGE_REPORTED" else "REVIEW_REQUIRED",
        "coverage_status": coverage_report["status"],
    })

    evidence_refs = []
    for node in evidence_graph.get("nodes", []):
        evidence_refs.append({"ref_id": node.get("node_id"),
                             "available_at": node.get("available_at")})
    assessment = assess_decision_context({
        "instrument": instrument, "as_of": as_of, "briefing": briefing,
        "scenarios": scenarios, "evidence_refs": evidence_refs,
    })
    payload = {
        "schema_version": SCHEMA_VERSION,
        "instrument": instrument.upper(),
        "as_of": cutoff.isoformat().replace("+00:00", "Z"),
        "scenarios": scenarios,
        "hypothesis_reasoning": hypothesis_report,
        "evidence_bundles": bundles,
        "briefing": briefing,
        "decision_assessment": assessment,
        "coverage_integrity": coverage_report,
        "input_fingerprint": _hash({"graph": evidence_graph,
                                   "scenario_definitions": scenario_definitions,
                                   "context_snapshot": context_snapshot,
                                   "hypothesis_definitions": hypothesis_definitions}),
        "risk_review": "NOT_PERFORMED",
        "execution": "NOT_REQUESTED",
        "limitations": [
            "This composition layer only joins existing deterministic components.",
            "Input snapshots are not fetched, independently authenticated, or persisted here.",
            "Scenario ACTIVE is a configuration match, not a trading signal.",
            "Hypothesis comparison is predicate-based evidence bookkeeping, not calibrated inference.",
            "Decision assessment is not risk approval or execution authorization.",
        ],
    }
    payload["review_id"] = "mr_" + payload["input_fingerprint"][:32]
    return payload
