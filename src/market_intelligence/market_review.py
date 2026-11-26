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


def build_market_review(evidence_graph: dict, scenario_definitions: list[dict],
                       context_snapshot: dict) -> dict:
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

    scenarios = evaluate_scenarios(evidence_graph, scenario_definitions)
    bundles = build_directional_evidence_bundles(evidence_graph)
    briefing_context = dict(context_snapshot)
    briefing_context["evidence_graph"] = evidence_graph
    briefing_context["scenarios"] = scenarios
    briefing_context["scenario_evaluation_status"] = "CONFIGURED" if scenario_definitions else "NOT_CONFIGURED"
    briefing = build_market_briefing(briefing_context)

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
        "evidence_bundles": bundles,
        "briefing": briefing,
        "decision_assessment": assessment,
        "input_fingerprint": _hash({"graph": evidence_graph,
                                   "scenario_definitions": scenario_definitions,
                                   "context_snapshot": context_snapshot}),
        "risk_review": "NOT_PERFORMED",
        "execution": "NOT_REQUESTED",
        "limitations": [
            "This composition layer only joins existing deterministic components.",
            "Input snapshots are not fetched, independently authenticated, or persisted here.",
            "Scenario ACTIVE is a configuration match, not a trading signal.",
            "Decision assessment is not risk approval or execution authorization.",
        ],
    }
    payload["review_id"] = "mr_" + payload["input_fingerprint"][:32]
    return payload
