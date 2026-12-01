"""Structured human-readable portfolio review briefing from coordinator output."""
from __future__ import annotations
import hashlib,json

def _hash(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def build_portfolio_review_briefing(coordinator_result):
 if not isinstance(coordinator_result,dict):raise ValueError("coordinator_result mapping required")
 selected=coordinator_result.get("selected",[]);risk=coordinator_result.get("risk_review_results",[])
 if not isinstance(selected,list) or not isinstance(risk,list):raise ValueError("invalid result structure")
 risk_by={(x.get("instrument"),x.get("opportunity_id")):x for x in risk if isinstance(x,dict)}
 rows=[]
 for candidate in selected:
  key=(candidate.get("instrument"),candidate.get("opportunity_id"));review=risk_by.get(key,{})
  rows.append({"instrument":key[0],"opportunity_id":key[1],"direction":candidate.get("direction"),
   "classification":candidate.get("classification"),"descriptive_score":candidate.get("score"),
   "risk_review_status":review.get("status","NOT_REVIEWED"),"reason_codes":review.get("reason_codes",[])})
 blocked=sum(x.get("risk_review_status")=="BLOCKED" for x in rows)
 clear=sum(x.get("risk_review_status")=="PASS_FOR_RISK_REVIEW" for x in rows)
 review_only=sum(str(x.get("risk_review_status","")).startswith("REVIEW_ONLY") for x in rows)
 history=coordinator_result.get("opportunity_history",{})
 result={"schema_version":"portfolio-review-briefing/0.1.0","as_of":coordinator_result.get("as_of"),
  "portfolio_status":coordinator_result.get("status"),"candidate_count":len(rows),
  "risk_review_blocked":blocked,"budget_passes":clear,"review_only":review_only,"candidates":rows,
  "history_status":history.get("status"),"history_integrity":history.get("integrity_status"),
  "warnings":list(coordinator_result.get("limitations",[])),
  "interpretation":["Scores are descriptive rankings, not probabilities.","Review results do not authorize order placement."],
  "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 result["briefing_hash"]=_hash(result);return result
