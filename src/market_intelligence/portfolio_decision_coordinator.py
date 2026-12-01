"""Portfolio Decision Coordinator: grouped shadow packets, shortlist and risk gates."""
from __future__ import annotations
import hashlib,json
from .portfolio_shadow_pipeline import run_portfolio_shadow_pipeline
from .opportunity_history_store import project_opportunity_history

def _hash(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def coordinate_portfolio_review(*,shadow_packets,as_of,risk_inputs,correlation_matrix=None,
 max_candidates=3,max_per_instrument=1,instrument_exposure=None,exposure_limits=None,
 defer_unknown_correlation=False,correlation_threshold=.85,account_exposure_gate=None,
 opportunity_history_root=None):
 """Run a bounded portfolio review and attach cutoff-consistent opportunity memory.

 History projection is optional and read-only; any history failure is represented
 explicitly and cannot convert the portfolio result into a pass.
 """
 result=run_portfolio_shadow_pipeline(shadow_packets=shadow_packets,as_of=as_of,
  risk_inputs=risk_inputs,correlation_matrix=correlation_matrix,max_candidates=max_candidates,
  max_per_instrument=max_per_instrument,instrument_exposure=instrument_exposure,
  exposure_limits=exposure_limits,defer_unknown_correlation=defer_unknown_correlation,
  correlation_threshold=correlation_threshold,account_exposure_gate=account_exposure_gate)
 history={"status":"NOT_CONFIGURED","projection":None}
 if opportunity_history_root is not None:
  try:
   projection=project_opportunity_history(opportunity_history_root,as_of=as_of)
   history={"status":"READ_ONLY_PROJECTED","projection":projection}
  except (OSError,ValueError,TypeError) as exc:
   history={"status":"BLOCKED","projection":None,"error_type":type(exc).__name__}
 result["opportunity_history"]=history
 result["coordinator_schema"]="portfolio-decision-coordinator/0.1.0"
 result["status_detail"]={"history_status":history["status"],"selected_count":len(result.get("selected",[])),"risk_rows":len(result.get("risk_review_results",[]))}
 result["execution_authorized"]=False;result["order_submission_allowed"]=False;result["live_trading_enabled"]=False
 result.pop("pipeline_hash",None);result["coordinator_hash"]=_hash(result)
 return result
