"""Portfolio Decision Coordinator with briefing and history diagnostics."""
from __future__ import annotations
import hashlib,json
from .portfolio_shadow_pipeline import run_portfolio_shadow_pipeline
from .opportunity_history_store import project_opportunity_history
from .opportunity_history_integrity import audit_opportunity_history
from .portfolio_review_briefing import build_portfolio_review_briefing

def _hash(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def coordinate_portfolio_review(*,shadow_packets,as_of,risk_inputs,correlation_matrix=None,
 max_candidates=3,max_per_instrument=1,instrument_exposure=None,exposure_limits=None,
 defer_unknown_correlation=False,correlation_threshold=.85,account_exposure_gate=None,
 opportunity_history_root=None):
 """Compose portfolio review with PIT history and a deterministic briefing."""
 result=run_portfolio_shadow_pipeline(shadow_packets=shadow_packets,as_of=as_of,
  risk_inputs=risk_inputs,correlation_matrix=correlation_matrix,max_candidates=max_candidates,
  max_per_instrument=max_per_instrument,instrument_exposure=instrument_exposure,
  exposure_limits=exposure_limits,defer_unknown_correlation=defer_unknown_correlation,
  correlation_threshold=correlation_threshold,account_exposure_gate=account_exposure_gate)
 history={"status":"NOT_CONFIGURED","projection":None,"integrity":None}
 if opportunity_history_root is not None:
  try:
   integrity=audit_opportunity_history(opportunity_history_root,as_of=as_of)
   projection=project_opportunity_history(opportunity_history_root,as_of=as_of)
   history={"status":"READ_ONLY_PROJECTED","projection":projection,"integrity":integrity,
    "integrity_status":"VALID" if integrity.get("valid") else "INVALID"}
  except (OSError,ValueError,TypeError) as exc:
   history={"status":"BLOCKED","projection":None,"integrity":None,"error_type":type(exc).__name__}
 result["opportunity_history"]=history
 result["coordinator_schema"]="portfolio-decision-coordinator/0.3.0"
 result["status_detail"]={"history_status":history["status"],"history_integrity":history.get("integrity_status"),
  "selected_count":len(result.get("selected",[])),"risk_rows":len(result.get("risk_review_results",[]))}
 result["execution_authorized"]=False;result["order_submission_allowed"]=False;result["live_trading_enabled"]=False
 result["portfolio_briefing"]=build_portfolio_review_briefing(result)
 result.pop("pipeline_hash",None);result.pop("coordinator_hash",None);result["coordinator_hash"]=_hash(result)
 return result
