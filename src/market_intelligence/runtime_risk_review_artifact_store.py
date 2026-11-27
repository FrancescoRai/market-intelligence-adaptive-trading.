"""Immutable persistence and integrity verification for explicit-config risk review artifacts."""
from __future__ import annotations
import hashlib,json
from pathlib import Path

def _canonical(payload):
 return json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")

def persist_review_artifact(root,review,*,recorded_at=None):
 if not isinstance(review,dict):raise ValueError("review must be mapping")
 if review.get("execution_authorized") is not False or review.get("order_submission_allowed") is not False:raise ValueError("execution flags must be explicitly false")
 safe={k:v for k,v in review.items() if k!="artifact_hash"}
 digest=hashlib.sha256(_canonical(safe)).hexdigest()
 artifact={**safe,"artifact_hash":digest,"artifact_recorded_at":recorded_at}
 folder=Path(root);folder.mkdir(parents=True,exist_ok=True);path=folder/(digest+".json")
 encoded=json.dumps(artifact,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n"
 if path.exists() and path.read_text(encoding="utf-8")!=encoded:raise FileExistsError("immutable artifact collision")
 if not path.exists():
  tmp=path.with_suffix(".tmp");tmp.write_text(encoded,encoding="utf-8");tmp.replace(path)
 return {"status":"PERSISTED_IMMUTABLE" if path.exists() else "FAILED","path":str(path),"artifact_hash":digest,"execution_authorized":False}

def verify_review_artifact(path):
 try:
  payload=json.loads(Path(path).read_text(encoding="utf-8"))
  digest=payload.get("artifact_hash")
  body={k:v for k,v in payload.items() if k not in {"artifact_hash","artifact_recorded_at"}}
  expected=hashlib.sha256(_canonical(body)).hexdigest()
  if digest!=expected:return {"status":"INVALID","reason_codes":["ARTIFACT_HASH_MISMATCH"],"execution_authorized":False}
  if payload.get("execution_authorized") is not False or payload.get("order_submission_allowed") is not False:return {"status":"INVALID","reason_codes":["EXECUTION_FLAGS_INVALID"],"execution_authorized":False}
  return {"status":"VALID","artifact_hash":digest,"review_status":payload.get("status"),"execution_authorized":False}
 except Exception as exc:return {"status":"INVALID","reason_codes":["ARTIFACT_READ_OR_PARSE_FAILURE"],"error_type":type(exc).__name__,"execution_authorized":False}
