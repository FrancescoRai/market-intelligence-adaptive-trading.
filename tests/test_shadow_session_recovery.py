from market_intelligence.shadow_session_recovery import assess_recovery
def test_recovery_review_never_authorizes_resume(tmp_path):
 p=assess_recovery(tmp_path,instrument="EURUSD",session_id="missing")
 assert p["resume_authorized"] is False and p["execution_authorized"] is False
 assert p["status"]=="BLOCKED"
