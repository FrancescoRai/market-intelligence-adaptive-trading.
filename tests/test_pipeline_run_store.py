import json, tempfile, unittest
from pathlib import Path
from market_intelligence.pipeline_run_store import create_or_resume, checkpoint, read_run_state

FP="a"*64
class RunStoreTests(unittest.TestCase):
 def test_create_and_resume(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"state.json"
   s=create_or_resume(p,"run1",FP)
   self.assertEqual(s["status"],"RUNNING")
   self.assertEqual(create_or_resume(p,"run1",FP,resume=True)["run_id"],"run1")
 def test_identity_mismatch(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"s.json"; create_or_resume(p,"r",FP)
   with self.assertRaises(ValueError): create_or_resume(p,"r","b"*64,resume=True)
 def test_checkpoint_and_integrity(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"s.json"; create_or_resume(p,"r",FP)
   checkpoint(p,"freeze","RUNNING",{"count":1})
   self.assertEqual(read_run_state(p)["checkpoints"][0]["phase"],"freeze")
   data=json.loads(p.read_text()); data["run_id"]="tampered"; p.write_text(json.dumps(data))
   with self.assertRaises(ValueError): read_run_state(p)
 def test_terminal_not_resumable(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"s.json"; create_or_resume(p,"r",FP)
   checkpoint(p,"final","COMPLETED")
   with self.assertRaises(ValueError): create_or_resume(p,"r",FP,resume=True)
if __name__=="__main__": unittest.main()
