import json
from pathlib import Path
import pytest
from market_intelligence.pipeline_provenance import build_manifest, verify_manifest

def test_manifest_detects_input_change(tmp_path):
 config=tmp_path/"config.json"; config.write_text("{}")
 data=tmp_path/"data.csv"; data.write_text("a,b\n1,2\n")
 m=build_manifest(run_id="r",config_path=config,inputs=[{"role":"bars","path":str(data)}])
 assert verify_manifest(m)["files_valid"]
 data.write_text("a,b\n1,3\n")
 assert not verify_manifest(m)["files_valid"]

def test_manifest_detects_manifest_mutation(tmp_path):
 config=tmp_path/"config.json"; config.write_text("{}")
 m=build_manifest(run_id="r",config_path=config,inputs=[])
 m["run_id"]="changed"
 with pytest.raises(ValueError): verify_manifest(m)
