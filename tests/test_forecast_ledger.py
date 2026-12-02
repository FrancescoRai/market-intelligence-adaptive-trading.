from __future__ import annotations

import json

import pytest

from market_intelligence.forecast_ledger import (
    ForecastLedgerError,
    LedgerConflictError,
    list_forecasts,
    load_forecast,
    load_outcomes,
    record_forecast,
    record_outcome,
)


def forecast_record(**overrides):
    record = {
        "forecast_id": "nq-2026-11-24-open",
        "record_type": "FORECAST",
        "instrument": "NQ",
        "timeframe": "M15",
        "issued_at": "2026-11-24T13:00:00Z",
        "information_cutoff": "2026-11-24T12:59:00Z",
        "horizon_start_at": "2026-11-24T13:00:00Z",
        "horizon_end_at": "2026-11-24T16:00:00Z",
        "model_version": "scenario-engine/0.2.0",
        "scenario": {
            "scenario_id": "opening-drive",
            "hypothesis": "BULLISH",
            "statement": "Conditional upside continuation after acceptance",
            "trigger": {"field": "close", "operator": "gt", "value": 21000},
            "invalidation": {"field": "close", "operator": "lt", "value": 20900},
        },
        "evaluation": {"schema_version": "forecast-evaluation/0.1.0", "metric": "closed_bar_threshold", "timeframe": "M15", "field": "close", "operator": "gt", "threshold": 21000, "observation_policy": "last_closed_bar_available_by_horizon_end"},
        "evidence_refs": [
            {"evidence_id": "market-state-001", "available_at": "2026-11-24T12:58:00Z"}
        ],
        "methodology_versions": {"market_structure": "0.1"},
        "assumptions": [],
        "limitations": ["No calibrated probability is asserted."],
    }
    record.update(overrides)
    return record


def outcome_record(**overrides):
    record = {
        "outcome_id": "horizon-close",
        "forecast_id": "nq-2026-11-24-open",
        "outcome_status": "CONFIRMED",
        "observed_at": "2026-11-24T16:00:00Z",
        "evaluated_at": "2026-11-24T16:01:00Z",
        "result": {
            "definition": "Close above the predeclared scenario threshold",
            "observed_value": 21045.0,
            "threshold": 21000.0,
            "evaluation": {"schema_version": "forecast-evaluation/0.1.0", "metric": "closed_bar_threshold", "timeframe": "M15", "field": "close", "operator": "gt", "threshold": 21000, "observation_policy": "last_closed_bar_available_by_horizon_end"},
        },
        "evidence_refs": [
            {"evidence_id": "closed-bar-001", "available_at": "2026-11-24T16:00:00Z"}
        ],
    }
    record.update(overrides)
    return record


def test_forecast_is_immutable_and_identical_retry_is_idempotent(tmp_path):
    first = record_forecast(tmp_path, forecast_record())
    second = record_forecast(tmp_path, forecast_record())
    assert first == second
    assert load_forecast(tmp_path, "nq-2026-11-24-open")["record_type"] == "FORECAST"
    assert len(list_forecasts(tmp_path)) == 1


def test_no_trade_decision_is_a_first_class_ledger_record(tmp_path):
    record = forecast_record(
        forecast_id="nq-no-trade-2026-11-24",
        record_type="NO_TRADE",
        scenario=None,
        no_trade_reason="Conflicting higher- and lower-timeframe evidence",
    )
    record_forecast(tmp_path, record)
    stored = load_forecast(tmp_path, "nq-no-trade-2026-11-24")
    assert stored["record_type"] == "NO_TRADE"
    assert stored["no_trade_reason"].startswith("Conflicting")


def test_rejects_evidence_not_available_at_cutoff(tmp_path):
    record = forecast_record(evidence_refs=[
        {"evidence_id": "future-news", "available_at": "2026-11-24T13:01:00Z"}
    ])
    with pytest.raises(ForecastLedgerError, match="declared cutoff"):
        record_forecast(tmp_path, record)


def test_rejects_timezone_naive_timestamps(tmp_path):
    record = forecast_record(issued_at="2026-11-24T13:00:00")
    with pytest.raises(ForecastLedgerError, match="timezone"):
        record_forecast(tmp_path, record)


def test_conflicting_duplicate_id_is_rejected(tmp_path):
    record_forecast(tmp_path, forecast_record())
    changed = forecast_record()
    changed["scenario"] = dict(changed["scenario"], statement="Changed after issuance")
    with pytest.raises(LedgerConflictError):
        record_forecast(tmp_path, changed)


def test_outcome_is_separate_and_only_recorded_after_horizon(tmp_path):
    record_forecast(tmp_path, forecast_record())
    early = outcome_record(observed_at="2026-11-24T15:59:59Z", evaluated_at="2026-11-24T15:59:59Z")
    with pytest.raises(ForecastLedgerError, match="horizon ends"):
        record_outcome(tmp_path, early)

    record_outcome(tmp_path, outcome_record())
    original = load_forecast(tmp_path, "nq-2026-11-24-open")
    outcomes = load_outcomes(tmp_path, "nq-2026-11-24-open")
    assert "outcome" not in original
    assert len(outcomes) == 1
    assert outcomes[0]["outcome_status"] == "CONFIRMED"


def test_outcome_evidence_cannot_be_from_after_evaluation_cutoff(tmp_path):
    record_forecast(tmp_path, forecast_record())
    outcome = outcome_record(evidence_refs=[
        {"evidence_id": "future-observation", "available_at": "2026-11-24T16:02:00Z"}
    ])
    with pytest.raises(ForecastLedgerError, match="declared cutoff"):
        record_outcome(tmp_path, outcome)


def test_payload_tampering_is_detected(tmp_path):
    path = record_forecast(tmp_path, forecast_record())
    envelope = json.loads(path.read_text(encoding="utf-8"))
    envelope["payload"]["scenario"]["statement"] = "tampered"
    path.write_text(json.dumps(envelope), encoding="utf-8")
    with pytest.raises(ForecastLedgerError, match="hash mismatch"):
        load_forecast(tmp_path, "nq-2026-11-24-open")


def test_outcome_cannot_change_predeclared_evaluation_rule(tmp_path):
    record_forecast(tmp_path, forecast_record())
    outcome = outcome_record()
    outcome["result"]["evaluation"] = {
        "metric": "different_metric",
        "success_condition": "close < 20000",
    }
    with pytest.raises(ForecastLedgerError, match="frozen in the forecast"):
        record_outcome(tmp_path, outcome)


def test_rejects_unsupported_schema_version(tmp_path):
    record = forecast_record(schema_version="forecast-record/9.9.9")
    with pytest.raises(ForecastLedgerError, match="Unsupported forecast schema_version"):
        record_forecast(tmp_path, record)



def test_forecast_evaluation_policy_is_normalized_and_frozen(tmp_path):
    record_forecast(tmp_path, forecast_record())
    stored = load_forecast(tmp_path, "nq-2026-11-24-open")
    assert stored["evaluation"]["observation_policy"] == "last_closed_bar_available_by_horizon_end"


def test_evaluation_timeframe_must_match_forecast_timeframe(tmp_path):
    record=forecast_record(evaluation={"schema_version":"forecast-evaluation/0.1.0","metric":"closed_bar_threshold","timeframe":"H1","field":"close","operator":"gt","threshold":21000,"observation_policy":"last_closed_bar_available_by_horizon_end"})
    with pytest.raises(ForecastLedgerError,match="timeframe must match"):
        record_forecast(tmp_path,record)


def test_ledger_rejects_duplicate_json_keys_and_nonstandard_numbers(tmp_path):
    path=record_forecast(tmp_path,forecast_record())
    path.write_text('{"payload":{},"payload":{},"payload_sha256":"x"}',encoding="utf-8")
    with pytest.raises(ForecastLedgerError,match="Duplicate JSON object key"):
        load_forecast(tmp_path,"nq-2026-11-24-open")


def test_ledger_rejects_nan_in_immutable_envelope(tmp_path):
    path=record_forecast(tmp_path,forecast_record())
    path.write_text('{"payload":{"value":NaN},"payload_sha256":"x"}',encoding="utf-8")
    with pytest.raises(ForecastLedgerError,match="Non-standard JSON constant"):
        load_forecast(tmp_path,"nq-2026-11-24-open")
