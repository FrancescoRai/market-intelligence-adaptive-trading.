"""Multi-instrument operational surveillance over the integrated review cycle."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json
from .operational_review_cycle import run_operational_review_cycle
from .multi_asset_intelligence import build_multi_asset_intelligence
SCHEMA="multi-instrument-operational-review/0.1.0"
def _instant(value):
 if not isinstance(value,str):raise ValueError("timezone-aware as_of required")
 d=datetime.fromisoformat(value.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone-aware as_of required")
 return d.astimezone(timezone.utc)
def _hash(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def run_multi_instrument_operational_review(*,cycles,as_of,shared_portfolio_context=None,multi_asset_inputs=None,invoke_model=False,model=None,endpoint="http://127.0.0.1:11434/api/generate",timeout_seconds=120):
 cutoff=_instant(as_of);cutoff_text=cutoff.isoformat().replace("+00:00","Z")
 if not isinstance(cycles,list) or not cycles:raise ValueError("non-empty cycles list required")
 normalized=[];seen=set()
 for spec in cycles:
  if not isinstance(spec,dict):raise ValueError("each cycle must be an object")
  symbol=str(spec.get("instrument") or spec.get("perception",{}).get("instrument") or "").strip().upper()
  if not symbol:raise ValueError("instrument missing in cycle")
  if symbol in seen:raise ValueError("duplicate instrument: "+symbol)
  seen.add(symbol)
  if not isinstance(spec.get("perception"),dict) or not isinstance(spec.get("artifacts"),dict):raise ValueError("perception and artifacts required for "+symbol)
  normalized.append((symbol,spec))
 results=[]
 for symbol,spec in sorted(normalized,key=lambda x:x[0]):
  portfolio=spec.get("portfolio_context",shared_portfolio_context)
  result=run_operational_review_cycle(perception=spec["perception"],as_of=cutoff_text,artifacts=spec["artifacts"],order_intent_directory=spec.get("order_intent_directory"),order_intent_store_path=spec.get("order_intent_store_path"),instrument=symbol,operating_mode=spec.get("operating_mode","SHADOW"),decision_context=spec.get("decision_context"),historical_context=spec.get("historical_context"),opportunity_context=spec.get("opportunity_context"),portfolio_context=portfolio,knowledge_context=spec.get("knowledge_context"),operator_objectives=spec.get("operator_objectives"),invoke_model=invoke_model,model=model,endpoint=endpoint,timeout_seconds=timeout_seconds)
  results.append(result)
 counts={"instruments":len(results),"blocked":sum(x["status"]=="BLOCKED" for x in results),"limited":sum(x["status"]=="LIMITED" for x in results),"ready_for_review":sum(x["status"]=="READY_FOR_REVIEW" for x in results),"model_invocations":sum(x["model_invocation"].get("status")=="RESPONSE_RECEIVED" for x in results)}
 multi_asset=None
 if multi_asset_inputs is not None:
  if not isinstance(multi_asset_inputs,dict):raise ValueError("multi_asset_inputs must be an object")
  multi_asset=build_multi_asset_intelligence(assessments=multi_asset_inputs["assessments"],as_of=cutoff_text,stop_risk_by_symbol=multi_asset_inputs["stop_risk_by_symbol"],returns_by_symbol=multi_asset_inputs["returns_by_symbol"],return_observation_cutoff=multi_asset_inputs["return_observation_cutoff"],correlation_threshold=multi_asset_inputs.get("correlation_threshold","0.85"),min_observations=multi_asset_inputs.get("min_observations",30),max_review_candidates=multi_asset_inputs.get("max_review_candidates",3),portfolio_contract_inputs=multi_asset_inputs.get("portfolio_contract_inputs"))
  if not multi_asset.get("review_evidence_complete",multi_asset["correlation_evidence_complete"]):counts["limited"]+=1
 status="BLOCKED" if counts["blocked"] else "LIMITED" if counts["limited"] else "READY_FOR_REVIEW"
 actions=[]
 for result in results:
  for action in result.get("next_actions",[]):
   actions.append({"instrument":result["instrument"],**action})
 actions.sort(key=lambda x:(x.get("priority","P9"),x["instrument"],x.get("action","")))
 output={"schema_version":SCHEMA,"as_of":cutoff_text,"status":status,"counts":counts,"instruments":[{"instrument":x["instrument"],"status":x["status"],"system_posture":x["operational_consciousness"]["system_posture"],"blocker_count":len(x["operational_consciousness"].get("blockers",[])),"warning_count":len(x["operational_consciousness"].get("warnings",[])),"order_counts":x["order_intent_book"].get("counts",{}),"cycle_hash":x["cycle_hash"]} for x in results],"cycles":results,"multi_asset_intelligence":multi_asset,"next_actions":actions,"portfolio_context_shared":shared_portfolio_context is not None,"portfolio_interpretation":"Shared portfolio context is passed through as supplied; cross-asset concentration is calculated only when explicit multi_asset_inputs are provided.","policy":{"execution_authorized":False,"order_submission_allowed":False,"broker_connection_allowed":False,"live_trading_enabled":False}}
 output["batch_hash"]=_hash({k:v for k,v in output.items() if k!="cycles"});return output
