from src.market_intelligence.broker_metadata_contract import validate_broker_metadata

def _base(**kw):
 d=dict(broker="B",server="S",symbol="X",tick_size="0.01",contract_size="100",volume_min="0.1",volume_max="10",volume_step="0.1",margin_model="M",trading_mode="enabled",metadata_snapshot_id="meta",observed_at="2026-11-26T10:00:00Z",decision_at="2026-11-26T10:01:00Z")
 d.update(kw);return validate_broker_metadata(**d)

def test_invalid_volume_grid_blocked():
 r=_base(volume_max="10.05")
 assert r.status=="BLOCKED"

def test_missing_identity_blocked():
 r=_base(server="")
 assert r.status=="BLOCKED"
