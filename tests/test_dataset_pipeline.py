import pandas as pd
import pytest
from market_intelligence.dataset_pipeline import build_dataset, DatasetPipelineError

def f():
 return pd.DataFrame({"time":pd.to_datetime(["2026-01-01T00:00:00Z"],utc=True),"open":[1.],"high":[2.],"low":[.5],"close":[1.5],"tick_volume":[2],"symbol":["XAUUSD"],"timeframe":["M15"],"source":["MT5"]})

def test_integrated_pipeline_ready():
 frame,meta=build_dataset([f()],symbol="XAUUSD",timeframe="M15")
 assert meta["ready"] and meta["integrity"]["accepted"]

def test_pipeline_with_lineage():
 _,meta=build_dataset([f()],symbol="XAUUSD",timeframe="M15",sources=[{"source_id":"feed","content_sha256":"a"*64}],retrieved_at="2026-11-25T12:00:00Z",transformations=[{"name":"assembly"}])
 assert meta["lineage"]["lineage_sha256"]

def test_stale_gate():
 with pytest.raises(DatasetPipelineError,match="stale"):
  build_dataset([f()],symbol="XAUUSD",timeframe="M15",now="2026-01-01T01:00:00Z",max_age_seconds=10)
