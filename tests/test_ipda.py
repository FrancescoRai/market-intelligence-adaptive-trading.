import pandas as pd
import pytest
from market_intelligence.ipda import classify_range_liquidity


def test_classifies_irl_and_erl_sides():
    levels = pd.DataFrame([
        {"level_id": "inside", "price": 150.0, "available_at": "2026-01-01T00:00:00Z"},
        {"level_id": "above", "price": 205.0, "available_at": "2026-01-01T00:00:00Z"},
        {"level_id": "below", "price": 95.0, "available_at": "2026-01-01T00:00:00Z"},
    ])
    result = classify_range_liquidity(levels, dealing_range_low=100, dealing_range_high=200,
        range_id="DR-1", range_available_at="2026-01-01T00:00:00Z", as_of="2026-01-02T00:00:00Z")
    assert result["range_class"].tolist() == ["IRL", "ERL", "ERL"]
    assert result["liquidity_side"].tolist() == ["INTERNAL", "BSL", "SSL"]


def test_excludes_future_data():
    levels = pd.DataFrame([{"level_id": "future", "price": 205.0,
                            "available_at": "2026-01-03T00:00:00Z"}])
    result = classify_range_liquidity(levels, dealing_range_low=100, dealing_range_high=200,
        range_id="DR-1", range_available_at="2026-01-01T00:00:00Z", as_of="2026-01-02T00:00:00Z")
    assert result.empty


def test_rejects_invalid_range():
    with pytest.raises(ValueError):
        classify_range_liquidity(pd.DataFrame(columns=["level_id", "price", "available_at"]),
            dealing_range_low=200, dealing_range_high=100, range_id="DR",
            range_available_at="2026-01-01T00:00:00Z", as_of="2026-01-02T00:00:00Z")
