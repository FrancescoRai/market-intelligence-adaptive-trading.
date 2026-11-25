import tempfile,unittest
from pathlib import Path
from market_intelligence.candidate_lifecycle import CandidateStore
from market_intelligence.candidate_provenance import build_candidate_provenance
from market_intelligence.candidate_provenance_integration import create_candidate_from_provenance,CandidateProvenanceIntegrationError
class IntegrationTests(unittest.TestCase):
 def test_create_bound_candidate(self):
  with tempfile.TemporaryDirectory() as td:
   a={"classification":"READY","assessment_id":"a","input_hash":"h","scenario_id":"s","instrument":"XAUUSD","as_of":"2026-11-25T10:00:00Z"}
   p=build_candidate_provenance(assessment=a,scenario={"scenario_id":"s"},evidence_refs=[],recorded_at="2026-11-25T10:01:00Z")
   c=create_candidate_from_provenance(store=CandidateStore(Path(td)/"c.db"),candidate_id="c1",provenance=p)
   self.assertEqual(c["status"],"CREATED");self.assertFalse(c["trading_authorized"]);self.assertEqual(c["payload"]["provenance"]["assessment_id"],"a")
 def test_invalid_safety_flags_reject(self):
  with tempfile.TemporaryDirectory() as td:
   p={"schema":"candidate-provenance/0.2","risk_review":"NOT_PERFORMED","paper_only":True,"trading_authorized":True}
   with self.assertRaises(CandidateProvenanceIntegrationError):create_candidate_from_provenance(store=CandidateStore(Path(td)/"c.db"),candidate_id="c",provenance=p)
if __name__=="__main__":unittest.main()
