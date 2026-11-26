from pathlib import Path
import json
import pytest

from market_intelligence.artifact_lineage import build_lineage_manifest, verify_lineage_manifest


def test_lineage_manifest_hash_and_file_verification(tmp_path):
    parent = tmp_path / "context.json"
    child = tmp_path / "scenario.json"
    parent.write_text('{"context":1}', encoding="utf-8")
    child.write_text('{"scenario":1}', encoding="utf-8")
    manifest = build_lineage_manifest(instrument="XAUUSD", as_of="2026-11-26T12:00:00Z", artifacts=[
        {"artifact_id":"context", "role":"context", "path":str(parent)},
        {"artifact_id":"scenario", "role":"scenario", "path":str(child), "parent_artifact_ids":["context"]},
    ])
    assert verify_lineage_manifest(manifest)["files_valid"] is True
    child.write_text('{"scenario":2}', encoding="utf-8")
    assert verify_lineage_manifest(manifest)["files_valid"] is False


def test_lineage_rejects_unknown_parent(tmp_path):
    file = tmp_path / "a.json"
    file.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError):
        build_lineage_manifest(instrument="XAUUSD", as_of="2026-11-26T12:00:00Z", artifacts=[
            {"artifact_id":"a", "role":"context", "path":str(file), "parent_artifact_ids":["missing"]},
        ])
