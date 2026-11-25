import json
from market_intelligence.manifest_export import export_dataset_manifest

def test_export_roundtrip(tmp_path):
 p=tmp_path/"nested"/"manifest.json"
 result=export_dataset_manifest({"schema":"x","value":1},p)
 assert result["bytes"]>0 and json.loads(p.read_text())["value"]==1
