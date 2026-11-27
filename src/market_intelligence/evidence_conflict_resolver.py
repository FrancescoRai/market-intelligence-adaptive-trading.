"""Explicitly exposes evidence conflicts without majority voting or forced conclusions."""
SCHEMA="evidence-conflict-resolver/0.1.0"
def resolve_conflicts(evidence,*,as_of):
 usable=[e for e in evidence if e.get("available_at") and e["available_at"]<=as_of]
 groups={}
 for e in usable:
  key=e.get("claim_key")
  if not key:continue
  groups.setdefault(key,[]).append(e)
 out=[]
 for key,items in sorted(groups.items()):
  values={}
  for e in items:values.setdefault(str(e.get("claim_value")),[]).append(e)
  conflict=len(values)>1
  out.append({"claim_key":key,"status":"CONFLICT" if conflict else "CONSISTENT","claim_values":[{"value":v,"evidence_ids":sorted(str(x.get("evidence_id")) for x in arr)} for v,arr in sorted(values.items())],"count":len(items),"resolution":"UNRESOLVED_CONFLICT" if conflict else "NO_CONFLICT_DETECTED"})
 return {"schema_version":SCHEMA,"as_of":as_of,"groups":out,"conflict_count":sum(x["status"]=="CONFLICT" for x in out),"resolution_policy":"Expose conflicts; no majority vote or automatic source precedence."}
