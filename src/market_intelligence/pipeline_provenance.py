"""Deterministic provenance manifest helpers for pipeline reports."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from datetime import datetime, timezone

SCHEMA="pipeline-provenance-manifest/0.1.0"
def sha256_file(path):
 p=Path(path)
 digest=hashlib.sha256()
 with p.open("rb") as stream:
  for chunk in iter(lambda:stream.read(1024*1024),b""): digest.update(chunk)
 return digest.hexdigest()
def build_manifest(*,run_id,config_path,inputs,report_id=None):
 if not isinstance(inputs,list): raise ValueError("inputs must be list")
 config=Path(config_path).resolve()
 entries=[]
 for item in inputs:
  if not isinstance(item,dict) or not isinstance(item.get("path"),str): raise ValueError("each input requires path")
  p=Path(item["path"]).resolve()
  entries.append({"role":item.get("role","input"),"path":str(p),"exists":p.exists(),
    "sha256":sha256_file(p) if p.is_file() else None,"size_bytes":p.stat().st_size if p.is_file() else None})
 body={"schema_version":SCHEMA,"run_id":run_id,"report_id":report_id,
  "generated_at":datetime.now(timezone.utc).isoformat(),
  "config":{"path":str(config),"sha256":sha256_file(config) if config.is_file() else None},
  "inputs":entries}
 body["manifest_sha256"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
 return body

def verify_manifest(manifest, *, verify_files=True):
 """Verify manifest self-hash and optionally current input/config file hashes."""
 if not isinstance(manifest,dict) or manifest.get("schema_version")!=SCHEMA:
  raise ValueError("unsupported provenance manifest")
 body=dict(manifest); expected=body.pop("manifest_sha256",None)
 actual=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
 if not isinstance(expected,str) or actual!=expected: raise ValueError("manifest integrity hash mismatch")
 checks=[]
 if verify_files:
  config=manifest.get("config",{})
  if config.get("path") and config.get("sha256"):
   p=Path(config["path"]); checks.append({"role":"config","path":str(p),"exists":p.is_file(),"match":p.is_file() and sha256_file(p)==config["sha256"]})
  for entry in manifest.get("inputs",[]):
   p=Path(entry["path"]); checks.append({"role":entry.get("role"),"path":str(p),"exists":p.is_file(),"match":p.is_file() and entry.get("sha256") is not None and sha256_file(p)==entry.get("sha256")})
 return {"valid":True,"manifest_hash_valid":True,"file_checks":checks,"files_valid":all(item["match"] for item in checks)}
