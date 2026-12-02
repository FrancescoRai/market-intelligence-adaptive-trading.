"""Fail-closed, read-only integrity audit for assembled Market State snapshots."""
from __future__ import annotations

from datetime import datetime, timezone


def _utc(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a timezone-aware ISO timestamp")
    try:
        dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{label} is invalid") from exc
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"{label} must be timezone-aware and include timezone")
    return dt.astimezone(timezone.utc)


def audit_market_state_snapshot(snapshot: dict) -> dict:
    """Inspect snapshot metadata, graph integrity and temporal boundedness.

    Findings are deterministic and non-mutating. Errors mark the audit invalid.
    """
    if not isinstance(snapshot, dict):
        raise ValueError("snapshot must be a mapping")
    instrument = snapshot.get("instrument")
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("snapshot instrument is required")
    cutoff = _utc(snapshot.get("as_of"), "snapshot as_of")
    errors, warnings = [], []
    graph = snapshot.get("evidence_graph")
    if not isinstance(graph, dict):
        errors.append("evidence_graph is missing or malformed")
        graph = {}
    graph_instrument = graph.get("instrument")
    if graph_instrument is not None and (
        not isinstance(graph_instrument, str)
        or graph_instrument.strip().upper() != instrument.strip().upper()
    ):
        errors.append("evidence_graph instrument mismatch")
    graph_cutoff = None
    try:
        graph_cutoff = _utc(graph.get("as_of"), "evidence_graph as_of")
        if graph_cutoff > cutoff:
            errors.append("evidence_graph cutoff exceeds snapshot cutoff")
    except ValueError as exc:
        errors.append(str(exc))
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    if not isinstance(nodes, list):
        errors.append("evidence_graph nodes must be a list")
        nodes = []
    if not isinstance(edges, list):
        errors.append("evidence_graph edges must be a list")
        edges = []
    node_ids, foreign, future, malformed = set(), 0, 0, 0
    for i, node in enumerate(nodes):
        if not isinstance(node, dict):
            malformed += 1
            errors.append(f"node[{i}] is not a mapping")
            continue
        nid = node.get("node_id")
        if not isinstance(nid, str) or not nid.strip():
            errors.append(f"node[{i}] missing node_id")
        elif nid in node_ids:
            errors.append(f"duplicate node_id: {nid}")
        else:
            node_ids.add(nid)
        node_instrument = node.get("instrument")
        if node_instrument is not None:
            if not isinstance(node_instrument, str) or not node_instrument.strip():
                errors.append(f"node[{i}] instrument is malformed")
            elif node_instrument.strip().upper() != instrument.strip().upper():
                foreign += 1
                errors.append(f"node[{i}] instrument mismatch")
        try:
            available = _utc(node.get("available_at"), f"node[{i}] available_at")
            if available > cutoff:
                future += 1
                errors.append(f"node[{i}] is after snapshot cutoff")
        except ValueError as exc:
            errors.append(str(exc))
    dangling = 0
    malformed_edges = 0
    for i, edge in enumerate(edges):
        if not isinstance(edge, dict):
            malformed_edges += 1
            errors.append(f"edge[{i}] is not a mapping")
            continue
        source, target = edge.get("source_node_id"), edge.get("target_node_id")
        if not isinstance(source, str) or not isinstance(target, str) or not source.strip() or not target.strip():
            malformed_edges += 1
            errors.append(f"edge[{i}] has malformed endpoint IDs")
            continue
        if source not in node_ids or target not in node_ids:
            dangling += 1
            errors.append(f"edge[{i}] references unknown node")
        if source == target:
            errors.append(f"edge[{i}] is a self-loop")
    declared_nodes = graph.get("node_count")
    declared_edges = graph.get("edge_count")
    if declared_nodes is not None and declared_nodes != len(nodes):
        errors.append("declared node_count does not match actual nodes")
    if declared_edges is not None and declared_edges != len(edges):
        errors.append("declared edge_count does not match actual edges")
    policy = graph.get("relationship_policy", {})
    if policy is not None and not isinstance(policy, dict):
        errors.append("relationship_policy must be a mapping")
    elif isinstance(policy, dict) and policy.get("cross_timeframe_directional_voting") == "PROHIBITED":
        warnings.append("Graph relationship policy prohibits cross-timeframe directional voting.")
    return {
        "schema_version": "snapshot-integrity-audit/0.1.0",
        "instrument": instrument.strip().upper(),
        "snapshot_as_of": cutoff.isoformat().replace("+00:00", "Z"),
        "valid": not errors,
        "status": "VALID" if not errors else "INVALID",
        "metrics": {
            "node_count": len(nodes), "unique_node_ids": len(node_ids),
            "edge_count": len(edges), "foreign_instrument_nodes": foreign,
            "future_nodes": future, "malformed_nodes": malformed,
            "dangling_edges": dangling, "malformed_edges": malformed_edges,
        },
        "errors": errors,
        "warnings": warnings,
        "execution_authorized": False,
    }
