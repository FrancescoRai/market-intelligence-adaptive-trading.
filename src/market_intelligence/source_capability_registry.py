"""Provider/source capability registry; configuration only, no fabricated connectivity."""
from __future__ import annotations
import hashlib,json
SCHEMA="source-capability-registry/0.1.0"
_ALLOWED={"LOCAL_FILE","MT5","HTTP","RSS","MANUAL","LOCAL_MODEL"}
def register_source(*,source_id,source_type,domains,instruments=None,timeframes=None,limitations=(),enabled=False,credential_required=False,point_in_time_supported=False):
 if not source_id or source_type not in _ALLOWED:raise ValueError("invalid source identity/type")
 packet={"schema_version":SCHEMA,"source_id":source_id,"source_type":source_type,"domains":sorted(set(domains)),"instruments":sorted(set(instruments or [])),"timeframes":sorted(set(timeframes or [])),"limitations":list(limitations),"enabled":bool(enabled),"credential_required":bool(credential_required),"point_in_time_supported":bool(point_in_time_supported)}
 packet["capability_hash"]=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest();return packet
def validate_registry(sources):
 ids=set();issues=[]
 for s in sources:
  if s.get("source_id") in ids:issues.append({"source_id":s.get("source_id"),"issue":"DUPLICATE_ID"})
  ids.add(s.get("source_id"))
  if s.get("enabled") and not s.get("domains"):issues.append({"source_id":s.get("source_id"),"issue":"ENABLED_WITHOUT_DOMAIN"})
  if s.get("enabled") and s.get("credential_required") and not s.get("limitations"):issues.append({"source_id":s.get("source_id"),"issue":"CREDENTIAL_LIMITATION_UNDOCUMENTED"})
 return {"status":"VALID" if not issues else "INVALID","source_count":len(sources),"issues":issues}
