import pytest
from market_intelligence.source_capability_registry import register_source,validate_registry
def test_registry_hash_and_duplicate():
 a=register_source(source_id="s",source_type="MT5",domains=["ohlc"])
 assert a["capability_hash"]
 assert validate_registry([a,a])["status"]=="INVALID"
def test_invalid_type():
 with pytest.raises(ValueError):register_source(source_id="x",source_type="unknown",domains=[])
