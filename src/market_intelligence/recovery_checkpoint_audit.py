"""Safe audit for recovery/checkpoint artifacts; does not modify or resume runs."""
from __future__ import annotations
from pathlib import Path
import json,hashlib
from .pipeline_run_store import read_run_state

def audit_recovery_checkpoints(*,state_paths,expected_run_ids=None):
 if not isinstance(state_paths,list):raise ValueError("state_paths must be list")\n if not state_paths:return {"schema_version":"recovery-checkpoint-audit/0.1.0","status":"UNKNOWN","items":[],"failures":["NO_CHECKPOINT_PATHS_SUPPLIED"],"read_only":True,"recovery_performed":False}
 expected_run_ids=expected_run_ids or {};rows=[];failures=[]
 for path in state_paths:
  p=Path(path);entry={"path":str(p)}
  try:
   state=read_run_state(p);entry.update({"status":"PASS","run_id":state.get("run_id"),"phase_count":len(state.get("checkpoints",[])),"state_hash":state.get("state_hash")})
   expected=expected_run_ids.get(str(p))
   if expected and expected!=state.get("run_id"):entry["status"]="FAIL";entry["issue"]="RUN_ID_MISMATCH"
   for cp in state.get("checkpoints",[]):
    if not isinstance(cp,dict) or cp.get("status") not in {"COMPLETED","FAILED","RUNNING","SKIPPED"}:entry["status"]="FAIL";entry["issue"]="CHECKPOINT_SCHEMA_INVALID";break
  except Exception as e:entry.update({"status":"FAIL","issue":type(e).__name__})
  if entry["status"]!="PASS":failures.append(str(p))
  rows.append(entry)
 return {"schema_version":"recovery-checkpoint-audit/0.1.0","status":"FAIL" if failures else "PASS","items":rows,"failures":failures,"read_only":True,"recovery_performed":False}
