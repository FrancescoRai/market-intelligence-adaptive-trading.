"""Detect overlapping event risk intervals from timestamped records."""
import hashlib,json
SCHEMA="event-overlap-detector/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def detect_event_overlaps(events):
 rows=[]
 for e in events or []:
  if isinstance(e,dict) and e.get("start") and e.get("end"):rows.append(e)
 rows.sort(key=lambda e:str(e["start"]));overlaps=[]
 for i,a in enumerate(rows):
  for b in rows[i+1:]:
   if str(b["start"])>=str(a["end"]):break
   if str(b["end"])>str(a["start"]):overlaps.append({"event_a":a.get("event_id"),"event_b":b.get("event_id"),"start_a":a.get("start"),"end_a":a.get("end"),"start_b":b.get("start"),"end_b":b.get("end")})
 p={"schema_version":SCHEMA,"event_count":len(rows),"overlap_count":len(overlaps),"overlaps":overlaps,"interpretation":"INTERVAL_OVERLAP_ONLY"}
 p["overlap_hash"]=_hash(p);return p
