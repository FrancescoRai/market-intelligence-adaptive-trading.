import unittest,tempfile,sqlite3
from pathlib import Path
from market_intelligence.paper_journal_integrity import audit_paper_journal

class PaperJournalAuditTests(unittest.TestCase):
 def test_missing_journal_blocked(self):
  with tempfile.TemporaryDirectory() as d:
   r=audit_paper_journal(Path(d)/"missing.db");self.assertEqual(r["status"],"BLOCKED")
 def test_empty_schema_audit_blocked(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"x.db";sqlite3.connect(p).close()
   r=audit_paper_journal(p);self.assertEqual(r["status"],"BLOCKED")
if __name__=="__main__":unittest.main()
