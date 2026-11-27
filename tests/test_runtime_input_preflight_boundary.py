import pandas as pd
from src.market_intelligence.runtime_input_preflight import inspect_runtime_bars
def test_naive_cutoff_returns_block_without_exception():
 f=pd.DataFrame({"time":pd.to_datetime(["2026-01-01T00:00:00Z"]),"open":[1],"high":[2],"low":[.5],"close":[1.5]})
 assert inspect_runtime_bars({"H1":f},as_of="2026-01-01T01:00:00",required_timeframes=["H1"])["status"]=="BLOCKED"
def test_bad_cutoff_returns_block():
 assert inspect_runtime_bars({},as_of="not-a-date",required_timeframes=["H1"])["blockers"]==["INVALID_CUTOFF"]
def test_nonpositive_price_specific_blocker():
 f=pd.DataFrame({"time":pd.to_datetime(["2026-01-01T00:00:00Z"]),"open":[1],"high":[2],"low":[0],"close":[1.5]})
 assert "H1:NONPOSITIVE_PRICE:low" in inspect_runtime_bars({"H1":f},as_of="2026-01-01T01:00:00Z",required_timeframes=["H1"])["blockers"]
