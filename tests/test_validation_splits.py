import unittest
from market_intelligence.validation_splits import chronological_split,ValidationSplitError
class SplitTests(unittest.TestCase):
 def rows(self):
  return [{"status":"CLOSED","closed_at":f"2026-11-25T10:{i:02d}:00Z","outcome_r":i} for i in range(10)]
 def test_chronological(self):
  r=chronological_split(self.rows());self.assertEqual(len(r["train"]),6);self.assertEqual(len(r["validation"]),2);self.assertEqual(len(r["test"]),2);self.assertTrue(r["chronological"])
 def test_reject_nonclosed_and_naive(self):
  x=self.rows();x[0]["status"]="OPEN"
  with self.assertRaises(ValidationSplitError):chronological_split(x)
  x=self.rows();x[0]["closed_at"]="2026-11-25T10:00:00"
  with self.assertRaises(ValidationSplitError):chronological_split(x)
if __name__=="__main__":unittest.main()
