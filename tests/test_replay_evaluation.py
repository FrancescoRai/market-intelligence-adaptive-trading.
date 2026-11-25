import unittest
from market_intelligence.replay_evaluation import evaluate_replay_partitions,ReplayEvaluationError
class ReplayEvaluationTests(unittest.TestCase):
 def records(self):
  return [{"status":"CLOSED","closed_at":f"2026-11-{i:02d}T10:00:00Z","outcome_r":str((i%3)-1)} for i in range(1,11)]
 def test_chronological_partitions(self):
  r=evaluate_replay_partitions(self.records());self.assertEqual(r["partition_sizes"],{"train":6,"validation":2,"test":2});self.assertFalse(r["test_set_used_for_tuning"])
 def test_reject_open(self):
  rows=self.records();rows[0]["status"]="OPEN"
  with self.assertRaises(ReplayEvaluationError):evaluate_replay_partitions(rows)

 def test_reject_nonfinite_and_boolean_fractions(self):
  for value in (float('nan'),float('inf'),True):
   with self.assertRaises(ReplayEvaluationError):evaluate_replay_partitions(self.records(),train_fraction=value)

 def test_partition_metrics_expose_expanded_descriptive_metrics(self):
  report=evaluate_replay_partitions(self.records())
  for name in ('train','validation','test'):
   metrics=report['metrics'][name]
   for key in ('gross_profit_r','gross_loss_r','average_win_r','average_loss_r','largest_win_r','largest_loss_r','consecutive_wins_max','consecutive_losses_max'):
    self.assertIn(key,metrics)
