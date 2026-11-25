"""Integrity verification for serialized lineage manifests."""
from __future__ import annotations
import hashlib,json
from .provenance import LineageError

def verify_lineage_manifest(manifest):
    if not isinstance(manifest,dict): raise LineageError("manifest must be object")
    supplied=manifest.get("lineage_sha256")
    if not isinstance(supplied,str) or len(supplied)!=64: raise LineageError("lineage hash missing or malformed")
    unsigned={k:v for k,v in manifest.items() if k!="lineage_sha256"}
    try: canonical=json.dumps(unsigned,sort_keys=True,separators=(",",":"),allow_nan=False)
    except (TypeError,ValueError) as exc: raise LineageError("manifest not canonicalizable") from exc
    actual=hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return {"valid":actual==supplied,"expected_sha256":supplied,"computed_sha256":actual}
