import pandas as pd
import pytest
from market_intelligence.replay_gate import evaluate_replay_gated, ReplayGateError

def frame():
 return pd.DataFrame({"time":pd.to_datetime(["2026-11-25T10:00:00Z","2026-11-25T10:15:00Z"],utc=True),"open":[1.,1.],"high":[2.,2.],"low":[.5,.5],"close":[1.5,1.5],"tick_volume":[2,2],"symbol":["XAUUSD"]*2,"timeframe":["M15"]*2,"source":["MT5"]*2})

def test_gate_requires_dataset_per_setup():
 with pytest.raises(ReplayGateError,match="missing preflight datasets"):
  evaluate_replay_gated(setups=[{"setup_id":"s"}],candle_map={"s":[]},dataset_frames={},timeframe="M15")

def test_gate_blocks_bad_dataset():
 bad=frame(); bad.loc[1,"high"]=0
 with pytest.raises(ReplayGateError):
  evaluate_replay_gated(setups=[{"setup_id":"s","side":"LONG","entry":1,"stop":.5,"target":2,"entry_at":"2026-11-25T10:00:00Z"}],candle_map={"s":[]},dataset_frames={"s":bad},timeframe="M15")
