import pytest
from src.market_intelligence.multi_instrument_operational_review import run_multi_instrument_operational_review
def spec(symbol):
 return {"instrument":symbol,"perception":{"instrument":symbol,"cutoff":"2026-12-02T10:00:00Z"},"artifacts":{k:{"status":"READY","as_of":"2026-12-02T10:00:00Z"} for k in ("market_data","data_quality","market_context","scenario","forecast","decision","memory")}}
def test_multi_symbol_batch_is_sorted_and_aggregated():
 r=run_multi_instrument_operational_review(cycles=[spec("XAUUSD"),spec("EURUSD")],as_of="2026-12-02T10:00:00Z")
 assert [x["instrument"] for x in r["instruments"]]==["EURUSD","XAUUSD"]
 assert r["counts"]["instruments"]==2 and r["status"]=="LIMITED"
 assert r["policy"]["live_trading_enabled"] is False
def test_duplicate_symbols_and_naive_cutoff_rejected():
 with pytest.raises(ValueError,match="duplicate instrument"):
  run_multi_instrument_operational_review(cycles=[spec("EURUSD"),spec("eurusd")],as_of="2026-12-02T10:00:00Z")
 with pytest.raises(ValueError,match="timezone-aware"):
  run_multi_instrument_operational_review(cycles=[spec("EURUSD")],as_of="2026-12-02T10:00:00")
