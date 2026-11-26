"""Non-authorizing scenario evaluation adapter for Market State snapshots."""
from __future__ import annotations

from datetime import datetime, timezone

from .scenario_engine import evaluate_scenarios


def _cutoff(value: str, label: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} requires an ISO timestamp")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{label} invalid timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{label} requires timezone")
    return parsed.astimezone(timezone.utc)


def evaluate_market_state_scenarios(snapshot: dict, definitions: list[dict]) -> dict:
    """Evaluate scenarios against a bounded snapshot; never authorizes execution."""
    if not isinstance(snapshot, dict):
        raise ValueError("market state snapshot must be an object")
    instrument = snapshot.get("instrument")
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("snapshot instrument is required")
    snapshot_cutoff = _cutoff(snapshot.get("as_of"), "snapshot as_of")
    graph = snapshot.get("evidence_graph")
    if not isinstance(graph, dict) or not isinstance(graph.get("nodes"), list):
        raise ValueError("snapshot must include a valid evidence graph")
    graph_instrument = graph.get("instrument")
    if graph_instrument is not None:
        if not isinstance(graph_instrument, str) or not graph_instrument.strip():
            raise ValueError("evidence graph instrument must be a non-empty string")
        if graph_instrument.strip().upper() != instrument.strip().upper():
            raise ValueError("snapshot/evidence graph instrument mismatch")
    graph_cutoff = _cutoff(graph.get("as_of"), "evidence graph as_of")
    if graph_cutoff > snapshot_cutoff:
        raise ValueError("evidence graph is newer than snapshot cutoff")
    evaluated = evaluate_scenarios(graph, definitions)
    return {
        "adapter_schema_version": "market-state-scenario-adapter/0.2.0",
        "snapshot_as_of": snapshot.get("as_of"),
        "instrument": instrument.strip().upper(),
        "scenario_count": len(evaluated),
        "scenarios": evaluated,
        "execution_authorized": False,
        "automated_execution_authorized": False,
    }
