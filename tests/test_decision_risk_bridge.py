from market_intelligence.decision_risk_bridge import build_bridge

CUT="2026-11-27T20:00:00+00:00"
OBS="2026-11-27T19:59:00+00:00"

def test_fail_closed():
    r=build_bridge(as_of=CUT,review={"review_id":"r","observed_at":OBS},risk_observation={})
    assert r["status"]=="BLOCKED" and not r["execution_authorized"]

def test_pass_is_non_authorizing_and_causal():
    r=build_bridge(as_of=CUT,review={"review_id":"r","observed_at":OBS},
      risk_observation={"observed_at":OBS,"status":"PASS","hard_veto":False,
      "data_integrity":"PASS","point_in_time_valid":True})
    assert r["status"]=="REVIEW_PASS" and r["execution_authorized"] is False
    assert r["paper_execution_enabled"] is False and r["live_trading_enabled"] is False

def test_observation_after_cutoff_blocks():
    r=build_bridge(as_of=CUT,review={"review_id":"r","observed_at":OBS},
      risk_observation={"observed_at":"2026-11-27T20:01:00+00:00","status":"PASS",
      "hard_veto":False,"data_integrity":"PASS","point_in_time_valid":True})
    assert "RISK_OBSERVED_AFTER_CUTOFF" in r["blockers"]

def test_naive_timestamp_blocks():
    r=build_bridge(as_of="2026-11-27T20:00:00",review={"review_id":"r","observed_at":OBS},
      risk_observation={"observed_at":OBS,"status":"PASS","hard_veto":False,
      "data_integrity":"PASS","point_in_time_valid":True})
    assert "CUTOFF_TIMESTAMP_INVALID" in r["blockers"]
