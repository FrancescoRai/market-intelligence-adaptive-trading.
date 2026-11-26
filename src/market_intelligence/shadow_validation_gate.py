"""Evidence-gated shadow/paper readiness. Review only, never order execution."""
from __future__ import annotations
from decimal import Decimal,InvalidOperation
from datetime import datetime

def _number(v,name):
 try:x=Decimal(str(v))
 except (ValueError,TypeError,InvalidOperation):raise ValueError(f"{name} must be numeric")
 if not x.is_finite():raise ValueError(f"{name} must be finite")
 return x

def assess_shadow_validation(*,evidence,thresholds=None):
 """Fail-closed assessment over explicit, operator-supplied validation evidence.

 Thresholds are explicit configuration; this module does not assert universal
 trading standards or infer missing measurements.
 """
 if not isinstance(evidence,dict):raise ValueError("evidence object required")
 t={"minimum_closed_observations":100,"minimum_resolved_forecasts":100,"minimum_coverage":Decimal("0.90"),"maximum_drawdown_r":Decimal("10"),"minimum_expectancy_r":Decimal("0")}
 if thresholds:
  if not isinstance(thresholds,dict):raise ValueError("thresholds must object")
  t.update(thresholds)
 required=("closed_paper_observations","resolved_forecasts","forecast_resolution_coverage","expectancy_r","max_drawdown_r","chronological","out_of_sample","data_integrity","point_in_time_verified","cost_model_included","manual_review_completed")
 checks=[];blockers=[]
 for key in required:
  val=evidence.get(key)
  ok=val is not None
  if key in {"chronological","out_of_sample","data_integrity","point_in_time_verified","cost_model_included","manual_review_completed"}:ok=val is True
  checks.append({"name":key,"status":"PASS" if ok else "FAIL","evidence":val})
  if not ok:blockers.append("EVIDENCE_MISSING_OR_FALSE:"+key)
 try:
  closed=int(evidence.get("closed_paper_observations",0));resolved=int(evidence.get("resolved_forecasts",0))
  coverage=_number(evidence.get("forecast_resolution_coverage",0),"coverage")
  expectancy=_number(evidence.get("expectancy_r",0),"expectancy")
  drawdown=_number(evidence.get("max_drawdown_r",0),"drawdown")
  if closed<t["minimum_closed_observations"]:blockers.append("MINIMUM_PAPER_OBSERVATIONS_NOT_MET")
  if resolved<t["minimum_resolved_forecasts"]:blockers.append("MINIMUM_RESOLVED_FORECASTS_NOT_MET")
  if coverage<_number(t["minimum_coverage"],"minimum_coverage"):blockers.append("FORECAST_COVERAGE_BELOW_THRESHOLD")
  if expectancy<_number(t["minimum_expectancy_r"],"minimum_expectancy_r"):blockers.append("EXPECTANCY_BELOW_THRESHOLD")
  if drawdown>_number(t["maximum_drawdown_r"],"maximum_drawdown_r"):blockers.append("DRAWDOWN_ABOVE_THRESHOLD")
 except (TypeError,ValueError):blockers.append("NUMERIC_EVIDENCE_INVALID")
 payload={"schema_version":"shadow-validation-gate/0.1.0","status":"PASS_FOR_SHADOW_REVIEW" if not blockers else "BLOCKED","checks":checks,"quantitative_checks":{"closed_observations":evidence.get("closed_paper_observations"),"resolved_forecasts":evidence.get("resolved_forecasts"),"coverage":evidence.get("forecast_resolution_coverage"),"expectancy_r":evidence.get("expectancy_r"),"max_drawdown_r":evidence.get("max_drawdown_r")},"thresholds":t,"blockers":sorted(set(blockers)),"paper_review_allowed":not blockers,"live_trading_ready":False,"execution_authorized":False,"limitations":["Evidence is operator supplied and not independently verified by this gate.","PASS only permits supervised shadow/paper review; it is not proof of edge or live readiness.","Thresholds must be justified, frozen before evaluation, and applied to genuinely out-of-sample data."]}
 return payload
