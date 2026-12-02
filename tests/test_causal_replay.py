import unittest
from market_intelligence.causal_replay import replay_trade, ReplayError


class ReplayTests(unittest.TestCase):
    def test_target_close(self):
        r = replay_trade(side="LONG", entry=100, stop=95, target=110, costs_r=".1",
                         entry_at="2026-11-25T10:00:00Z",
                         candles=[{"time":"2026-11-25T10:01:00Z","open":100,"high":111,"low":99,"close":108}])
        self.assertEqual(r["net_r"], "1.9")

    def test_both_hits_stop_first(self):
        r = replay_trade(side="LONG", entry=100, stop=95, target=110,
                         entry_at="2026-11-25T10:00:00Z",
                         candles=[{"time":"2026-11-25T10:01:00Z","open":100,"high":111,"low":94,"close":108}])
        self.assertEqual(r["exit_reason"], "BOTH_HIT_STOP_FIRST_ASSUMPTION")
        self.assertEqual(r["net_r"], "-1")

    def test_causal_cutoff_and_order(self):
        with self.assertRaises(ReplayError):
            replay_trade(side="LONG",entry=100,stop=95,target=110,entry_at="2026-11-25T10:01:00Z",
                         candles=[{"time":"2026-11-25T10:01:00Z","open":100,"high":101,"low":99,"close":100}])
        with self.assertRaises(ReplayError):
            replay_trade(side="LONG",entry=100,stop=95,target=110,entry_at="2026-11-25T10:00:00Z",
                         candles=[{"time":"2026-11-25T10:02:00Z","open":100,"high":101,"low":99,"close":100},
                                  {"time":"2026-11-25T10:01:00Z","open":100,"high":101,"low":99,"close":100}])

    def test_long_stop_gap_uses_open_price(self):
        r = replay_trade(side="LONG",entry=100,stop=95,target=110,entry_at="2026-11-25T10:00:00Z",
                         candles=[{"time":"2026-11-25T10:01:00Z","open":93,"high":96,"low":92,"close":94}])
        self.assertEqual(r["exit_reason"], "STOP_GAP")
        self.assertEqual(r["exit"], "93")
        self.assertEqual(r["gross_r"], "-1.4")

    def test_short_target_gap_uses_open_price(self):
        r = replay_trade(side="SHORT",entry=100,stop=105,target=90,entry_at="2026-11-25T10:00:00Z",
                         candles=[{"time":"2026-11-25T10:01:00Z","open":88,"high":91,"low":87,"close":89}])
        self.assertEqual(r["exit_reason"], "TARGET_GAP")
        self.assertEqual(r["exit"], "88")
        self.assertEqual(r["gross_r"], "2.4")

    def test_pre_cutoff_candle_ignored_but_input_order_checked(self):
        r = replay_trade(side="LONG",entry=100,stop=95,target=110,entry_at="2026-11-25T10:00:00Z",
                         candles=[{"time":"2026-11-25T09:59:00Z","open":100,"high":111,"low":99,"close":108},
                                  {"time":"2026-11-25T10:01:00Z","open":100,"high":101,"low":99,"close":100}])
        self.assertEqual(r["status"], "OPEN_AT_REPLAY_END")


if __name__ == "__main__":
    unittest.main()
