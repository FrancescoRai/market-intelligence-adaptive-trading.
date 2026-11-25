import tempfile,unittest
from pathlib import Path
from market_intelligence.candidate_lifecycle import CandidateStore,CandidateLifecycleError
class CandidateTests(unittest.TestCase):
 def test_transitions_and_invalid_transition(self):
  with tempfile.TemporaryDirectory() as d:
   s=CandidateStore(Path(d)/"c.db");s.create(candidate_id="x",instrument="xauusd",created_at="2026-11-25T12:00:00Z",payload={})
   s.transition(candidate_id="x",to_status="ASSESSED",at="2026-11-25T12:01:00Z",reason="assessment recorded")
   with self.assertRaises(CandidateLifecycleError):s.transition(candidate_id="x",to_status="PAPER_ACTIVE",at="2026-11-25T12:02:00Z",reason="skip gates")
   self.assertEqual(s.get("x")["status"],"ASSESSED")
 def test_duplicate_create_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   s=CandidateStore(Path(d)/"c.db");s.create(candidate_id="x",instrument="x",created_at="2026-11-25T12:00:00Z",payload={})
   with self.assertRaises(CandidateLifecycleError):s.create(candidate_id="x",instrument="x",created_at="2026-11-25T12:00:00Z",payload={})
 def test_nan_payload_and_naive_timestamp_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   s=CandidateStore(Path(d)/"c.db")
   with self.assertRaises(CandidateLifecycleError):s.create(candidate_id="x",instrument="x",created_at="2026-11-25T12:00:00",payload={})
   with self.assertRaises(CandidateLifecycleError):s.create(candidate_id="x",instrument="x",created_at="2026-11-25T12:00:00Z",payload={"bad":float("nan")})
if __name__=="__main__":unittest.main()
