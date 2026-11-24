"""Point-in-time calculations from BLS monthly index and employment levels.

These are deterministic level changes, not official release surprises or
consensus comparisons. Every feature retains exact observation dependencies.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
from typing import Any

from .bls_data import BLS_SERIES, SOURCE_ID, observation_version_id
from .macro_data import stable_observation_id


BLS_MACRO_FEATURES_VERSION = "bls-macro-features/0.1.0"
BLS_FEATURE_SPECS = {
    "BLS_CUSR0000SA0": {
        "mom": (
            "US_BLS_CPI_U_ALL_ITEMS_SA_MOM_PERCENT",
            "PERCENT",
            "((CURRENT_INDEX / PRIOR_MONTH_INDEX) - 1) * 100",
            1,
        ),
        "yoy": (
            "US_BLS_CPI_U_ALL_ITEMS_SA_YOY_PERCENT",
            "PERCENT",
            "((CURRENT_INDEX / INDEX_12_MONTHS_PRIOR) - 1) * 100",
            12,
        ),
    },
    "BLS_CES0000000001": {
        "mom": (
            "US_BLS_TOTAL_NONFARM_EMPLOYMENT_LEVEL_CHANGE_SA_THOUSANDS",
            "THOUSANDS_OF_JOBS",
            "CURRENT_LEVEL - PRIOR_MONTH_LEVEL",
            1,
        ),
    },
}


def _utc(value: str | datetime, field_name: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
    if not isinstance(parsed, datetime) or parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field_name} must be a timezone-aware timestamp")
    return parsed.astimezone(timezone.utc)


def _prior_month(observation_date: date, months: int) -> date:
    month_index = observation_date.year * 12 + observation_date.month - 1 - months
    year, month_zero = divmod(month_index, 12)
    return date(year, month_zero + 1, 1)


def _select_bls_observations(
    records: list[dict[str, Any]],
    *,
    cutoff: datetime,
) -> dict[tuple[str, date], dict[str, Any]]:
    candidates: dict[tuple[str, date], list[dict[str, Any]]] = {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("BLS macro observation records must be objects")
        if record.get("source_id") != SOURCE_ID:
            continue
        series_id = record.get("series_id")
        if not isinstance(series_id, str) or series_id not in {
            f"BLS_{item}" for item in BLS_SERIES
        }:
            raise ValueError(f"Unsupported BLS macro series: {series_id}")
        if record.get("epistemic_class") != "OBSERVATION":
            raise ValueError("BLS feature inputs must be OBSERVATION records")
        if record.get("point_in_time_eligible") is not True:
            continue
        if record.get("temporal_integrity_status") != "FIRST_SEEN_SNAPSHOT_ONLY":
            raise ValueError("BLS feature input has an unsupported temporal integrity status")
        if record.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM":
            raise ValueError("BLS first-seen observation has an invalid availability basis")
        if record.get("observation_id") != stable_observation_id(record):
            raise ValueError("BLS observation identity mismatch")
        if record.get("observation_version_id") != observation_version_id(record):
            raise ValueError("BLS observation version identity mismatch")
        available_at = _utc(record.get("available_at"), "BLS available_at")
        retrieved_at = _utc(record.get("retrieved_at"), "BLS retrieved_at")
        if available_at != retrieved_at:
            raise ValueError("BLS first-seen available_at must equal retrieved_at")
        if available_at > cutoff:
            continue
        observation_date = date.fromisoformat(record["observation_date"])
        if observation_date.day != 1:
            raise ValueError("BLS monthly observation_date must be the first day of the month")
        spec = BLS_SERIES[series_id.removeprefix("BLS_")]
        if (
            record.get("source_url") != "https://api.bls.gov/publicAPI/v1/timeseries/data/"
            or record.get("unit") != spec["unit"]
            or record.get("frequency") != "MONTHLY"
            or record.get("geography") != "US"
            or record.get("series_label") != spec["label"]
            or record.get("published_at") is not None
        ):
            raise ValueError("BLS observation source/series metadata mismatch")
        try:
            value = Decimal(str(record["value"]))
        except (KeyError, TypeError, InvalidOperation) as exc:
            raise ValueError("BLS observation value must be decimal") from exc
        if not value.is_finite():
            raise ValueError("BLS observation value must be finite")
        if value <= 0:
            raise ValueError("BLS CPI/payroll level observation must be positive")
        candidates.setdefault((series_id, observation_date), []).append(record)

    selected = {}
    for key, items in candidates.items():
        latest_time = max(_utc(item["available_at"], "BLS available_at") for item in items)
        latest = [
            item for item in items
            if _utc(item["available_at"], "BLS available_at") == latest_time
        ]
        distinct_values = {str(Decimal(str(item["value"]))) for item in latest}
        if len(distinct_values) > 1:
            raise ValueError(f"Conflicting BLS observations share available_at: {key}")
        selected[key] = sorted(latest, key=lambda item: item["observation_id"])[-1]
    return selected


def _feature(
    feature_name: str,
    observation_date: date,
    dependencies: list[dict[str, Any]],
    value: Decimal,
    unit: str,
    formula: str,
    cutoff: datetime,
    dependency_group: str,
) -> dict[str, Any]:
    dependency_ids = sorted(item["observation_version_id"] for item in dependencies)
    available_at = max(_utc(item["available_at"], "BLS available_at") for item in dependencies)
    identity = {
        "feature_name": feature_name,
        "observation_date": observation_date.isoformat(),
        "value": str(value),
        "unit": unit,
        "formula": formula,
        "dependency_observation_ids": dependency_ids,
        "version": BLS_MACRO_FEATURES_VERSION,
    }
    feature_id = hashlib.sha256(
        json.dumps(identity, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {
        "feature_id": feature_id,
        "schema_version": BLS_MACRO_FEATURES_VERSION,
        "feature_name": feature_name,
        "observation_date": observation_date.isoformat(),
        "value": str(value),
        "unit": unit,
        "formula": formula,
        "epistemic_class": "CALCULATION",
        "available_at": available_at.isoformat(),
        "as_of": cutoff.isoformat(),
        "dependency_group": dependency_group,
        "source_ids": [SOURCE_ID],
        "derived_from_observation_ids": dependency_ids,
        "limitations": [
            "Deterministic calculation from BLS observation levels; not an official consensus surprise.",
            "BLS API v1 first-seen retrieval time is used; original release timestamp and prior vintages are not reconstructed.",
            "Revisions are point-in-time only from snapshots actually acquired by this system.",
        ],
    }


def build_bls_macro_features(
    records: list[dict[str, Any]],
    *,
    as_of: str | datetime,
) -> dict[str, Any]:
    """Calculate CPI SA month/year changes and total nonfarm level change."""
    cutoff = _utc(as_of, "as_of")
    if not isinstance(records, list):
        raise ValueError("records must be a list")
    selected = _select_bls_observations(records, cutoff=cutoff)
    dates = sorted({key[1] for key in selected})
    features = []
    missing_inputs: dict[str, dict[str, list[str]]] = {}

    for observation_date in dates:
        for series_id, variants in BLS_FEATURE_SPECS.items():
            current = selected.get((series_id, observation_date))
            if current is None:
                continue
            for variant, (feature_name, unit, formula, lag_months) in variants.items():
                prior_date = _prior_month(observation_date, lag_months)
                prior = selected.get((series_id, prior_date))
                if prior is None:
                    missing_inputs.setdefault(observation_date.isoformat(), {})[feature_name] = [
                        f"{series_id}@{prior_date.isoformat()}"
                    ]
                    continue
                current_value = Decimal(str(current["value"]))
                prior_value = Decimal(str(prior["value"]))
                if prior_value == 0:
                    raise ValueError(f"Zero prior value for BLS feature {feature_name}")
                value = (
                    (current_value / prior_value - Decimal("1")) * Decimal("100")
                    if unit == "PERCENT"
                    else current_value - prior_value
                )
                features.append(_feature(
                    feature_name,
                    observation_date,
                    [prior, current],
                    value,
                    unit,
                    formula,
                    cutoff,
                    series_id,
                ))

    features.sort(key=lambda item: (item["observation_date"], item["feature_name"], item["feature_id"]))
    latest_by_name: dict[str, dict[str, Any]] = {}
    for item in features:
        latest_by_name[item["feature_name"]] = item
    return {
        "schema_version": BLS_MACRO_FEATURES_VERSION,
        "as_of": cutoff.isoformat(),
        "status": "AVAILABLE" if features else "INSUFFICIENT_DATA",
        "source_observation_count": len(selected),
        "feature_count": len(features),
        "features": features,
        "latest_features": sorted(
            latest_by_name.values(),
            key=lambda item: item["feature_name"],
        ),
        "missing_inputs_by_date": missing_inputs,
        "limitations": [
            "CPI changes are calculated from the seasonally adjusted index series selected above.",
            "Total nonfarm change is a difference of employment levels in thousands, not a consensus surprise.",
            "No interpolation, forward filling, consensus substitution or directional inference is performed.",
        ],
    }
