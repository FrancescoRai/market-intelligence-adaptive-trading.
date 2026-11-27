import pandas as pd
from src.market_intelligence.runtime_input_preflight import inspect_runtime_bars
def mk(times=None,values=None):
 times=times or ["2026-01-01T00:00:00Z","2026-01-01T01:00:00Z"]
 values=values or {"open":[1.,1.],"high":[2.,2.],"low":[.5,.5],"close":[1.5,1.5]}
 return pd.DataFrame({"time":pd.to_datetime(times),**values})
def test_preflight_detects_unsorted():
 f=mk(["2026-01-01T01:00:00Z","2026-01-01T00:00:00Z"])
 assert "H1:TIME_NOT_SORTED" in inspect_runtime_bars({"H1":f},as_of="2026-01-01T02:00:00Z",required_timeframes=["H1"])["blockers"]
def test_preflight_detects_future():
 f=mk(["2026-01-01T00:00:00Z","2026-01-01T03:00:00Z"])
 assert "H1:FUTURE_ROWS_PRESENT" in inspect_runtime_bars({"H1":f},as_of="2026-01-01T02:00:00Z",required_timeframes=["H1"])["blockers"]
def test_preflight_detects_nonfinite():
 v={"open":[1.,float("inf")],"high":[2.,2.],"low":[.5,.5],"close":[1.5,1.5]}
 assert "H1:NONFINITE:open" in inspect_runtime_bars({"H1":mk(values=v)},as_of="2026-01-01T02:00:00Z",required_timeframes=["H1"])["blockers"]
def test_missing_tf_blocked():
 assert inspect_runtime_bars({},as_of="2026-01-01T02:00:00Z",required_timeframes=["H1"])["status"]=="BLOCKED"
def test_cutoff_timezone_required():
 assert "CUTOFF_TIMEZONE_REQUIRED" in inspect_runtime_bars({"H1":mk()},as_of="2026-01-01T02:00:00",required_timeframes=["H1"])["blockers"]
