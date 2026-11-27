"""Point-in-time macro event registry; records facts without asserting market impact."""
import json,hashlib
from pathlib import Path
SCHEMA="macro-event-registry/0.1.0"
def _canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
def register_event(*,event_id,name,scheduled_at,source,available_at,category,importance=None,consensus=None,previous=None,actual=None,source_ref=None):
 if not all([event_id,name,scheduled_at,source,available_at,category]):raise ValueError("required event fields missing")
 if actual is not None and available_at<scheduled_at:raise ValueError("actual cannot be recorded as available before event time")
 e={"schema_version":SCHEMA,"event_id":event_id,"name":name,"scheduled_at":scheduled_at,"source":source,"available_at":available_at,
 "category":category,"importance":importance,"consensus":consensus,"previous":previous,"actual":actual,"source_ref":source_ref}
 e["record_hash"]=hashlib.sha256(_canon(e).encode()).hexdigest();return e
def append_event(directory,event):
 if event.get("schema_version")!=SCHEMA:raise ValueError("invalid schema")
 p=Path(directory)/"macro_events.jsonl";p.parent.mkdir(parents=True,exist_ok=True);line=_canon(event)
 if p.exists() and any(json.loads(x).get("event_id")==event["event_id"] for x in p.read_text(encoding="utf-8").splitlines() if x.strip()):
  raise ValueError("event_id already exists; corrections must be separate records with explicit supersession")
 with p.open("a",encoding="utf-8") as f:f.write(line+"\n")
 return {"status":"APPENDED","event_id":event["event_id"]}
def visible_events(directory,as_of):
 p=Path(directory)/"macro_events.jsonl"
 if not p.exists():return []
 return [e for e in (json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()) if e.get("available_at","")<=as_of]
