import json
import pytest
from market_intelligence.risk_review_audit import append_risk_review, read_risk_review_ledger


def envelope(review_id="r-1", classification="BLOCKED"):
    return {"schema_version":"candidate-risk-review/0.1.0","review_id":review_id,
            "classification":classification,"execution_authorized":False,
            "sizing":{"status":"BLOCKED"},"portfolio_exposure":{"status":"BLOCKED"}}


def test_append_and_verify_hash_chain(tmp_path):
    path=tmp_path/"ledger.json"
    first=append_risk_review(path,envelope(),recorded_at="2026-11-26T12:00:00Z")
    second=append_risk_review(path,envelope("r-2"),recorded_at="2026-11-26T12:01:00Z")
    records=read_risk_review_ledger(path)
    assert first["status"]=="RECORDED"
    assert second["sequence"]==1
    assert len(records)==2
    assert records[1]["previous_hash"]==records[0]["record_hash"]


def test_append_is_idempotent_for_same_review(tmp_path):
    path=tmp_path/"ledger.json"
    a=append_risk_review(path,envelope(),recorded_at="2026-11-26T12:00:00Z")
    b=append_risk_review(path,envelope(),recorded_at="2026-11-26T12:05:00Z")
    assert a["record_hash"]==b["record_hash"]
    assert b["status"]=="ALREADY_RECORDED"
    assert len(read_risk_review_ledger(path))==1


def test_rejects_execution_authorized_envelope(tmp_path):
    payload=envelope(); payload["execution_authorized"]=True
    with pytest.raises(ValueError):
        append_risk_review(tmp_path/"ledger.json",payload)


def test_tampering_is_detected(tmp_path):
    path=tmp_path/"ledger.json"
    append_risk_review(path,envelope())
    records=json.loads(path.read_text())
    records[0]["envelope"]["classification"]="PASS_FOR_RISK_REVIEW"
    path.write_text(json.dumps(records))
    with pytest.raises(ValueError):
        read_risk_review_ledger(path)


def test_timezone_naive_recording_time_rejected(tmp_path):
    with pytest.raises(ValueError):
        append_risk_review(tmp_path/"ledger.json",envelope(),recorded_at="2026-11-26T12:00:00")

def test_ledger_rejects_boolean_sequence_even_if_zero(tmp_path):
    path=tmp_path/"ledger.json"
    append_risk_review(path,envelope())
    records=json.loads(path.read_text())
    records[0]["sequence"]=True
    payload={k:v for k,v in records[0].items() if k!="record_hash"}
    import hashlib
    canonical=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    records[0]["record_hash"]=hashlib.sha256(canonical.encode()).hexdigest()
    path.write_text(json.dumps(records))
    with pytest.raises(ValueError):
        read_risk_review_ledger(path)

def test_ledger_rejects_malformed_timestamp_even_if_rehashed(tmp_path):
    path=tmp_path/"ledger.json"
    append_risk_review(path,envelope())
    records=json.loads(path.read_text())
    records[0]["recorded_at"]="not-a-date"
    payload={k:v for k,v in records[0].items() if k!="record_hash"}
    import hashlib
    canonical=json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    records[0]["record_hash"]=hashlib.sha256(canonical.encode()).hexdigest()
    path.write_text(json.dumps(records))
    with pytest.raises(ValueError):
        read_risk_review_ledger(path)
