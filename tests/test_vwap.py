import pandas as pd
import pytest

from market_intelligence.vwap import build_anchored_vwap, build_session_vwap


def bars():
    times = pd.date_range("2026-01-05 09:00", periods=4, freq="1h", tz="UTC")
    return pd.DataFrame({
        "time": times,
        "open": [99.0, 100.0, 101.0, 102.0],
        "high": [101.0, 102.0, 103.0, 104.0],
        "low": [99.0, 100.0, 101.0, 102.0],
        "close": [100.0, 101.0, 102.0, 103.0],
        "tick_volume": [10, 20, 30, 40],
    })


def test_session_vwap_uses_only_completed_bars_and_explicit_session():
    result = build_session_vwap(
        bars(),
        {"LONDON_TEST": {"timezone": "UTC", "start": "09:00", "end": "13:00"}},
        instrument="XAUUSD",
        as_of="2026-01-05T12:00:00Z",
        volume_type="BROKER_TICK_VOLUME",
        volume_source="MT5_BROKER_CFD:DemoServer",
    )
    assert len(result) == 3
    assert result.iloc[-1]["bar_open_time"] == "2026-01-05T11:00:00+00:00"
    expected = (100.0 * 10 + 101.0 * 20 + 102.0 * 30) / 60
    assert result.iloc[-1]["vwap"] == pytest.approx(expected)
    assert result.iloc[-1]["derived_at"] == "2026-01-05T12:00:00+00:00"
    assert result.iloc[-1]["volume_type"] == "BROKER_TICK_VOLUME"
    assert result.iloc[-1]["volume_semantics_status"] == "DECLARED_NOT_INDEPENDENTLY_VERIFIED"


def test_anchored_vwap_requires_explicit_observed_bar_open():
    result = build_anchored_vwap(
        bars(),
        instrument="XAUUSD",
        as_of="2026-01-05T12:00:00Z",
        anchor_time="2026-01-05T10:00:00Z",
        anchor_id="manual-event-2026-01-05",
        volume_type="BROKER_TICK_VOLUME",
        volume_source="MT5_BROKER_CFD:DemoServer",
    )
    assert len(result) == 2
    assert result.iloc[0]["bar_open_time"] == "2026-01-05T10:00:00+00:00"
    expected = (101.0 * 20 + 102.0 * 30) / 50
    assert result.iloc[-1]["vwap"] == pytest.approx(expected)
    assert result.iloc[-1]["anchor_id"] == "manual-event-2026-01-05"
    assert result.iloc[-1]["derived_at"] == "2026-01-05T12:00:00+00:00"


def test_vwap_does_not_accept_unknown_volume_semantics():
    with pytest.raises(ValueError, match="explicitly classified"):
        build_session_vwap(
            bars(),
            {"SESSION": {"timezone": "UTC", "start": "09:00", "end": "13:00"}},
            instrument="XAUUSD",
            as_of="2026-01-05T12:00:00Z",
            volume_type="UNKNOWN",
            volume_source="unknown-feed",
        )


def test_anchored_vwap_rejects_non_bar_anchor_and_future_anchor():
    with pytest.raises(ValueError, match="match an observed bar open"):
        build_anchored_vwap(
            bars(), instrument="XAUUSD", as_of="2026-01-05T12:00:00Z",
            anchor_time="2026-01-05T10:30:00Z", anchor_id="not-a-bar",
            volume_type="BROKER_TICK_VOLUME", volume_source="MT5",
        )
    with pytest.raises(ValueError, match="after as_of"):
        build_anchored_vwap(
            bars(), instrument="XAUUSD", as_of="2026-01-05T12:00:00Z",
            anchor_time="2026-01-05T13:00:00Z", anchor_id="future",
            volume_type="BROKER_TICK_VOLUME", volume_source="MT5",
        )


def test_completed_vwap_bars_reject_missing_volume():
    data = bars()
    data.loc[1, "tick_volume"] = None
    with pytest.raises(ValueError, match="finite, non-missing"):
        build_session_vwap(
            data,
            {"SESSION": {"timezone": "UTC", "start": "09:00", "end": "13:00"}},
            instrument="XAUUSD",
            as_of="2026-01-05T12:00:00Z",
            volume_type="BROKER_TICK_VOLUME",
            volume_source="MT5",
        )
