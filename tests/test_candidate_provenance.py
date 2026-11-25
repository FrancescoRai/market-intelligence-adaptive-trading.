import unittest
from market_intelligence.candidate_provenance import build_candidate_provenance,CandidateProvenanceError
class ProvenanceTests(unittest.TestCase):
 def fixture(self):
  a={"classification":"ASSESSMENT_READY_FOR_RISK_REVIEW","assessment_id":"a","input_hash":"h","scenario_id":"s","instrument":"XAUUSD","as_of":"2026-11-25T10:00:00Z"}
  return a,{"scenario_id":"s","status":"ACTIVE"}
 def test_valid_link(self):
  a,s=self.fixture();p=build_candidate_provenance(assessment=a,scenario=s,evidence_refs=[{"ref_id":"e","available_at":"2026-11-25T09:00:00Z"}],recorded_at="2026-11-25T10:01:00Z")
  self.assertFalse(p["trading_authorized"]);self.assertTrue(p["provenance_hash"])
 def test_future_evidence_blocks(self):
  a,s=self.fixture()
  with self.assertRaises(CandidateProvenanceError):build_candidate_provenance(assessment=a,scenario=s,evidence_refs=[{"ref_id":"e","available_at":"2026-11-25T11:00:00Z"}],recorded_at="2026-11-25T11:00:00Z")
 def test_naive_cutoff_blocks(self):
  a,s=self.fixture();a["as_of"]="2026-11-25T10:00:00"
  with self.assertRaises(CandidateProvenanceError):build_candidate_provenance(assessment=a,scenario=s,evidence_refs=[],recorded_at="2026-11-25T10:01:00Z")
 def test_recorded_before_cutoff_blocks(self):
  a,s=self.fixture()
  with self.assertRaises(CandidateProvenanceError):build_candidate_provenance(assessment=a,scenario=s,evidence_refs=[],recorded_at="2026-11-25T09:59:00Z")
if __name__=="__main__":unittest.main()
