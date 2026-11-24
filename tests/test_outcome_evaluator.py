from __future__ import annotations

import pandas as pd
import pytest

from market_intelligence.outcome_evaluator import build_outcome_record


def forecast():
    return {
        "forecast_id": "fc_example",
        "record_type": "FORECAST",
        "instrument": "NAS100",
        "issued_at": "2026-11-24T13:00:00Z",
        "horizon_start_at": "2026-11-24T13:00:00Z",
        "horizon_end_at": "2026-11-24T14:00:00Z",
        "evaluation": {
            "schema_version": "forecast-evaluation/0.1.0",
            "metric": "closed_bar_threshold",
            "timeframe": "M15",
            "field": "close",
            "operator": "gt",
            "threshold": 21000,
            "observation_policy": "last_closed_bar_available_by_horizon_end",
        },
    }


def test_outcome_uses_last_bar_proven_closed_by_horizon_end():
    bars = pd.DataFrame({
        "time": pd.to_datetime([
            "2026-11-24T13:00:00Z",
            "2026-11-24T13:15:00Z",
            "2026-11-24T13:30:00Z",
            "2026-11-24T13:45:00Z",
            "2026-11-24T14:00:00Z",
        ]),
        "close": [20980, 21005, 21015, 20995, 21100],
    })
    outcome = build_outcome_record(
        forecast(), bars, evaluated_at="2026-11-24T14:01:00Z"
    )
    assert outcome["outcome_status"] == "CONDITION_NOT_MET"
    assert outcome["result"]["observed_value"] == 20995.0
    assert outcome["result"]["bar_available_at"] == "2026-11-24T14:00:00Z"
    assert outcome["result"]["profitability_assessment"] == "NOT_EVALUATED"


def test_future_bar_close_is_not_used_before_horizon_end():
    bars = pd.DataFrame({
        "time": pd.to_datetime([
            "2026-11-24T13:00:00Z",
            "2026-11-24T13:15:00Z",
            "2026-11-24T14:00:00Z",
            "2026-11-24T14:15:00Z",
        ]),
        "close": [20980, 21005, 21100, 21200],
    })
    outcome = build_outcome_record(
        forecast(), bars, evaluated_at="2026-11-24T14:05:00Z"
    )
    assert outcome["outcome_status"] == "CONDITION_MET"
    assert outcome["result"]["bar_available_at"] == "2026-11-24T14:00:00Z"
    assert outcome["result"]["observed_value"] == 21005.0


def test_missing_closed_bar_is_indeterminate_not_a_failed_condition():
    bars = pd.DataFrame({
        "time": pd.to_datetime(["2026-11-24T13:00:00Z"]),
        "close": [20980],
    })
    outcome = build_outcome_record(
        forecast(), bars, evaluated_at="2026-11-24T14:01:00Z"
    )
    assert outcome["outcome_status"] == "INDETERMINATE"
    assert outcome["result"]["matched"] is None
    assert outcome["evidence_refs"] == []


def test_evaluation_before_horizon_end_and_naive_bars_are_rejected():
    bars = pd.DataFrame({
        "time": pd.to_datetime(["2026-11-24T13:00:00Z", "2026-11-24T13:15:00Z"]),
        "close": [20980, 21005],
    })
    with pytest.raises(ValueError, match="before the forecast horizon"):
        build_outcome_record(forecast(), bars, evaluated_at="2026-11-24T13:59:59Z")
    naive = bars.copy()
    naive["time"] = pd.to_datetime(["2026-11-24 13:00:00", "2026-11-24 13:15:00"])
    with pytest.raises(ValueError, match="timezone-aware"):
        build_outcome_record(forecast(), naive, evaluated_at="2026-11-24T14:01:00Z")
