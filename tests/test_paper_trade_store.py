import tempfile,unittest
from pathlib import Path
from market_intelligence.paper_trade_store import PaperTradeStore,PaperTradeError
class PaperTradeStoreTests(unittest.TestCase):
 def test_open_close_and_metrics_feed(self):
  with tempfile.TemporaryDirectory() as d:
   s=PaperTradeStore(Path(d)/"paper.db");s.open_trade(trade_id="t1",candidate_id="c1",instrument="xauusd",side="LONG",opened_at="2026-11-25T10:00:00Z",entry=2000,stop=1990,size=1)
   closed=s.close_trade(trade_id="t1",closed_at="2026-11-25T11:00:00Z",exit=2010,outcome_r=1,reason="paper observation")
   self.assertEqual(closed["status"],"CLOSED");self.assertEqual(len(closed["events"]),2);self.assertEqual(s.closed_results()[0]["outcome_r"],"1")
 def test_stop_side_and_reclose_guard(self):
  with tempfile.TemporaryDirectory() as d:
   s=PaperTradeStore(Path(d)/"paper.db")
   with self.assertRaises(PaperTradeError):s.open_trade(trade_id="bad",candidate_id=None,instrument="x",side="LONG",opened_at="2026-11-25T10:00:00Z",entry=100,stop=101,size=1)
   s.open_trade(trade_id="t",candidate_id=None,instrument="x",side="SHORT",opened_at="2026-11-25T10:00:00Z",entry=100,stop=101,size=1)
   s.close_trade(trade_id="t",closed_at="2026-11-25T11:00:00Z",exit=99,outcome_r=1,reason="close")
   with self.assertRaises(PaperTradeError):s.close_trade(trade_id="t",closed_at="2026-11-25T12:00:00Z",exit=98,outcome_r=2,reason="again")
if __name__=="__main__":unittest.main()
