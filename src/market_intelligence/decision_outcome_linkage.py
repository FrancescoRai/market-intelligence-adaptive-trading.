"""A-317: audit explicit decision/forecast/outcome linkages without mutating ledgers."""
from __future__ import annotations
from datetime import datetime
def _dt(v):
 if not isinstance(v,str):return None
 try:d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError:return None
 return d if d.tzinfo else None
def audit_decision_outcome_links(*,decisions:list,forecasts:list,outcomes:list)->dict:
 if not all(isinstance(x,list) for x in (decisions,forecasts,outcomes)):raise ValueError("inputs must be lists")
 dmap={};fmap={};omap={}
 issues=[]
 for d in decisions:
  if not isinstance(d,dict) or not d.get("decision_id"):issues.append("DECISION_RECORD_INVALID");continue
  if d["decision_id"] in dmap:issues.append("DUPLICATE_DECISION_ID")
  dmap[d["decision_id"]]=d
 for f in forecasts:
  if not isinstance(f,dict) or not f.get("forecast_id"):issues.append("FORECAST_RECORD_INVALID");continue
  fmap[f["forecast_id"]]=f
 for o in outcomes:
  if not isinstance(o,dict) or not o.get("outcome_id"):issues.append("OUTCOME_RECORD_INVALID");continue
  omap[o["outcome_id"]]=o
 links=[];missing=[]
 for d in dmap.values():
  refs=d.get("forecast_refs",[])
  if not isinstance(refs,list):issues.append("FORECAST_REFS_NOT_LIST");continue
  for ref in refs:
   fid=ref.get("forecast_id") if isinstance(ref,dict) else None
   f=fmap.get(fid)
   if not f:missing.append({"decision_id":d["decision_id"],"forecast_id":fid,"status":"FORECAST_NOT_FOUND"});continue
   cutoff=_dt(d.get("information_cutoff") or d.get("decision_at"));forecast_at=_dt(f.get("forecast_at") or f.get("created_at"))
   if cutoff is None or forecast_at is None or forecast_at>cutoff:issues.append("FORECAST_CAUSAL_TIME_INVALID")
   outcome_refs=f.get("outcome_refs",[]) or f.get("outcomes",[])
   matched=[]
   for r in outcome_refs:
    oid=r.get("outcome_id") if isinstance(r,dict) else r
    if oid in omap:matched.append(omap[oid])
   if not matched:missing.append({"decision_id":d["decision_id"],"forecast_id":fid,"status":"OUTCOME_NOT_LINKED"})
   else:
    for o in matched:
     observed=_dt(o.get("observed_at") or o.get("outcome_at"))
     if observed is None:issues.append("OUTCOME_TIME_INVALID")
     links.append({"decision_id":d["decision_id"],"forecast_id":fid,"outcome_id":o.get("outcome_id"),"decision_cutoff":d.get("information_cutoff"),"outcome_observed_at":o.get("observed_at") or o.get("outcome_at"),"outcome_post_decision":bool(observed and cutoff and observed>cutoff)})
 return {"schema_version":"decision-outcome-link-audit/0.1.0","decision_count":len(dmap),"forecast_count":len(fmap),"outcome_count":len(omap),"link_count":len(links),"links":links,"missing":missing,"issues":sorted(set(issues)),"status":"BLOCKED" if issues else ("PARTIAL" if missing else "PASS"),"execution_authorized":False,"limitations":["This audit does not establish forecast profitability or causal attribution; links are declared and require source reconciliation."]}
