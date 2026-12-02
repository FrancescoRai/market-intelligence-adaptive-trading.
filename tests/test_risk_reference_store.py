from decimal import Decimal
from types import SimpleNamespace
import pytest

from market_intelligence.risk_snapshots import build_account_snapshot
from market_intelligence.risk_reference_store import RiskReferenceStore, RiskReferenceStoreError

COMMON={"source":"test","broker":"b","server":"s","account_scope":"acct","received_at":"2026-11-26T12:00:01Z","freshness_status":"FRESH"}
def snap(equity, stamp):
    return build_account_snapshot(SimpleNamespace(currency="USD",balance=equity,equity=equity,margin=0,margin_free=equity,margin_level=None,leverage=100),**COMMON,observed_at=stamp)

def test_daily_baseline_roundtrip_and_duplicate_refusal(tmp_path):
    store=RiskReferenceStore(tmp_path/"risk.jsonl")
    base=snap(Decimal("1000"),"2026-11-26T00:00:00Z")
    store.capture_daily_baseline(base)
    assert store.get_daily_baseline(snap(Decimal("950"),"2026-11-26T12:00:00Z")).equity==Decimal("1000")
    with pytest.raises(RiskReferenceStoreError):
        store.capture_daily_baseline(snap(Decimal("999"),"2026-11-26T01:00:00Z"))

def test_hwm_only_moves_up_and_roundtrips(tmp_path):
    store=RiskReferenceStore(tmp_path/"risk.jsonl")
    first=snap(Decimal("1000"),"2026-11-26T00:00:00Z")
    store.update_high_water(first)
    returned=store.update_high_water(snap(Decimal("950"),"2026-11-26T01:00:00Z"))
    assert returned.equity==Decimal("1000")
    new= snap(Decimal("1100"),"2026-11-26T02:00:00Z")
    assert store.update_high_water(new).equity==Decimal("1100")
    assert store.get_high_water(first).equity==Decimal("1100")

def test_hwm_rejects_chronologically_older_snapshot(tmp_path):
    store=RiskReferenceStore(tmp_path/"risk.jsonl")
    store.update_high_water(snap(Decimal("1000"),"2026-11-26T02:00:00Z"))
    with pytest.raises(RiskReferenceStoreError):
        store.update_high_water(snap(Decimal("1050"),"2026-11-26T01:00:00Z"))

def test_tampering_is_detected(tmp_path):
    path=tmp_path/"risk.jsonl"; store=RiskReferenceStore(path)
    store.capture_daily_baseline(snap(Decimal("1000"),"2026-11-26T00:00:00Z"))
    raw=path.read_text().replace('"equity":"1000"', '"equity":"900"',1)
    path.write_text(raw)
    with pytest.raises(RiskReferenceStoreError):
        store.get_daily_baseline(snap(Decimal("950"),"2026-11-26T12:00:00Z"))

def test_reference_reads_are_cutoff_bound(tmp_path):
    store=RiskReferenceStore(tmp_path/"risk.jsonl")
    later=snap(Decimal("1200"),"2026-11-26T12:00:00Z")
    store.capture_daily_baseline(later,recorded_at="2026-11-26T12:00:01Z")
    store.update_high_water(later,recorded_at="2026-11-26T12:00:01Z")
    current=snap(Decimal("1000"),"2026-11-26T13:00:00Z")
    assert store.get_daily_baseline(current,as_of="2026-11-26T11:00:00Z") is None
    assert store.get_high_water(current,as_of="2026-11-26T11:00:00Z") is None

def test_reference_ledger_rejects_out_of_order_append(tmp_path):
    store=RiskReferenceStore(tmp_path/"risk.jsonl")
    store.update_high_water(snap(Decimal("1000"),"2026-11-26T12:00:00Z"),recorded_at="2026-11-26T12:00:01Z")
    with pytest.raises(RiskReferenceStoreError,match="older than the latest"):
        store.capture_daily_baseline(snap(Decimal("1000"),"2026-11-26T10:00:00Z"),recorded_at="2026-11-26T10:00:01Z")
