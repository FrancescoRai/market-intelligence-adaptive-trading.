import json
from pathlib import Path
from market_intelligence.pipeline_provenance import build_manifest

def test_manifest_hashes_inputs(tmp_path):
 config=tmp_path/"config.json"; config.write_text('{"a":1}',encoding="utf-8")
 data=tmp_path/"bars.csv"; data.write_text("time,close\n1,2\n",encoding="utf-8")
 m=build_manifest(run_id="r1",config_path=config,inputs=[{"role":"bars","path":str(data)}])
 assert m["inputs"][0]["sha256"]
 assert m["config"]["sha256"]
 assert m["manifest_sha256"]
