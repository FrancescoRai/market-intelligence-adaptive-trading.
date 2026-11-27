"""Fail-closed readiness assessment for inputs; does not authorize trading."""
from __future__ import annotations
SCHEMA="data-readiness-gate/0.1.0"
def assess_readiness(*,required_domains,domain_status,as_of):
 checks=[]
 for domain in required_domains:
  d=domain_status.get(domain,{})
  status=d.get("status","MISSING")
  fresh=d.get("as_of")
  available=status=="AVAILABLE" and fresh is not None and fresh<=as_of
  checks.append({"domain":domain,"status":status,"as_of":fresh,"ready":available,"reason":None if available else "MISSING_STALE_OR_UNAVAILABLE"})
 ready=bool(checks) and all(x["ready"] for x in checks)
 return {"schema_version":SCHEMA,"as_of":as_of,"status":"READY_FOR_ANALYSIS" if ready else "DEGRADED_BLOCKED","checks":checks,"analysis_allowed":ready,"execution_authorized":False,"live_trading_enabled":False}
