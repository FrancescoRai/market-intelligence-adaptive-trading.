"""Non-authorizing scenario evaluation adapter for Market State snapshots."""
from __future__ import annotations

from .scenario_engine import evaluate_scenarios


def evaluate_market_state_scenarios(snapshot: dict, definitions: list[dict]) -> dict:
    """Evaluate scenario definitions against the snapshot's evidence graph.

    This adapter intentionally does not mutate the snapshot or authorize execution.
    """
    if not isinstance(snapshot, dict):
        raise ValueError("market state snapshot must be an object")
    graph = snapshot.get("evidence_graph")
    if not isinstance(graph, dict) or not isinstance(graph.get("nodes"), list):
        raise ValueError("snapshot must include a valid evidence graph")
    if graph.get("instrument") and str(graph["instrument"]).upper() != str(snapshot.get("instrument", "")).upper():
        raise ValueError("snapshot/evidence graph instrument mismatch")
    if graph.get("as_of") and snapshot.get("as_of"):
        import pandas as pd
        g = pd.Timestamp(graph["as_of"])
        s = pd.Timestamp(snapshot["as_of"])
        g = g.tz_localize("UTC") if g.tzinfo is None else g.tz_convert("UTC")
        s = s.tz_localize("UTC") if s.tzinfo is None else s.tz_convert("UTC")
        if g > s:
            raise ValueError("evidence graph is newer than snapshot cutoff")
    evaluated = evaluate_scenarios(graph, definitions)
    return {
        "adapter_schema_version": "market-state-scenario-adapter/0.1.0",
        "snapshot_as_of": snapshot.get("as_of"),
        "instrument": snapshot.get("instrument"),
        "scenario_count": len(evaluated),
        "scenarios": evaluated,
        "execution_authorized": False,
    }
