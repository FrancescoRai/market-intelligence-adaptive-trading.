from pathlib import Path
import json
import pytest
from market_intelligence.shadow_intelligence_review import persist_shadow_intelligence_review


def packet():
    import hashlib
    p = {
        "schema_version": "shadow-intelligence-review/0.1.0",
        "instrument": "EURUSD",
        "review_only": True,
        "paper_execution_enabled": False,
        "live_trading_enabled": False,
        "execution_authorized": False,
    }
    p["packet_hash"] = hashlib.sha256(json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return p


def test_immutable_persist_and_idempotency(tmp_path):
    p = packet()
    path = persist_shadow_intelligence_review(p, tmp_path)
    assert path.exists()
    assert persist_shadow_intelligence_review(p, tmp_path) == path
    assert json.loads(path.read_text())["execution_authorized"] is False


def test_hash_mismatch_rejected(tmp_path):
    p = packet()
    p["instrument"] = "GBPUSD"
    with pytest.raises(ValueError, match="hash verification"):
        persist_shadow_intelligence_review(p, tmp_path)


def test_invalid_packet_rejected(tmp_path):
    with pytest.raises(ValueError, match="invalid"):
        persist_shadow_intelligence_review({}, tmp_path)
