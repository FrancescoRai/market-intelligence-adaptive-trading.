import hashlib
import json

import pytest

from market_intelligence.explicit_risk_controls_loader import SCHEMA as CONTROL_SCHEMA
from market_intelligence.runtime_candidate_risk_input_loader import SCHEMA, load_runtime_candidate_risk_inputs


def _controls():
    return {"schema":CONTROL_SCHEMA,
        "risk_policy":{"policy_id":"p1","version":"1","risk_fraction":"0.01","account_scope":"demo",
            "valid_from":"2026-01-01T00:00:00Z","valid_until":"2027-01-01T00:00:00Z","approval_reference":"APP-1"},
        "proposal":{"proposal_id":"x1","symbol":"EURUSD","side":"LONG","entry_price":"1.1","stop_price":"1.09",
            "round_turn_cost_buffer_account_currency_per_lot":"2","cost_buffer_basis":"operator estimate","proposed_at":"2026-12-01T09:00:00Z"},
        "portfolio_exposure_policy":{"max_open_positions":3,"max_same_symbol_positions":1,"max_same_symbol_volume":"0.2",
            "require_stop_for_existing_positions":True},
        "approval_metadata":{"operator":"operator","approval_reference":"APP-1","approved_at":"2026-12-01T08:00:00Z","change_reason":"explicit review"},
        "optional_controls":{}}


def _snapshot_package():
    base={"schema_version":1,"snapshot_id":"snap-1","source":"MT5 read adapter","source_api":"account_info",
        "broker":"demo-broker","server":"demo-server","account_scope":"demo","observed_at":"2026-12-01T09:30:00Z",
        "received_at":"2026-12-01T09:30:01Z","source_time":"2026-12-01T09:30:00Z","freshness_status":"FRESH",
        "quality_status":"VALID","missing_fields":[],"warnings":[],"normalizer_version":"1"}
    account={"envelope":{"schema_name":"AccountSnapshot",**base},"account_currency":"USD","balance":"10000","equity":"10000",
        "margin_used":"0","margin_free":"10000","margin_level_percent":None,"leverage":100}
    instrument={"envelope":{"schema_name":"InstrumentRiskSnapshot",**base},"symbol":"EURUSD","currency_base":"EUR",
        "currency_profit":"USD","currency_margin":"USD","point":"0.00001","digits":5,"trade_tick_size":"0.00001",
        "trade_tick_value_raw":"1","trade_tick_value_profit":"1","trade_tick_value_loss":"1","tick_value_currency":"USD",
        "tick_value_unit":"USD_PER_TICK_PER_LOT","contract_size":"100000","volume_min":"0.01","volume_max":"100",
        "volume_step":"0.01","trade_mode":0,"trade_calc_mode":0}
    exposure={"envelope":{"schema_name":"OpenPositionExposureSnapshot",**base},"query_status":"SUCCESS","coverage":"COMPLETE",
        "positions_count":0,"positions":[]}
    body={"account":account,"instruments":[instrument],"exposure":exposure}
    canonical=json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    return {"snapshot_hash":hashlib.sha256(canonical.encode()).hexdigest(),**body}


def _write_bundle(tmp_path, *, freshness="FRESH", optional_controls=None):
    controls=_controls()
    if optional_controls is not None:
        controls["optional_controls"]=optional_controls
    controls_path=tmp_path/"controls.json"
    controls_path.write_text(json.dumps(controls),encoding="utf-8")
    snapshot=_snapshot_package()
    for component in (snapshot["account"],snapshot["instruments"][0],snapshot["exposure"]):
        component["envelope"]["freshness_status"]=freshness
    body={key:value for key,value in snapshot.items() if key!="snapshot_hash"}
    canonical=json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    snapshot["snapshot_hash"]=hashlib.sha256(canonical.encode()).hexdigest()
    snapshot_path=tmp_path/"snapshot.json"
    snapshot_path.write_text(json.dumps(snapshot),encoding="utf-8")
    wrapper=tmp_path/"runtime-risk.json"
    wrapper.write_text(json.dumps({"schema":SCHEMA,"snapshot_package_path":"snapshot.json",
        "risk_controls_path":"controls.json","expected_account_scope":"demo"}),encoding="utf-8")
    return wrapper


def test_runtime_bundle_reconstructs_typed_point_in_time_snapshots(tmp_path):
    wrapper=_write_bundle(tmp_path)
    inputs=load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")
    assert inputs["account"].equity == 10000
    assert inputs["instrument"].symbol == "EURUSD"
    assert inputs["proposal"].symbol == "EURUSD"
    assert inputs["exposure_snapshot"].coverage == "COMPLETE"


def test_runtime_bundle_blocks_unvalidated_snapshots(tmp_path):
    wrapper=_write_bundle(tmp_path,freshness="UNKNOWN")
    with pytest.raises(ValueError,match="failed PIT validation"):
        load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")


def test_runtime_bundle_rejects_unreconstructed_optional_controls(tmp_path):
    wrapper=_write_bundle(tmp_path,optional_controls={"aggregate_risk_limit":"100"})
    with pytest.raises(ValueError,match="does not yet reconstruct optional controls"):
        load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")


def test_runtime_candidate_risk_failure_is_a_gate_block_not_a_crashed_cycle():
    from market_intelligence.runtime_candidate_risk_review import run_candidate_risk_review
    result=run_candidate_risk_review(decision={"classification":"TRADE_CANDIDATE","decision_id":"d1"},
        inputs={"_loader_error":"invalid snapshot package"})
    assert result["status"] == "BLOCKED"
    assert result["reason_codes"] == ["RISK_INPUT_PACKAGE_LOAD_FAILED"]
    assert result["execution_authorized"] is False
