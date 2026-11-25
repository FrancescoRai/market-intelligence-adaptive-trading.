"""Safe JSON sidecar export for dataset pipeline metadata."""
from __future__ import annotations
import json,os,tempfile
from pathlib import Path

class ManifestExportError(ValueError): pass

def export_dataset_manifest(manifest, destination):
    if not isinstance(manifest,dict): raise ManifestExportError("manifest must be object")
    try: payload=json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+"\n"
    except (TypeError,ValueError) as exc: raise ManifestExportError("manifest cannot be serialized") from exc
    target=Path(destination)
    target.parent.mkdir(parents=True,exist_ok=True)
    temp_path=None
    try:
        with tempfile.NamedTemporaryFile("w",encoding="utf-8",newline="\n",dir=str(target.parent),delete=False) as temp:
            temp.write(payload); temp.flush(); os.fsync(temp.fileno()); temp_path=temp.name
        os.replace(temp_path,target)
    except OSError as exc:
        if temp_path and os.path.exists(temp_path):
            try: os.unlink(temp_path)
            except OSError: pass
        raise ManifestExportError(f"atomic export failed: {exc}") from exc
    return {"path":str(target),"bytes":len(payload.encode("utf-8"))}
