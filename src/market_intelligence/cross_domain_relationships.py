"""Explicit cross-domain relationship observations; no causal or trading inference."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib,json
RELATION_SCHEMA="cross-domain-observation/0.1.0"

def _dt(s):
 d=datetime.fromisoformat(str(s).replace("Z","+00:00"))
 if d.tzinfo is None: raise ValueError("timezone required")
 return d.astimezone(timezone.utc)

def build_cross_domain_relations(context:dict, *, as_of:str, max_age_hours:int=168):
 cutoff=_dt(as_of); findings=[]; missing=[]
 # Only observations that explicitly encode relationship metadata are considered.
 for domain,packet in context.get("domains",{}).items():
  for rec in packet.get("records",[]):
   values=rec.get("values",{})
   relation=values.get("relationship")
   if not isinstance(relation,dict): continue
   required=("relation_id","left","right","direction","basis")
   if any(not relation.get(k) for k in required):
    missing.append({"domain":domain,"observation_id":rec.get("observation_id"),"reason":"relationship metadata incomplete"});continue
   age=(cutoff-_dt(rec["available_at"])).total_seconds()/3600
   if age<0 or age>max_age_hours:
    missing.append({"relation_id":relation["relation_id"],"reason":"outside freshness window","age_hours":age});continue
   findings.append({"relation_id":relation["relation_id"],"left":relation["left"],"right":relation["right"],
     "direction":relation["direction"],"basis":relation["basis"],"source_domain":domain,
     "observed_at":rec["observed_at"],"available_at":rec["available_at"],
     "age_hours":age,"source":rec.get("source"),"evidence_id":rec.get("observation_id"),
     "interpretation":"SOURCE_REPORTED_RELATIONSHIP_NOT_CAUSAL"})
 findings.sort(key=lambda x:(x["relation_id"],x["available_at"]))
 body={"schema_version":RELATION_SCHEMA,"as_of":cutoff.isoformat(),"max_age_hours":max_age_hours,
   "observations":findings,"excluded_or_incomplete":missing,
   "status":"AVAILABLE" if findings else "NO_EXPLICIT_RELATIONSHIP_OBSERVATIONS",
   "limitations":["No correlations are calculated from unaligned data.","Reported relationship is not causal and not a forecast.","Input source and methodology remain responsible for its own definition."]}
 body["hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
 return body
