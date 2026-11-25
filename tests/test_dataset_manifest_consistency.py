import pytest
from market_intelligence.dataset_manifest_consistency import validate_dataset_manifest_consistency, DatasetManifestConsistencyError

def base():
 return {"assembly":{"fingerprint_sha256":"a"*64,"rows":2},"integrity":{"accepted":True,"rows":2},"lineage":{"dataset_fingerprint":"a"*64}}

def test_manifest_consistent(): assert validate_dataset_manifest_consistency(base())["consistent"]

def test_mismatch_blocked():
 m=base(); m["lineage"]["dataset_fingerprint"]="b"*64
 with pytest.raises(DatasetManifestConsistencyError,match="fingerprint mismatch"): validate_dataset_manifest_consistency(m)

def test_row_mismatch_blocked():
 m=base(); m["integrity"]["rows"]=3
 with pytest.raises(DatasetManifestConsistencyError,match="row count mismatch"): validate_dataset_manifest_consistency(m)
