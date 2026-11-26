from market_intelligence.recovery_checkpoint_audit import audit_recovery_checkpoints
def test_missing_checkpoint_fail(tmp_path):
 r=audit_recovery_checkpoints(state_paths=[tmp_path/"absent"]);assert r["status"]=="FAIL" and not r["recovery_performed"]
