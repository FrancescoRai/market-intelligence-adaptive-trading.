from market_intelligence.local_agent_perception import build_local_agent_perception,render_local_agent_system_brief

def test_perception_bundle_has_guardrails_and_hash():
 packet={"instrument":"EURUSD","as_of":"2026-01-01T00:00:00Z","context":{"x":1}}
 bundle=build_local_agent_perception(runtime_packet=packet,knowledge_evidence=[{"evidence_id":"E1","text":"rule","verified":True}])
 assert bundle["bundle_hash"] and bundle["execution_authorized"] is False
 assert bundle["knowledge_evidence"][0]["evidence_id"]=="E1"
 assert "never place orders" in render_local_agent_system_brief(bundle).lower()


def test_perception_preserves_integrated_risk_and_historical_feedback():
    packet={
        "instrument":"EURUSD",
        "as_of":"2026-11-27T12:00:00Z",
        "risk_review":{"status":"BLOCKED","reason_codes":["RISK_INPUTS_NOT_SUPPLIED"]},
        "risk_constrained_disposition":{"shadow_classification":"DEFER","execution_authorized":False},
        "decision_outcome_attribution":{"record_count":2,"records":[{"status":"MATURE"},{"status":"IMMATURE"}]},
        "decision_feedback_summary":{"group_count":1},
        "decision_error_taxonomy":{"record_count":1},
        "decision_memory_history":{"decision_count":3},
        "descriptive_feedback":{"status":"OUTCOMES_AVAILABLE","learning_enabled":False},
    }
    bundle=build_local_agent_perception(runtime_packet=packet)
    assert bundle["risk_review"]["status"]=="BLOCKED"
    assert bundle["risk_constrained_disposition"]["shadow_classification"]=="DEFER"
    assert bundle["decision_outcome_attribution"]["record_count"]==2
    assert bundle["decision_feedback_summary"]["group_count"]==1
    assert bundle["decision_error_taxonomy"]["record_count"]==1
    assert bundle["decision_memory_history"]["decision_count"]==3
    assert bundle["descriptive_feedback"]["learning_enabled"] is False
    assert bundle["execution_authorized"] is False


def test_perception_exposes_historical_methodology_attribution():
    packet={
        "instrument":"EURUSD",
        "as_of":"2026-11-27T12:00:00Z",
        "decision_methodology_attribution":{
            "schema_version":"decision-methodology-attribution/0.3.0",
            "decision_count":2,
            "group_count":1,
            "records":[{"decision_id":"d1","methodology":"WYCKOFF","source_family":"PDF-WYCKOFF"}],
            "execution_authorized":False,
        },
    }
    bundle=build_local_agent_perception(runtime_packet=packet)
    assert bundle["decision_methodology_attribution"]["group_count"]==1
    assert bundle["decision_methodology_attribution"]["records"][0]["methodology"]=="WYCKOFF"
