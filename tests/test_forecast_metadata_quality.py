from market_intelligence.forecast_metadata_quality import audit_forecast_metadata
from market_intelligence.forecast_ledger import record_forecast


def _record(fid, *, methods=None, labels=None):
    r={"forecast_id":fid,"record_type":"FORECAST","instrument":"EURUSD","timeframe":"M15",
       "issued_at":"2026-11-26T10:00:00Z","information_cutoff":"2026-11-26T09:59:00Z",
       "horizon_start_at":"2026-11-26T10:00:00Z","horizon_end_at":"2026-11-26T11:00:00Z",
       "model_version":"m1","evidence_refs":[],"scenario":{"scenario_id":fid,"hypothesis":"BULLISH",
       "statement":"s","trigger":"x","invalidation":"y"},
       "evaluation":{"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold",
       "timeframe":"M15","field":"close","operator":"gt","threshold":1}}
    if methods is not None:r["methodology_versions"]=methods
    if labels is not None:r["context_labels"]=labels
    return r


def test_metadata_coverage_and_inventory(tmp_path):
    record_forecast(tmp_path,_record("a",methods={"wyckoff":"v1"},labels={"regime":"trend","session":"london"}))
    record_forecast(tmp_path,_record("b"))
    result=audit_forecast_metadata(tmp_path)
    assert result["forecast_count"]==2
    assert result["coverage"]["methodology_metadata"]==0.5
    assert result["coverage"]["context_labels"]==0.5
    assert result["methodology_inventory"]=={"wyckoff":1}
    assert result["context_label_key_inventory"]=={"regime":1,"session":1}
    assert result["status"]=="ISSUES_FOUND"


def test_empty_metadata_audit_null_coverage(tmp_path):
    result=audit_forecast_metadata(tmp_path)
    assert result["coverage"]["context_labels"] is None
    assert result["status"]=="CLEAN"
