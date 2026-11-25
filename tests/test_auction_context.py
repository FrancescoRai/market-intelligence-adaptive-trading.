import pandas as pd
import pytest

from src.market_intelligence.auction_context import build_auction_context


def test_auction_context_reports_price_location_and_filters_future_profiles():
    cutoff = pd.Timestamp("2026-01-02T00:00:00Z")
    bins = pd.DataFrame([
        {"profile_id":"p1","session_name":"RTH","session_date":"2026-01-01","metric_namespace":"VOL_PROXY",
         "price_center":100.0,"price_low":99.5,"price_high":100.5,"is_poc":True,"in_value_area":True,"available_at":cutoff-pd.Timedelta(hours=1)},
        {"profile_id":"p1","session_name":"RTH","session_date":"2026-01-01","metric_namespace":"VOL_PROXY",
         "price_center":101.0,"price_low":100.5,"price_high":101.5,"is_poc":False,"in_value_area":True,"available_at":cutoff-pd.Timedelta(hours=1)},
        {"profile_id":"future","session_name":"RTH","session_date":"2026-01-02","metric_namespace":"VOL_PROXY",
         "price_center":200.0,"price_low":199.5,"price_high":200.5,"is_poc":True,"in_value_area":True,"available_at":cutoff+pd.Timedelta(hours=1)},
    ])
    result = build_auction_context(bins, pd.DataFrame(), instrument="XAUUSD", as_of=cutoff.isoformat(), current_price=102)
    assert len(result["profiles"]) == 1
    assert result["profiles"][0]["price_location_vs_value"] == "ABOVE_VALUE"


def test_auction_context_rejects_missing_availability_timestamp():
    bins = pd.DataFrame([{"profile_id":"p1"}])
    with pytest.raises(ValueError, match="requires available_at"):
        build_auction_context(bins, pd.DataFrame(), instrument="NQ", as_of="2026-01-02T00:00:00Z")
