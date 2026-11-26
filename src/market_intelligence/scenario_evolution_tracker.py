"""Append-only scenario evolution tracker with causal timestamp checks."""
from __future__ import annotations
import json,hashlib,sqlite3
from pathlib import Path
from datetime import datetime,timezone

class ScenarioEvolutionError(ValueError): pass
_STATES={"ACTIVE","SUPERSEDED","INVALIDATED","CLOSED","DEFERRED"}
_ALLOWED={"ACTIVE":{"SUPERSEDED","INVALIDATED","CLOSED","DEFERRED"},"DEFERRED":{"ACTIVE","SUPERSEDED","INVALIDATED","CLOSED"},"SUPERSEDED":set(),"INVALIDATED":set(),"CLOSED":set()}

def _ts(v):
 if not isinstance(v,str): raise ScenarioEvolutionError("timestamp must be ISO string")
 try:d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError as e:raise ScenarioEvolutionError("invalid timestamp") from e
 if d.tzinfo is None or d.utcoffset() is None:raise ScenarioEvolutionError("timezone required")
 return d.astimezone(timezone.utc).isoformat().replace("+00:00","Z")
def _dump(v):
 try:return json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False,ensure_ascii=False)
 except (TypeError,ValueError) as e:raise ScenarioEvolutionError("strict JSON required") from e
def _hash(b):return hashlib.sha256(_dump(b).encode()).hexdigest()

class ScenarioEvolutionStore:
 def __init__(self,path):
  self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
  with self._db() as c:c.execute("CREATE TABLE IF NOT EXISTS scenario_events(event_id TEXT PRIMARY KEY,scenario_id TEXT NOT NULL,version INTEGER NOT NULL,event_type TEXT NOT NULL,event_at TEXT NOT NULL,information_cutoff TEXT NOT NULL,actor TEXT NOT NULL,reason TEXT NOT NULL,payload TEXT NOT NULL,prev_hash TEXT NOT NULL,event_hash TEXT NOT NULL,UNIQUE(scenario_id,version))")
 def _db(self):return sqlite3.connect(self.path,timeout=10)
 def _rows(self,c,sid):return c.execute("SELECT event_id,scenario_id,version,event_type,event_at,information_cutoff,actor,reason,payload,prev_hash,event_hash FROM scenario_events WHERE scenario_id=? ORDER BY version",(sid,)).fetchall()
 def get(self,sid):
  with self._db() as c:r=self._rows(c,sid)
  return self._project(r) if r else None
 def _project(self,rows):
  state=None;ver=0;prev="GENESIS";events=[]
  for r in rows:
   eid,sid,v,typ,at,cut,actor,reason,payload,link,h=r;body={"event_id":eid,"scenario_id":sid,"version":v,"event_type":typ,"event_at":at,"information_cutoff":cut,"actor":actor,"reason":reason,"payload":json.loads(payload),"prev_hash":link}
   if v!=ver+1 or link!=prev or _hash(body)!=h:raise ScenarioEvolutionError("event chain integrity failure")
   p=json.loads(payload);new=p.get("state")
   if new not in _STATES or (state is None and (v!=1 or typ!="CREATE" or new!="ACTIVE")) or (state is not None and new not in _ALLOWED[state]):raise ScenarioEvolutionError("stored transition invalid")
   if at<cut:raise ScenarioEvolutionError("event timestamp precedes information cutoff")
   state=new;ver=v;prev=h;events.append({"event_id":eid,"version":v,"type":typ,"at":at,"cutoff":cut,"reason":reason,"payload":p,"hash":h})
  return {"scenario_id":rows[-1][1],"state":state,"version":ver,"events":events,"latest_payload":events[-1]["payload"],"chain_hash":prev,"execution_authorized":False}
 def create(self,sid,*,at,information_cutoff,actor,reason,payload):
  return self._append(sid,"CREATE","ACTIVE",at,information_cutoff,actor,reason,payload,0)
 def transition(self,sid,*,event_type,to_state,at,information_cutoff,actor,reason,payload=None,expected_version=None):
  if event_type not in {"REVISE","INVALIDATE","SUPERSEDE","DEFER","CLOSE","REACTIVATE"}:raise ScenarioEvolutionError("unsupported event")
  mapping={"REVISE":"ACTIVE","INVALIDATE":"INVALIDATED","SUPERSEDE":"SUPERSEDED","DEFER":"DEFERRED","CLOSE":"CLOSED","REACTIVATE":"ACTIVE"}
  if to_state!=mapping[event_type]:raise ScenarioEvolutionError("event/state mapping mismatch")
  cur=self.get(sid)
  if not cur:raise ScenarioEvolutionError("scenario missing")
  if expected_version is not None and expected_version!=cur["version"]:raise ScenarioEvolutionError("version conflict")
  if event_type=="REVISE" and cur["state"]!="ACTIVE":raise ScenarioEvolutionError("only active scenario may be revised")
  if event_type=="REACTIVATE" and cur["state"]!="DEFERRED":raise ScenarioEvolutionError("only deferred scenario may reactivate")
  return self._append(sid,event_type,to_state,at,information_cutoff,actor,reason,payload or {},cur["version"])
 def _append(self,sid,typ,state,at,cut,actor,reason,payload,expected):
  at,cut=_ts(at),_ts(cut)
  if at<cut:raise ScenarioEvolutionError("event_at must not precede information_cutoff")
  if not all(isinstance(x,str) and x.strip() for x in [sid,actor,reason]):raise ScenarioEvolutionError("identity, actor and reason required")
  if not isinstance(payload,dict):raise ScenarioEvolutionError("payload must be object")
  with self._db() as c:
   c.execute("BEGIN IMMEDIATE");rows=self._rows(c,sid)
   if rows:
    cur=self._project(rows);ver=cur["version"];old=cur["state"];prev=cur["chain_hash"]
    if ver!=expected:raise ScenarioEvolutionError("version conflict")
    if state not in _ALLOWED[old]:raise ScenarioEvolutionError(f"transition {old}->{state} prohibited")
   else:
    if expected!=0 or typ!="CREATE":raise ScenarioEvolutionError("scenario not initialized")
    ver=0;prev="GENESIS"
   v=ver+1;eid=f"{sid}-evt-{v:06d}";p={**payload,"state":state}
   b={"event_id":eid,"scenario_id":sid,"version":v,"event_type":typ,"event_at":at,"information_cutoff":cut,"actor":actor.strip(),"reason":reason.strip(),"payload":p,"prev_hash":prev};h=_hash(b)
   c.execute("INSERT INTO scenario_events VALUES(?,?,?,?,?,?,?,?,?,?,?)",(eid,sid,v,typ,at,cut,actor.strip(),reason.strip(),_dump(p),prev,h))
  return self.get(sid)
 def verify(self,sid):
  p=self.get(sid);return {"status":"VALID" if p else "NOT_FOUND","scenario_id":sid,"version":p["version"] if p else 0,"execution_authorized":False}
