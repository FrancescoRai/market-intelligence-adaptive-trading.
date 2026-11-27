from market_intelligence.runtime_shadow_cycle import _aggregate_cycle_gates

def base():
 return {"veto":{"status":"PASS"},"freshness":{"status":"PASS"},"event_risk":{"status":"PASS"},"decision":{"classification":"NO_TRADE"},"risk_review":{"status":"NOT_APPLICABLE"},"portfolio_guard":{"status":"PASS"},"portfolio_stress":{"status":"PASS"},"evidence_ledger":{"status":"SYNTHESIZED"},"methodology_coverage":{"status":"PASS"}}

def test_unsupplied_event_calendar_is_incomplete():
 d=base();d["event_risk"]={"status":"NOT_RUN","reason":"calendar missing"}
 assert _aggregate_cycle_gates(**d)["status"]=="REVIEW_ONLY_INCOMPLETE"

def test_methodology_gate_blocked_blocks_packet():
 d=base();d["methodology_coverage"]={"summary":{"covered":0,"conflicted":1,"insufficient":0},"methodologies":[{}]}
 r=_aggregate_cycle_gates(**d)
 assert r["status"]=="BLOCKED"
 assert "METHODOLOGY_CONFLICTS" in r["blockers"]
