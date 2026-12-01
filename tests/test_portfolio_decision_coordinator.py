from market_intelligence.portfolio_decision_coordinator import coordinate_portfolio_review

def _packet():
 return {"instrument":"XAUUSD","as_of":"2026-01-01T00:00:00Z","opportunity_assessment":{"as_of":"2026-01-01T00:00:00Z","opportunities":[{"instrument":"XAUUSD","opportunity_id":"o1","scenario_id":"s1","direction":"LONG","score":80,"classification":"HIGH_QUALITY"}]}}
def _risk():
 return {"XAUUSD":{"as_of":"2026-01-01T00:00:00Z","equity":1000,"open_risk":0,"proposed_risk":5,"max_risk_fraction":.01,"max_total_risk_fraction":.02}}

def test_coordinator_composes_review_and_marks_history_not_configured():
 r=coordinate_portfolio_review(shadow_packets=[_packet()],as_of="2026-01-01T00:00:00Z",risk_inputs=_risk())
 assert r["opportunity_history"]["status"]=="NOT_CONFIGURED"
 assert r["execution_authorized"] is False

def test_integrity_report_is_attached_when_history_root_supplied(tmp_path):
 r=coordinate_portfolio_review(shadow_packets=[_packet()],as_of="2026-01-01T00:00:00Z",risk_inputs=_risk(),opportunity_history_root=str(tmp_path))
 assert r["opportunity_history"]["integrity"] is not None
 assert r["status_detail"]["history_integrity"]=="VALID"
 assert r["execution_authorized"] is False
