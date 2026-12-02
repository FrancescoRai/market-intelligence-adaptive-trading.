import unittest
from decimal import Decimal
from market_intelligence.paper_metrics import evaluate_closed_paper_results


class PaperMetricTests(unittest.TestCase):
    def test_metrics_closed_only(self):
        m = evaluate_closed_paper_results([
            {"status":"CLOSED","outcome_r":1,"closed_at":"2026-01-01T00:00:00Z"},
            {"status":"CLOSED","outcome_r":-0.5,"closed_at":"2026-01-02T00:00:00Z"},
            {"status":"OPEN","outcome_r":5},
        ])
        self.assertEqual(m.total, 2)
        self.assertEqual(m.expectancy_r, Decimal("0.25"))
        self.assertEqual(m.max_drawdown_r, Decimal("0.5"))

    def test_empty(self):
        self.assertIsNone(evaluate_closed_paper_results([]).expectancy_r)

    def test_chronology_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_closed_paper_results([
                {"status":"CLOSED","outcome_r":1,"closed_at":"2026-01-02T00:00:00Z"},
                {"status":"CLOSED","outcome_r":-1,"closed_at":"2026-01-01T00:00:00Z"},
            ])

    def test_missing_closed_outcome_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_closed_paper_results([{"status":"CLOSED"}])

    def test_expanded_aggregates_and_streaks(self):
        m = evaluate_closed_paper_results([
            {"status":"CLOSED","outcome_r":2},{"status":"CLOSED","outcome_r":1},
            {"status":"CLOSED","outcome_r":-1},{"status":"CLOSED","outcome_r":-2},
            {"status":"CLOSED","outcome_r":-0.5},{"status":"CLOSED","outcome_r":0},
            {"status":"CLOSED","outcome_r":3},
        ])
        self.assertEqual(m.gross_profit_r, Decimal("6"))
        self.assertEqual(m.gross_loss_r, Decimal("3.5"))
        self.assertEqual(m.average_win_r, Decimal("2"))
        self.assertEqual(m.average_loss_r, Decimal("-1.166666666666666666666666667"))
        self.assertEqual(m.largest_win_r, Decimal("3"))
        self.assertEqual(m.largest_loss_r, Decimal("-2"))
        self.assertEqual(m.consecutive_losses_max, 3)
        self.assertEqual(m.consecutive_wins_max, 2)

    def test_undefined_win_loss_metrics_are_none(self):
        m = evaluate_closed_paper_results([{"status":"CLOSED","outcome_r":1}])
        self.assertIsNone(m.average_loss_r)
        self.assertIsNone(m.largest_loss_r)
        self.assertIsNone(m.profit_factor)

    def test_timezone_offsets_are_compared_in_utc(self):
        rows = [
            {"status":"CLOSED","outcome_r":1,"closed_at":"2026-01-01T10:00:00+02:00"},
            {"status":"CLOSED","outcome_r":-1,"closed_at":"2026-01-01T07:30:00+01:00"},
        ]
        with self.assertRaises(ValueError):
            evaluate_closed_paper_results(rows)


if __name__ == "__main__":
    unittest.main()
