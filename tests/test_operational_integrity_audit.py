from market_intelligence.operational_integrity_audit import audit_operational_integrity
import sqlite3
def test_read_only_sqlite_pass(tmp_path):
 p=tmp_path/"x.db";sqlite3.connect(p).close();r=audit_operational_integrity(sqlite_paths=[p]);assert r["status"]=="PASS" and r["read_only"]
def test_missing_path_fails(tmp_path):
 r=audit_operational_integrity(required_paths=[tmp_path/"missing"]);assert r["status"]=="FAIL"
