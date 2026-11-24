import pandas as pd
import pytest

from market_intelligence.tpo_profile import build_session_bar_range_tpo


def frame():
    times = pd.date_range("2026-01-05 09:00", periods=6, freq="15min", tz="UTC")
    return pd.DataFrame({
        "time": times,
        "high": [100.2, 101.2, 101.2, 102.2, 101.2, 100.2],
        "low": [99.8, 100.8, 100.8, 101.8, 100.8, 99.8],
    })


def build(as_of="2026-01-05T10:30:00Z", bracket_minutes=30):
    return build_session_bar_range_tpo(
        frame(),
        {"RTH": {"timezone": "UTC", "start": "09:00", "end": "11:00"}},
        instrument="NQ",
        as_of=as_of,
        tick_size=1,
        bracket_minutes=bracket_minutes,
        source="NQ_OHLC_TEST",
    )


def test_tpo_counts_each_price_bin_once_per_bracket_not_per_bar():
    result = build()
    assert result["metric_namespace"].unique().tolist() == ["BAR_RANGE_TPO_PROXY"]
    assert result["observation_basis"].unique().tolist() == [
        "BAR_HIGH_LOW_RANGE_ASSIGNED_TO_TIME_BRACKET"
    ]
    assert result["bracket_count"].unique().tolist() == [3]
    # Two 15-minute bars in a 30-minute bracket still contribute one TPO per row.
    assert int(result.loc[result["price_center"] == 100.5, "tpo_count"].iloc[0]) == 3
    assert result["tpo_count"].max() <= 3


def test_tpo_is_point_in_time_and_uses_only_completed_bars():
    result = build(as_of="2026-01-05T10:00:00Z")
    assert result["available_at"].unique().tolist() == ["2026-01-05T10:00:00+00:00"]
    assert result["derived_at"].unique().tolist() == ["2026-01-05T10:00:00+00:00"]
    assert result["bracket_count"].unique().tolist() == [2]


def test_tpo_poc_and_value_area_are_deterministic():
    first = build()
    second = build()
    assert first.equals(second)
    assert int(first.loc[first["is_poc"], "tpo_count"].iloc[0]) == first["tpo_count"].max()
    assert first.loc[first["in_value_area"], "tpo_count"].sum() >= (
        0.70 * first["tpo_count"].sum()
    )


def test_tpo_rejects_bars_that_cross_bracket_boundaries():
    with pytest.raises(ValueError, match="crosses a bracket boundary"):
        build(bracket_minutes=10)


def test_tpo_rejects_invalid_tick_size_and_session():
    with pytest.raises(ValueError, match="finite and positive"):
        build_session_bar_range_tpo(
            frame(), {"RTH": {"timezone": "UTC", "start": "09:00", "end": "11:00"}},
            instrument="NQ", as_of="2026-01-05T10:30:00Z", tick_size=0,
            source="NQ_OHLC_TEST",
        )
    with pytest.raises(ValueError, match="must differ"):
        build_session_bar_range_tpo(
            frame(), {"RTH": {"timezone": "UTC", "start": "09:00", "end": "09:00"}},
            instrument="NQ", as_of="2026-01-05T10:30:00Z", tick_size=1,
            source="NQ_OHLC_TEST",
        )


def test_tpo_does_not_publish_unclosed_final_bar():
    result = build()
    assert result["last_bar_open_time"].unique().tolist() == ["2026-01-05T10:00:00+00:00"]
    assert result["available_at"].unique().tolist() == ["2026-01-05T10:15:00+00:00"]
