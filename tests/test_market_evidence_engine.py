from market_intelligence.market_evidence_engine import evaluate_market_evidence


def context():
    return {
        "schema_version": "integrated-market-context/0.1.0",
        "instrument": "EURUSD",
        "as_of": "2026-11-27T12:00:00+00:00",
        "execution_authorized": False,
        "timeframes": {
            "H1": {"features": [{
                "time": "2026-11-27T10:00:00+00:00",
                "available_at": "2026-11-27T11:00:00+00:00",
                "close": 1.2, "regime": "TREND",
                "directional_efficiency": 0.8,
                "close_location_in_range": 0.9
            }], "confirmed_swings": []},
            "H4": {"features": [{
                "time": "2026-11-27T08:00:00+00:00",
                "available_at": "2026-11-27T12:00:00+00:00",
                "close": 1.1, "regime": "RANGE",
                "directional_efficiency": 0.15,
                "close_location_in_range": 0.4
            }], "confirmed_swings": []}
        }
    }


def test_engine_emits_bounded_score_and_no_execution():
    result = evaluate_market_evidence(context())
    assert -1 <= result["directional_evidence_score"] <= 1
    assert result["directional_bias"] in {"BULLISH", "BEARISH", "NEUTRAL"}
    assert result["execution_authorized"] is False
    assert result["order_submission_allowed"] is False
    assert result["timeframes_observed"] == 2


def test_future_available_feature_is_blocked():
    data = context()
    data["timeframes"]["H1"]["features"][0]["available_at"] = "2026-11-27T13:00:00+00:00"
    result = evaluate_market_evidence(data)
    assert "NO_CAUSAL_FEATURES:H1" in result["blockers"]


def test_cutoff_cannot_precede_context():
    import pytest
    with pytest.raises(ValueError):
        evaluate_market_evidence(context(), as_of="2026-11-27T10:00:00+00:00")

def test_engine_chooses_latest_causal_feature_not_array_last():
    data=context()
    data["timeframes"]["H1"]["features"]=[
      {"time":"2026-11-27T09:00:00Z","available_at":"2026-11-27T10:00:00Z","close":1.0,"regime":"TREND","directional_efficiency":0.8,"close_location_in_range":0.8},
      {"time":"2026-11-27T12:00:00Z","available_at":"2026-11-27T13:00:00Z","close":1.5,"regime":"TREND","directional_efficiency":0.9,"close_location_in_range":0.9}]
    result=evaluate_market_evidence(data,as_of="2026-11-27T12:00:00Z")
    row=next(x for x in result["timeframes"] if x["timeframe"]=="H1")
    assert row["status"]=="AVAILABLE"
    assert row["evidence"][0]["factor"]=="TREND_DIRECTION"
