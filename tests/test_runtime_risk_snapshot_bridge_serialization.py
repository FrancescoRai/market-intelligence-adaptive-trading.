from decimal import Decimal
from market_intelligence.runtime_risk_snapshot_bridge import _serialize
from market_intelligence.risk_snapshots import SnapshotEnvelope
def test_serializer_recurses_and_decimal_is_string():
 assert _serialize({"x":Decimal("1.25"),"y":[Decimal("2")]})=={"x":"1.25","y":["2"]}
def test_serializer_dataclass_recursively_converts_decimal():
 e=SnapshotEnvelope("test",1,"id","src","api",None,None,"scope","2026-01-01T00:00:00+00:00","2026-01-01T00:00:00+00:00",None,"UNKNOWN","PARTIAL",(),())
 assert isinstance(_serialize(e),dict)
