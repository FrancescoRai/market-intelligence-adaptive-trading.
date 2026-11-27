"""Event-risk window evaluator for externally supplied economic/event calendars.

No calendar is fetched here. The caller must provide timestamped, provenance-bearing
events. This module flags proximity and data quality; it does not predict impact.
"""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json
def _utc(v):
 d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def evaluate_event_risk(events,*,as_of,instrument=None,pre_event_minutes=30,post_event_minutes=30,minimum_impact="HIGH"):
 cutoff=_utc(as_of);threshold={"LOW":1,"MEDIUM":2,"HIGH":3,"CRITICAL":4}.get(str(minimum_impact).upper())
 if threshold is None:raise ValueError("invalid minimum impact")
 if pre_event_minutes<0 or post_event_minutes<0:raise ValueError("windows must be nonnegative")
 rows=[];blockers=[];excluded=[]
 for i,e in enumerate(events or []):
  if not isinstance(e,dict):excluded.append({"index":i,"reason":"NOT_OBJECT"});continue
  eid=str(e.get("event_id") or "")
  try:stamp=_utc(e.get("scheduled_at"))
  except Exception:excluded.append({"index":i,"event_id":eid,"reason":"INVALID_EVENT_TIMESTAMP"});continue
  impact=str(e.get("impact","UNKNOWN")).upper();rank={"LOW":1,"MEDIUM":2,"HIGH":3,"CRITICAL":4}.get(impact)
  if rank is None:excluded.append({"index":i,"event_id":eid,"reason":"UNKNOWN_IMPACT"});continue
  currencies=e.get("currencies") or e.get("affected_assets") or []
  if instrument and currencies and str(instrument).upper() not in [str(x).upper() for x in currencies] and not any(str(instrument).upper().startswith(str(x).upper()) for x in currencies):continue
  if not eid:excluded.append({"index":i,"reason":"MISSING_EVENT_ID"});continue
  if not e.get("source"):excluded.append({"index":i,"event_id":eid,"reason":"MISSING_SOURCE_PROVENANCE"});continue
  try:
   source_as_of=_utc(e.get("source_as_of"))
  except Exception:
   excluded.append({"index":i,"event_id":eid,"reason":"MISSING_SOURCE_AS_OF"});continue
  if source_as_of>cutoff:
   excluded.append({"index":i,"event_id":eid,"reason":"FUTURE_SOURCE_AS_OF"});continue
  delta=(stamp-cutoff).total_seconds()/60
  window=delta<=pre_event_minutes and delta>=-post_event_minutes
  eligible=rank>=threshold
  status="IN_WINDOW" if window and eligible else "UPCOMING" if delta>pre_event_minutes and eligible else "PAST_WINDOW" if delta< -post_event_minutes and eligible else "LOWER_IMPACT"
  if window and eligible:blockers.append("EVENT_WINDOW:"+eid)
  rows.append({"event_id":eid,"name":str(e.get("name","")),"scheduled_at":stamp.isoformat(),"minutes_until_event":delta,"impact":impact,"currencies_or_assets":currencies,"source":e.get("source"),"source_as_of":source_as_of.isoformat(),"status":status,"window_applies":window and eligible})
 rows.sort(key=lambda x:x["scheduled_at"])
 payload={"schema_version":"event-risk-window/0.1.0","instrument":instrument,"as_of":cutoff.isoformat(),"status":"BLOCKED" if blockers else "INCOMPLETE" if excluded else "PASS","events":rows,"blockers":sorted(set(blockers)),"excluded":excluded,"policy":{"pre_event_minutes":pre_event_minutes,"post_event_minutes":post_event_minutes,"minimum_impact":minimum_impact},"limitations":["Calendar data must be supplied by caller and verified; no data is fetched.","Instrument-to-event mapping is simplistic and requires explicit asset/currency coverage.","A blocked event window is a review constraint, not a market forecast or order-control.","No surprise, consensus, revision, or historical event-response model is included."],"execution_authorized":False}
 payload["event_risk_hash"]=_hash(payload);return payload
