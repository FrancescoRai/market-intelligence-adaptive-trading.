"""Deterministic trigger/invalidation monitor for frozen scenario snapshots."""
SCHEMA="scenario-trigger-monitor/0.1.0"
def monitor_scenarios(*,scenarios,observations,as_of):
 results=[]
 for s in scenarios:
  sid=s.get("scenario_id",s.get("id"))
  triggers=s.get("triggers",[]);invalidations=s.get("invalidations",[])
  matches=[];invalid=[]
  for obs in observations:
   if obs.get("available_at") is None or obs.get("available_at")>as_of:continue
   oid=obs.get("evidence_id")
   for t in triggers:
    if t.get("evidence_id")==oid and t.get("condition_met") is True:matches.append(oid)
   for inv in invalidations:
    if inv.get("evidence_id")==oid and inv.get("condition_met") is True:invalid.append(oid)
  status="INVALIDATED" if invalid else ("TRIGGERED" if matches else "UNCONFIRMED")
  results.append({"scenario_id":sid,"status":status,"trigger_evidence":sorted(set(matches)),"invalidating_evidence":sorted(set(invalid)),"as_of":as_of})
 return {"schema_version":SCHEMA,"as_of":as_of,"results":results,"execution_authorized":False}
