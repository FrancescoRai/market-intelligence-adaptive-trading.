from market_intelligence.portfolio_decision_coordinator import coordinate_portfolio_review

def _packet():
 return {"instrument":"XAUUSD","as_of":"2026-01-01T00:00:00Z","opportunity_assessment":{"as_of":"2026-01-01T00:00:00Z","opportunities":[{"instrument":"XAUUSD","opportunity_id":"o1","scenario_id":"s1","direction":"LONG","score":80,"classification":"HIGH_QUALITY"}]}}
def _risk():
 return {"XAUUSD":{"as_of":"2026-01-01T00:00:00Z","equity":1000,"open_risk":0,"proposed_risk":5,"max_risk_fraction":.01,"max_total_risk_fraction":.02}}

def test_coordinator_embeds_briefing():
 r=coordinate_portfolio_review(shadow_packets=[_packet()],as_of="2026-01-01T00:00:00Z",risk_inputs=_risk())
 assert r["portfolio_briefing"]["candidate_count"]==1
 assert r["portfolio_briefing"]["execution_authorized"] is False
 assert r["execution_authorized"] is False

def test_briefing_includes_integrity_diagnostic(tmp_path):
 r=coordinate_portfolio_review(shadow_packets=[_packet()],as_of="2026-01-01T00:00:00Z",risk_inputs=_risk(),opportunity_history_root=str(tmp_path))
 assert r["portfolio_briefing"]["history_integrity"]=="VALID"
