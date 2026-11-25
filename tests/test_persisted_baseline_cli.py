"""Tests for the persisted baseline evaluation bridge and CLI contract (not executed)."""
import unittest
from unittest.mock import patch
from argparse import Namespace

from market_intelligence.cli import cmd_evaluate_persisted_baseline

class PersistedBaselineCliTests(unittest.TestCase):
    def test_missing_baseline_is_fail_closed(self):
        with patch("market_intelligence.risk_baseline_store.RiskBaselineStore.get", return_value=None), \
             patch("market_intelligence.risk_baseline_store.RiskBaselineStore.__init__", return_value=None):
            args=Namespace(database="unused",account_scope="demo",session_date="2026-11-25",
                current_equity="1000",max_daily_loss_fraction="0.02",max_drawdown_fraction="0.10")
            self.assertEqual(cmd_evaluate_persisted_baseline(args),2)

if __name__ == "__main__":
    unittest.main()
