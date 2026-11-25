"""Load and integrity-check exported JSON dataset manifests."""
from __future__ import annotations
import json
from pathlib import Path
from .lineage_verification import verify_lineage_manifest

class ManifestLoadError(ValueError): pass

def load_checked_manifest(path, *, require_lineage=True):
    target=Path(path)
    if not target.is_file(): raise ManifestLoadError("manifest file not found")
    try: payload=json.loads(target.read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc: raise ManifestLoadError("manifest unreadable or malformed JSON") from exc
    if not isinstance(payload,dict): raise ManifestLoadError("manifest root must be object")
    lineage=payload.get("lineage")
    if require_lineage:
        if not isinstance(lineage,dict): raise ManifestLoadError("lineage missing")
        result=verify_lineage_manifest(lineage)
        if not result["valid"]: raise ManifestLoadError("lineage integrity verification failed")
    return payload
