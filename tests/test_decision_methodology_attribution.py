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


def test_methodology_group_joins_mature_and_immature_outcomes_by_decision_id():
    decisions=[{
        "decision_id":"d-outcome",
        "decision_at":"2026-11-27T10:00:00Z",
        "information_cutoff":"2026-11-27T10:00:00Z",
        "decision_type":"DEFER",
        "decision_source_classification":"TRADE_CANDIDATE",
    }]
    evidence=[{
        "decision_id":"d-outcome",
        "evidence_id":"wy-1",
        "methodology":"WYCKOFF",
        "source_group":"PDF-WYCKOFF",
        "bias":"BULLISH",
        "available_at":"2026-11-27T09:30:00Z",
    }]
    outcomes=[
        {"decision_id":"d-outcome","status":"MATURE","horizon_bars":1,"alignment":True,"observed_at":"2026-11-27T11:00:00Z","directional_change_pct":0.2},
        {"decision_id":"d-outcome","status":"IMMATURE","horizon_bars":3,"alignment":None},
        {"decision_id":"d-outcome","status":"MATURE","horizon_bars":5,"alignment":False,"observed_at":"2026-11-27T13:00:00Z","directional_change_pct":-0.1},
    ]
    result=attribute_decision_methodologies(
        decisions,evidence,as_of="2026-11-27T12:00:00Z",decision_outcomes=outcomes
    )
    association=result["records"][0]["outcome_association"]
    assert result["schema_version"]=="decision-methodology-attribution/0.3.0"
    assert association["status"]=="AVAILABLE"
    assert association["mature_observation_count"]==1
    assert association["immature_observation_count"]==1
    assert association["aligned_count"]==1
    assert association["opposed_count"]==0
    assert association["alignment_rate"]==1.0
    assert result["skipped_outcomes"]==[{"decision_id":"d-outcome","reason":"OUTCOME_AFTER_CUTOFF"}]


def test_methodology_group_reports_outcome_pending_without_mature_bars():
    decisions=[{"decision_id":"d-pending","decision_at":"2026-11-27T10:00:00Z","information_cutoff":"2026-11-27T10:00:00Z","decision_type":"NO_TRADE"}]
    evidence=[{"decision_id":"d-pending","evidence_id":"crt-1","methodology":"CRT","source_group":"PDF-CRT","bias":"UNKNOWN","available_at":"2026-11-27T09:00:00Z"}]
    result=attribute_decision_methodologies(
        decisions,evidence,as_of="2026-11-27T12:00:00Z",
        decision_outcomes=[{"decision_id":"d-pending","status":"IMMATURE","horizon_bars":1,"alignment":None}],
    )
    association=result["records"][0]["outcome_association"]
    assert association["status"]=="PENDING"
    assert association["mature_observation_count"]==0
    assert association["immature_observation_count"]==1
    assert association["alignment_rate"] is None
