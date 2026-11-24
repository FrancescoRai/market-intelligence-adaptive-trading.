from copy import deepcopy
from decimal import Decimal

import pytest

from market_intelligence.bls_data import SOURCE_ID, observation_version_id
from market_intelligence.bls_features import build_bls_macro_features
from market_intelligence.macro_data import stable_observation_id
from market_intelligence.macro_evidence_graph import build_macro_evidence_graph


CUTOFF = "2026-11-24T12:00:00+00:00"


def record(series, observation_date, value, available_at="2026-11-24T10:00:00+00:00"):
    raw_series_id = series.removeprefix("BLS_")
    item = {
        "schema_version": "macro-observation/0.1.0",
        "source_id": SOURCE_ID,
        "source_name": "U.S. Bureau of Labor Statistics — Public Data API v1",
        "source_url": "https://api.bls.gov/publicAPI/v1/timeseries/data/",
        "series_id": series,
        "series_label": (
            "CPI-U, U.S. city average, all items, seasonally adjusted"
            if series == "BLS_CUSR0000SA0"
            else "All employees, total nonfarm, seasonally adjusted"
        ),
        "observation_date": observation_date,
        "value": str(value),
        "unit": "INDEX_1982_84_100" if series == "BLS_CUSR0000SA0" else "THOUSANDS_OF_JOBS",
        "frequency": "MONTHLY",
        "geography": "US",
        "retrieved_at": available_at,
        "available_at": available_at,
        "published_at": None,
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
        "temporal_integrity_status": "FIRST_SEEN_SNAPSHOT_ONLY",
        "point_in_time_eligible": True,
        "epistemic_class": "OBSERVATION",
        "raw_value": str(value),
        "source_record_id": f"{raw_series_id}:{observation_date[:4]}:M{observation_date[5:7]}",
        "notes": ["first-seen BLS observation"],
    }
    item["observation_id"] = stable_observation_id(item)
    item["observation_version_id"] = observation_version_id(item)
    return item


def test_bls_features_calculate_cpi_mom_and_total_nonfarm_level_change():
    records = [
        record("BLS_CUSR0000SA0", "2026-01-01", "300.0"),
        record("BLS_CUSR0000SA0", "2026-02-01", "303.0", "2026-11-24T11:00:00+00:00"),
        record("BLS_CES0000000001", "2026-01-01", "150000.0"),
        record("BLS_CES0000000001", "2026-02-01", "150100.0", "2026-11-24T11:00:00+00:00"),
    ]

    result = build_bls_macro_features(records, as_of=CUTOFF)

    features = {item["feature_name"]: item for item in result["features"]}
    assert result["feature_count"] == 2
    assert Decimal(features["US_BLS_CPI_U_ALL_ITEMS_SA_MOM_PERCENT"]["value"]) == Decimal("1.00")
    assert Decimal(features[
        "US_BLS_TOTAL_NONFARM_EMPLOYMENT_LEVEL_CHANGE_SA_THOUSANDS"
    ]["value"]) == Decimal("100.0")
    assert all(item["epistemic_class"] == "CALCULATION" for item in result["features"])
    assert all(item["available_at"] == "2026-11-24T11:00:00+00:00" for item in result["features"])


def test_bls_features_calculate_cpi_yoy_from_exact_12_month_dependency():
    records = [
        record("BLS_CUSR0000SA0", "2025-01-01", "290.0"),
        record("BLS_CUSR0000SA0", "2026-01-01", "300.0", "2026-11-24T11:00:00+00:00"),
    ]

    result = build_bls_macro_features(records, as_of=CUTOFF)

    assert result["feature_count"] == 1
    feature = result["features"][0]
    assert feature["feature_name"] == "US_BLS_CPI_U_ALL_ITEMS_SA_YOY_PERCENT"
    assert Decimal(feature["value"]).quantize(Decimal("0.0001")) == Decimal("3.4483")
    assert feature["derived_from_observation_ids"] == sorted(
        item["observation_version_id"] for item in records
    )


def test_bls_features_exclude_observations_not_available_by_cutoff():
    records = [
        record("BLS_CUSR0000SA0", "2026-01-01", "300.0"),
        record("BLS_CUSR0000SA0", "2026-02-01", "303.0", "2026-11-24T12:01:00+00:00"),
    ]

    result = build_bls_macro_features(records, as_of=CUTOFF)

    assert result["feature_count"] == 0


def test_bls_features_do_not_interpolate_missing_months():
    records = [
        record("BLS_CUSR0000SA0", "2026-01-01", "300.0"),
        record("BLS_CUSR0000SA0", "2026-03-01", "304.0"),
    ]

    result = build_bls_macro_features(records, as_of=CUTOFF)

    assert result["feature_count"] == 0
    assert result["missing_inputs_by_date"]["2026-03-01"][
        "US_BLS_CPI_U_ALL_ITEMS_SA_MOM_PERCENT"
    ] == ["BLS_CUSR0000SA0@2026-02-01"]


def test_bls_features_select_revisions_as_known_at_each_cutoff():
    records = [
        record("BLS_CUSR0000SA0", "2026-01-01", "300.0", "2026-11-24T10:00:00+00:00"),
        record("BLS_CUSR0000SA0", "2026-01-01", "299.0", "2026-11-24T11:30:00+00:00"),
        record("BLS_CUSR0000SA0", "2026-02-01", "303.0", "2026-11-24T11:00:00+00:00"),
    ]

    before_revision = build_bls_macro_features(
        records, as_of="2026-11-24T11:15:00+00:00"
    )
    after_revision = build_bls_macro_features(records, as_of=CUTOFF)

    assert Decimal(before_revision["features"][0]["value"]) == Decimal("1.00")
    assert Decimal(after_revision["features"][0]["value"]).quantize(
        Decimal("0.0001")
    ) == Decimal("1.3378")
    assert before_revision["features"][0]["feature_id"] != after_revision["features"][0]["feature_id"]


def test_bls_features_reject_conflicting_values_with_same_availability_time():
    records = [
        record("BLS_CUSR0000SA0", "2026-01-01", "300.0"),
        record("BLS_CUSR0000SA0", "2026-01-01", "301.0"),
        record("BLS_CUSR0000SA0", "2026-02-01", "303.0"),
    ]

    with pytest.raises(ValueError, match="Conflicting BLS observations"):
        build_bls_macro_features(records, as_of=CUTOFF)


def test_bls_features_integrate_into_macro_evidence_graph_with_explicit_edges():
    records = [
        record("BLS_CUSR0000SA0", "2026-01-01", "300.0"),
        record("BLS_CUSR0000SA0", "2026-02-01", "303.0"),
        record("BLS_CES0000000001", "2026-01-01", "150000.0"),
        record("BLS_CES0000000001", "2026-02-01", "150100.0"),
    ]
    feature_context = build_bls_macro_features(records, as_of=CUTOFF)
    graph = build_macro_evidence_graph({
        "as_of": CUTOFF,
        "source_observations": records,
        "features": feature_context["features"],
    })

    assert graph["node_count"] == 6
    assert graph["edge_count"] == 4
    assert all(edge["relation"] == "DERIVED_FROM" for edge in graph["edges"])



def test_macro_evidence_graph_rejects_tampered_bls_observation_version_id():
    records = [
        record("BLS_CUSR0000SA0", "2026-01-01", "300.0"),
        record("BLS_CUSR0000SA0", "2026-02-01", "303.0"),
    ]
    features = build_bls_macro_features(records, as_of=CUTOFF)["features"]
    tampered = deepcopy(records)
    tampered[0]["observation_version_id"] = "not-the-version-hash"

    with pytest.raises(ValueError, match="version identity does not match"):
        build_macro_evidence_graph({
            "as_of": CUTOFF,
            "source_observations": tampered,
            "features": features,
        })
