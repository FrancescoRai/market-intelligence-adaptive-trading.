import pytest
from market_intelligence.integrated_shadow_cycle import run_cycle,persist_cycle
def test_cycle_hash_persistence(tmp_path):
 p=run_cycle({"as_of":"t","review":{"review_id":"r"},"risk_observation":{},"closed_observations":[]});assert p["bridge"]["status"]=="BLOCKED" and not p["live_trading_enabled"];q=persist_cycle(p,tmp_path);assert persist_cycle(p,tmp_path)==q;p["packet_hash"]="bad"
 with pytest.raises(ValueError):persist_cycle(p,tmp_path)
