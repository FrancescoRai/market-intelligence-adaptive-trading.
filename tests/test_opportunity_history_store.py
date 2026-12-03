from market_intelligence.opportunity_history_store import record_opportunity_observations,project_opportunity_history
def assessment(c):return {"instrument":"EURUSD","as_of":c,"opportunities":[{"scenario_id":"S1","direction":"BULLISH","classification":"HIGH_QUALITY","score":72,"components":{"x":72},"conflicts":[],"blockers":[],"trigger":"t","invalidation":"i","evidence_refs":[],"opportunity_hash":"h","risk_review_required":True}]}
def test_idempotent_cutoff(tmp_path):
 a=assessment("2026-11-30T12:00:00Z");r=record_opportunity_observations(tmp_path,a,as_of=a["as_of"])
 assert r["observed_count"]==1
 assert record_opportunity_observations(tmp_path,a,as_of=a["as_of"])["observed_count"]==1
 assert project_opportunity_history(tmp_path,as_of=a["as_of"])["opportunity_count"]==1
 assert project_opportunity_history(tmp_path,as_of="2026-11-30T11:00:00Z")["opportunity_count"]==0
def test_blocked_state(tmp_path):
 a=assessment("2026-11-30T12:00:00Z");a["opportunities"][0]["blockers"]=["VETO"]
 record_opportunity_observations(tmp_path,a,as_of=a["as_of"])
 assert project_opportunity_history(tmp_path,as_of=a["as_of"])["opportunities"][0]["state"]=="BLOCKED"

def test_cutoff_accepts_equivalent_utc_serializations_but_not_different_instants(tmp_path):
 import pytest
 a=assessment("2026-11-30T12:00:00+00:00")
 result=record_opportunity_observations(tmp_path,a,as_of="2026-11-30T13:00:00+01:00")
 assert result["status"]=="PERSISTED"
 a["as_of"]="2026-11-30T12:00:01Z"
 with pytest.raises(ValueError,match="assessment/cutoff mismatch"):
  record_opportunity_observations(tmp_path,a,as_of="2026-11-30T12:00:00Z")
