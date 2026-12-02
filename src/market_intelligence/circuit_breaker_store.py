"""Append-only circuit-breaker state ledger with fail-safe recovery.

Single-process file access; this does not claim cross-process locking.
"""
from __future__ import annotations
import json,hashlib,os
from datetime import datetime,timezone
from pathlib import Path

class CircuitBreakerStoreError(Exception):pass

def _utc(v):
 if not isinstance(v,str):raise CircuitBreakerStoreError("timestamp required")
 try:d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError as e:raise CircuitBreakerStoreError("timestamp invalid") from e
 if d.tzinfo is None:raise CircuitBreakerStoreError("timestamp must be aware")
 return d.astimezone(timezone.utc).isoformat()

def _hash(payload):
 return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()

class CircuitBreakerStore:
 def __init__(self,path):self.path=Path(path)
 def read_latest(self):
  if not self.path.exists():return {"state":"OPEN","reason_codes":["LEDGER_MISSING"],"fail_safe":True,"sequence":0}
  try:
   lines=self.path.read_text(encoding="utf-8").splitlines()
   if not lines:raise ValueError("empty ledger")
   expected=1;last=None
   for line in lines:
    record=json.loads(line);checksum=record.pop("checksum",None)
    if checksum!=_hash(record):raise ValueError("checksum")
    if record.get("sequence")!=expected:raise ValueError("sequence")
    if record.get("schema_version")!=1 or record.get("state") not in {"OPEN","CLOSED"}:raise ValueError("schema/state")
    _utc(record.get("recorded_at"))
    if not isinstance(record.get("reason_codes"),list):raise ValueError("reasons")
    record["checksum"]=checksum;last=record;expected+=1
   return last
  except Exception:
   return {"state":"OPEN","reason_codes":["LEDGER_CORRUPT"],"fail_safe":True,"sequence":0}
 def read_at(self,as_of):
  """Return the latest verified state available at an aware UTC cutoff."""
  try:
   cutoff=datetime.fromisoformat(as_of.replace("Z","+00:00"))
   if cutoff.tzinfo is None: raise ValueError("cutoff must be aware")
   cutoff=cutoff.astimezone(timezone.utc)
   if not self.path.exists(): return {"state":"OPEN","reason_codes":["LEDGER_MISSING"],"fail_safe":True,"sequence":0}
   lines=self.path.read_text(encoding="utf-8").splitlines(); expected=1; eligible=[]; previous_stamp=None
   if not lines: raise ValueError("empty ledger")
   for line in lines:
    record=json.loads(line); checksum=record.pop("checksum",None)
    if checksum!=_hash(record) or record.get("sequence")!=expected: raise ValueError("checksum/sequence")
    if record.get("schema_version")!=1 or record.get("state") not in {"OPEN","CLOSED"} or not isinstance(record.get("reason_codes"),list): raise ValueError("schema/state")
    stamp=datetime.fromisoformat(_utc(record.get("recorded_at")))
    if previous_stamp is not None and stamp<previous_stamp: raise ValueError("chronology")
    previous_stamp=stamp
    record["checksum"]=checksum
    if stamp<=cutoff: eligible.append(record)
    expected+=1
   if eligible: return eligible[-1]
   return {"state":"OPEN","reason_codes":["NO_STATE_AT_CUTOFF"],"fail_safe":True,"sequence":0}
  except Exception:
   return {"state":"OPEN","reason_codes":["LEDGER_CORRUPT"],"fail_safe":True,"sequence":0}
 def append(self,*,state,reason_codes,recorded_at,operator_reference=None):
  if state not in {"OPEN","CLOSED"}:raise CircuitBreakerStoreError("invalid state")
  stamp=_utc(recorded_at)
  if state=="CLOSED" and not isinstance(operator_reference,str) or state=="CLOSED" and not operator_reference.strip():raise CircuitBreakerStoreError("manual reset reference required")
  latest=self.read_latest()
  if latest.get("sequence",0)>0 and datetime.fromisoformat(stamp)<datetime.fromisoformat(_utc(latest.get("recorded_at"))):raise CircuitBreakerStoreError("append timestamp is older than latest ledger record")
  if latest.get("fail_safe") and state=="CLOSED":raise CircuitBreakerStoreError("cannot reset fail-safe ledger without recovery procedure")
  sequence=int(latest.get("sequence",0))+1
  payload={"schema_version":1,"sequence":sequence,"state":state,"reason_codes":sorted(set(reason_codes)),"recorded_at":stamp,"operator_reference":operator_reference}
  payload["checksum"]=_hash(payload)
  self.path.parent.mkdir(parents=True,exist_ok=True)
  with self.path.open("a",encoding="utf-8") as f:f.write(json.dumps(payload,sort_keys=True)+"\n")
  return payload
