"""SQLite-backed opportunity candidate lifecycle, paper/review only."""
from __future__ import annotations
import json, sqlite3
from pathlib import Path
from datetime import datetime

_ALLOWED={"CREATED":{"ASSESSED","REJECTED","EXPIRED"},"ASSESSED":{"RISK_REVIEW","REJECTED","EXPIRED"},"RISK_REVIEW":{"READY_FOR_PAPER","BLOCKED","REJECTED","EXPIRED"},"READY_FOR_PAPER":{"PAPER_ACTIVE","REJECTED","EXPIRED"},"PAPER_ACTIVE":{"PAPER_CLOSED","CANCELLED"},"PAPER_CLOSED":set(),"BLOCKED":set(),"REJECTED":set(),"EXPIRED":set(),"CANCELLED":set()}
class CandidateLifecycleError(ValueError): pass
class CandidateStore:
 def __init__(self,path):
  self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
  with self._db() as c:c.execute("CREATE TABLE IF NOT EXISTS candidates(candidate_id TEXT PRIMARY KEY,instrument TEXT NOT NULL,created_at TEXT NOT NULL,status TEXT NOT NULL,version INTEGER NOT NULL,payload TEXT NOT NULL,history TEXT NOT NULL)")
 def _db(self): return sqlite3.connect(self.path,timeout=10)
 def create(self,*,candidate_id,instrument,created_at,payload):
  if not candidate_id.strip() or not instrument.strip():raise CandidateLifecycleError("identity required")
  dt=datetime.fromisoformat(created_at.replace("Z","+00:00"));
  if dt.tzinfo is None:raise CandidateLifecycleError("timestamp must include timezone")
  body=json.dumps(payload,sort_keys=True,allow_nan=False)
  hist=json.dumps([{"status":"CREATED","at":dt.isoformat()}])
  with self._db() as c:
   try:c.execute("INSERT INTO candidates VALUES(?,?,?,?,?,?,?)",(candidate_id,instrument.upper(),dt.isoformat(),"CREATED",1,body,hist))
   except sqlite3.IntegrityError as e:raise CandidateLifecycleError("candidate_id already exists") from e
  return self.get(candidate_id)
 def transition(self,*,candidate_id,to_status,at,reason):
  dt=datetime.fromisoformat(at.replace("Z","+00:00"));
  if dt.tzinfo is None:raise CandidateLifecycleError("timestamp must include timezone")
  if not isinstance(reason,str) or not reason.strip():raise CandidateLifecycleError("reason required")
  with self._db() as c:
   c.execute("BEGIN IMMEDIATE");row=c.execute("SELECT status,version,history FROM candidates WHERE candidate_id=?",(candidate_id,)).fetchone()
   if not row:raise CandidateLifecycleError("candidate not found")
   old,version,history=row
   if to_status not in _ALLOWED.get(old,set()):raise CandidateLifecycleError(f"invalid transition {old}->{to_status}")
   h=json.loads(history);h.append({"status":to_status,"at":dt.isoformat(),"reason":reason.strip()})
   c.execute("UPDATE candidates SET status=?,version=version+1,history=? WHERE candidate_id=? AND version=?",(to_status,json.dumps(h),candidate_id,version))
   if c.total_changes!=1:raise CandidateLifecycleError("concurrent update conflict")
  return self.get(candidate_id)
 def get(self,candidate_id):
  with self._db() as c:r=c.execute("SELECT candidate_id,instrument,created_at,status,version,payload,history FROM candidates WHERE candidate_id=?",(candidate_id,)).fetchone()
  if not r:return None
  return {"candidate_id":r[0],"instrument":r[1],"created_at":r[2],"status":r[3],"version":r[4],"payload":json.loads(r[5]),"history":json.loads(r[6]),"trading_authorized":False}
