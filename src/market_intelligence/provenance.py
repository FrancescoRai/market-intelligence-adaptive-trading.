"""Append-only-friendly provenance primitives for datasets and transformations."""
from __future__ import annotations
import hashlib, json
from datetime import datetime

class LineageError(ValueError): pass

def _aware_iso(value, field):
    if not isinstance(value, str): raise LineageError(f"{field} must be ISO timestamp text")
    try: dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError as exc: raise LineageError(f"{field} invalid timestamp") from exc
    if dt.tzinfo is None or dt.utcoffset() is None: raise LineageError(f"{field} must be timezone-aware")
    return dt.isoformat()

def build_lineage_manifest(*, dataset_fingerprint, sources, transformations, retrieved_at, schema="lineage/0.1"):
    if not isinstance(dataset_fingerprint,str) or len(dataset_fingerprint)!=64 or any(ch not in "0123456789abcdef" for ch in dataset_fingerprint.lower()):
        raise LineageError("dataset_fingerprint must be SHA-256 hex")
    if not isinstance(sources,list) or not sources: raise LineageError("non-empty sources required")
    if not isinstance(transformations,list): raise LineageError("transformations must be a list")
    retrieved=_aware_iso(retrieved_at,"retrieved_at")
    source_rows=[]
    seen=set()
    for item in sources:
        if not isinstance(item,dict): raise LineageError("source entry must be object")
        sid=item.get("source_id")
        digest=item.get("content_sha256")
        if not isinstance(sid,str) or not sid.strip() or sid in seen: raise LineageError("source_id missing or duplicate")
        if not isinstance(digest,str) or len(digest)!=64 or any(ch not in "0123456789abcdef" for ch in digest.lower()): raise LineageError("source content hash must be SHA-256 hex")
        seen.add(sid)
        row={"source_id":sid,"content_sha256":digest.lower()}
        if "retrieved_at" in item: row["retrieved_at"]=_aware_iso(item["retrieved_at"],f"{sid}.retrieved_at")
        if "provider" in item: row["provider"]=str(item["provider"])
        if "instrument" in item: row["instrument"]=str(item["instrument"])
        source_rows.append(row)
    steps=[]
    for step in transformations:
        if not isinstance(step,dict) or not isinstance(step.get("name"),str) or not step["name"].strip(): raise LineageError("transformation name required")
        steps.append({"name":step["name"],"version":str(step.get("version","unspecified")),"parameters":step.get("parameters",{})})
    manifest={"schema":schema,"dataset_fingerprint":dataset_fingerprint.lower(),"retrieved_at":retrieved,"sources":sorted(source_rows,key=lambda x:x["source_id"]),"transformations":steps}
    try: canonical=json.dumps(manifest,sort_keys=True,separators=(",",":"),allow_nan=False)
    except (TypeError,ValueError) as exc: raise LineageError("manifest contains non-canonical parameters") from exc
    manifest["lineage_sha256"]=hashlib.sha256(canonical.encode()).hexdigest()
    return manifest
