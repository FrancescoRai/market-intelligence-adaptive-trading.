"""Strict normalized market observation contract; provenance and point-in-time safe."""
from __future__ import annotations
import hashlib,json
from datetime import datetime
SCHEMA="normalized-market-observation/0.1.0"
def _dt(v):
 d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
 if d.tzinfo is None: raise ValueError("timestamp must be timezone-aware")
 return d
def normalize_observation(*,source,instrument,timeframe,observed_at,available_at,kind,values,source_ref=None):
 if not all((source,instrument,timeframe,kind)): raise ValueError("required identity fields missing")
 obs=_dt(observed_at); avail=_dt(available_at)
 if avail<obs: raise ValueError("available_at cannot precede observed_at")
 if not isinstance(values,dict) or not values: raise ValueError("values must be non-empty mapping")
 clean={}
 for k,v in values.items():
  if not isinstance(k,str) or not k: raise ValueError("value keys must be nonempty strings")
  if isinstance(v,bool) or not isinstance(v,(int,float,str)) or (isinstance(v,float) and not __import__('math').isfinite(v)): raise ValueError("unsupported or non-finite value")
  clean[k]=v
 if kind.upper()=="OHLC":
  required={"open","high","low","close"}
  if not required.issubset(clean):raise ValueError("OHLC fields missing")
  o,h,l,c=map(float,(clean["open"],clean["high"],clean["low"],clean["close"]))
  if min(o,h,l,c)<=0 or h<max(o,c) or l>min(o,c) or h<l:raise ValueError("invalid OHLC envelope")
 packet={"schema_version":SCHEMA,"source":source,"instrument":instrument,"timeframe":timeframe,"observed_at":obs.isoformat(),"available_at":avail.isoformat(),"kind":kind,"values":clean,"source_ref":source_ref}
 packet["observation_id"]=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
 return packet
def deduplicate_observations(items):
 seen=set();out=[]
 for item in items:
  ident=item.get("observation_id")
  if not ident: raise ValueError("observation_id missing")
  if ident in seen:continue
  seen.add(ident);out.append(item)
 return out
def visible_observations(items,as_of):
 cutoff=_dt(as_of)
 return [x for x in items if _dt(x["available_at"])<=cutoff]
