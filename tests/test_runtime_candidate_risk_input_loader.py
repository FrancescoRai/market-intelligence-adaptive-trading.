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
        "broker":"demo-broker","server":"demo-server","account_scope":"demo","observed_at":"2026-12-01T09:59:30Z",
        "received_at":"2026-12-01T09:59:31Z","source_time":"2026-12-01T09:59:30Z","freshness_status":"FRESH",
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
    snapshot=_snapshot_package()
    for component in (snapshot["account"],snapshot["instruments"][0],snapshot["exposure"]):
        component["envelope"]["freshness_status"]=freshness
    body={key:value for key,value in snapshot.items() if key!="snapshot_hash"}
    canonical=json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    snapshot["snapshot_hash"]=hashlib.sha256(canonical.encode()).hexdigest()
    snapshot_path=tmp_path/"snapshot.json"
    snapshot_path.write_text(json.dumps(snapshot),encoding="utf-8")
    controls=_controls()
    if optional_controls is True:
        from market_intelligence.risk_snapshot_package_loader import load_verified_risk_snapshot
        from market_intelligence.risk_reference_store import RiskReferenceStore
        from market_intelligence.circuit_breaker_store import CircuitBreakerStore
        loaded=load_verified_risk_snapshot(snapshot_path,expected_account_scope="demo",expected_symbol="EURUSD")
        reference=tmp_path/"references.jsonl"
        references=RiskReferenceStore(reference)
        references.capture_daily_baseline(loaded["account"],recorded_at="2026-12-01T09:59:31Z")
        references.update_high_water(loaded["account"],recorded_at="2026-12-01T09:59:31Z")
        breaker=tmp_path/"breaker.jsonl"
        breaker_store=CircuitBreakerStore(breaker)
        breaker_store.append(state="OPEN",reason_codes=["OPERATOR_REVIEW"],recorded_at="2026-12-01T09:00:00Z")
        breaker_store.append(state="CLOSED",reason_codes=[],recorded_at="2026-12-01T09:05:00Z",operator_reference="APP-1")
        required_controls=["sizing","portfolio_exposure","account_state","daily_loss","drawdown",
            "transaction_cost","aggregate_stop_risk","projected_margin","circuit_breaker","risk_reference_store"]
        base={"schema_version":1,"snapshot_id":"quote-1","source":"MT5 read adapter","source_api":"symbol_info_tick",
            "broker":"demo-broker","server":"demo-server","account_scope":"demo","observed_at":"2026-12-01T09:59:30Z",
            "received_at":"2026-12-01T09:59:31Z","source_time":"2026-12-01T09:59:30Z","freshness_status":"FRESH",
            "quality_status":"VALID","missing_fields":[],"warnings":[],"normalizer_version":"1"}
        controls["optional_controls"]={
            "risk_profile":{"profile_id":"profile-1","version":"1","required_controls":required_controls,
                "optional_controls":[],"maximum_missing_controls":0,"approval_reference":"APP-1","account_scope":"demo"},
            "account_state_policy":{"max_margin_used_fraction_of_equity":"0.9","min_free_margin":"100"},
            "daily_loss_policy":{"max_loss_fraction":"0.1"},
            "drawdown_policy":{"max_drawdown_fraction":"0.2"},
            "transaction_cost_policy":{"max_spread_price":"0.001","max_slippage_price":"0.0001","require_fresh_quote":True},
            "quote_snapshot":{"envelope":{"schema_name":"QuoteSnapshot",**base},"spread_price":"0.0001"},
            "pending_order_snapshot":{"status":"VALID","complete":True,"quality_status":"VALID","freshness_status":"FRESH",
                "snapshot_id":"pending-1","source":"MT5 read adapter","broker":"demo-broker","server":"demo-server",
                "account_scope":"demo","observed_at":"2026-12-01T09:59:30Z","received_at":"2026-12-01T09:59:31Z",
                "orders_count":0,"orders":[]},
            "pending_order_max_age_seconds":120,
            "risk_snapshot_max_age_seconds":120,"risk_snapshot_max_skew_seconds":60,
            "aggregate_risk_limit":"1000",
            "projected_margin_policy":{"minimum_free_margin_after":"1000","minimum_margin_level_percent_after":"100"},
            "candidate_margin_requirement":{"schema_version":"broker-margin-estimate/0.1.0","amount":"100","currency":"USD",
                "instrument":"EURUSD","side":"BUY","quantity":"0.09","account_scope":"demo","broker":"demo-broker",
                "server":"demo-server","observed_at":"2026-12-01T09:59:30Z","received_at":"2026-12-01T09:59:31Z",
                "source":"reviewed MT5 margin estimate","snapshot_id":"margin-1",
                "calculation_basis":"explicit reviewed broker estimate","quality_status":"VALID","freshness_status":"FRESH"},
            "margin_calculation_basis":"explicit reviewed broker estimate",
            "quote_max_age_seconds":3600,
            "risk_reference_store_path":"references.jsonl","circuit_breaker_store_path":"breaker.jsonl",
            "capture_daily_baseline_if_missing":False}
    elif optional_controls is not None:
        controls["optional_controls"]=optional_controls
    controls_path=tmp_path/"controls.json"
    controls_path.write_text(json.dumps(controls),encoding="utf-8")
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


def test_runtime_bundle_rejects_incomplete_optional_controls(tmp_path):
    wrapper=_write_bundle(tmp_path,optional_controls={"aggregate_risk_limit":"100"})
    with pytest.raises(ValueError,match="complete typed control set"):
        load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")


def test_candidate_risk_review_passes_only_with_complete_typed_controls(tmp_path):
    wrapper=_write_bundle(tmp_path,optional_controls=True)
    inputs=load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")
    from market_intelligence.runtime_candidate_risk_review import run_candidate_risk_review
    result=run_candidate_risk_review(decision={"classification":"TRADE_CANDIDATE","decision_id":"d1",
        "instrument":"EURUSD","as_of":"2026-12-01T10:00:00Z"},inputs=inputs)
    assert result["status"] == "PASS_FOR_SHADOW_REVIEW", result
    assert result["execution_authorized"] is False
    margin=result["risk_review"]["projected_margin_review"]
    assert margin["evidence_snapshot_id"] == "margin-1"
    assert margin["evidence_source"] == "reviewed MT5 margin estimate"


def test_runtime_candidate_risk_failure_is_a_gate_block_not_a_crashed_cycle():
    from market_intelligence.runtime_candidate_risk_review import run_candidate_risk_review
    result=run_candidate_risk_review(decision={"classification":"TRADE_CANDIDATE","decision_id":"d1"},
        inputs={"_loader_error":"invalid snapshot package"})
    assert result["status"] == "BLOCKED"
    assert result["reason_codes"] == ["RISK_INPUT_PACKAGE_LOAD_FAILED"]
    assert result["execution_authorized"] is False

@pytest.mark.parametrize("observed,received",[("2026-12-01T10:01:00Z","2026-12-01T10:01:01Z"),("2026-12-01T08:00:00Z","2026-12-01T08:00:01Z")])
def test_optional_controls_reject_future_or_stale_quote(tmp_path, observed, received):
    wrapper=_write_bundle(tmp_path,optional_controls=True)
    controls_path=tmp_path/"controls.json"
    controls=json.loads(controls_path.read_text())
    envelope=controls["optional_controls"]["quote_snapshot"]["envelope"]
    envelope["observed_at"]=observed; envelope["received_at"]=received
    controls_path.write_text(json.dumps(controls))
    with pytest.raises(ValueError,match="quote snapshot"):
        load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")

def test_nonempty_limit_pending_snapshot_is_added_to_aggregate_risk(tmp_path):
    wrapper=_write_bundle(tmp_path,optional_controls=True)
    controls_path=tmp_path/"controls.json"
    controls=json.loads(controls_path.read_text())
    snapshot=controls["optional_controls"]["pending_order_snapshot"]
    snapshot["orders"]=[{"order_id":"pending-1","instrument":"EURUSD","side":"BUY","order_type":"LIMIT",
        "limit_price":"1.1","stop_loss":"1.09","remaining_quantity":"0.1","observed_at":"2026-12-01T09:59:30Z",
        "source":"MT5 read adapter","snapshot_id":"pending-1"}]; snapshot["orders_count"]=1
    controls_path.write_text(json.dumps(controls))
    inputs=load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")
    from market_intelligence.runtime_candidate_risk_review import run_candidate_risk_review
    result=run_candidate_risk_review(decision={"classification":"TRADE_CANDIDATE","decision_id":"d1",
        "instrument":"EURUSD","as_of":"2026-12-01T10:00:00Z"},inputs=inputs)
    assert result["status"] == "PASS_FOR_SHADOW_REVIEW", result
    aggregate=result["risk_review"]["aggregate_stop_risk_review"]
    assert aggregate["status"] == "PASS_FOR_RISK_REVIEW"
    assert aggregate["pending_order_stop_risk"] == 100


def test_nonempty_unsupported_pending_order_type_fails_closed(tmp_path):
    wrapper=_write_bundle(tmp_path,optional_controls=True)
    controls_path=tmp_path/"controls.json"
    controls=json.loads(controls_path.read_text())
    snapshot=controls["optional_controls"]["pending_order_snapshot"]
    snapshot["orders"]=[{"order_id":"pending-1","instrument":"EURUSD","side":"BUY","order_type":"STOP",
        "limit_price":"1.1","stop_loss":"1.09","remaining_quantity":"0.1","observed_at":"2026-12-01T09:59:30Z",
        "source":"MT5 read adapter","snapshot_id":"pending-1"}]
    snapshot["orders_count"]=1
    controls_path.write_text(json.dumps(controls))
    with pytest.raises(ValueError,match="only explicit BUY/SELL LIMIT"):
        load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")


def test_optional_controls_reject_risk_snapshots_outside_configured_skew(tmp_path):
    wrapper=_write_bundle(tmp_path,optional_controls=True)
    snapshot_path=tmp_path/"snapshot.json"
    snapshot=json.loads(snapshot_path.read_text())
    snapshot["instruments"][0]["envelope"]["observed_at"]="2026-12-01T09:58:00Z"
    snapshot["instruments"][0]["envelope"]["source_time"]="2026-12-01T09:58:00Z"
    body={key:value for key,value in snapshot.items() if key!="snapshot_hash"}
    canonical=json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    snapshot["snapshot_hash"]=hashlib.sha256(canonical.encode()).hexdigest()
    snapshot_path.write_text(json.dumps(snapshot),encoding="utf-8")
    with pytest.raises(ValueError,match="point-in-time skew"):
        load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")


def test_optional_controls_reject_stale_broker_margin_estimate(tmp_path):
    wrapper=_write_bundle(tmp_path,optional_controls=True)
    controls_path=tmp_path/"controls.json"
    controls=json.loads(controls_path.read_text())
    margin=controls["optional_controls"]["candidate_margin_requirement"]
    margin["observed_at"]="2026-12-01T09:00:00Z"
    margin["received_at"]="2026-12-01T09:00:01Z"
    controls_path.write_text(json.dumps(controls))
    with pytest.raises(ValueError,match="broker margin estimate is stale"):
        load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")


def test_candidate_risk_blocks_margin_estimate_for_different_sized_quantity(tmp_path):
    wrapper=_write_bundle(tmp_path,optional_controls=True)
    controls_path=tmp_path/"controls.json"
    controls=json.loads(controls_path.read_text())
    controls["optional_controls"]["candidate_margin_requirement"]["quantity"]="0.08"
    controls_path.write_text(json.dumps(controls))
    inputs=load_runtime_candidate_risk_inputs(wrapper,as_of="2026-12-01T10:00:00Z",instrument="EURUSD")
    from market_intelligence.runtime_candidate_risk_review import run_candidate_risk_review
    result=run_candidate_risk_review(decision={"classification":"TRADE_CANDIDATE","decision_id":"d1",
        "instrument":"EURUSD","as_of":"2026-12-01T10:00:00Z"},inputs=inputs)
    assert result["status"] == "BLOCKED"
    reasons=result["risk_review"]["projected_margin_review"]["reason_codes"]
    assert "MARGIN_ESTIMATE_QUANTITY_MISMATCH" in reasons
