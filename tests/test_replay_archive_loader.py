import json
import pandas as pd
import pytest
from market_intelligence.dataset_assembly import assemble_ohlc_chunks
from market_intelligence.provenance import build_lineage_manifest
from market_intelligence.manifest_export import export_dataset_manifest
from market_intelligence.replay_archive_loader import load_verified_replay_dataset, ReplayArchiveError

def sample():
 return pd.DataFrame({"time":pd.to_datetime(["2026-11-24T10:00:00Z","2026-11-24T10:01:00Z"]), "open":[1.,1.1],"high":[1.2,1.3],"low":[.9,1.],"close":[1.1,1.2],"tick_volume":[10,11],"symbol":["EURUSD"]*2,"timeframe":["M1"]*2,"source":["test"]*2})

def write_archive(tmp_path,frame):
 p=tmp_path/"bars.parquet"; frame.to_parquet(p)
 assembled,am=assemble_ohlc_chunks([frame],symbol="EURUSD",timeframe="M1")
 lineage=build_lineage_manifest(dataset_fingerprint=am["fingerprint_sha256"],sources=[{"source_id":"test","content_sha256":"a"*64}],transformations=[],retrieved_at="2026-11-24T10:02:00Z")
 from market_intelligence.dataset_integrity import inspect_dataset
 integ=inspect_dataset(assembled,"M1").to_dict()
 manifest={"schema":"dataset-pipeline/0.1","assembly":am,"integrity":integ,"lineage":lineage,"ready":True}
 export_dataset_manifest(manifest,p.with_suffix(".manifest.json")); return p

def test_load_verified_archive(tmp_path):
 p=write_archive(tmp_path,sample()); r=load_verified_replay_dataset(p,require_lineage=True)
 assert r["replay_authorized"] is False and r["preflight"]["ready"]

def test_tampered_data_rejected(tmp_path):
 p=write_archive(tmp_path,sample()); f=pd.read_parquet(p); f.loc[0,"close"]=1.15; f.to_parquet(p)
 with pytest.raises(ReplayArchiveError,match="fingerprint"): load_verified_replay_dataset(p)

def test_missing_sidecar_rejected(tmp_path):
 p=tmp_path/"bars.parquet"; sample().to_parquet(p)
 with pytest.raises(ReplayArchiveError,match="sidecar"): load_verified_replay_dataset(p)
