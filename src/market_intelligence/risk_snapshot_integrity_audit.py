"""Verify persisted risk snapshot payload hashes; no live-data or execution access."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
def verify_risk_snapshot_file(path):
 p=Path(path)
 result={"status":"INVALID","reason_codes":[],"execution_authorized":False,"path":str(p)}
 try:
  data=json.loads(p.read_text(encoding="utf-8"))
 except Exception as exc:
  result["reason_codes"]=["SNAPSHOT_READ_OR_JSON_FAILURE"];result["error_type"]=type(exc).__name__;return result
 if not isinstance(data,dict) or not isinstance(data.get("snapshot_hash"),str):
  result["reason_codes"]=["SNAPSHOT_HASH_FIELD_MISSING"];return result
 expected=data["snapshot_hash"];payload={k:v for k,v in data.items() if k!="snapshot_hash"}
 canonical=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 actual=hashlib.sha256(canonical.encode()).hexdigest()
 if actual!=expected:result["reason_codes"].append("SNAPSHOT_HASH_MISMATCH")
 result["status"]="VALID" if not result["reason_codes"] else "INVALID"
 result["snapshot_hash"]=expected
 return result
def audit_risk_snapshot_archive(root):
 root=Path(root)
 if not root.exists():return {"status":"EMPTY","reason_codes":["SNAPSHOT_ARCHIVE_NOT_FOUND"],"files_checked":0,"invalid_files":[],"execution_authorized":False}
 files=sorted(root.rglob("*.json"))
 if not files:return {"status":"EMPTY","reason_codes":["SNAPSHOT_ARCHIVE_EMPTY"],"files_checked":0,"invalid_files":[],"execution_authorized":False}
 checks=[verify_risk_snapshot_file(p) for p in files]
 invalid=[x for x in checks if x["status"]!="VALID"]
 return {"status":"INVALID" if invalid else "VALID","reason_codes":["SNAPSHOT_ARCHIVE_CONTAINS_INVALID_FILES"] if invalid else [],"files_checked":len(files),"invalid_files":invalid,"execution_authorized":False}
