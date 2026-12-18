import json
import pytest
from market_intelligence.options_chain_snapshot import (
    OptionsSnapshotError, load_options_evidence, persist_options_snapshot,
    validate_options_snapshot,
)

def payload():
    return {"schema_version":"options-chain-input/0.1.0","provider_id":"provider-x","source_url":"https://data.example/options",
        "instrument":"NAS100","underlying_symbol":"NDX","venue":"OPRA","product_type":"INDEX_OPTIONS",
        "currency":"USD","multiplier":"100","settlement":"PM_CASH","as_of":"2026-12-03T15:00:00Z",
        "contracts":[{"contract_id":"c1","expiry":"2026-12-04","option_type":"CALL","strike":25000,"open_interest":1000,"volume":50,"quote_as_of":"2026-12-03T14:59:00Z","gamma":0.002}],"greek_model":"provider-greeks-v1"}

def test_snapshot_preserves_expiry_oi_and_never_infers_dealer_gamma(tmp_path):
    value=payload();value["contracts"].append({"contract_id":"p1","expiry":"2026-12-04","option_type":"PUT","strike":24500,"open_interest":800,"volume":20,"quote_as_of":"2026-12-03T14:59:00Z","gamma":0.003})
    snapshot=validate_options_snapshot(value,received_at="2026-12-03T15:01:00Z")
    assert snapshot["positioning_level"]=="P1_GREEKS_MODEL_DECLARED"
    assert snapshot["open_interest_by_expiry"][0]["CALL"]==1000
    assert snapshot["open_interest_by_expiry"][0]["PUT"]==800
    assert snapshot["dealer_side"]=="UNKNOWN" and snapshot["gex_status"]=="NOT_COMPUTED"
    path=persist_options_snapshot(snapshot,tmp_path)
    visible=load_options_evidence(tmp_path,instrument="NAS100",as_of="2026-12-03T15:02:00Z")
    future=load_options_evidence(tmp_path,instrument="NAS100",as_of="2026-12-03T15:00:30Z")
    assert path.exists() and visible["snapshot_count"]==1 and future["excluded_future"]==1

def test_oi_only_is_p0_and_future_quotes_or_unknown_greeks_are_rejected():
    value=payload();value["contracts"][0].pop("gamma");value.pop("greek_model")
    assert validate_options_snapshot(value)["positioning_level"]=="P0_OPEN_INTEREST_ONLY"
    value=payload();value["contracts"][0]["quote_as_of"]="2026-12-03T15:01:00Z"
    with pytest.raises(OptionsSnapshotError,match="after snapshot"):
        validate_options_snapshot(value)
    value=payload();value.pop("greek_model")
    with pytest.raises(OptionsSnapshotError,match="greek_model"):
        validate_options_snapshot(value)
    value=payload();value["as_of"]="2026-12-03T15:02:00Z"
    with pytest.raises(OptionsSnapshotError,match="after received_at"):
        validate_options_snapshot(value,received_at="2026-12-03T15:01:00Z")

def test_options_loader_rejects_future_market_time_with_backdated_receipt(tmp_path):
    snapshot=validate_options_snapshot(payload(),received_at="2026-12-03T15:01:00Z")
    snapshot["as_of"]="2026-12-03T15:03:00Z"
    body={key:value for key,value in snapshot.items() if key!="snapshot_hash"}
    import hashlib
    digest=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),
        ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    snapshot["snapshot_hash"]=digest
    directory=tmp_path/"NAS100";directory.mkdir()
    (directory/(digest+".json")).write_text(json.dumps(snapshot))
    result=load_options_evidence(tmp_path,instrument="NAS100",as_of="2026-12-03T15:02:00Z")
    assert result["snapshot_count"]==0
    assert result["issues"]==[{"file":digest+".json","reason":"OptionsSnapshotError"}]

def test_options_snapshot_rejects_bad_identity_and_inconsistent_quotes(tmp_path):
    value=payload();value["contracts"].append(dict(value["contracts"][0]))
    with pytest.raises(OptionsSnapshotError,match="duplicated"):
        validate_options_snapshot(value)
    value=payload();value["contracts"][0].update(bid=3,ask=2)
    with pytest.raises(OptionsSnapshotError,match="ask"):
        validate_options_snapshot(value)
    valid=validate_options_snapshot(payload())
    valid["open_interest_by_expiry"][0]["CALL"]=0
    with pytest.raises(OptionsSnapshotError,match="hash mismatch"):
        persist_options_snapshot(valid,tmp_path)

def test_options_import_cli_is_registered(tmp_path):
    from market_intelligence.cli import build_parser
    path=tmp_path/"chain.json";path.write_text(json.dumps(payload()))
    args=build_parser().parse_args(["options-snapshot-import","--input-json",str(path),"--output-dir",str(tmp_path)])
    assert args.func.__name__=="cmd_options_snapshot_import"
