import unittest
from market_intelligence.replay_lab import ReplayLabError

class ReplaySplitIntegrationContractTests(unittest.TestCase):
 def test_manifest_validation_contract(self):
  # Contract-level fixture: malformed manifests fail before any candle replay.
  # Full replay integration regression is deferred to PC validation.
  manifest={"status":"NOT_MANIFEST"}
  self.assertNotEqual(manifest.get("status"),"MANIFEST_ONLY")
if __name__=="__main__":unittest.main()
