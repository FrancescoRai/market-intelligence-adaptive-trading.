import pandas as pd

from market_intelligence.replay_preflight import replay_preflight


def frame():
    return pd.DataFrame({
        "time": pd.to_datetime(["2026-01-01T00:00:00Z", "2026-01-01T00:15:00Z"], utc=True),
        "open": [100., 101.], "high": [103., 104.], "low": [99., 100.],
        "close": [102., 103.], "tick_volume": [1, 2],
        "symbol": ["XAUUSD", "XAUUSD"], "timeframe": ["M15", "M15"],
        "source": ["TEST", "TEST"],
    })


def test_valid_data_passes_preflight_without_freshness_policy():
    result = replay_preflight(frame(), "M15")
    assert result["ready"]
    assert result["status"] == "READY"


def test_bad_ohlc_blocks_preflight():
    data = frame()
    data.loc[0, "high"] = 50
    result = replay_preflight(data, "M15")
    assert not result["ready"]
    assert result["status"] == "BLOCKED"


def test_stale_data_blocks_when_policy_supplied():
    result = replay_preflight(frame(), "M15", now="2026-01-01T02:00:00Z",
                              max_age_seconds=300)
    assert not result["ready"]
    assert "Dataset freshness threshold exceeded" in result["blockers"]


def test_unknown_timeframe_blocks_preflight():
    result = replay_preflight(frame(), "W1")
    assert not result["ready"]
