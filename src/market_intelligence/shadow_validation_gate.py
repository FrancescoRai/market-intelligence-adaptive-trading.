"""Evidence-gated shadow/paper readiness. Review only, never order execution."""
from __future__ import annotations
from decimal import Decimal,InvalidOperation

def _number(v,name):
 if isinstance(v,bool):raise ValueError(f"{name} must be numeric")
 try:x=Decimal(str(v))
 except (ValueError,TypeError,InvalidOperation):raise ValueError(f"{name} must be numeric")
 if not x.is_finite():raise ValueError(f"{name} must be finite")
 return x

def assess_shadow_validation(*,evidence,thresholds=None):
 if not isinstance(evidence,dict):raise ValueError("evidence object required")
 t={"minimum_closed_observations":100,"minimum_resolved_forecasts":100,"minimum_coverage":Decimal("0.90"),"maximum_drawdown_r":Decimal("10"),"minimum_expectancy_r":Decimal("0")}
 if thresholds is not None:
  if not isinstance(thresholds,dict):raise ValueError("thresholds must object")
  unknown=set(thresholds)-set(t)
  if unknown:raise ValueError("unknown threshold keys: "+",".join(sorted(unknown)))
  t.update(thresholds)
 required=("closed_paper_observations","resolved_forecasts","forecast_resolution_coverage","expectancy_r","max_drawdown_r","chronological","out_of_sample","data_integrity","point_in_time_verified","cost_model_included","manual_review_completed")
 checks=[];blockers=[]
 for key in required:
  val=evidence.get(key);ok=val is not None
  if key in {"chronological","out_of_sample","data_integrity","point_in_time_verified","cost_model_included","manual_review_completed"}:ok=val is True
  checks.append({"name":key,"status":"PASS" if ok else "FAIL","evidence":val})
  if not ok:blockers.append("EVIDENCE_MISSING_OR_FALSE:"+key)
 try:
  raw_closed=evidence.get("closed_paper_observations");raw_resolved=evidence.get("resolved_forecasts")
  if isinstance(raw_closed,bool) or isinstance(raw_resolved,bool) or not isinstance(raw_closed,int) or not isinstance(raw_resolved,int):raise ValueError("counts must be integers")
  closed=raw_closed;resolved=raw_resolved
  if closed<0 or resolved<0:raise ValueError("counts invalid")
  coverage=_number(evidence.get("forecast_resolution_coverage",0),"coverage");expectancy=_number(evidence.get("expectancy_r",0),"expectancy");drawdown=_number(evidence.get("max_drawdown_r",0),"drawdown")
  minimum_coverage=_number(t["minimum_coverage"],"minimum_coverage");maximum_dd=_number(t["maximum_drawdown_r"],"maximum_drawdown_r");minimum_exp=_number(t["minimum_expectancy_r"],"minimum_expectancy_r")
  minimum_closed=int(t["minimum_closed_observations"]);minimum_resolved=int(t["minimum_resolved_forecasts"])
  if minimum_closed<1 or minimum_resolved<1 or minimum_coverage<0 or minimum_coverage>1 or maximum_dd<0:raise ValueError("thresholds out of bounds")
  if coverage<0 or coverage>1 or drawdown<0:raise ValueError("metric out of bounds")
  if closed<minimum_closed:blockers.append("MINIMUM_PAPER_OBSERVATIONS_NOT_MET")
  if resolved<minimum_resolved:blockers.append("MINIMUM_RESOLVED_FORECASTS_NOT_MET")
  if coverage<minimum_coverage:blockers.append("FORECAST_COVERAGE_BELOW_THRESHOLD")
  if expectancy<minimum_exp:blockers.append("EXPECTANCY_BELOW_THRESHOLD")
  if drawdown>maximum_dd:blockers.append("DRAWDOWN_ABOVE_THRESHOLD")
 except (TypeError,ValueError):blockers.append("NUMERIC_EVIDENCE_INVALID")
 payload={"schema_version":"shadow-validation-gate/0.1.0","status":"PASS_FOR_SHADOW_REVIEW" if not blockers else "BLOCKED","checks":checks,"quantitative_checks":{"closed_observations":evidence.get("closed_paper_observations"),"resolved_forecasts":evidence.get("resolved_forecasts"),"coverage":evidence.get("forecast_resolution_coverage"),"expectancy_r":evidence.get("expectancy_r"),"max_drawdown_r":evidence.get("max_drawdown_r")},"thresholds":t,"blockers":sorted(set(blockers)),"paper_review_allowed":not blockers,"live_trading_ready":False,"execution_authorized":False,"limitations":["Evidence is operator supplied and not independently verified by this gate.","PASS only permits supervised shadow/paper review; it is not proof of edge or live readiness.","Thresholds must be justified, frozen before evaluation, and applied to genuinely out-of-sample data."]}
 return payload
