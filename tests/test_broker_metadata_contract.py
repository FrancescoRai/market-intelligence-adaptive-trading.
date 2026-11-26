from src.market_intelligence.broker_metadata_contract import validate_broker_metadata

def test_valid_metadata_contract():
 r=validate_broker_metadata(broker="B",server="S",symbol="EURUSD",tick_size="0.00001",contract_size="100000",volume_min="0.01",volume_max="100",volume_step="0.01",margin_model="broker",trading_mode="enabled",metadata_snapshot_id="id",observed_at="2026-11-26T10:00:00Z",decision_at="2026-11-26T10:01:00Z")
 assert r.status=="PASS_FOR_RISK_REVIEW"

def test_stale_metadata_blocks():
 r=validate_broker_metadata(broker="B",server="S",symbol="EURUSD",tick_size="0.00001",contract_size="100000",volume_min="0.01",volume_max="100",volume_step="0.01",margin_model="broker",trading_mode="enabled",metadata_snapshot_id="id",observed_at="2026-11-26T09:00:00Z",decision_at="2026-11-26T10:00:00Z",maximum_age_seconds=10)
 assert r.status=="BLOCKED"
