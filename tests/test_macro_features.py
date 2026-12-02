from datetime import datetime, timezone

import pytest

from market_intelligence.macro_features import build_treasury_curve_features
from market_intelligence.macro_data import stable_observation_id


CUTOFF = "2026-11-24T12:00:00+00:00"
AVAILABLE = "2026-11-24T10:00:00+00:00"


def record(series_id, value, *, available_at=AVAILABLE, observation_date="2026-11-23"):
    item = {
        "schema_version": "macro-observation/0.1.0",
        "source_id": "SRC-TREASURY-DAILY-RATES-XML-2026-A",
        "series_id": series_id,
        "observation_date": observation_date,
        "value": str(value),
        "unit": "PERCENT_PER_ANNUM",
        "source_record_id": f"{observation_date}:{series_id}",
        "retrieved_at": available_at,
        "available_at": available_at,
        "point_in_time_eligible": True,
        "temporal_integrity_status": "FIRST_SEEN_SNAPSHOT_ONLY",
        "epistemic_class": "OBSERVATION",
    }
    item["observation_id"] = stable_observation_id(item)
    return item


def test_treasury_curve_features_calculate_exact_date_spread_and_breakeven_proxy():
    records = [
        record("TREASURY_NOMINAL_2Y", "4.00"),
        record("TREASURY_NOMINAL_10Y", "4.50"),
        record("TREASURY_REAL_10Y", "2.00"),
    ]

    result = build_treasury_curve_features(records, as_of=CUTOFF)

    assert result["status"] == "AVAILABLE"
    assert result["feature_count"] == 2
    features = {item["feature_name"]: item for item in result["latest_features"]}
    assert features["US_TREASURY_2S10S_SLOPE_BP"]["value"] == "-50.00"
    assert features["US_TREASURY_10Y_BREAKEVEN_PROXY_BP"]["value"] == "250.00"
    assert features["US_TREASURY_10Y_BREAKEVEN_PROXY_BP"]["epistemic_class"] == "CALCULATION"
    assert any("not pure expected inflation" in item for item in features[
        "US_TREASURY_10Y_BREAKEVEN_PROXY_BP"
    ]["limitations"])


def test_treasury_curve_features_exclude_observations_not_yet_available():
    records = [
        record("TREASURY_NOMINAL_2Y", "4.00"),
        record("TREASURY_NOMINAL_10Y", "4.50", available_at="2026-11-24T12:01:00+00:00"),
        record("TREASURY_REAL_10Y", "2.00"),
    ]

    result = build_treasury_curve_features(records, as_of=CUTOFF)

    assert result["status"] == "INSUFFICIENT_DATA"
    assert result["feature_count"] == 0


def test_treasury_curve_features_do_not_interpolate_or_mix_observation_dates():
    records = [
        record("TREASURY_NOMINAL_2Y", "4.00", observation_date="2026-11-20"),
        record("TREASURY_NOMINAL_10Y", "4.50", observation_date="2026-11-23"),
        record("TREASURY_REAL_10Y", "2.00", observation_date="2026-11-23"),
    ]

    result = build_treasury_curve_features(records, as_of=CUTOFF)

    assert result["status"] == "AVAILABLE"
    assert result["feature_count"] == 1
    assert {item["feature_name"] for item in result["latest_features"]} == {
        "US_TREASURY_10Y_BREAKEVEN_PROXY_BP"
    }


def test_treasury_curve_features_fail_closed_on_same_time_conflicting_values():
    records = [
        record("TREASURY_NOMINAL_2Y", "4.00"),
        record("TREASURY_NOMINAL_2Y", "4.10"),
        record("TREASURY_NOMINAL_10Y", "4.50"),
    ]

    with pytest.raises(ValueError, match="Conflicting Treasury observations"):
        build_treasury_curve_features(records, as_of=CUTOFF)


def test_treasury_curve_features_report_missing_real_curve_without_blocking_slope():
    records = [
        record("TREASURY_NOMINAL_2Y", "4.00"),
        record("TREASURY_NOMINAL_10Y", "4.50"),
    ]

    result = build_treasury_curve_features(records, as_of=CUTOFF)

    assert result["status"] == "AVAILABLE"
    assert result["feature_count"] == 1
    assert result["latest_features"][0]["feature_name"] == "US_TREASURY_2S10S_SLOPE_BP"
    assert result["missing_inputs_by_date"]["2026-11-23"][
        "US_TREASURY_10Y_BREAKEVEN_PROXY_BP"
    ] == ["TREASURY_REAL_10Y"]


def test_treasury_curve_features_reject_naive_cutoff():
    with pytest.raises(ValueError, match="timezone-aware"):
        build_treasury_curve_features([], as_of=datetime(2026, 11, 24, 12))
