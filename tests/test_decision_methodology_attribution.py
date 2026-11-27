from market_intelligence.decision_methodology_attribution import attribute_decision_methodologies

def test_methodology_attribution_groups_and_filters_cutoff():
    decisions=[{"decision_id":"d1","decision_at":"2026-11-27T12:00:00Z","information_cutoff":"2026-11-27T12:00:00Z","decision_type":"DEFER","decision_source_classification":"WATCH","selected_scenario_id":None}]
    evidence=[{"decision_id":"d1","evidence_id":"e1","methodology":"WYCKOFF","source_group":"PRICE","bias":"BULLISH","available_at":"2026-11-27T10:00:00Z"},{"decision_id":"d1","evidence_id":"e2","methodology":"ICT","source_group":"LIQUIDITY","bias":"BEARISH","available_at":"2026-11-27T13:00:00Z"}]
    r=attribute_decision_methodologies(decisions,evidence_records=evidence,as_of="2026-11-27T12:00:00Z")
    assert r["group_count"]==1 and r["records"][0]["methodology"]=="WYCKOFF"


def test_future_decisions_and_post_decision_evidence_are_excluded():
    decisions=[
        {"decision_id":"past","decision_at":"2026-11-27T10:00:00Z","information_cutoff":"2026-11-27T10:00:00Z","decision_type":"TRADE_CANDIDATE"},
        {"decision_id":"future","decision_at":"2026-11-27T13:00:00Z","information_cutoff":"2026-11-27T13:00:00Z","decision_type":"TRADE_CANDIDATE"},
    ]
    evidence=[
        {"decision_id":"past","evidence_id":"e1","methodology":"WYCKOFF","source_group":"PDF","bias":"BULLISH","available_at":"2026-11-27T09:30:00Z"},
        {"decision_id":"past","evidence_id":"e2","methodology":"ICT","source_group":"LIQUIDITY","bias":"BEARISH","available_at":"2026-11-27T10:30:00Z"},
        {"decision_id":"future","evidence_id":"e3","methodology":"CRT","source_group":"RANGE","bias":"BULLISH","available_at":"2026-11-27T11:00:00Z"},
    ]
    result=attribute_decision_methodologies(decisions,evidence,as_of="2026-11-27T12:00:00Z")
    assert result["decision_count"]==1
    assert result["group_count"]==1
    assert result["records"][0]["decision_id"]=="past"
    assert result["records"][0]["methodology"]=="WYCKOFF"
    assert result["skipped_evidence"][0]["reason"]=="EVIDENCE_AFTER_DECISION_CUTOFF"
