import pandas as pd
from src.market_intelligence.runtime_input_preflight import inspect_runtime_bars

def frame():
 return pd.DataFrame({"time":pd.to_datetime(["2026-01-01T00:00:00Z","2026-01-01T01:00:00Z"]),"open":[1,1],"high":[2,2],"low":[.5,.5],"close":[1.5,1.5]})
def test_pass():
 assert inspect_runtime_bars({"H1":frame()},as_of="2026-01-01T02:00:00Z",required_timeframes=["H1"])["status"]=="PASS"
def test_duplicate_block():
 f=frame();f.loc[1,"time"]=f.loc[0,"time"]
 assert "H1:DUPLICATE_TIMESTAMPS" in inspect_runtime_bars({"H1":f},as_of="2026-01-01T02:00:00Z",required_timeframes=["H1"])["blockers"]
def test_bad_geometry_block():
 f=frame();f.loc[0,"high"]=0.4
 assert "H1:OHLC_GEOMETRY_INVALID" in inspect_runtime_bars({"H1":f},as_of="2026-01-01T02:00:00Z",required_timeframes=["H1"])["blockers"]


def test_boolean_ohlc_values_block():
 f=frame();f.loc[0,'open']=True
 result=inspect_runtime_bars({'H1':f},as_of='2026-01-01T02:00:00Z',required_timeframes=['H1'])
 assert 'H1:BOOLEAN_PRICE:open' in result['blockers']


def test_timezone_naive_bar_timestamps_block_before_utc_coercion():
 f=frame()
 f["time"]=pd.to_datetime(["2026-01-01 00:00:00","2026-01-01 01:00:00"])
 result=inspect_runtime_bars({"H1":f},as_of="2026-01-01T02:00:00Z",required_timeframes=["H1"])
 assert result["status"]=="BLOCKED"
 assert "H1:TIMEZONE_MISSING" in result["blockers"]
