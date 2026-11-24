import pandas as pd
import pytest

from market_intelligence.volume_profile import build_session_bar_volume_profile


def bars():
    times = pd.date_range("2026-01-05 09:00", periods=5, freq="1h", tz="UTC")
    return pd.DataFrame({
        "time": times,
        "high": [100.2, 100.2, 101.2, 102.2, 103.2],
        "low": [99.8, 99.8, 100.8, 101.8, 102.8],
        "close": [100.0, 100.0, 101.0, 102.0, 103.0],
        "tick_volume": [10, 20, 30, 25, 15],
    })


def test_session_profile_uses_completed_bars_and_keeps_proxy_namespace():
    result = build_session_bar_volume_profile(
        bars(),
        {"RTH": {"timezone": "UTC", "start": "09:00", "end": "14:00"}},
        instrument="XAUUSD",
        as_of="2026-01-05T13:00:00Z",
        tick_size=1.0,
        volume_type="BROKER_TICK_VOLUME",
        volume_source="MT5_BROKER_CFD:Demo",
    )
    assert len(result) == 3
    assert result["metric_namespace"].unique().tolist() == ["BAR_VOLUME_PROXY_AT_PRICE"]
    assert result["volume_type"].unique().tolist() == ["BROKER_TICK_VOLUME"]
    assert result["observation_basis"].unique().tolist() == [
        "COMPLETED_BAR_VOLUME_ASSIGNED_TO_SINGLE_PRICE"
    ]
    assert result["activity"].sum() == pytest.approx(85.0)
    assert result["available_at"].unique().tolist() == ["2026-01-05T13:00:00+00:00"]
    assert result["derived_at"].unique().tolist() == ["2026-01-05T13:00:00+00:00"]


def test_profile_poc_and_value_area_are_deterministic():
    result = build_session_bar_volume_profile(
        bars(),
        {"RTH": {"timezone": "UTC", "start": "09:00", "end": "14:00"}},
        instrument="XAUUSD",
        as_of="2026-01-05T13:00:00Z",
        tick_size=1.0,
        volume_type="BROKER_TICK_VOLUME",
        volume_source="MT5",
        value_area_percent=0.70,
    )
    poc = result.loc[result["is_poc"]]
    assert len(poc) == 1
    assert float(poc.iloc[0]["activity"]) == 30.0
    assert result.loc[result["in_value_area"], "activity"].sum() >= 0.70 * result["activity"].sum()


def test_profile_rejects_unknown_volume_semantics_and_invalid_tick_size():
    common = dict(
        frame=bars(),
        sessions={"RTH": {"timezone": "UTC", "start": "09:00", "end": "14:00"}},
        instrument="XAUUSD", as_of="2026-01-05T13:00:00Z",
        volume_source="MT5",
    )
    with pytest.raises(ValueError, match="explicitly classified"):
        build_session_bar_volume_profile(**common, tick_size=1, volume_type="UNKNOWN")
    with pytest.raises(ValueError, match="finite and positive"):
        build_session_bar_volume_profile(**common, tick_size=0, volume_type="BROKER_TICK_VOLUME")


def test_profile_rejects_future_session_or_invalid_completed_bar_volume():
    data = bars()
    data.loc[1, "tick_volume"] = -1
    with pytest.raises(ValueError, match="non-negative volume"):
        build_session_bar_volume_profile(
            data, {"RTH": {"timezone": "UTC", "start": "09:00", "end": "14:00"}},
            instrument="XAUUSD", as_of="2026-01-05T13:00:00Z",
            tick_size=1, volume_type="BROKER_TICK_VOLUME", volume_source="MT5",
        )


def test_profile_rejects_zero_length_session_window():
    with pytest.raises(ValueError, match="Session start and end must differ"):
        build_session_bar_volume_profile(
            bars(), {"INVALID": {"timezone": "UTC", "start": "09:00", "end": "09:00"}},
            instrument="XAUUSD", as_of="2026-01-05T13:00:00Z",
            tick_size=1, volume_type="BROKER_TICK_VOLUME", volume_source="MT5",
        )
