"""Read-only filesystem/SQLite integrity diagnostics; no repairs or mutations."""
from __future__ import annotations
from pathlib import Path
import sqlite3, hashlib

def audit_operational_integrity(*,sqlite_paths=(),required_paths=(),hash_paths=()):
 checks=[];fail=[];unknown=[]
 for raw in required_paths:
  p=Path(raw);ok=p.exists()
  checks.append({"type":"path_exists","path":str(p),"status":"PASS" if ok else "FAIL"})
  if not ok:fail.append("PATH_MISSING:"+str(p))
 for raw in sqlite_paths:
  p=Path(raw)
  if not p.exists():checks.append({"type":"sqlite_integrity","path":str(p),"status":"FAIL","detail":"file missing"});fail.append("SQLITE_MISSING:"+str(p));continue
  try:
   with sqlite3.connect(f"file:{p.resolve()}?mode=ro",uri=True) as c:
    result=c.execute("PRAGMA integrity_check").fetchall();fk=c.execute("PRAGMA foreign_key_check").fetchall()
   ok=result==[("ok",)] and not fk
   checks.append({"type":"sqlite_integrity","path":str(p),"status":"PASS" if ok else "FAIL","integrity_check":result,"foreign_key_violations":fk})
   if not ok:fail.append("SQLITE_INTEGRITY:"+str(p))
  except Exception as e:
   checks.append({"type":"sqlite_integrity","path":str(p),"status":"ERROR","detail":type(e).__name__});fail.append("SQLITE_AUDIT_ERROR:"+str(p))
 for raw in hash_paths:
  p=Path(raw)
  if not p.is_file():checks.append({"type":"sha256","path":str(p),"status":"FAIL","detail":"file missing"});fail.append("HASH_PATH_MISSING:"+str(p));continue
  h=hashlib.sha256()
  with p.open("rb") as f:
   for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
  checks.append({"type":"sha256","path":str(p),"status":"PASS","sha256":h.hexdigest()})
 if not checks: unknown.append("NO_CHECKS_PERFORMED")
 status="FAIL" if fail else ("UNKNOWN" if unknown else "PASS")
 return {"schema_version":"operational-integrity-audit/0.1.0","status":status,"checks":checks,"failures":fail,"unknowns":unknown,"read_only":True,"execution_authorized":False,"limitations":["This audit checks only the explicitly supplied paths/databases.","It does not validate ledger semantics, backups, broker state, or repair corruption."]}
