"""Operational readiness report: explicit checklist with conservative blocking semantics."""
from __future__ import annotations
def assess_operational_readiness(*,as_of,checks):
 if not isinstance(checks,list):raise ValueError("checks must be a list")
 normalized=[];blockers=[]
 for i,c in enumerate(checks):
  if not isinstance(c,dict) or not isinstance(c.get("name"),str) or not c["name"].strip():raise ValueError(f"check[{i}] malformed")
  status=c.get("status")
  if status not in {"PASS","FAIL","UNKNOWN","NOT_APPLICABLE"}:raise ValueError("invalid readiness status")
  item={"name":c["name"],"status":status,"evidence":c.get("evidence"),"required":c.get("required",True)}
  normalized.append(item)
  if item["required"] and status!="PASS":blockers.append(c["name"]+":"+status)
 status="NOT_READY" if blockers else "REVIEW_ONLY_READY"
 return {"schema_version":"operational-readiness/0.1.0","as_of":as_of,"status":status,"checks":normalized,"blockers":blockers,"live_trading_ready":False,"execution_authorized":False,"limitations":["REVIEW_ONLY_READY is not live/paper readiness; additional broker, data, strategy, operational and regulatory validation is required."]}
