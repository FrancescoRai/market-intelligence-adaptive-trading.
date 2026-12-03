"""Integrated cutoff-consistent operational review and optional local AI handoff."""
from datetime import datetime,timezone
import hashlib,json
from .operational_consciousness import build_operational_consciousness
from .order_intent_book import compile_order_intent_book
from .systemwide_operational_brief import compile_systemwide_operational_brief
from .local_agent_supervisory_brief import build_supervisory_brief
from .local_agent_perception import render_local_agent_system_brief
SCHEMA="integrated-operational-review-cycle/0.1.0"
def _cutoff(v):
 if not isinstance(v,str):raise ValueError("timezone-aware as_of required")
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone-aware as_of required")
 return d.astimezone(timezone.utc).isoformat()
def _hash(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def run_operational_review_cycle(*,perception,as_of,artifacts,order_intent_directory=None,order_intent_store_path=None,instrument=None,operating_mode="SHADOW",decision_context=None,historical_context=None,opportunity_context=None,portfolio_context=None,knowledge_context=None,operator_objectives=None,invoke_model=False,model=None,endpoint="http://127.0.0.1:11434/api/generate",timeout_seconds=120):
 if not isinstance(perception,dict) or not isinstance(artifacts,dict):raise ValueError("perception and artifacts must be objects")
 cutoff=_cutoff(as_of);symbol=str(instrument or perception.get("instrument") or "").strip().upper()
 if not symbol:raise ValueError("instrument required")
 if perception.get("instrument") and str(perception["instrument"]).upper()!=symbol:raise ValueError("perception instrument mismatch")
 p=dict(perception);p.update(instrument=symbol,cutoff=cutoff,as_of=cutoff)
 if order_intent_directory and order_intent_store_path:raise ValueError("configure either order-intent directory or event store, not both")
 if order_intent_store_path:
  from .order_intent_store import OrderIntentEventStore
  book=OrderIntentEventStore(order_intent_store_path).review_book(as_of=cutoff,instrument=symbol)
 else:
  book=compile_order_intent_book(order_intent_directory,as_of=cutoff,instrument=symbol) if order_intent_directory else {"status":"NOT_CONFIGURED","intents":[],"queue":[],"counts":{"visible":0,"invalid":0},"issues":[{"code":"ORDER_INTENT_DIRECTORY_NOT_CONFIGURED"}],"execution_authorized":False,"broker_submission_allowed":False,"live_trading_enabled":False}
 domain=dict(artifacts);domain["order_management"]={"status":"BLOCKED" if book["status"]=="BLOCKED" else "NOT_CONFIGURED" if book["status"]=="NOT_CONFIGURED" else "READY","as_of":cutoff,"artifact_hash":book.get("book_hash"),"blockers":["ORDER_INTENT_BOOK_INTEGRITY_FAILURE"] if book["status"]=="BLOCKED" else []}
 if isinstance(portfolio_context,dict):domain["portfolio"]={"status":str(portfolio_context.get("status","UNKNOWN")).upper(),"as_of":portfolio_context.get("as_of",cutoff),"artifact_hash":portfolio_context.get("summary_hash",portfolio_context.get("hash")),"blockers":portfolio_context.get("blockers",[])}
 consciousness=build_operational_consciousness(instrument=symbol,as_of=cutoff,artifacts=domain,operating_mode=operating_mode)
 orders=book.get("intents",[])
 systemwide=compile_systemwide_operational_brief(perception=p,consciousness=consciousness,decision_context=decision_context,historical_context=historical_context,opportunity_context=opportunity_context,order_intents=orders,portfolio_context=portfolio_context,knowledge_context=knowledge_context,operator_objectives=operator_objectives)
 supervisory=build_supervisory_brief(perception=p,consciousness=consciousness,learning_context=historical_context,order_intents=orders,portfolio_state=portfolio_context,operator_objectives=operator_objectives)
 context=dict(p);context.update(order_intent_book=book,operational_consciousness=consciousness,systemwide_operational_brief=systemwide,supervisory_brief=supervisory,decision_context=decision_context,opportunity_context=opportunity_context,portfolio_context=portfolio_context,knowledge_context=knowledge_context,operator_objectives=operator_objectives or [],review_cycle_policy={"as_of":cutoff,"analysis_only_if_blocked":True,"execution_authorized":False,"order_submission_allowed":False,"broker_connection_allowed":False,"live_trading_enabled":False})
 # Do not send the compiled briefs back inside each other: that repeated the
 # same perception and exposed incompatible historical output-key lists.
 model_input=dict(p);model_input.update(
  operational_posture={"system_posture":consciousness.get("system_posture"),"blockers":consciousness.get("blockers",[]),"warnings":consciousness.get("warnings",[]),"capabilities":consciousness.get("capabilities",{})},
  order_intent_book={"status":book.get("status"),"counts":book.get("counts"),"issues":book.get("issues",[]),"intents":orders,"next_actions":book.get("next_actions",[])},
  decision_context=decision_context,historical_context=historical_context,
  opportunity_context=opportunity_context,portfolio_context=portfolio_context,
  knowledge_context=knowledge_context,operator_objectives=operator_objectives or [],
  review_cycle_policy={"as_of":cutoff,"analysis_only_if_blocked":True,"execution_authorized":False,"order_submission_allowed":False,"broker_connection_allowed":False,"live_trading_enabled":False})
 prompt=render_local_agent_system_brief(model_input);invocation={"status":"NOT_INVOKED","reason":"EXPLICIT_OPT_IN_REQUIRED","execution_authorized":False,"order_submission_allowed":False}
 if invoke_model:
  if not isinstance(model,str) or not model.strip():invocation={"status":"BLOCKED","reason":"MODEL_NAME_REQUIRED","execution_authorized":False,"order_submission_allowed":False}
  else:
   from .local_model_adapter import invoke_local_model
   invocation=invoke_local_model(model_input,model=model,endpoint=endpoint,timeout_seconds=timeout_seconds)
 blockers=consciousness.get("blockers",[]);actions=list(book.get("next_actions",[]))
 if blockers:actions.insert(0,{"priority":"P0","action":"RESOLVE_SYSTEM_BLOCKERS","count":len(blockers)})
 result={"schema_version":SCHEMA,"instrument":symbol,"as_of":cutoff,"status":"BLOCKED" if consciousness["system_posture"]=="BLOCKED" else "LIMITED" if consciousness["system_posture"]=="LIMITED" else "READY_FOR_REVIEW","order_intent_book":book,"operational_consciousness":consciousness,"systemwide_operational_brief":systemwide,"supervisory_brief":supervisory,"model_context":context,"model_prompt":prompt,"model_invocation":invocation,"next_actions":actions,"policy":{"execution_authorized":False,"order_submission_allowed":False,"broker_connection_allowed":False,"live_trading_enabled":False,"deterministic_gates_override_model":True}}
 result["cycle_hash"]=_hash({k:v for k,v in result.items() if k not in {"model_prompt","model_invocation"}});return result
