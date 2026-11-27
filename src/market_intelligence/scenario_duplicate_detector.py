"""Deterministic duplicate scenario detection by stable content fingerprint."""
import hashlib,json
SCHEMA="scenario-duplicate-detection/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def detect_duplicates(candidates):
 groups={}
 for c in candidates or []:
  if not isinstance(c,dict):continue
  fingerprint=_hash({"instrument":c.get("instrument"),"timeframe":c.get("timeframe"),"direction":c.get("direction"),"type":c.get("scenario_type"),"trigger":c.get("trigger"),"invalidation":c.get("invalidation")})
  groups.setdefault(fingerprint,[]).append(c.get("scenario_id"))
 dup=[{"fingerprint":k,"scenario_ids":v,"duplicate_count":len(v)-1} for k,v in sorted(groups.items()) if len(v)>1]
 p={"schema_version":SCHEMA,"candidate_count":len(candidates or []),"duplicate_groups":dup,"duplicate_count":sum(x["duplicate_count"] for x in dup),"action":"REPORT_ONLY"}
 p["report_hash"]=_hash(p);return p
