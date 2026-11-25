"""Cross-module integration checks for the dataset pipeline and replay gate."""
from market_intelligence.dataset_pipeline import build_dataset
from market_intelligence.session_gap_classifier import classify_gaps
from market_intelligence.provenance import build_lineage_manifest

def test_integrated_provenance_and_gap_evidence():
 import pandas as pd
 frame=pd.DataFrame({"time":pd.to_datetime(["2026-11-25T10:00:00Z"],utc=True),"open":[1.],"high":[2.],"low":[.5],"close":[1.5],"tick_volume":[2],"symbol":["XAUUSD"],"timeframe":["M15"],"source":["MT5"]})
 _,report=build_dataset([frame],symbol="XAUUSD",timeframe="M15",sources=[{"source_id":"MT5","content_sha256":"c"*64}],retrieved_at="2026-11-25T12:00:00Z",transformations=[{"name":"normalized"}])
 assert report["ready"] and report["lineage"]
 gap=[{"from":"2026-11-25T10:00:00Z","to":"2026-11-25T11:00:00Z"}]
 assert classify_gaps(gap)[0]["calendar_classification"]=="UNKNOWN"
