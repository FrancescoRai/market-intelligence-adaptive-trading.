"""Source-agnostic, point-in-time evidence graph assembly.

The graph records observations and explicit references; it does not infer
support/contrary relationships or assign trading meaning.
"""
from __future__ import annotations

import hashlib
from typing import Mapping

import pandas as pd


GRAPH_SCHEMA_VERSION = "evidence-graph/0.6.0"

_SOURCE_SPECS = {
    "swing_points": ("SWING_POINT", ("pivot_time", "event_type"), "confirmed_at", "OBSERVATION"),
    "structure_events": ("STRUCTURE_EVENT", ("event_time", "event_type", "level_pivot_time"), "event_time", "DERIVED_EVENT"),
    "fair_value_gaps": ("FAIR_VALUE_GAP", "fvg_id", "available_at", "OBSERVATION"),
    "fvg_interactions": ("FVG_INTERACTION", "interaction_id", "available_at", "OBSERVATION"),
    "liquidity_pools": ("LIQUIDITY_POOL", "level_id", "available_at", "OBSERVATION"),
    "liquidity_state_events": ("LIQUIDITY_STATE_EVENT", ("level_id", "event_time", "state"), "event_time", "DERIVED_EVENT"),
    "reference_levels": ("REFERENCE_LEVEL", "level_id", "available_at", "OBSERVATION"),
    "vwap_references": ("VWAP_REFERENCE", "reference_id", "available_at", "OBSERVATION"),
    "bar_volume_profile": ("BAR_PROFILE_BIN", ("profile_id", "bin_index"), "available_at", "OBSERVATION"),
    "bar_range_tpo": ("TPO_PROFILE_BIN", ("profile_id", "bin_index"), "available_at", "OBSERVATION"),
    "initial_balance": ("INITIAL_BALANCE", "initial_balance_id", "available_at", "DERIVED_EVENT"),\n    "initial_balance_extensions": ("INITIAL_BALANCE_EXTENSION", "extension_id", "available_at", "OBSERVATION"),
    "value_migration": ("VALUE_MIGRATION", "migration_id", "available_at", "OBSERVATION"),
}


def _json_value(value):
    if value is None or value is pd.NA:
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if isinstance(value, (list, tuple)):
        return [_json_value(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _json_value(item) for key, item in value.items()}
    if hasattr(value, "item"):
        value = value.item()
    if pd.isna(value):
        return None
    if isinstance(value, (str, int, float, bool)):
        return value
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
    if pd.isna(cutoff):
        raise ValueError("Invalid evidence graph as_of timestamp")
    cutoff = cutoff.tz_localize("UTC") if cutoff.tzinfo is None else cutoff.tz_convert("UTC")
    if not instrument.strip() or not timeframe.strip():
        raise ValueError("Evidence graph instrument and timeframe are required")
    nodes: list[dict] = []
    source_index: dict[str, dict[str, str]] = {}
    source_coverage: dict[str, dict[str, int]] = {}

    unknown_sources = sorted(set(sources).difference(_SOURCE_SPECS))
    if unknown_sources:
        raise ValueError(f"Unsupported evidence sources: {', '.join(unknown_sources)}")

    for source_name in sorted(sources):
        frame = sources[source_name]
        node_type, identity_columns, available_column, epistemic_class = _SOURCE_SPECS[source_name]
        identity_columns = (identity_columns,) if isinstance(identity_columns, str) else identity_columns
        if frame is None or frame.empty:
            source_index[source_name] = {}
            source_coverage[source_name] = {"eligible_rows": 0, "included_nodes": 0}
            continue
        required = set(identity_columns) | {available_column}
        if missing := sorted(required.difference(frame.columns)):
            raise ValueError(f"Missing {source_name} columns: {', '.join(missing)}")
        data = frame.copy()
        data[available_column] = pd.to_datetime(data[available_column], utc=True, errors="coerce")
        if data[available_column].isna().any():
            raise ValueError(f"Invalid {available_column} in {source_name}")
        data = data.loc[data[available_column] <= cutoff]
        input_rows = len(data)
        identities: dict[str, str] = {}
        for record in data.to_dict(orient="records"):
            identity_parts = [record.get(column) for column in identity_columns]
            if any(value is None or pd.isna(value) for value in identity_parts):
                raise ValueError(f"Missing identity in {source_name}")
            identity = "|".join(str(value) for value in identity_parts)
            if identity in identities:
                raise ValueError(f"Duplicate identity in {source_name}: {identity}")
            node_id = _stable_id(f"{source_name}:{instrument}:{timeframe}", identity)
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
        source_coverage[source_name] = {"eligible_rows": input_rows, "included_nodes": len(identities)}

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

    pool_nodes = source_index.get("liquidity_pools", {})
    for state_event in sources.get("liquidity_state_events", pd.DataFrame()).to_dict(orient="records"):
        state_identity = "|".join(
            str(state_event.get(column)) for column in ("level_id", "event_time", "state")
        )
        state_node_id = source_index.get("liquidity_state_events", {}).get(state_identity)
        pool_node_id = pool_nodes.get(str(state_event.get("level_id")))
        if state_node_id and pool_node_id:
            edges.append({
                "edge_id": _stable_id("edge", f"{state_node_id}:OBSERVES_LIQUIDITY_POOL_STATE:{pool_node_id}"),
                "source_node_id": state_node_id,
                "target_node_id": pool_node_id,
                "relation": "OBSERVES_LIQUIDITY_POOL_STATE",
                "basis": "EXPLICIT_LEVEL_ID_REFERENCE",
            })

    swing_nodes = source_index.get("swing_points", {})
    swing_lookup = {}
    for swing in sources.get("swing_points", pd.DataFrame()).to_dict(orient="records"):
        swing_identity = str(swing.get("pivot_time")) + "|" + str(swing.get("event_type"))
        swing_lookup[(str(swing.get("pivot_time")), str(swing.get("event_type")))] = swing_nodes.get(swing_identity)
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
        structure_identity = "|".join(str(event.get(column)) for column in ("event_time", "event_type", "level_pivot_time"))
        event_id = source_index.get("structure_events", {}).get(structure_identity)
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
        "source_coverage": source_coverage,
        "nodes": nodes,
        "edges": edges,
        "relationship_policy": {
            "support_and_contrary": "NOT_INFERRED",
            "proximity_based_links": "PROHIBITED",
        },
    }


def merge_evidence_graphs(
    graphs: Mapping[str, dict],
    *,
    as_of: str,
    instrument: str,
) -> dict:
    """Merge per-timeframe graphs without voting or cross-timeframe inference."""
    cutoff = pd.Timestamp(as_of)
    if pd.isna(cutoff):
        raise ValueError("Invalid merged evidence graph as_of timestamp")
    cutoff = cutoff.tz_localize("UTC") if cutoff.tzinfo is None else cutoff.tz_convert("UTC")
    if not instrument.strip():
        raise ValueError("Merged evidence graph instrument is required")

    nodes_by_id: dict[str, dict] = {}
    source_coverage: dict[str, dict[str, int]] = {}
    graph_cutoffs: dict[str, str] = {}
    graph_timeframes = sorted(graphs)
    for timeframe in graph_timeframes:
        graph = graphs[timeframe]
        if not isinstance(graph, dict) or graph.get("instrument") != instrument:
            raise ValueError(f"Evidence graph instrument mismatch for {timeframe}")
        if graph.get("timeframe") != timeframe:
            raise ValueError(f"Evidence graph timeframe mismatch for {timeframe}")
        graph_cutoffs[timeframe] = str(graph.get("as_of", ""))
        for source in (graph.get("source_coverage") or {}):
            source_coverage.setdefault(source, {"eligible_rows": 0, "included_nodes": 0})
        for node in graph.get("nodes", []):
            if not isinstance(node, dict):
                raise ValueError(f"Invalid evidence node in {timeframe}")
            if node.get("instrument") != instrument or node.get("timeframe") != timeframe:
                raise ValueError(f"Evidence node instrument/timeframe mismatch in {timeframe}")
            available = pd.to_datetime(node.get("available_at"), utc=True, errors="coerce")
            if pd.isna(available):
                raise ValueError(f"Invalid node available_at in {timeframe}")
            if available > cutoff:
                continue
            node_id = node.get("node_id")
            if not isinstance(node_id, str) or not node_id:
                raise ValueError(f"Missing node_id in {timeframe}")
            if node_id in nodes_by_id:
                raise ValueError(f"Duplicate evidence node ID across graphs: {node_id}")
            nodes_by_id[node_id] = node

    source_coverage_by_timeframe: dict[str, dict[str, dict[str, int]]] = {}
    for timeframe in graph_timeframes:
        timeframe_sources = graphs[timeframe].get("source_coverage") or {}
        source_coverage_by_timeframe[timeframe] = {}
        for source in timeframe_sources:
            count = sum(
                node.get("source_collection") == source and node.get("timeframe") == timeframe
                for node in nodes_by_id.values()
            )
            source_coverage_by_timeframe[timeframe][source] = {
                "eligible_rows": count,
                "included_nodes": count,
            }

    for source in source_coverage:
        count = sum(node.get("source_collection") == source for node in nodes_by_id.values())
        source_coverage[source] = {"eligible_rows": count, "included_nodes": count}

    retained_ids = set(nodes_by_id)
    edges_by_id: dict[str, dict] = {}
    for timeframe in graph_timeframes:
        for edge in graphs[timeframe].get("edges", []):
            if edge.get("source_node_id") not in retained_ids or edge.get("target_node_id") not in retained_ids:
                continue
            edge_id = edge.get("edge_id")
            if not isinstance(edge_id, str) or not edge_id:
                raise ValueError(f"Missing edge_id in {timeframe}")
            if edge_id in edges_by_id:
                raise ValueError(f"Duplicate evidence edge ID across graphs: {edge_id}")
            edges_by_id[edge_id] = edge

    nodes = sorted(nodes_by_id.values(), key=lambda item: (item["available_at"], item["node_id"]))
    edges = sorted(edges_by_id.values(), key=lambda item: item["edge_id"])
    return {
        "schema_version": GRAPH_SCHEMA_VERSION,
        "instrument": instrument,
        "timeframe": "MULTI",
        "timeframes": graph_timeframes,
        "input_graph_cutoffs": graph_cutoffs,
        "as_of": cutoff.isoformat(),
        "node_count": len(nodes),
        "edge_count": len(edges),
        "source_coverage": source_coverage,
        "source_coverage_by_timeframe": source_coverage_by_timeframe,
        "nodes": nodes,
        "edges": edges,
        "relationship_policy": {
            "support_and_contrary": "NOT_INFERRED",
            "cross_timeframe_directional_voting": "PROHIBITED",
            "proximity_based_links": "PROHIBITED",
        },
    }
