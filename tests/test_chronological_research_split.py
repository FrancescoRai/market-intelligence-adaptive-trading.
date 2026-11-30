import unittest
from market_intelligence.chronological_research_split import build_chronological_split_manifest

class SplitManifestTests(unittest.TestCase):
 def test_chronological_manifest_and_flags(self):
  p=[{"label":"train","start":"2025-01-01T00:00:00Z","end":"2025-06-30T00:00:00Z","role":"TRAIN"},
     {"label":"test","start":"2025-07-01T00:00:00Z","end":"2025-12-31T00:00:00Z","role":"TEST"}]
  r=build_chronological_split_manifest(dataset_fingerprint="c"*64,periods=p,embargo_seconds=3600)
  self.assertTrue(r["chronological"]);self.assertFalse(r["random_shuffling"]);self.assertFalse(r["trading_authorized"])
 def test_overlap_or_gap_blocked(self):
  p=[{"label":"a","start":"2025-01-01T00:00:00Z","end":"2025-01-10T00:00:00Z"},
     {"label":"b","start":"2025-01-10T00:00:00Z","end":"2025-02-01T00:00:00Z"}]
  with self.assertRaises(ValueError):build_chronological_split_manifest(dataset_fingerprint="d"*64,periods=p)
  with self.assertRaises(ValueError):build_chronological_split_manifest(dataset_fingerprint="d"*64,periods=p,embargo_seconds=86400)
if __name__=="__main__":unittest.main()
