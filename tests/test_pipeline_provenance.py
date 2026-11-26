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


def test_verify_manifest_detects_mutated_input(tmp_path):
 from market_intelligence.pipeline_provenance import verify_manifest
 config=tmp_path/"config.json"; config.write_text('{"a":1}',encoding="utf-8")
 data=tmp_path/"bars.csv"; data.write_text("time,close\\n1,2\\n",encoding="utf-8")
 m=build_manifest(run_id="r2",config_path=config,inputs=[{"role":"bars","path":str(data)}])
 assert verify_manifest(m)["files_valid"] is True
 data.write_text("time,close\\n1,3\\n",encoding="utf-8")
 result=verify_manifest(m)
 assert result["manifest_hash_valid"] is True
 assert result["files_valid"] is False

def test_cli_verification_returns_nonzero_on_mutation(tmp_path, capsys):
 from argparse import Namespace
 from market_intelligence.cli import cmd_verify_pipeline_provenance
 config=tmp_path/"config.json"; config.write_text('{"a":1}',encoding="utf-8")
 data=tmp_path/"bars.csv"; data.write_text("time,close\\n1,2\\n",encoding="utf-8")
 m=build_manifest(run_id="r3",config_path=config,inputs=[{"role":"bars","path":str(data)}])
 manifest=tmp_path/"manifest.json"; manifest.write_text(json.dumps(m),encoding="utf-8")
 assert cmd_verify_pipeline_provenance(Namespace(manifest=str(manifest),skip_files=False))==0
 data.write_text("changed",encoding="utf-8")
 assert cmd_verify_pipeline_provenance(Namespace(manifest=str(manifest),skip_files=False))==2
