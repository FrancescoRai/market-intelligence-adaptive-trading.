"""Temporal horizon index describing coverage and freshness in existing local context."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json
HORIZONS={"monthly":["MN1"],"weekly":["W1"],"daily":["D1"],"strategic":["MN1","W1","D1"],"tactical":["H4","H1"],"operational":["M30","M15","M5","M1"]}

def build_horizon_coverage(*, instrument:str, as_of:str, timeframe_status:dict):
 dt=datetime.fromisoformat(as_of.replace("Z","+00:00"))
 if dt.tzinfo is None: raise ValueError("as_of timezone required")
 horizons={}
 for label,tfs in HORIZONS.items():
  entries={tf:timeframe_status.get(tf,{"status":"NOT_SUPPLIED"}) for tf in tfs}
  available=sum(1 for x in entries.values() if isinstance(x,dict) and x.get("status") in ("AVAILABLE","OK","PASS"))
  horizons[label]={"required_timeframes":list(tfs),"coverage":entries,"available_count":available,
    "total_count":len(tfs),"status":"AVAILABLE" if available==len(tfs) else "PARTIAL" if available else "NOT_AVAILABLE"}
 body={"schema_version":"horizon-coverage/0.1.0","instrument":instrument,"as_of":dt.astimezone(timezone.utc).isoformat(),"horizons":horizons,
  "limitations":["Coverage labels do not imply predictive skill.","Availability depends on instrument history and data source."]}
 body["hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
 return body
