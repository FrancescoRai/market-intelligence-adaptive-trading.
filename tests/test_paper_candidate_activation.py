import tempfile,unittest
from pathlib import Path
from market_intelligence.candidate_lifecycle import CandidateStore
from market_intelligence.paper_candidate_activation import activate_candidate_for_paper,PaperActivationError
class ActivationTests(unittest.TestCase):
 def fixture(self,td):
  st=CandidateStore(Path(td)/"c.db")
  st.create(candidate_id="x",instrument="EURUSD",created_at="2026-11-25T10:00:00Z",payload={"provenance":{"paper_only":True,"trading_authorized":False}})
  st.transition(candidate_id="x",to_status="ASSESSED",at="2026-11-25T10:01:00Z",reason="assessment completed")
  st.transition(candidate_id="x",to_status="RISK_REVIEW",at="2026-11-25T10:02:00Z",reason="risk review")
  st.transition(candidate_id="x",to_status="READY_FOR_PAPER",at="2026-11-25T10:03:00Z",reason="review gates pass")
  return st
 def test_requires_review(self):
  with tempfile.TemporaryDirectory() as td:
   st=self.fixture(td)
   with self.assertRaises(PaperActivationError):activate_candidate_for_paper(store=st,candidate_id="x",at="2026-11-25T10:04:00Z",operator_reviewed=False,reason="review")
 def test_activation_is_paper_only(self):
  with tempfile.TemporaryDirectory() as td:
   st=self.fixture(td);r=activate_candidate_for_paper(store=st,candidate_id="x",at="2026-11-25T10:04:00Z",operator_reviewed=True,reason="operator reviewed")
   self.assertEqual(r["status"],"PAPER_ACTIVE");self.assertFalse(r["trading_authorized"])
if __name__=="__main__":unittest.main()
