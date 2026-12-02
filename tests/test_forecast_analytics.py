from __future__ import annotations

from market_intelligence.forecast_analytics import build_forecast_quality_report
from market_intelligence.forecast_ledger import record_forecast, record_outcome


def evaluation():
    return {
        "schema_version": "forecast-evaluation/0.1.0",
        "metric": "closed_bar_threshold",
        "timeframe": "M15",
        "field": "close",
        "operator": "gt",
        "threshold": 21000,
    }


def record(record_type, forecast_id, status=None):
    common = {
        "forecast_id": forecast_id,
        "record_type": record_type,
        "instrument": "NAS100",
        "timeframe": "M15",
        "issued_at": "2026-11-24T13:00:00Z",
        "information_cutoff": "2026-11-24T12:59:00Z",
        "horizon_start_at": "2026-11-24T13:00:00Z",
        "horizon_end_at": "2026-11-24T14:00:00Z",
        "model_version": "scenario-engine/0.2.0",
        "evaluation": evaluation(),
        "evidence_refs": [],
    }
    if record_type == "FORECAST":
        common["scenario"] = {
            "scenario_id": "breakout",
            "hypothesis": "BULLISH",
            "statement": "Breakout",
            "trigger": {"conditions": []},
            "invalidation": {"conditions": []},
        }
    else:
        common["scenario"] = None
        common["no_trade_reason"] = "Scenario was WAITING"
        common["assumptions"] = {"scenario_id": "breakout"}
    return common


def outcome(forecast_id, status, outcome_id):
    return {
        "outcome_id": outcome_id,
        "forecast_id": forecast_id,
        "outcome_status": status,
        "observed_at": "2026-11-24T14:00:00Z",
        "evaluated_at": "2026-11-24T14:01:00Z",
        "result": {
            "evaluation": {
                **evaluation(),
                "observation_policy": "last_closed_bar_available_by_horizon_end",
            },
            "matched": status == "CONDITION_MET",
        },
        "evidence_refs": [],
    }


def test_report_keeps_forecast_and_no_trade_groups_separate(tmp_path):
    record_forecast(tmp_path, record("FORECAST", "forecast-1"))
    record_forecast(tmp_path, record("NO_TRADE", "no-trade-1"))
    record_outcome(tmp_path, outcome("forecast-1", "CONDITION_MET", "out-1"))
    record_outcome(tmp_path, outcome("no-trade-1", "CONDITION_NOT_MET", "out-2"))

    report = build_forecast_quality_report(tmp_path)
    assert report["forecast_record_count"] == 2
    assert report["records_with_outcome"] == 2
    assert len(report["groups"]) == 2
    assert {group["record_type"] for group in report["groups"]} == {"FORECAST", "NO_TRADE"}
    assert all(group["condition_sample_count"] == 1 for group in report["groups"])


def test_report_counts_indeterminate_and_pending_separately(tmp_path):
    record_forecast(tmp_path, record("FORECAST", "forecast-pending"))
    record_forecast(tmp_path, record("FORECAST", "forecast-indeterminate"))
    record_outcome(
        tmp_path, outcome("forecast-indeterminate", "INDETERMINATE", "out-indeterminate")
    )
    report = build_forecast_quality_report(tmp_path)
    assert report["pending_records"] == 1
    assert report["indeterminate_records"] == 1
    assert report["groups"][0]["observed_condition_match_fraction"] is None


def test_report_is_deterministic_for_unchanged_ledger(tmp_path):
    record_forecast(tmp_path, record("FORECAST", "forecast-1"))
    first = build_forecast_quality_report(tmp_path)
    second = build_forecast_quality_report(tmp_path)
    assert first == second


def test_report_does_not_mix_instruments_or_forecast_timeframes(tmp_path):
    base = record("FORECAST", "forecast-a")
    record_forecast(tmp_path, base)
    other_market = record("FORECAST", "forecast-b")
    other_market["instrument"] = "XAUUSD"
    record_forecast(tmp_path, other_market)
    other_tf = record("FORECAST", "forecast-c")
    other_tf["timeframe"] = "H1"
    other_tf["evaluation"]["timeframe"] = "H1"
    record_forecast(tmp_path, other_tf)
    report = build_forecast_quality_report(tmp_path)
    assert len(report["groups"]) == 3
    assert {(g["instrument"], g["timeframe"]) for g in report["groups"]} == {
        ("NAS100", "M15"), ("XAUUSD", "M15"), ("NAS100", "H1")
    }


def test_report_exposes_type_and_outcome_coverage_breakdown(tmp_path):
    record_forecast(tmp_path, record("FORECAST", "forecast-covered"))
    record_forecast(tmp_path, record("NO_TRADE", "no-trade-pending"))
    record_outcome(tmp_path, outcome("forecast-covered", "CONDITION_MET", "out-covered"))
    report = build_forecast_quality_report(tmp_path)
    assert report["record_type_counts"] == {"FORECAST": 1, "NO_TRADE": 1}
    assert report["record_type_latest_outcome_counts"] == {
        "FORECAST": {"CONDITION_MET": 1}, "NO_TRADE": {}
    }
    assert report["outcome_coverage_fraction"] == 0.5


def test_empty_ledger_has_null_coverage_fraction(tmp_path):
    report = build_forecast_quality_report(tmp_path)
    assert report["forecast_record_count"] == 0
    assert report["outcome_coverage_fraction"] is None


def test_rollups_aggregate_by_instrument_and_timeframe_without_pooling(tmp_path):
    base = record("FORECAST", "rollup-a")
    record_forecast(tmp_path, base)
    second = record("FORECAST", "rollup-b")
    second["instrument"] = "XAUUSD"
    record_forecast(tmp_path, second)
    third = record("FORECAST", "rollup-c")
    third["timeframe"] = "H1"
    third["evaluation"]["timeframe"] = "H1"
    record_forecast(tmp_path, third)
    record_outcome(tmp_path, outcome("rollup-a", "CONDITION_MET", "rollup-out-a"))
    h1_outcome = outcome("rollup-c", "INDETERMINATE", "rollup-out-c")
    h1_outcome["result"]["evaluation"]["timeframe"] = "H1"
    record_outcome(tmp_path, h1_outcome)

    report = build_forecast_quality_report(tmp_path)
    rollups = {(item["instrument"], item["timeframe"]): item
               for item in report["instrument_timeframe_rollups"]}
    assert len(rollups) == 3
    assert rollups[("NAS100", "M15")]["outcome_coverage_fraction"] == 1.0
    assert rollups[("NAS100", "M15")]["observed_condition_match_fraction"] == 1.0
    assert rollups[("XAUUSD", "M15")]["outcome_coverage_fraction"] == 0.0
    assert rollups[("NAS100", "H1")]["indeterminate_count"] == 1
    assert rollups[("NAS100", "H1")]["observed_condition_match_fraction"] is None


def test_global_status_counts_are_sorted_for_stable_report_output(tmp_path):
    record_forecast(tmp_path, record("FORECAST", "status-a"))
    record_forecast(tmp_path, record("FORECAST", "status-b"))
    record_outcome(tmp_path, outcome("status-a", "INDETERMINATE", "status-out-a"))
    record_outcome(tmp_path, outcome("status-b", "CONDITION_MET", "status-out-b"))
    report = build_forecast_quality_report(tmp_path)
    assert list(report["latest_outcome_status_counts"]) == sorted(
        report["latest_outcome_status_counts"]
    )


def test_quality_report_as_of_excludes_future_outcome(tmp_path):
 record_forecast(tmp_path,record("FORECAST","cutoff-forecast"))
 record_outcome(tmp_path,outcome("cutoff-forecast","CONDITION_MET","cutoff-outcome"))
 report=build_forecast_quality_report(tmp_path,as_of="2026-11-24T14:00:00Z")
 assert report["records_with_outcome"]==0
 assert report["pending_records"]==1
 assert report["outcome_history_record_count"]==0
 assert report["as_of"]=="2026-11-24T14:00:00Z"


def test_quality_report_as_of_excludes_forecasts_not_yet_issued(tmp_path):
    visible = record("FORECAST", "visible-at-cutoff")
    visible["issued_at"] = "2026-11-24T13:00:00Z"
    record_forecast(tmp_path, visible)
    future = record("NO_TRADE", "future-at-cutoff")
    future["issued_at"] = "2026-11-24T15:00:00Z"
    future["information_cutoff"] = "2026-11-24T14:59:00Z"
    future["horizon_start_at"] = future["issued_at"]
    future["horizon_end_at"] = "2026-11-24T16:00:00Z"
    record_forecast(tmp_path, future)
    report = build_forecast_quality_report(tmp_path, as_of="2026-11-24T14:00:00Z")
    assert report["forecast_record_count"] == 1
    assert report["record_type_counts"] == {"FORECAST": 1}
    assert report["pending_records"] == 1
