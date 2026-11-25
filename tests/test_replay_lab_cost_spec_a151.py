import pytest
from market_intelligence.replay_lab import evaluate_replay_batch, ReplayLabError

def setup(spec=None, extra=None):
 s={"setup_id":"cost","side":"LONG","entry":100,"stop":95,"target":110,"entry_at":"2026-11-25T10:00:00Z"}
 if spec is not None:s["cost_spec"]=spec
 if extra:s.update(extra)
 return s
def candles():
 return {"cost":[{"time":"2026-11-25T10:01:00Z","open":100,"high":111,"low":99,"close":110}]}
def spec(stop=5):
 return {"stop_distance":stop,"tick_size":1,"tick_value_per_lot":1,"volume":1,"spread_ticks":1,"slippage_ticks":1,"commission_round_trip":1}

def test_estimated_cost_spec_is_recorded():
 r=evaluate_replay_batch(setups=[setup(spec())],candle_map=candles())
 x=r["results"][0]
 assert x["cost_source"]=="EXPLICIT_ASSUMPTIONS_ESTIMATE"
 assert x["cost_estimate"]["estimate_only"] is True
 assert x["cost_estimate"]["trading_authorized"] is False

def test_stop_distance_mismatch_rejected():
 with pytest.raises(ReplayLabError,match="must match"):
  evaluate_replay_batch(setups=[setup(spec(4))],candle_map=candles())

def test_dual_cost_inputs_rejected():
 with pytest.raises(ReplayLabError,match="OR"):
  evaluate_replay_batch(setups=[setup(spec(),{"costs_r":0.1})],candle_map=candles())

def test_incomplete_spec_rejected():
 bad=spec();bad.pop("commission_round_trip")
 with pytest.raises(ReplayLabError,match="incomplete"):
  evaluate_replay_batch(setups=[setup(bad)],candle_map=candles())
