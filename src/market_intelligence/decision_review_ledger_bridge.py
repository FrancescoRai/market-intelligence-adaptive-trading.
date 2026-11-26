"""Bridge Decision Review snapshots into immutable forecast/no-trade ledger records."""
from __future__ import annotations

from .forecast_ledger import record_forecast


def build_ledger_record_from_review(
    review: dict,
    *,
    forecast_id: str,
    model_version: str,
    timeframe: str,
    horizon_start_at: str,
    horizon_end_at: str,
    evaluation: dict,
    scenario_id: str | None = None,
    evidence_refs: list[dict] | None = None,
) -> dict:
    """Build an explicit ledger record; horizon/evaluation must be caller-defined.

    This bridge never invents horizon parameters or converts review eligibility
    into trade approval. A NO_TRADE review creates a first-class NO_TRADE record.
    """
    if not isinstance(review, dict) or not isinstance(review.get("gate"), dict):
        raise ValueError("review must contain a gate")
    gate = review["gate"]
    decision = gate.get("decision")
    if decision not in {"NO_TRADE", "ELIGIBLE_FOR_REVIEW"}:
        raise ValueError("unsupported review decision")
    snapshot_cutoff = review.get("as_of")
    if not isinstance(snapshot_cutoff, str) or not snapshot_cutoff.strip():
        raise ValueError("review cutoff required")
    scenario_eval = review.get("scenario_evaluation", {})
    scenarios = scenario_eval.get("scenarios", []) if isinstance(scenario_eval, dict) else []
    active = [s for s in scenarios if isinstance(s, dict) and s.get("status") == "ACTIVE"]
    chosen = None
    if decision == "ELIGIBLE_FOR_REVIEW":
        if not review.get("snapshot_integrity", {}).get("valid", True):
            raise ValueError("invalid snapshot cannot be recorded as forecast")
        if not active:
            raise ValueError("eligible review requires an active scenario")
        if scenario_id is None:
            if len(active) != 1:
                raise ValueError("scenario_id required when multiple active scenarios exist")
            chosen = active[0]
        else:
            chosen = next((s for s in active if s.get("scenario_id") == scenario_id), None)
            if chosen is None:
                raise ValueError("scenario_id is not among active evaluated scenarios")
    graph = review.get("snapshot_integrity", {})
    if not isinstance(graph, dict):
        graph = {}
    # Snapshot graph node refs are extracted from the scenario's matched evidence IDs.
    refs = []
    graph_snapshot = review.get("scenario_evaluation", {})
    graph_nodes = graph_snapshot.get("evidence_graph", {}).get("nodes", []) if isinstance(graph_snapshot, dict) else []
    nodes_by_id = {n.get("node_id"): n for n in graph_nodes if isinstance(n, dict) and isinstance(n.get("node_id"), str)}
    if chosen:
        matched_ids = set()
        for rule in chosen.get("trigger_evaluations", []):
            matched_ids.update(rule.get("matched_node_ids", []))
        for nid in sorted(matched_ids):
            node = nodes_by_id.get(nid)
            if node and node.get("available_at"):
                refs.append({"evidence_id":nid,"available_at":node["available_at"]})
    if evidence_refs is not None:
        if not isinstance(evidence_refs, list) or not all(isinstance(x, dict) for x in evidence_refs):
            raise ValueError("evidence_refs must be a list of objects")
        refs = list(evidence_refs)
    base = {
        "forecast_id":forecast_id,"record_type":"NO_TRADE" if decision=="NO_TRADE" else "FORECAST",
        "instrument":review.get("instrument"),"timeframe":timeframe,"issued_at":snapshot_cutoff,
        "information_cutoff":snapshot_cutoff,"horizon_start_at":horizon_start_at,
        "horizon_end_at":horizon_end_at,"model_version":model_version,
        "evaluation":evaluation,"evidence_refs":refs,
        "limitations":["Decision Review bridge creates a record only; no trade authorization or execution is implied."],
    }
    if chosen:
        base["scenario"]={
            "scenario_id":chosen["scenario_id"],"hypothesis":chosen["hypothesis"],
            "statement":chosen.get("title",chosen["scenario_id"]),
            "trigger":chosen.get("trigger_evaluations") or [{"status":"ACTIVE","matched_evidence_refs":refs}],
            "invalidation":chosen.get("invalidation_evaluations") or [{"status":"NOT_DEFINED_IN_EVALUATOR"}],
        }
    else:
        base["no_trade_reason"]="; ".join(gate.get("blockers",[])) or "Review returned NO_TRADE"
        base["scenario"]=None
    return base


def persist_review_record(root, review: dict, **kwargs):
    """Persist the constructed record in the immutable Forecast Ledger."""
    record=build_ledger_record_from_review(review,**kwargs)
    return record_forecast(root,record)
