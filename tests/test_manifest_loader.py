import json
import pytest
from market_intelligence.manifest_loader import load_checked_manifest, ManifestLoadError
from market_intelligence.provenance import build_lineage_manifest

def manifest():
 return {"schema":"dataset-pipeline/0.1","lineage":build_lineage_manifest(dataset_fingerprint="a"*64,sources=[{"source_id":"feed","content_sha256":"b"*64}],transformations=[],retrieved_at="2026-11-25T12:00:00Z")}

def test_load_verified_manifest(tmp_path):
 p=tmp_path/"m.json"; p.write_text(json.dumps(manifest()))
 assert load_checked_manifest(p)["schema"]=="dataset-pipeline/0.1"

def test_tampered_manifest_rejected(tmp_path):
 m=manifest(); m["lineage"]["sources"][0]["source_id"]="altered"
 p=tmp_path/"m.json"; p.write_text(json.dumps(m))
 with pytest.raises(ManifestLoadError,match="integrity"): load_checked_manifest(p)

def test_missing_lineage_rejected(tmp_path):
 p=tmp_path/"m.json"; p.write_text(json.dumps({"schema":"x"}))
 with pytest.raises(ManifestLoadError,match="lineage missing"): load_checked_manifest(p)
