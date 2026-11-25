import unittest
from decimal import Decimal
from market_intelligence.paper_metrics import evaluate_closed_paper_results
class PaperMetricTests(unittest.TestCase):
 def test_metrics_closed_only(self):
  m=evaluate_closed_paper_results([{"status":"CLOSED","outcome_r":1,"closed_at":"2026-01-01T00:00:00Z"},{"status":"CLOSED","outcome_r":-0.5,"closed_at":"2026-01-02T00:00:00Z"},{"status":"OPEN","outcome_r":5}])
  self.assertEqual(m.total,2);self.assertEqual(m.expectancy_r,Decimal("0.25"));self.assertEqual(m.max_drawdown_r,Decimal("0.5"))
 def test_empty(self):self.assertIsNone(evaluate_closed_paper_results([]).expectancy_r)
 def test_chronology_rejected(self):
  with self.assertRaises(ValueError):evaluate_closed_paper_results([{"status":"CLOSED","outcome_r":1,"closed_at":"2026-01-02T00:00:00Z"},{"status":"CLOSED","outcome_r":-1,"closed_at":"2026-01-01T00:00:00Z"}])
 def test_missing_closed_outcome_rejected(self):
  with self.assertRaises(ValueError):evaluate_closed_paper_results([{"status":"CLOSED"}])
if __name__=="__main__":unittest.main()
