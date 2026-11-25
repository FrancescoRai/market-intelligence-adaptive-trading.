import unittest
from market_intelligence.causal_replay import replay_trade,ReplayError
class ReplayTests(unittest.TestCase):
 def test_target_close(self):
  r=replay_trade(side="LONG",entry=100,stop=95,target=110,costs_r=".1",entry_at="2026-11-25T10:00:00Z",candles=[{"time":"2026-11-25T10:01:00Z","open":100,"high":111,"low":99,"close":108}])
  self.assertEqual(r["net_r"],"0.9")
 def test_both_hits_stop_first(self):
  r=replay_trade(side="LONG",entry=100,stop=95,target=110,entry_at="2026-11-25T10:00:00Z",candles=[{"time":"2026-11-25T10:01:00Z","open":100,"high":111,"low":94,"close":108}])
  self.assertEqual(r["exit_reason"],"BOTH_HIT_STOP_FIRST_ASSUMPTION");self.assertEqual(r["net_r"],"-1")
 def test_causal_cutoff_and_order(self):
  with self.assertRaises(ReplayError):replay_trade(side="LONG",entry=100,stop=95,target=110,entry_at="2026-11-25T10:01:00Z",candles=[{"time":"2026-11-25T10:01:00Z","open":100,"high":101,"low":99,"close":100}])
  with self.assertRaises(ReplayError):replay_trade(side="LONG",entry=100,stop=95,target=110,entry_at="2026-11-25T10:00:00Z",candles=[{"time":"2026-11-25T10:02:00Z","open":100,"high":101,"low":99,"close":100},{"time":"2026-11-25T10:01:00Z","open":100,"high":101,"low":99,"close":100}])
if __name__=="__main__":unittest.main()
