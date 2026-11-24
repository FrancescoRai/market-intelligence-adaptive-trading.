"""Source-agnostic, point-in-time evidence graph assembly.

The graph records observations and explicit references; it does not infer
support/contrary relationships or assign trading meaning.
"""
from __future__ import annotations

import hashlib
import json
from typing import Mapping

import pandas as pd


GRAPH_SCHEMA_VERSION = "evidence-graph/0.1.0"

_SOURCE_SPECS = {
    "swing_points": ("SWING_POINT", "pivot_time", "confirmed_at", "OBSERVATION"),
    "structure_events": ("STRUCTURE_EVENT", "event_time", "event_time", "DERIVED_EVENT"),
    "fair_value_gaps": ("FAIR_VALUE_GAP", "fvg_id", "available_at", "OBSERVATION"),
    "fvg_interactions": ("FVG_INTERACTION", "interaction_id", "available_at", "OBSERVATION"),
    "liquidity_pools": ("LIQUIDITY_POOL", "level_id", "available_at", "OBSERVATION"),
    "liquidity_state_events": ("LIQUIDITY_STATE_EVENT", "event_id", "available_at", "DERIVED_EVENT"),
}


def _json_value(value):
    if value is None or value is pd.NA:
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if hasattr(value, "item"):
        value = value.item()
    if pd.isna(value):
        return None
    if isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (list, tuple)):
        return [_json_value(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _json_value(item) for key, item in value.items()}
    return str(value)


def _stable_id(namespace: str, identity: str) -> str:
    digest = hashlib.sha256(f"{namespace}:{identity}".encode("utf-8")).hexdigest()
    return f"ev_{digest[:24]}"


def build_evidence_graph(
    sources: Mapping[str, pd.DataFrame],
    *,
    as_of: str,
    instrument: str,
    timeframe: str,
) -> dict:
    """Build deterministic nodes and explicit-reference edges at an as-of cutoff."""
    cutoff = pd.Timestamp(as_of)
    cutoff = cutoff.tz_localize("UTC") if cutoff.tzinfo is None else cutoff.tz_convert("UTC")
    nodes: list[dict] = []
    source_index: dict[str, dict[str, str]] = {}

    unknown_sources = sorted(set(sources).difference(_SOURCE_SPECS))
    if unknown_sources:
        raise ValueError(f"Unsupported evidence sources: {', '.join(unknown_sources)}")

    for source_name in sorted(sources):
        frame = sources[source_name]
        node_type, identity_column, available_column, epistemic_class = _SOURCE_SPECS[source_name]
        if frame is None or frame.empty:
            source_index[source_name] = {}
            continue
        required = {identity_column, available_column}
        if missing := sorted(required.difference(frame.columns)):
            raise ValueError(f"Missing {source_name} columns: {', '.join(missing)}")
        data = frame.copy()
        data[available_column] = pd.to_datetime(data[available_column], utc=True, errors="coerce")
        if data[available_column].isna().any():
            raise ValueError(f"Invalid {available_column} in {source_name}")
        data = data.loc[data[available_column] <= cutoff]
        identities: dict[str, str] = {}
        for record in data.to_dict(orient="records"):
            raw_identity = record.get(identity_column)
            if raw_identity is None or pd.isna(raw_identity):
                raise ValueError(f"Missing identity in {source_name}")
            identity = str(raw_identity)
            if identity in identities:
                raise ValueError(f"Duplicate {identity_column} in {source_name}: {identity}")
            node_id = _stable_id(source_name, identity)
            payload = {key: _json_value(value) for key, value in record.items()}
            nodes.append({
                "node_id": node_id,
                "node_type": node_type,
                "source_collection": source_name,
                "source_identity": identity,
                "instrument": instrument,
                "timeframe": timeframe,
                "event_time": payload.get("event_time") or payload.get("pivot_time"),
                "available_at": payload[available_column],
                "epistemic_class": epistemic_class,
                "source": payload.get("source", "UNKNOWN"),
                "detector_version": payload.get("detector_version", "UNVERSIONED"),
                "payload": payload,
            })
            identities[identity] = node_id
        source_index[source_name] = identities

    edges: list[dict] = []
    fvg_nodes = source_index.get("fair_value_gaps", {})
    for interaction in sources.get("fvg_interactions", pd.DataFrame()).to_dict(orient="records"):
        source_id = str(interaction.get("interaction_id"))
        target_id = fvg_nodes.get(str(interaction.get("fvg_id")))
        interaction_id = source_index.get("fvg_interactions", {}).get(source_id)
        if target_id and interaction_id:
            edges.append({
                "edge_id": _stable_id("edge", f"{interaction_id}:INTERACTS_WITH:{target_id}"),
                "source_node_id": interaction_id,
                "target_node_id": target_id,
                "relation": "INTERACTS_WITH",
                "basis": "EXPLICIT_FVG_ID_REFERENCE",
            })

    swing_nodes = source_index.get("swing_points", {})
    swing_lookup = {}
    for swing in sources.get("swing_points", pd.DataFrame()).to_dict(orient="records"):
        swing_lookup[(str(swing.get("pivot_time")), str(swing.get("event_type")))] = (
            swing_nodes.get(str(swing.get("pivot_time")))
        )
    for event in sources.get("structure_events", pd.DataFrame()).to_dict(orient="records"):
        pivot = event.get("level_pivot_time")
        event_time = event.get("event_time")
        if pivot is None or pd.isna(pivot) or event_time is None or pd.isna(event_time):
            continue
        # The break event schema identifies the broken pivot timestamp, not its side.
        candidates = [
            node_id for (pivot_time, _kind), node_id in swing_lookup.items()
            if pivot_time == str(pivot) and node_id
        ]
        event_id = source_index.get("structure_events", {}).get(str(event_time))
        if event_id and len(set(candidates)) == 1:
            target_id = candidates[0]
            edges.append({
                "edge_id": _stable_id("edge", f"{event_id}:BREAKS_LEVEL_DEFINED_BY:{target_id}"),
                "source_node_id": event_id,
                "target_node_id": target_id,
                "relation": "BREAKS_LEVEL_DEFINED_BY",
                "basis": "EXPLICIT_LEVEL_PIVOT_TIME_REFERENCE",
            })

    nodes.sort(key=lambda item: (item["available_at"], item["node_id"]))
    edges.sort(key=lambda item: item["edge_id"])
    return {
        "schema_version": GRAPH_SCHEMA_VERSION,
        "instrument": instrument,
        "timeframe": timeframe,
        "as_of": cutoff.isoformat(),
        "node_count": len(nodes),
        "edge_count": len(edges),
        "nodes": nodes,
        "edges": edges,
        "relationship_policy": {
            "support_and_contrary": "NOT_INFERRED",
            "proximity_based_links": "PROHIBITED",
        },
    }
