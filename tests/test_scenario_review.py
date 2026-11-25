from market_intelligence.scenario_review import review_scenarios


def test_review_aggregates_status_and_conflict_without_ranking():
    result = review_scenarios([
        {"scenario_id": "a", "status": "ACTIVE", "trigger_evaluations": [{"matched": True}]},
        {"scenario_id": "b", "status": "ACTIVE", "trigger_evaluations": [{"matched": True}],
         "invalidation_evaluations": [{"matched": False}]},
        {"scenario_id": "c", "status": "INSUFFICIENT_DATA", "coverage": {"missing_sources": ["x"]}},
    ])
    assert result["status_counts"]["ACTIVE"] == 2
    assert result["active_scenario_conflict"] is True
    assert result["review_required"] is True
    assert result["items"][2]["missing_sources"] == ["x"]


def test_empty_scenario_list_is_explicit():
    result = review_scenarios([])
    assert result["scenario_count"] == 0
    assert result["active_scenario_conflict"] is False
    assert result["review_required"] is False
