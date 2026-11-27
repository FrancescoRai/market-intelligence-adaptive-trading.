"""Action-oriented, deterministic translation of runtime completion audit gaps."""
from __future__ import annotations
from .runtime_completion_audit import audit_runtime_packet, audit_packet_pre_risk_readiness

ACTION_MAP={
 "input_preflight":"Inspect runtime input preflight, instrument/timeframe selection and local data availability.",
 "data_quality":"Resolve data quality vetoes; inspect OHLC integrity, source provenance and missing coverage.",
 "context_freshness":"Refresh or explicitly reject stale market/context inputs.",
 "scenario_candidates":"Review scenario definitions, trigger dependencies and evidence coverage.",
 "decision_assessment":"Resolve blocked or missing decision assessment prerequisites.",
 "forecast_output":"Check forecast composition, horizon definitions and invalidation requirements.",
 "decision_memory":"Ensure the decision record is explicitly persisted and read back.",
 "methodology_evidence":"Review evidence coverage and explicitly preserve conflict/insufficient states.",
 "portfolio_risk_inputs":"Resolve portfolio risk guard inputs before requesting a risk review.",
 "stress_inputs":"Complete stress scenario coverage and resolve invalid/missing stress inputs.",
 "execution_disabled":"Restore fail-closed execution flags; review blocked if any execution flag is enabled.",
 "risk_review":"Perform the separately controlled risk review; do not infer approval.",
 "packet_hash":"Seal and verify the canonical packet hash."
}
def diagnose_runtime_packet(packet):
    pre=audit_packet_pre_risk_readiness(packet)
    final=audit_runtime_packet(packet)
    checks=final.get("checks",{})
    gaps=[{"gate":name,"action":ACTION_MAP.get(name,"Inspect the missing gate and evidence.")} for name,value in checks.items() if value is False]
    result={"schema_version":"runtime-gap-diagnostics/0.1.0","pre_risk_status":pre.get("status"),
      "pre_risk_missing":pre.get("missing_or_not_proven",[]),"final_status":final.get("status"),
      "completion_percentage":final.get("completion_percentage"),"gaps":gaps,
      "ordered_worklist":[g["action"] for g in gaps],
      "interpretation":"Checklist derived from audit failures; it does not modify packets, waive gates, or authorize execution.",
      "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    return result
