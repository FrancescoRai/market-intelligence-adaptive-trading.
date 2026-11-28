from __future__ import annotations

import json

import pytest

from market_intelligence.forecast_ledger import record_forecast
from market_intelligence.decision_memory import (
    DecisionMemoryConflict,
    DecisionMemoryError,
    load_decision,
    load_no_trade_session,
    list_decisions,
    list_no_trade_sessions,
    record_decision,
    record_decision_revision,
    list_decision_revisions,
    record_no_trade_session,
    search_decisions,
    search_no_trade_sessions,
)


def decision_record(**overrides):
    record = {
        "decision_id": "dec_nas100_20261124_1300",
        "instrument": "NAS100",
        "decision_at": "2026-11-24T13:00:00Z",
        "recorded_at": "2026-11-24T13:00:02Z",
        "information_cutoff": "2026-11-24T12:59:00Z",
        "actor": {"type": "HUMAN", "id": "operator"},
        "decision_type": "NO_TRADE",
        "rationale": "Conflicting evidence and incomplete confirmation.",
        "scenario_refs": [
            {"scenario_id": "amd_distribution", "status": "WAITING"}
        ],
        "forecast_refs": [],
        "analysis_refs": [
            {"ref_id": "analysis_001", "available_at": "2026-11-24T12:58:00Z"}
        ],
        "evidence_refs": [
            {"ref_id": "ev_structure_001", "available_at": "2026-11-24T12:58:30Z"}
        ],
        "disagreements": {
            "bullish": ["ev_structure_001"],
            "bearish": ["ev_liquidity_002"],
        },
        "risk_assessment": {
            "status": "BLOCKED",
            "reasons": ["No validated exposure snapshot"],
        },
        "authorization": {"status": "NOT_REQUESTED"},
        "context_refs": {"replay_id": "rp_example"},
    }
    record.update(overrides)
    return record


def no_trade_session(**overrides):
    record = {
        "session_id": "session_nas100_20261124",
        "instrument": "NAS100",
        "session_start_at": "2026-11-24T13:00:00Z",
        "session_end_at": "2026-11-24T16:00:00Z",
        "recorded_at": "2026-11-24T16:00:05Z",
        "session_result": "NO_TRADE_DECLARED",
        "closure_reason": "No setup satisfied all configured conditions.",
        "decision_ids": ["dec_nas100_20261124_1300"],
        "execution_verification": {
            "status": "NOT_VERIFIED",
            "evidence_refs": [],
        },
        "limitations": [
            "No broker reconciliation was performed.",
            "This record does not prove that no external execution occurred.",
        ],
    }
    record.update(overrides)
    return record


def test_decision_is_immutable_and_preserves_explicit_no_trade_rationale(tmp_path):
    first = record_decision(tmp_path, decision_record())
    second = record_decision(tmp_path, decision_record())
    assert first == second
    stored = load_decision(tmp_path, "dec_nas100_20261124_1300")
    assert stored["decision_type"] == "NO_TRADE"
    assert stored["risk_assessment"]["status"] == "BLOCKED"
    assert stored["authorization"]["status"] == "NOT_REQUESTED"
    assert stored["execution_status"] == "NOT_PERFORMED_BY_DECISION_MEMORY"
    assert "The payload SHA-256 detects mismatches but is not a digital signature." in stored["limitations"]
    assert len(list_decisions(tmp_path, instrument="nas100")) == 1


def test_decision_rejects_future_evidence_and_recorded_time_before_decision(tmp_path):
    future = decision_record(evidence_refs=[
        {"ref_id": "future", "available_at": "2026-11-24T13:00:01Z"}
    ])
    with pytest.raises(DecisionMemoryError, match="unavailable"):
        record_decision(tmp_path, future)

    early_record = decision_record(recorded_at="2026-11-24T12:59:59Z")
    with pytest.raises(DecisionMemoryError, match="cannot precede"):
        record_decision(tmp_path, early_record)


def test_decision_rejects_unscoped_external_approval_and_execution_claim(tmp_path):
    approval = decision_record(authorization={
        "status": "APPROVED_EXTERNALLY",
        "approval_reference": "approval-123",
    })
    with pytest.raises(DecisionMemoryError, match="authorization.scope"):
        record_decision(tmp_path, approval)

    execution = decision_record(execution={"order_id": "123"})
    with pytest.raises(DecisionMemoryError, match="cannot claim an execution"):
        record_decision(tmp_path, execution)

def test_external_approval_requires_cutoff_available_evidence_reference(tmp_path):
    approval = decision_record(
        decision_type="TRADE_CANDIDATE",
        authorization={
            "status": "APPROVED_EXTERNALLY",
            "approval_reference": "approval-123",
            "scope": "review-only",
            "approval_evidence_ref": "missing-approval-evidence",
        },
    )
    with pytest.raises(DecisionMemoryError, match="link to evidence"):
        record_decision(tmp_path, approval)



def test_conflicting_decision_id_is_rejected(tmp_path):
    record_decision(tmp_path, decision_record())
    changed = decision_record(rationale="Different rationale")
    with pytest.raises(DecisionMemoryConflict):
        record_decision(tmp_path, changed)


def test_no_trade_session_can_declare_unverified_execution_status(tmp_path):
    record_decision(tmp_path, decision_record())
    session = record_no_trade_session(tmp_path, no_trade_session())
    assert session.exists()
    stored = load_no_trade_session(tmp_path, "session_nas100_20261124")
    assert stored["session_result"] == "NO_TRADE_DECLARED"
    assert stored["execution_verification"]["status"] == "NOT_VERIFIED"
    assert "NO_TRADE_DECLARED does not prove absence of external execution." in stored["limitations"]
    assert len(list_no_trade_sessions(tmp_path, instrument="NAS100")) == 1


def test_reconciled_zero_requires_evidence_and_user_attestation_requires_identity(tmp_path):
    record_decision(tmp_path, decision_record())
    reconciled = no_trade_session(execution_verification={
        "status": "RECONCILED_ZERO",
        "evidence_refs": [],
    })
    with pytest.raises(DecisionMemoryError, match="requires reconciliation evidence"):
        record_no_trade_session(tmp_path, reconciled)

    attested = no_trade_session(execution_verification={
        "status": "USER_ATTESTED_ZERO",
        "evidence_refs": [],
    })
    with pytest.raises(DecisionMemoryError, match="attested_by"):
        record_no_trade_session(tmp_path, attested)

def test_decision_forecast_reference_uses_separate_forecast_ledger_root(tmp_path):
    forecast_root = tmp_path / "forecast_ledger"
    record_forecast(forecast_root, {
        "forecast_id": "fc_prior_scenario",
        "record_type": "FORECAST",
        "instrument": "NAS100",
        "timeframe": "M15",
        "issued_at": "2026-11-24T12:58:00Z",
        "information_cutoff": "2026-11-24T12:57:00Z",
        "horizon_start_at": "2026-11-24T12:58:00Z",
        "horizon_end_at": "2026-11-24T14:00:00Z",
        "model_version": "scenario-engine/0.2.0",
        "scenario": {
            "scenario_id": "amd_distribution",
            "hypothesis": "BEARISH",
            "statement": "Conditional downside scenario",
            "trigger": {"field": "close", "operator": "lt", "value": 21000},
            "invalidation": {"field": "close", "operator": "gt", "value": 21100},
        },
        "evaluation": {
            "schema_version": "forecast-evaluation/0.1.0",
            "metric": "closed_bar_threshold",
            "timeframe": "M15",
            "field": "close",
            "operator": "lt",
            "threshold": 21000,
        },
        "evidence_refs": [],
    })
    record = decision_record(forecast_refs=[{"forecast_id": "fc_prior_scenario"}])
    record_decision(tmp_path, record, forecast_root=forecast_root)
    stored = load_decision(
        tmp_path, record["decision_id"], forecast_root=forecast_root
    )
    assert stored["forecast_refs"][0]["forecast_id"] == "fc_prior_scenario"



def test_no_trade_session_must_reference_existing_decisions(tmp_path):
    with pytest.raises(DecisionMemoryError, match="unavailable"):
        record_no_trade_session(tmp_path, no_trade_session())

def test_no_trade_session_rejects_decisions_outside_session_or_other_instrument(tmp_path):
    record_decision(tmp_path, decision_record())
    outside = no_trade_session(session_start_at="2026-11-24T13:01:00Z")
    with pytest.raises(DecisionMemoryError, match="outside its interval"):
        record_no_trade_session(tmp_path, outside)

    record_decision(tmp_path, decision_record(
        decision_id="dec_other_instrument",
        instrument="XAUUSD",
    ))
    mismatch = no_trade_session(decision_ids=["dec_other_instrument"])
    with pytest.raises(DecisionMemoryError, match="instrument mismatch"):
        record_no_trade_session(tmp_path, mismatch)

def test_decision_search_uses_exact_instrument_type_scenario_and_time_filters(tmp_path):
    record_decision(tmp_path, decision_record())
    result = search_decisions(
        tmp_path,
        instrument="nas100",
        decision_type="NO_TRADE",
        scenario_id="amd_distribution",
        start_at="2026-11-24T12:59:00Z",
        end_at="2026-11-24T13:01:00Z",
    )
    assert result["result_count"] == 1
    assert result["decisions"][0]["decision_id"] == "dec_nas100_20261124_1300"
    assert result["query"]["match_mode"] == "EXACT_RELATIONAL_FILTERS_NO_SIMILARITY_RANKING"


def test_no_trade_session_search_preserves_unverified_status(tmp_path):
    record_decision(tmp_path, decision_record())
    record_no_trade_session(tmp_path, no_trade_session())
    result = search_no_trade_sessions(
        tmp_path,
        instrument="NAS100",
        execution_verification="NOT_VERIFIED",
        start_at="2026-11-24T15:00:00Z",
        end_at="2026-11-24T17:00:00Z",
    )
    assert result["result_count"] == 1
    assert result["sessions"][0]["session_id"] == "session_nas100_20261124"
    assert "not proof of zero external executions" in result["limitations"][0]



def test_documented_decision_memory_examples_satisfy_record_contracts(tmp_path):
    from pathlib import Path

    root = Path(__file__).parents[1] / "examples" / "decision_memory"
    decision = json.loads(
        (root / "no_trade_decision.example.json").read_text(encoding="utf-8")
    )
    session = json.loads(
        (root / "no_trade_session.example.json").read_text(encoding="utf-8")
    )
    record_decision(tmp_path, decision)
    record_no_trade_session(tmp_path, session)
    assert load_no_trade_session(tmp_path, session["session_id"])["execution_verification"]["status"] == "NOT_VERIFIED"



def test_memory_payload_tampering_is_detected(tmp_path):
    path = record_decision(tmp_path, decision_record())
    envelope = json.loads(path.read_text(encoding="utf-8"))
    envelope["payload"]["rationale"] = "tampered"
    path.write_text(json.dumps(envelope), encoding="utf-8")
    with pytest.raises(DecisionMemoryError, match="hash mismatch"):
        load_decision(tmp_path, "dec_nas100_20261124_1300")


def test_build_decision_from_risk_review_defers_blocked_review():
    from market_intelligence.decision_memory import build_decision_from_risk_review
    review={"classification":"BLOCKED","execution_authorized":False,"risk_review_summary":{"classification":"BLOCKED","component_statuses":{"sizing":"BLOCKED"},"blocked_components":["sizing"],"reason_codes":[]},"envelope_validation":{"status":"BLOCKED"}}
    record=build_decision_from_risk_review(decision_id="bridge_test_001",instrument="EURUSD",decision_at="2026-11-24T13:00:00Z",recorded_at="2026-11-24T13:00:02Z",information_cutoff="2026-11-24T12:59:00Z",actor={"type":"SYSTEM","id":"risk-bridge"},rationale="Risk review bridge test",risk_review=review)
    assert record["decision_type"]=="DEFER"
    assert record["risk_assessment"]["status"]=="BLOCKED"
    assert record["authorization"]["status"]=="NOT_REQUESTED"
    assert record["execution_status"]=="NOT_PERFORMED_BY_DECISION_MEMORY"

def test_build_decision_from_risk_review_never_marks_execution_authorized():
    from market_intelligence.decision_memory import build_decision_from_risk_review
    review={"classification":"PASS_FOR_RISK_REVIEW","execution_authorized":False,"risk_review_summary":{"classification":"PASS_FOR_RISK_REVIEW","component_statuses":{"sizing":"SIZED_CANDIDATE"},"blocked_components":[],"reason_codes":[],"execution_authorized":False},"envelope_validation":{"status":"VALID_REVIEW_ENVELOPE","execution_authorized":False}}
    record=build_decision_from_risk_review(decision_id="bridge_test_002",instrument="EURUSD",decision_at="2026-11-24T13:00:00Z",recorded_at="2026-11-24T13:00:02Z",information_cutoff="2026-11-24T12:59:00Z",actor={"type":"SYSTEM","id":"risk-bridge"},rationale="Risk review bridge test",risk_review=review)
    assert record["decision_type"]=="TRADE_CANDIDATE"
    assert record["risk_assessment"]["status"]=="ASSESSED"
    assert record["authorization"]["status"]=="NOT_REQUESTED"
    assert record["execution_status"]=="NOT_PERFORMED_BY_DECISION_MEMORY"


def test_record_risk_review_decision_persists_and_reads_back(tmp_path):
    from market_intelligence.decision_memory import record_risk_review_decision
    review={"classification":"BLOCKED","execution_authorized":False,"risk_review_summary":{"classification":"BLOCKED","component_statuses":{"sizing":"BLOCKED"},"blocked_components":["sizing"],"reason_codes":[]},"envelope_validation":{"status":"BLOCKED"}}
    result=record_risk_review_decision(tmp_path,decision_id="bridge_persist_001",instrument="EURUSD",decision_at="2026-11-24T13:00:00Z",recorded_at="2026-11-24T13:00:02Z",information_cutoff="2026-11-24T12:59:00Z",actor={"type":"SYSTEM","id":"risk-bridge"},rationale="Persist risk review bridge",risk_review=review)
    assert result["status"]=="RECORDED_AND_READ_BACK"
    assert result["decision_type"]=="DEFER"
    assert result["risk_status"]=="BLOCKED"
    assert result["authorization_status"]=="NOT_REQUESTED"
    assert result["execution_status"]=="NOT_PERFORMED_BY_DECISION_MEMORY"
    assert result["path"]
    stored = load_decision(tmp_path, "bridge_persist_001")
    assert stored["risk_assessment"]["source_risk_review_payload"] == review


def test_bridge_defers_pass_claim_without_valid_envelope_validation():
    from market_intelligence.decision_memory import build_decision_from_risk_review
    review={"classification":"PASS_FOR_RISK_REVIEW","execution_authorized":False,"risk_review_summary":{"classification":"PASS_FOR_RISK_REVIEW","component_statuses":{"sizing":"SIZED_CANDIDATE"},"blocked_components":[],"reason_codes":[],"execution_authorized":False},"envelope_validation":{"status":"BLOCKED","execution_authorized":False}}
    record=build_decision_from_risk_review(decision_id="bridge_test_003",instrument="EURUSD",decision_at="2026-11-24T13:00:00Z",recorded_at="2026-11-24T13:00:02Z",information_cutoff="2026-11-24T12:59:00Z",actor={"type":"SYSTEM","id":"risk-bridge"},rationale="Invalid envelope bridge test",risk_review=review)
    assert record["decision_type"] == "DEFER"
    assert record["risk_assessment"]["status"] == "BLOCKED"


def test_decision_requires_forecast_scenario_linked_in_scenario_refs(tmp_path):
    forecast_root = tmp_path / "forecast_ledger"
    record_forecast(forecast_root, {
        "forecast_id": "fc_scenario_link_test",
        "record_type": "FORECAST",
        "instrument": "NAS100",
        "timeframe": "M15",
        "issued_at": "2026-11-24T12:58:00Z",
        "information_cutoff": "2026-11-24T12:57:00Z",
        "horizon_start_at": "2026-11-24T12:58:00Z",
        "horizon_end_at": "2026-11-24T14:00:00Z",
        "model_version": "scenario-engine/0.2.0",
        "scenario": {
            "scenario_id": "forecast_scenario_not_linked",
            "hypothesis": "BEARISH",
            "statement": "Conditional scenario",
            "trigger": {"field": "close", "operator": "lt", "value": 21000},
            "invalidation": {"field": "close", "operator": "gt", "value": 21100},
        },
        "evaluation": {
            "schema_version": "forecast-evaluation/0.1.0",
            "metric": "closed_bar_threshold",
            "timeframe": "M15",
            "field": "close",
            "operator": "lt",
            "threshold": 21000,
        },
        "evidence_refs": [],
    })
    with pytest.raises(DecisionMemoryError, match="scenario is not linked"):
        record_decision(tmp_path, decision_record(
            forecast_refs=[{"forecast_id": "fc_scenario_link_test"}]
        ), forecast_root=forecast_root)


def test_decision_revision_is_append_only_and_bound_to_parent_hash(tmp_path):
    import hashlib
    from market_intelligence.decision_memory import _canonical
    record_decision(tmp_path,decision_record())
    parent=load_decision(tmp_path,"dec_nas100_20261124_1300")
    proposed=dict(parent);proposed["rationale"]="Reviewed replay revision"
    revision={
        "schema_version":"decision-revision/0.1.0",
        "revision_id":"REV-test-parent-1",
        "decision_id":parent["decision_id"],
        "instrument":parent["instrument"],
        "revision_at":"2026-11-24T13:05:00Z",
        "information_cutoff":"2026-11-24T13:04:00Z",
        "revision_reason":"REPLAY_CONFLICT",
        "previous_payload_sha256":hashlib.sha256(_canonical(parent)).hexdigest(),
        "proposed_payload_sha256":hashlib.sha256(_canonical(proposed)).hexdigest(),
        "changed_fields":["rationale"],"proposed_snapshot":proposed,
        "limitations":[],
    }
    record_decision_revision(tmp_path,revision)
    revisions=list_decision_revisions(tmp_path,decision_id=parent["decision_id"])
    assert len(revisions)==1
    assert revisions[0]["proposed_snapshot"]["rationale"]=="Reviewed replay revision"
    assert revisions[0]["previous_payload_sha256"]==revision["previous_payload_sha256"]
    assert load_decision(tmp_path,parent["decision_id"])["rationale"]==parent["rationale"]


def test_decision_revision_rejects_parent_or_proposed_payload_hash_mismatch(tmp_path):
    import hashlib
    from market_intelligence.decision_memory import _canonical
    record_decision(tmp_path,decision_record())
    parent=load_decision(tmp_path,"dec_nas100_20261124_1300")
    proposed=dict(parent);proposed["rationale"]="changed"
    valid={
        "schema_version":"decision-revision/0.1.0","revision_id":"REV-invalid-hash-1",
        "decision_id":parent["decision_id"],"instrument":parent["instrument"],
        "revision_at":"2026-11-24T13:05:00Z","information_cutoff":"2026-11-24T13:04:00Z",
        "revision_reason":"REPLAY_CONFLICT",
        "previous_payload_sha256":hashlib.sha256(_canonical(parent)).hexdigest(),
        "proposed_payload_sha256":hashlib.sha256(_canonical(proposed)).hexdigest(),
        "changed_fields":["rationale"],"proposed_snapshot":proposed,"limitations":[],
    }
    wrong_parent={**valid,"revision_id":"REV-invalid-parent-1","previous_payload_sha256":"0"*64}
    with pytest.raises(DecisionMemoryError,match="does not match immutable parent"):
        record_decision_revision(tmp_path,wrong_parent)
    wrong_snapshot={**valid,"revision_id":"REV-invalid-proposal-1","proposed_snapshot":{**proposed,"rationale":"different"}}
    with pytest.raises(DecisionMemoryError,match="does not match proposed_snapshot"):
        record_decision_revision(tmp_path,wrong_snapshot)


def test_decision_memory_rejects_duplicate_keys_and_nonstandard_json_constants(tmp_path):
    path=record_decision(tmp_path,decision_record())
    path.write_text('{"payload":{},"payload":{},"payload_sha256":"bad"}',encoding="utf-8")
    with pytest.raises(DecisionMemoryError,match="Duplicate JSON object key"):
        load_decision(tmp_path,"dec_nas100_20261124_1300")
    path.write_text('{"payload":{"value":NaN},"payload_sha256":"bad"}',encoding="utf-8")
    with pytest.raises(DecisionMemoryError,match="Non-standard JSON constant"):
        load_decision(tmp_path,"dec_nas100_20261124_1300")
