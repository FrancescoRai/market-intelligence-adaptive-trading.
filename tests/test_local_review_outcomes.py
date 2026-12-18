import pytest
from market_intelligence.local_review_outcomes import attribute_local_review_scenarios

def review(stamp, direction="BULLISH"):
    return {"as_of":stamp,"packet_hash":"a"*64,"scenarios":[{"label":"trend","direction":direction,"time_horizon":"intraday"}]}

def test_local_scenario_outcomes_use_only_closed_bars_and_fixed_horizons():
    bars=[{"time":f"2026-12-01T{hour:02d}:00:00Z","close":close} for hour,close in [(9,100),(10,101),(11,102),(12,99),(13,98)]]
    result=attribute_local_review_scenarios([review("2026-12-01T10:00:00Z")],bars,as_of="2026-12-01T12:30:00Z",horizons=(1,3))
    assert [row["status"] for row in result["outcomes"]]==["MATURE","IMMATURE"]
    assert result["outcomes"][0]["alignment"] is True
    assert result["outcomes"][0]["observed_at"]=="2026-12-01T11:00:00Z"
    assert result["execution_authorized"] is False

def test_local_scenario_outcomes_exclude_unclosed_and_non_directional_scenarios():
    bars=[{"time":f"2026-12-01T{hour:02d}:00:00Z","close":100+hour} for hour in (9,10,11,12)]
    result=attribute_local_review_scenarios([review("2026-12-01T10:30:00Z","NEUTRAL")],bars,as_of="2026-12-01T11:30:00Z")
    assert result["outcomes"]==[]
    with pytest.raises(ValueError):
        attribute_local_review_scenarios([],bars,as_of="2026-12-01T11:00:00")


