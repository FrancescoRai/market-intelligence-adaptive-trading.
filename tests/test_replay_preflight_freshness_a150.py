import pandas as pd
from market_intelligence.replay_preflight import replay_preflight

def frame():
 return pd.DataFrame({"time":pd.to_datetime(["2026-11-24T10:00:00Z","2026-11-24T10:01:00Z"]), "open":[1.,1.1],"high":[1.2,1.3],"low":[.9,1.],"close":[1.1,1.2],"tick_volume":[10,11],"symbol":["EURUSD"]*2,"timeframe":["M1"]*2,"source":["test"]*2})

def test_freshness_limit_without_now_blocks():
 r=replay_preflight(frame(),"M1",max_age_seconds=60)
 assert not r["ready"] and "reference time" in r["blockers"][0]

def test_invalid_negative_age_blocks():
 r=replay_preflight(frame(),"M1",now="2026-11-24T10:02:00Z",max_age_seconds=-1)
 assert not r["ready"]

def test_age_gate_rejects_stale():
 r=replay_preflight(frame(),"M1",now="2026-11-24T10:10:00Z",max_age_seconds=30)
 assert not r["ready"]
