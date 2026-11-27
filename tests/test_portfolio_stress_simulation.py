from src.market_intelligence.portfolio_stress_simulation import stress_portfolio


def test_partial_coverage_and_signed_pnl():
    result = stress_portfolio(
        [{"factor": "EURUSD", "signed_exposure": 10000}, {"factor": "GOLD", "signed_exposure": 2000}],
        [{"scenario_id": "riskoff", "factor_shocks": {"EURUSD": -.02}}],
        as_of="x",
    )
    scenario = result["scenarios"][0]
    assert scenario["estimated_pnl"] == -200
    assert scenario["coverage_status"] == "PARTIAL"
    assert scenario["uncovered_factors"] == ["GOLD"]
    assert result["status"] == "INCOMPLETE"


def test_complete_coverage_passes():
    result = stress_portfolio(
        [{"factor": "EURUSD", "signed_exposure": 10000}],
        [{"scenario_id": "down", "factor_shocks": {"EURUSD": -.02}}],
        as_of="x",
    )
    assert result["status"] == "PASS"
    assert result["scenarios"][0]["estimated_pnl"] == -200


def test_empty_inputs_do_not_pass():
    result = stress_portfolio([], [], as_of="x")
    assert result["status"] == "BLOCKED"
    assert len(result["invalid_inputs"]) == 2


def test_malformed_and_duplicate_scenarios_block():
    result = stress_portfolio(
        [{"factor": "FX", "signed_exposure": 10}],
        [
            {"scenario_id": "bad", "factor_shocks": {"FX": float("nan")}},
            {"scenario_id": "bad", "factor_shocks": {"FX": -.1}},
        ],
        as_of="x",
    )
    assert result["status"] == "BLOCKED"
    assert len(result["invalid_inputs"]) == 2


def test_bool_and_nonfinite_exposure_block():
    result = stress_portfolio(
        [{"factor": "FX", "signed_exposure": True}, {"factor": "GOLD", "signed_exposure": float("inf")}],
        [{"scenario_id": "risk", "factor_shocks": {"FX": -.1}}],
        as_of="x",
    )
    assert result["status"] == "BLOCKED"
    assert len(result["invalid_inputs"]) == 2
