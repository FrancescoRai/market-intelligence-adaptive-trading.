import unittest
from market_intelligence.replay_lab import evaluate_replay_batch,ReplayLabError
class ReplayLabCostTests(unittest.TestCase):
 def test_cost_spec_integrated(self):
  setups=[{"setup_id":"a","side":"LONG","entry":100,"stop":95,"target":110,"entry_at":"2026-11-25T10:00:00Z","cost_spec":{"stop_distance":5,"tick_size":1,"tick_value_per_lot":1,"volume":1,"spread_ticks":1,"slippage_ticks":1,"commission_round_trip":0}}]
  candles={"a":[{"time":"2026-11-25T10:01:00Z","open":100,"high":111,"low":99,"close":108}]}
  r=evaluate_replay_batch(setups=setups,candle_map=candles)
  self.assertEqual(r["schema"],"replay-lab/0.5");self.assertEqual(r["results"][0]["cost_source"],"EXPLICIT_ASSUMPTIONS_ESTIMATE");self.assertEqual(r["results"][0]["costs_r"],"0.4");self.assertEqual(r["results"][0]["net_r"],"1.6")
 def test_cost_spec_conflict(self):
  s={"setup_id":"a","side":"LONG","entry":100,"stop":95,"target":110,"entry_at":"2026-11-25T10:00:00Z","costs_r":0,"cost_spec":{}}
  with self.assertRaises(ReplayLabError):evaluate_replay_batch(setups=[s],candle_map={"a":[]})
