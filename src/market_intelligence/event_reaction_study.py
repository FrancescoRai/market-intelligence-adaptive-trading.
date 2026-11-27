"""Event reaction study, strictly descriptive and point-in-time.

Calculates aligned event-window returns from supplied price observations and events.
No causality or event-driven trade signal is inferred.
"""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json,math
def _utc(x):
 d=datetime.fromisoformat(str(x).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def _num(x):
 try:v=float(x)
 except (TypeError,ValueError):return None
 return v if math.isfinite(v) and v>0 else None
def study_event_windows(events,price_rows,*,as_of,windows_minutes=(-60,-15,15,60,240)):
 cutoff=_utc(as_of);prices=[]
 for row in price_rows or []:
  try:t=_utc(row["time"]);p=_num(row["close"])
  except Exception:continue
  if t<=cutoff and p:prices.append((t,p))
 prices.sort();dedup={t:p for t,p in prices};prices=sorted(dedup.items())
 result=[];excluded=[]
 for event in events or []:
  try:ts=_utc(event["scheduled_at"])
  except Exception:excluded.append({"event":event.get("event_id"),"reason":"INVALID_TIMESTAMP"});continue
  if ts>cutoff:excluded.append({"event":event.get("event_id"),"reason":"EVENT_AFTER_AS_OF"});continue
  if not event.get("source"):excluded.append({"event":event.get("event_id"),"reason":"MISSING_PROVENANCE"});continue
  anchor=min(prices,key=lambda x:abs((x[0]-ts).total_seconds())) if prices else None
  if not anchor or abs((anchor[0]-ts).total_seconds())>86400:excluded.append({"event":event.get("event_id"),"reason":"NO_NEARBY_PRICE_ANCHOR"});continue
  row={"event_id":event.get("event_id"),"scheduled_at":ts.isoformat(),"anchor_time":anchor[0].isoformat(),"anchor_price":anchor[1],"source":event.get("source"),"windows":{}}
  for minute in windows_minutes:
   if not isinstance(minute,int):raise ValueError("window must be integer minutes")
   target=ts.timestamp()+minute*60
   candidates=[x for x in prices if x[0].timestamp()<=target]
   p=candidates[-1] if candidates else None
   if p is None:row["windows"][str(minute)]={"status":"UNAVAILABLE","return":None}
   else:row["windows"][str(minute)]={"status":"AVAILABLE","observed_time":p[0].isoformat(),"return_from_anchor":p[1]/anchor[1]-1}
  result.append(row)
 payload={"schema_version":"event-reaction-study/0.1.0","as_of":cutoff.isoformat(),"events":result,"excluded":excluded,"windows_minutes":list(windows_minutes),"limitations":["Event price responses are descriptive and not causal attribution.","Window values use last available price at/before each requested offset.","Intraday session gaps, price-source integrity, volatility and concurrent events confound event studies.","Future price observations beyond as_of excluded."],"execution_authorized":False}
 payload["study_hash"]=_hash(payload);return payload
