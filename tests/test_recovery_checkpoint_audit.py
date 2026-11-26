from market_intelligence.recovery_checkpoint_audit import audit_recovery_checkpoints
from market_intelligence.pipeline_run_store import create_or_resume,checkpoint
import hashlib

def test_missing_checkpoint_fail(tmp_path):
 r=audit_recovery_checkpoints(state_paths=[tmp_path/"absent"]);assert r["status"]=="FAIL" and not r["recovery_performed"]

def test_valid_checkpoint_audit_pass(tmp_path):
 p=tmp_path/"state.json"
 fp=hashlib.sha256(b"config").hexdigest()
 create_or_resume(p,"run-1",fp)
 checkpoint(p,"phase-one","COMPLETED",{"evidence":"test"})
 r=audit_recovery_checkpoints(state_paths=[p],expected_run_ids={str(p):"run-1"})
 assert r["status"]=="PASS" and r["items"][0]["phase_count"]==1 and r["read_only"]


def test_empty_paths_unknown():
 r=audit_recovery_checkpoints(state_paths=[])
 assert r["status"]=="UNKNOWN" and "NO_CHECKPOINT_PATHS_SUPPLIED" in r["failures"]
