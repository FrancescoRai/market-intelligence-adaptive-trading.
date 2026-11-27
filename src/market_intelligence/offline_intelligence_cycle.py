"""Offline read-only intelligence composition over local OHLC Parquet."""
from __future__ import annotations
import json
from pathlib import Path
from .offline_parquet_review_workflow import run_offline_parquet_review
from .market_outlook_engine import build_market_outlook
from .hypothesis_reasoning import compare_hypotheses
from .artifact_lineage import build_lineage_manifest, verify_lineage_manifest
from .settings import settings
from .mt5_adapter import _safe_symbol
from .forecast_outcome_review import review_persisted_forecast_outcomes
from .global_market_context import build_global_market_context
from .cross_domain_relationships import build_cross_domain_relations\nfrom .horizon_coverage import build_horizon_coverage\nfrom .local_reasoner_contract import build_reasoner_request

DEFAULT_HORIZONS = [
    {"horizon": "intraday", "timeframe": "M15", "monitor_conditions": [], "invalidation_conditions": []},
    {"horizon": "short_term", "timeframe": "H1", "monitor_conditions": [], "invalidation_conditions": []},
    {"horizon": "swing", "timeframe": "H4", "monitor_conditions": [], "invalidation_conditions": []},
    {"horizon": "macro_structure", "timeframe": "D1", "monitor_conditions": [], "invalidation_conditions": []},
]

DEFAULT_HYPOTHESES = [
    {"hypothesis_id": "bullish_structure", "statement": "Directional evidence supports bullish structure",
     "predicates": [{"role": "SUPPORTS", "source_collection": "market_state", "field": "direction", "operator": "eq", "value": "BULLISH"},
                    {"role": "CONTRADICTS", "source_collection": "market_state", "field": "direction", "operator": "eq", "value": "BEARISH"}]},
    {"hypothesis_id": "bearish_structure", "statement": "Directional evidence supports bearish structure",
     "predicates": [{"role": "SUPPORTS", "source_collection": "market_state", "field": "direction", "operator": "eq", "value": "BEARISH"},
                    {"role": "CONTRADICTS", "source_collection": "market_state", "field": "direction", "operator": "eq", "value": "BULLISH"}]},
]

def _lineage_integrity_passed(checks: dict) -> bool:
    return (isinstance(checks, dict) and checks.get("valid") is True
            and checks.get("manifest_hash_valid") is True and checks.get("files_valid") is True)

def _persist(root: Path, name: str, payload: dict) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    path = root / (name + ".json")
    encoded = json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if path.exists():
        if path.read_text(encoding="utf-8") != encoded:
            raise FileExistsError(f"artifact collision: {path}")
    else:
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(encoded, encoding="utf-8")
        tmp.replace(path)
    return path

def run_offline_intelligence_cycle(*, symbol: str, timeframes: tuple[str, ...] = ("M15", "H1", "H4", "D1"),
                                   as_of: str | None = None, horizons: list[dict] | None = None,
                                   hypotheses: list[dict] | None = None) -> dict:
    base = run_offline_parquet_review(symbol=symbol, timeframes=timeframes, as_of=as_of)
    data = settings.data_dir
    thesis = json.loads(Path(base["thesis_snapshot"]).read_text(encoding="utf-8"))
    context = json.loads(Path(base["context_snapshot"]).read_text(encoding="utf-8"))
    scenarios = json.loads(Path(base["scenario_snapshot"]).read_text(encoding="utf-8"))
    outlook = build_market_outlook(thesis, horizons or DEFAULT_HORIZONS, as_of=base["as_of"])
    safe_symbol = _safe_symbol(symbol)
    outlook_path = _persist(data / "offline_outlook" / safe_symbol, outlook["outlook_hash"], outlook)

    reasoning = None
    graph = context.get("evidence_graph")
    definitions = hypotheses if hypotheses is not None else DEFAULT_HYPOTHESES
    if isinstance(graph, dict) and isinstance(graph.get("nodes"), list):
        reasoning = compare_hypotheses(graph, definitions, as_of=base["as_of"])
    else:
        reasoning = {"status": "NOT_AVAILABLE", "reason": "Persisted context lacks a usable evidence_graph",
                     "hypothesis_definitions": definitions}

    artifacts = [
        {"artifact_id": "context", "role": "context", "path": base["context_snapshot"],
         "schema_version": context.get("schema_version"), "observed_at": base["as_of"]},
        {"artifact_id": "scenarios", "role": "scenario", "path": base["scenario_snapshot"],
         "parent_artifact_ids": ["context"], "schema_version": scenarios.get("schema_version"), "observed_at": base["as_of"]},
        {"artifact_id": "thesis", "role": "other", "path": base["thesis_snapshot"],
         "parent_artifact_ids": ["context", "scenarios"], "schema_version": thesis.get("schema_version"), "observed_at": base["as_of"]},
        {"artifact_id": "outlook", "role": "other", "path": str(outlook_path),
         "parent_artifact_ids": ["thesis"], "schema_version": outlook.get("schema_version"), "observed_at": base["as_of"]},
    ]
    if base.get("review_path") and Path(base["review_path"]).is_file():
        artifacts.append({"artifact_id": "review", "role": "review", "path": base["review_path"],
                          "parent_artifact_ids": ["context", "scenarios"], "schema_version": "review-report",
                          "observed_at": base["as_of"]})
    lineage = build_lineage_manifest(instrument=symbol, as_of=base["as_of"], artifacts=artifacts)
    checks = verify_lineage_manifest(lineage, verify_files=True)
    lineage_path = _persist(data / "offline_lineage" / safe_symbol, lineage["manifest_hash"], lineage)
    outcome_review = review_persisted_forecast_outcomes(symbol=symbol, dimensions=("timeframe", "model_version"))
    global_context = build_global_market_context(data / "global_context", as_of=base["as_of"])
    global_context_path = _persist(data / "global_context_reports" / safe_symbol, global_context["context_hash"], global_context)\n    cross_domain = build_cross_domain_relations(global_context, as_of=base["as_of"])\n    cross_domain_path = _persist(data / "cross_domain_reports" / safe_symbol, cross_domain["hash"], cross_domain)\n    timeframe_status = {tf: {"status": "AVAILABLE", **inventory} for tf, inventory in base.get("parquet_inventory", {}).items()}\n    horizon_coverage = build_horizon_coverage(instrument=symbol, as_of=base["as_of"], timeframe_status=timeframe_status)\n    evidence_ids = {str(node.get("node_id")) for node in graph.get("nodes", []) if isinstance(node, dict) and node.get("node_id")} if isinstance(graph, dict) else set()\n    learning_context = build_learning_context(data / "forecast_ledger", instrument=symbol, as_of=base["as_of"])\n    reasoner_context = {"context": context, "global_context": global_context, "cross_domain": cross_domain, "horizon_coverage": horizon_coverage, "thesis": thesis, "scenario_candidates": scenarios, "hypothesis_reasoning": reasoning, "learning_context": learning_context}\n    reasoner_request = build_reasoner_request(instrument=symbol, as_of=base["as_of"], context_packet=reasoner_context, question="Analyze competing market scenarios across monthly, weekly, daily and tactical horizons. Identify relevant macro/intermarket/options evidence, levels, triggers, invalidations, missing data and contradictions. Do not invent probabilities.")
    reasoner_request["request"]["context"]["evidence_registry"] = sorted(evidence_ids)\n    local_reasoner_result = None\n    if invoke_local_model:\n        if not local_model:\n            local_reasoner_result = {"status": "MODEL_NOT_CONFIGURED", "execution_authorized": False}\n        else:\n            local_reasoner_result = invoke_local_reasoner(reasoner_request, model=local_model, evidence_ids=evidence_ids)\n    lineage_ok = _lineage_integrity_passed(checks)
    packet_status = "COMPOSED_REQUIRES_RUNTIME_VALIDATION" if lineage_ok else "BLOCKED_LINEAGE_INTEGRITY"
    packet = {"schema_version": "offline-intelligence-cycle/0.1.3", "instrument": symbol, "as_of": base["as_of"],
              "source_mode": "LOCAL_PARQUET_OFFLINE", "review": base, "context": context,
              "scenarios": scenarios, "thesis": thesis, "outlook": outlook,
              "hypothesis_reasoning": reasoning, "persisted_outcome_review": outcome_review, "learning_context": learning_context, "local_reasoner_result": local_reasoner_result, "global_market_context": global_context,
              "global_market_context_path": str(global_context_path), "cross_domain_relationships": cross_domain,
              "cross_domain_relationships_path": str(cross_domain_path), "horizon_coverage": horizon_coverage,\n              "local_reasoner_request": reasoner_request, "outlook_path": str(outlook_path),
              "lineage_manifest": lineage, "lineage_path": str(lineage_path),
              "lineage_verification": checks, "lineage_integrity_passed": lineage_ok, "status": packet_status,
              "live_trading_enabled": False, "execution_authorized": False,
              "limitations": ["Thesis is heuristic and non-probabilistic.",
                             "Outlook cards do not claim calibrated odds or price targets.",
                             "Hypothesis reasoning is predicate evidence bookkeeping, not calibrated inference.",
                             "Inputs remain local OHLC/derived snapshots; global domains require populated archives and source integrations.", "Learning context is cutoff-safe and descriptive; methodology review and strategy changes remain manual/controlled.", "Local model invocation is opt-in and must be explicitly configured; adapter not runtime-verified."]}
    return packet
