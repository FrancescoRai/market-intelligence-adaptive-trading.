from market_intelligence.decision_methodology_attribution import attribute_decision_methodologies

def test_methodology_attribution_groups_and_filters_cutoff():
    decisions=[{"decision_id":"d1","classification":"WATCH","selected_scenario_id":None}]
    evidence=[{"decision_id":"d1","evidence_id":"e1","methodology":"WYCKOFF","source_group":"PRICE","bias":"BULLISH","available_at":"2026-11-27T10:00:00Z"},{"decision_id":"d1","evidence_id":"e2","methodology":"ICT","source_group":"LIQUIDITY","bias":"BEARISH","available_at":"2026-11-27T13:00:00Z"}]
    r=attribute_decision_methodologies(decisions,evidence_records=evidence,as_of="2026-11-27T12:00:00Z")
    assert r["group_count"]==1 and r["records"][0]["methodology"]=="WYCKOFF"
