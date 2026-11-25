from market_intelligence.decision_assessment import assess_decision_context


def _base():
    cutoff = "2026-11-25T12:00:00Z"
    briefing = {"instrument": "XAUUSD", "as_of": cutoff,
                "context_completeness": "CONTEXT_REVIEWABLE",
                "review_gates": [{"id": "TIMEFRAME_COVERAGE", "status": "AVAILABLE"}]}
    scenario = {"scenario_id": "s1", "status": "ACTIVE",
                "trigger_definitions": [{"condition": "configured"}],
                "invalidation_definitions": [{"condition": "configured"}],
                "horizon_minutes": 60, "coverage": {}}
    evidence = [{"ref_id": "e1", "available_at": cutoff}]
    return {"instrument": "XAUUSD", "as_of": cutoff, "briefing": briefing,
            "scenarios": [scenario], "evidence_refs": evidence}


def test_ready_assessment_is_not_risk_authorization():
    out = assess_decision_context(_base())
    assert out["classification"] == "ASSESSMENT_READY_FOR_RISK_REVIEW"
    assert out["risk_review"] == "NOT_PERFORMED"
    assert out["execution"] == "NOT_REQUESTED"


def test_future_evidence_blocks():
    data = _base()
    data["evidence_refs"][0]["available_at"] = "2026-11-25T12:01:00Z"
    assert assess_decision_context(data)["classification"] == "ASSESSMENT_BLOCKED"


def test_briefing_mismatch_blocks():
    data = _base()
    data["briefing"]["as_of"] = "2026-11-25T11:59:00Z"
    assert assess_decision_context(data)["classification"] == "ASSESSMENT_BLOCKED"


def test_multiple_active_scenarios_requires_review():
    data = _base()
    data["scenarios"].append(dict(data["scenarios"][0], scenario_id="s2"))
    assert assess_decision_context(data)["classification"] == "REQUIRES_OPERATOR_REVIEW"


def test_no_active_scenario_is_no_action():
    data = _base()
    data["scenarios"][0]["status"] = "WAITING"
    assert assess_decision_context(data)["classification"] == "NO_ACTION"


def test_missing_invalidation_blocks():
    data = _base()
    data["scenarios"][0]["invalidation_definitions"] = []
    assert assess_decision_context(data)["classification"] == "ASSESSMENT_BLOCKED"


def test_unknown_scenario_status_requires_operator_review():
    data = _base()
    data["scenarios"][0]["status"] = "UNKNOWN_BUT_CLAIMED"
    assert assess_decision_context(data)["classification"] == "REQUIRES_OPERATOR_REVIEW"


def test_no_active_scenario_with_failed_context_is_blocked():
    data = _base()
    data["scenarios"][0]["status"] = "WAITING"
    data["evidence_refs"][0]["available_at"] = "2026-11-25T12:01:00Z"
    assert assess_decision_context(data)["classification"] == "ASSESSMENT_BLOCKED"


def test_no_active_scenario_with_unresolved_gate_is_blocked():
    data = _base()
    data["scenarios"][0]["status"] = "WAITING"
    data["briefing"]["review_gates"][0]["status"] = "UNRESOLVED"
    assert assess_decision_context(data)["classification"] == "ASSESSMENT_BLOCKED"
