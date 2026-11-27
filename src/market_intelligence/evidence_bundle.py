"""Directional evidence bundles built from explicit, point-in-time evidence only.

This module organizes evidence for competing hypotheses. It deliberately
avoids scoring, probability estimates, and direction inference from event names.
"""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Iterable


BUNDLE_SCHEMA_VERSION = "evidence-bundle/0.1.0"
DIRECTIONS = ("BULLISH", "BEARISH")


def _bundle_id(instrument: str, timeframe: str, as_of: str, direction: str) -> str:
    raw = "|".join((instrument, timeframe, as_of, direction, BUNDLE_SCHEMA_VERSION))
    return "eb_" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def _explicit_direction(payload: dict) -> tuple[str, str]:
    """Return a direction only when a source field explicitly declares one."""
    for field in ("evidence_direction", "resulting_trend"):
        value = payload.get(field)
        if isinstance(value, str) and value.upper() in (*DIRECTIONS, "NEUTRAL"):
            return value.upper(), field
    return "UNKNOWN", "NO_EXPLICIT_DIRECTION_FIELD"


def build_directional_evidence_bundles(
    evidence_graph: dict,
    *,
    required_sources: Iterable[str] = (),
) -> list[dict]:
    """Build bullish and bearish dossiers without voting or weighting evidence."""
    if not isinstance(evidence_graph, dict):
        raise ValueError("evidence_graph must be a dictionary")
    instrument = evidence_graph.get("instrument")
    timeframe = evidence_graph.get("timeframe")
    as_of = evidence_graph.get("as_of")
    if not all(isinstance(value, str) and value.strip() for value in (instrument, timeframe, as_of)):
        raise ValueError("Evidence graph instrument, timeframe and as_of are required")

    nodes = evidence_graph.get("nodes")
    if not isinstance(nodes, list):
        raise ValueError("Evidence graph nodes must be a list")
    cutoff = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
    if cutoff.tzinfo is None or cutoff.utcoffset() is None:
        raise ValueError("Evidence graph as_of must be timezone-aware")
    cutoff = cutoff.astimezone(timezone.utc)
    for node in nodes:
        if not isinstance(node, dict) or not node.get("node_id"):
            raise ValueError("Every evidence node must have a node_id")
        timestamp = node.get("available_at")
        if not isinstance(timestamp, str):
            raise ValueError("Every evidence node must have an ISO available_at")
        parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("Evidence node available_at must be timezone-aware")
        parsed = parsed.astimezone(timezone.utc)
        if parsed > cutoff:
            raise ValueError("Evidence graph contains a node later than its as_of cutoff")

    source_coverage = evidence_graph.get("source_coverage") or {}
    present_sources = set(source_coverage) if isinstance(source_coverage, dict) else {
        node.get("source_collection") for node in nodes
        if isinstance(node.get("source_collection"), str)
    }
    required = sorted(set(required_sources))
    missing_sources = sorted(set(required).difference(present_sources))
    coverage_status = (
        "INSUFFICIENT_EVIDENCE" if not nodes else
        "PARTIAL_COVERAGE" if missing_sources else "AVAILABLE"
    )

    bundles = []
    for hypothesis in DIRECTIONS:
        supporting = []
        contrary = []
        neutral = []
        unclassified = []
        for node in nodes:
            payload = node.get("payload") or {}
            if not isinstance(payload, dict):
                payload = {}
            observed_direction, direction_basis = _explicit_direction(payload)
            item = {
                "node_id": node["node_id"],
                "node_type": node.get("node_type", "UNKNOWN"),
                "source_collection": node.get("source_collection", "UNKNOWN"),
                "source_identity": node.get("source_identity"),
                "event_time": node.get("event_time"),
                "available_at": node.get("available_at"),
                "epistemic_class": node.get("epistemic_class", "UNKNOWN"),
                "observed_direction": observed_direction,
                "direction_basis": direction_basis,
                "source": node.get("source", "UNKNOWN"),
                "detector_version": node.get("detector_version", "UNVERSIONED"),
            }
            if observed_direction == hypothesis:
                supporting.append(item)
            elif observed_direction in DIRECTIONS and observed_direction != hypothesis:
                contrary.append(item)
            elif observed_direction == "NEUTRAL":
                neutral.append(item)
            else:
                unclassified.append(item)

        bundles.append({
            "bundle_id": _bundle_id(instrument, timeframe, as_of, hypothesis),
            "schema_version": BUNDLE_SCHEMA_VERSION,
            "instrument": instrument,
            "timeframe": timeframe,
            "as_of": as_of,
            "hypothesis": hypothesis,
            "status": coverage_status,
            "coverage": {
                "required_sources": required,
                "present_sources": sorted(present_sources),
                "missing_sources": missing_sources,
                "node_count": len(nodes),
                "source_record_counts": {
                    source: int(details.get("included_nodes", 0))
                    for source, details in sorted(source_coverage.items())
                } if isinstance(source_coverage, dict) else {},
            },
            "evidence": {
                "supporting": supporting,
                "contrary": contrary,
                "neutral": neutral,
                "unclassified": unclassified,
            },
            "counts": {
                "supporting": len(supporting),
                "contrary": len(contrary),
                "neutral": len(neutral),
                "unclassified": len(unclassified),
            },
            "assessment": {
                "result": "NOT_ASSESSED",
                "score": None,
                "probability": None,
                "reason": "Evidence is organized, not weighted or calibrated. Explicit directional fields only are classified.",
            },
            "limitations": [
                "Hypothesis relevance is read only from explicit evidence_direction/resulting_trend fields; geometric direction is not treated as support.",
                "Event names, price proximity and graph relationships do not create directional evidence.",
                "Evidence counts are not votes, confidence or probabilities.",
                "Missing sources remain visible and are not interpreted as negative evidence.",
            ],
        })
    return bundles
