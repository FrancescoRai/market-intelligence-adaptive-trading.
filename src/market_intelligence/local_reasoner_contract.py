"""Provider-neutral local reasoner request/response contract; safe parsing and evidence grounding."""
from __future__ import annotations
import json
REASONER_SCHEMA="local-reasoner-envelope/0.1.0"
CLAIM_CLASSES=("OBSERVATION","INTERPRETATION","HYPOTHESIS","FORECAST","UNKNOWN")
def build_reasoner_request(*, instrument:str, as_of:str, context_packet:dict, question:str="Analyze market context and competing scenarios"):
 return {"schema_version":REASONER_SCHEMA,"request":{"instrument":instrument,"as_of":as_of,"question":question,
  "instructions":["Use only supplied evidence; explicitly list missing data.","Separate observation, interpretation, hypothesis, forecast and unknown.",
  "Never fabricate citations, market prices, probabilities or sources.","Generate competing scenarios with triggers and invalidations.",
  "Discuss multi-timeframe and cross-domain context; expose disagreement.","Do not calculate sizing or authorize execution."],
  "context":context_packet,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}}
def validate_reasoner_response(response, *, evidence_ids:set[str]):
 if isinstance(response,str):
  try: response=json.loads(response)
  except json.JSONDecodeError as e: raise ValueError("response must be valid JSON") from e
 if not isinstance(response,dict): raise ValueError("response must be object")
 claims=response.get("claims",[])
 if not isinstance(claims,list): raise ValueError("claims must be list")
 violations=[]
 for i,claim in enumerate(claims):
  if not isinstance(claim,dict): violations.append({"index":i,"reason":"claim must be object"});continue
  if claim.get("classification") not in CLAIM_CLASSES: violations.append({"index":i,"reason":"invalid classification"})
  refs=claim.get("evidence_ids",[])
  if not isinstance(refs,list): violations.append({"index":i,"reason":"evidence_ids must be list"});continue
  unknown=[ref for ref in refs if ref not in evidence_ids]
  if unknown: violations.append({"index":i,"reason":"unknown evidence references","refs":unknown})
 scenarios=response.get("scenarios",[])
 if not isinstance(scenarios,list): violations.append({"reason":"scenarios must be list"})
 else:
  for i,s in enumerate(scenarios):
   if not isinstance(s,dict) or not s.get("trigger") or not s.get("invalidation"):
    violations.append({"scenario_index":i,"reason":"scenario requires trigger and invalidation"})
 return {"valid":not violations,"violations":violations,"validated_claim_count":len(claims),
  "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
