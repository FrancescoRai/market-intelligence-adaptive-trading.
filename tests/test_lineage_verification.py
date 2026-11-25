from market_intelligence.provenance import build_lineage_manifest
from market_intelligence.lineage_verification import verify_lineage_manifest

def test_manifest_verifies():
 m=build_lineage_manifest(dataset_fingerprint="a"*64,sources=[{"source_id":"feed","content_sha256":"b"*64}],transformations=[],retrieved_at="2026-11-25T12:00:00Z")
 assert verify_lineage_manifest(m)["valid"]

def test_tampering_detected():
 m=build_lineage_manifest(dataset_fingerprint="a"*64,sources=[{"source_id":"feed","content_sha256":"b"*64}],transformations=[],retrieved_at="2026-11-25T12:00:00Z")
 m["sources"][0]["source_id"]="tampered"
 assert not verify_lineage_manifest(m)["valid"]
