from market_intelligence.runtime_risk_snapshot_bridge import acquire_risk_snapshots

def test_fail_closed_when_mt5_unavailable():
 r=acquire_risk_snapshots(symbol="EURUSD",account_scope="test",terminal_path="missing-terminal")
 assert r["status"]=="BLOCKED" and r["execution_authorized"] is False
