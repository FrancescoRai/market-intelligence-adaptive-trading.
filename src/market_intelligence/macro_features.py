"""Point-in-time Treasury curve features; no interpolation or directional rules."""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
from typing import Any

from .macro_data import stable_observation_id
from .treasury_rates import SOURCE_ID


TREASURY_CURVE_FEATURES_VERSION = "treasury-curve-features/0.1.0"
FEATURE_SPECS = {
    "US_TREASURY_2S10S_SLOPE_BP": (
        ("TREASURY_NOMINAL_2Y", "TREASURY_NOMINAL_10Y"),
        "BASIS_POINTS",
        "NOMINAL_10Y_MINUS_2Y",
    ),
    "US_TREASURY_10Y_BREAKEVEN_PROXY_BP": (
        ("TREASURY_NOMINAL_10Y", "TREASURY_REAL_10Y"),
        "BASIS_POINTS",
        "NOMINAL_10Y_MINUS_REAL_10Y",
    ),
}


def _utc_datetime(value: str | datetime, field_name: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
    if not isinstance(parsed, datetime) or parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field_name} must be a timezone-aware ISO-8601 timestamp")
    return parsed.astimezone(timezone.utc)


def _select_observations(
    records: list[dict[str, Any]],
    *,
    cutoff: datetime,
) -> dict[tuple[date, str], dict[str, Any]]:
    candidates: dict[tuple[date, str], list[dict[str, Any]]] = {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Macro observation records must be objects")
        if record.get("source_id") != SOURCE_ID:
            raise ValueError("Treasury curve inputs must use the registered Treasury source")
        if record.get("epistemic_class") != "OBSERVATION":
            raise ValueError("Treasury curve inputs must be source observations")
        if record.get("unit") != "PERCENT_PER_ANNUM":
            raise ValueError("Treasury curve inputs must use PERCENT_PER_ANNUM")
        if record.get("temporal_integrity_status") not in {
            "FIRST_SEEN_SNAPSHOT_ONLY", "PUBLICATION_TIME_VERIFIED",
        } or record.get("point_in_time_eligible") is not True:
            continue
        if record.get("observation_id") != stable_observation_id(record):
            raise ValueError("Treasury observation identity mismatch")
        observation_date = date.fromisoformat(record["observation_date"])
        available_at = _utc_datetime(record["available_at"], "available_at")
        retrieved_at = _utc_datetime(record["retrieved_at"], "retrieved_at")
        if available_at > retrieved_at:
            raise ValueError("Treasury observation available_at is later than retrieved_at")
        if available_at > cutoff:
            continue
        try:
            value = Decimal(str(record["value"]))
        except (InvalidOperation, KeyError, TypeError) as exc:
            raise ValueError("Treasury input value must be a decimal") from exc
        if not value.is_finite():
            raise ValueError("Treasury input value must be finite")
        series_id = record.get("series_id")
        if not isinstance(series_id, str) or not series_id:
            raise ValueError("Treasury input series_id is required")
        if not isinstance(record.get("observation_id"), str) or not record["observation_id"]:
            raise ValueError("Treasury input observation_id is required")
        candidates.setdefault((observation_date, series_id), []).append(record)

    selected = {}
    for key, items in candidates.items():
        latest_time = max(_utc_datetime(item["available_at"], "available_at") for item in items)
        latest = [
            item for item in items
            if _utc_datetime(item["available_at"], "available_at") == latest_time
        ]
        distinct_values = {str(Decimal(str(item["value"]))) for item in latest}
        if len(distinct_values) > 1:
            raise ValueError(
                f"Conflicting Treasury observations share the same available_at: {key}"
            )
        selected[key] = sorted(latest, key=lambda item: item["observation_id"])[-1]
    return selected


def _feature_record(
    feature_name: str,
    observation_date: date,
    dependencies: list[dict[str, Any]],
    value: Decimal,
    unit: str,
    formula: str,
    cutoff: datetime,
) -> dict[str, Any]:
    dependency_ids = sorted(item["observation_id"] for item in dependencies)
    available_at = max(
        _utc_datetime(item["available_at"], "available_at") for item in dependencies
    )
    identity = {
        "feature_name": feature_name,
        "observation_date": observation_date.isoformat(),
        "value": str(value),
        "dependency_observation_ids": dependency_ids,
        "formula": formula,
        "version": TREASURY_CURVE_FEATURES_VERSION,
    }
    feature_id = hashlib.sha256(
        json.dumps(identity, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    limitations = [
        "Feature is a deterministic calculation, not a forecast or trade signal.",
        "No interpolation or forward filling is performed.",
        "Input availability is first-seen system time; this does not reconstruct original public release time.",
    ]
    if feature_name == "US_TREASURY_10Y_BREAKEVEN_PROXY_BP":
        limitations.append(
            "Nominal minus real Treasury yield is a breakeven proxy, not pure expected inflation; "
            "inflation-risk and TIPS-liquidity premia are not separated."
        )
    return {
        "feature_id": feature_id,
        "schema_version": TREASURY_CURVE_FEATURES_VERSION,
        "feature_name": feature_name,
        "observation_date": observation_date.isoformat(),
        "value": str(value),
        "unit": unit,
        "formula": formula,
        "epistemic_class": "CALCULATION",
        "available_at": available_at.isoformat(),
        "as_of": cutoff.isoformat(),
        "dependency_group": feature_name,
        "source_ids": sorted({item["source_id"] for item in dependencies}),
        "derived_from_observation_ids": dependency_ids,
        "limitations": limitations,
    }


def build_treasury_curve_features(
    records: list[dict[str, Any]],
    *,
    as_of: str | datetime,
) -> dict[str, Any]:
    """Build 2s10s slope and 10Y breakeven proxy only on exact-date available inputs."""
    cutoff = _utc_datetime(as_of, "as_of")
    if not isinstance(records, list):
        raise ValueError("records must be a list")
    selected = _select_observations(records, cutoff=cutoff)
    dates = sorted({item[0] for item in selected})
    features = []
    missing_by_date = {}

    for observation_date in dates:
        for feature_name, (series_ids, unit, formula) in FEATURE_SPECS.items():
            dependencies = [
                selected.get((observation_date, series_id))
                for series_id in series_ids
            ]
            missing = [
                series_id for series_id, item in zip(series_ids, dependencies)
                if item is None
            ]
            if missing:
                missing_by_date.setdefault(observation_date.isoformat(), {})[feature_name] = missing
                continue
            values = [Decimal(str(item["value"])) for item in dependencies]
            value = (values[0] - values[1]) * Decimal("100")
            features.append(_feature_record(
                feature_name, observation_date, dependencies, value, unit, formula, cutoff
            ))

    latest_date = max(
        (date.fromisoformat(item["observation_date"]) for item in features),
        default=None,
    )
    latest_features = [
        item for item in features
        if latest_date is not None and item["observation_date"] == latest_date.isoformat()
    ]
    return {
        "schema_version": "treasury-macro-context/0.1.0",
        "as_of": cutoff.isoformat(),
        "status": "AVAILABLE" if features else "INSUFFICIENT_DATA",
        "source_observation_count": len(selected),
        "source_observations": [
            dict(record)
            for _key, record in sorted(
                selected.items(),
                key=lambda item: (item[0][0], item[0][1], item[1]["observation_id"]),
            )
        ],
        "feature_count": len(features),
        "latest_observation_date": latest_date.isoformat() if latest_date else None,
        "latest_features": latest_features,
        "features": features,
        "missing_inputs_by_date": missing_by_date,
        "limitations": [
            "Only exact-date observations available by as_of are combined.",
            "No missing values are interpolated or forward-filled.",
            "No cross-asset correlation, causal claim, macro regime or directional bias is inferred.",
            "Historical values before first-seen availability are excluded.",
        ],
    }
