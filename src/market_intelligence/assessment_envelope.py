"""Build a normalized assessment envelope from existing MIE context objects."""
from __future__ import annotations


def build_assessment_envelope(context: dict, briefing: dict) -> dict:
    if not isinstance(context, dict) or not isinstance(briefing, dict):
        raise ValueError("context and briefing must be objects")
    if context.get("instrument") != briefing.get("instrument"):
        raise ValueError("context and briefing instrument mismatch")
    if context.get("as_of") != briefing.get("as_of"):
        raise ValueError("context and briefing cutoff mismatch")
    scenarios = context.get("scenarios")
    if not isinstance(scenarios, list):
        raise ValueError("context.scenarios must be a list")
    graph = context.get("evidence_graph")
    if not isinstance(graph, dict) or not isinstance(graph.get("nodes"), list):
        raise ValueError("context requires evidence_graph.nodes")
    refs = []
    for node in graph["nodes"]:
        if not isinstance(node, dict):
            raise ValueError("evidence graph node must be object")
        node_id = node.get("node_id")
        available_at = node.get("available_at")
        if not isinstance(node_id, str) or not node_id:
            raise ValueError("graph node requires node_id")
        if not isinstance(available_at, str) or not available_at:
            raise ValueError(f"graph node {node_id} requires available_at")
        refs.append({"ref_id": node_id, "available_at": available_at})
    return {
        "instrument": context["instrument"],
        "as_of": context["as_of"],
        "briefing": briefing,
        "scenarios": scenarios,
        "evidence_refs": refs,
    }
