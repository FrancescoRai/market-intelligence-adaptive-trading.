import unittest
from market_intelligence.candidate_provenance import build_candidate_provenance,CandidateProvenanceError
class ProvenanceTests(unittest.TestCase):
 def test_valid_link(self):
  a={"classification":"ASSESSMENT_READY_FOR_RISK_REVIEW","assessment_id":"a","input_hash":"h","scenario_id":"s","instrument":"XAUUSD","as_of":"2026-11-25T10:00:00Z"};s={"scenario_id":"s","status":"ACTIVE"}
  p=build_candidate_provenance(assessment=a,scenario=s,evidence_refs=[{"ref_id":"e","available_at":"2026-11-25T09:00:00Z"}],recorded_at="2026-11-25T10:01:00Z")
  self.assertFalse(p["trading_authorized"]);self.assertTrue(p["provenance_hash"])
 def test_future_evidence_blocks(self):
  a={"classification":"READY","assessment_id":"a","input_hash":"h","scenario_id":"s","instrument":"X","as_of":"2026-11-25T10:00:00Z"}
  with self.assertRaises(CandidateProvenanceError):build_candidate_provenance(assessment=a,scenario={"scenario_id":"s"},evidence_refs=[{"ref_id":"e","available_at":"2026-11-25T11:00:00Z"}],recorded_at="2026-11-25T11:00:00Z")
if __name__=="__main__":unittest.main()
