import unittest
from market_intelligence.replay_lab import evaluate_replay_batch,ReplayLabError
class CostRiskConsistencyTests(unittest.TestCase):
 def test_mismatch_rejected(self):
  s={"setup_id":"x","side":"LONG","entry":100,"stop":95,"target":110,"entry_at":"2026-11-25T10:00:00Z","cost_spec":{"stop_distance":4,"tick_size":1,"tick_value_per_lot":1,"volume":1,"spread_ticks":1,"slippage_ticks":0,"commission_round_trip":0}}
  c={"x":[{"time":"2026-11-25T10:01:00Z","open":100,"high":101,"low":99,"close":100}]}
  with self.assertRaises(ReplayLabError):evaluate_replay_batch(setups=[s],candle_map=c)
 def test_exact_risk_allowed(self):
  s={"setup_id":"x","side":"LONG","entry":100,"stop":95,"target":110,"entry_at":"2026-11-25T10:00:00Z","cost_spec":{"stop_distance":5,"tick_size":1,"tick_value_per_lot":1,"volume":1,"spread_ticks":1,"slippage_ticks":0,"commission_round_trip":0}}
  c={"x":[{"time":"2026-11-25T10:01:00Z","open":100,"high":101,"low":99,"close":100}]}
  r=evaluate_replay_batch(setups=[s],candle_map=c);self.assertEqual(r["results"][0]["cost_source"],"EXPLICIT_ASSUMPTIONS_ESTIMATE")
