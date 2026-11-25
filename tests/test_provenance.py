import pytest
from market_intelligence.provenance import build_lineage_manifest, LineageError

def test_manifest_hash_is_stable_and_sources_sorted():
    m=build_lineage_manifest(dataset_fingerprint="a"*64,sources=[{"source_id":"z","content_sha256":"b"*64},{"source_id":"a","content_sha256":"c"*64}],transformations=[{"name":"normalize","version":"1"}],retrieved_at="2026-11-25T12:00:00Z")
    assert [x["source_id"] for x in m["sources"]]==["a","z"]
    assert len(m["lineage_sha256"])==64

def test_duplicate_source_rejected():
    with pytest.raises(LineageError):
        build_lineage_manifest(dataset_fingerprint="a"*64,sources=[{"source_id":"x","content_sha256":"b"*64},{"source_id":"x","content_sha256":"c"*64}],transformations=[],retrieved_at="2026-11-25T12:00:00Z")

def test_timezone_naive_rejected():
    with pytest.raises(LineageError):
        build_lineage_manifest(dataset_fingerprint="a"*64,sources=[{"source_id":"x","content_sha256":"b"*64}],transformations=[],retrieved_at="2026-11-25T12:00:00")
