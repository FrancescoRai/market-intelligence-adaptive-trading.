"""Append-only, point-in-time forecast and no-trade ledger.

Forecasts and their later outcomes are stored as separate immutable records.
The module is deliberately independent of SQLite migrations and methodology
adapters: it records what the system asserted, not whether that assertion was
profitable or suitable for execution.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from pathlib import Path
from typing import Any


FORECAST_SCHEMA_VERSION = "forecast-record/0.1.0"
OUTCOME_SCHEMA_VERSION = "forecast-outcome/0.1.0"
_RECORD_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_OUTCOME_STATUSES = {
    "CONFIRMED", "INVALIDATED", "CONDITION_MET", "CONDITION_NOT_MET",
    "EXPIRED", "MIXED", "INDETERMINATE",
}


class ForecastLedgerError(ValueError):
    """Base error for invalid or inconsistent ledger records."""


class LedgerConflictError(ForecastLedgerError):
    """An immutable record ID already exists with different content."""


def _parse_timestamp(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ForecastLedgerError(f"{field} must be a non-empty ISO-8601 timestamp")
    from datetime import datetime, timezone

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ForecastLedgerError(f"{field} is not a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ForecastLedgerError(f"{field} must include a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _validate_id(value: Any, field: str) -> str:
    if not isinstance(value, str) or not _RECORD_ID.fullmatch(value):
        raise ForecastLedgerError(
            f"{field} must contain 1-128 safe ASCII letters, digits, '.', '_' or '-'"
        )
    return value


def _canonical_json(value: dict) -> bytes:
    try:
        return (
            json.dumps(
                value,
                sort_keys=True,
                separators=(",", ":"),
                ensure_ascii=False,
                allow_nan=False,
            )
            + "\n"
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ForecastLedgerError(f"Record is not canonical JSON: {exc}") from exc


def _validate_evidence_refs(value: Any, cutoff: str, field: str) -> list[dict]:
    if not isinstance(value, list):
        raise ForecastLedgerError(f"{field} must be a list")
    normalized = []
    seen = set()
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            raise ForecastLedgerError(f"{field}[{index}] must be an object")
        evidence_id = _validate_id(item.get("evidence_id"), f"{field}[{index}].evidence_id")
        if evidence_id in seen:
            raise ForecastLedgerError(f"{field} contains duplicate evidence_id: {evidence_id}")
        seen.add(evidence_id)
        available_at = _parse_timestamp(
            item.get("available_at"), f"{field}[{index}].available_at"
        )
        if available_at > cutoff:
            raise ForecastLedgerError(
                f"{field}[{index}] was not available at its declared cutoff"
            )
        normalized_item = dict(item)
        normalized_item["evidence_id"] = evidence_id
        normalized_item["available_at"] = available_at
        normalized.append(normalized_item)
    return normalized



def _validate_evaluation(value: Any) -> dict:
    if not isinstance(value, dict) or not value:
        raise ForecastLedgerError("evaluation must freeze the outcome definition before the horizon")
    result = dict(value)
    if result.get("schema_version") != "forecast-evaluation/0.1.0":
        raise ForecastLedgerError("Unsupported evaluation schema_version")
    if result.get("metric") != "closed_bar_threshold":
        raise ForecastLedgerError("Unsupported evaluation metric")
    timeframe = result.get("timeframe")
    if not isinstance(timeframe, str) or not timeframe.strip():
        raise ForecastLedgerError("evaluation.timeframe must be a non-empty string")
    result["timeframe"] = timeframe.strip().upper()
    if result.get("field") != "close":
        raise ForecastLedgerError("evaluation.field must be close")
    operator = result.get("operator")
    if not isinstance(operator, str) or operator not in {"gt", "gte", "lt", "lte", "eq"}:
        raise ForecastLedgerError("evaluation.operator is unsupported")
    threshold = result.get("threshold")
    if (
        not isinstance(threshold, (int, float))
        or isinstance(threshold, bool)
        or not math.isfinite(float(threshold))
    ):
        raise ForecastLedgerError("evaluation.threshold must be a finite number")
    if result.get("observation_policy", "last_closed_bar_available_by_horizon_end") != (
        "last_closed_bar_available_by_horizon_end"
    ):
        raise ForecastLedgerError("Unsupported evaluation observation_policy")
    result["observation_policy"] = "last_closed_bar_available_by_horizon_end"
    return result


def validate_forecast_record(record: dict) -> dict:
    """Validate and normalize a forecast or an explicit no-trade decision."""
    if not isinstance(record, dict):
        raise ForecastLedgerError("Forecast record must be an object")
    result = dict(record)
    if result.get("schema_version", FORECAST_SCHEMA_VERSION) != FORECAST_SCHEMA_VERSION:
        raise ForecastLedgerError("Unsupported forecast schema_version")
    result["schema_version"] = FORECAST_SCHEMA_VERSION
    result["forecast_id"] = _validate_id(result.get("forecast_id"), "forecast_id")
    kind = result.get("record_type")
    if not isinstance(kind, str) or kind not in {"FORECAST", "NO_TRADE"}:
        raise ForecastLedgerError("record_type must be FORECAST or NO_TRADE")
    for field in ("instrument", "model_version"):
        if not isinstance(result.get(field), str) or not result[field].strip():
            raise ForecastLedgerError(f"{field} must be a non-empty string")
    for field in ("timeframe",):
        if not isinstance(result.get(field), str) or not result[field].strip():
            raise ForecastLedgerError(f"{field} must be a non-empty string")

    result["information_cutoff"] = _parse_timestamp(
        result.get("information_cutoff"), "information_cutoff"
    )
    result["issued_at"] = _parse_timestamp(result.get("issued_at"), "issued_at")
    result["horizon_start_at"] = _parse_timestamp(
        result.get("horizon_start_at"), "horizon_start_at"
    )
    result["horizon_end_at"] = _parse_timestamp(
        result.get("horizon_end_at"), "horizon_end_at"
    )
    if result["issued_at"] < result["information_cutoff"]:
        raise ForecastLedgerError("issued_at cannot precede information_cutoff")
    if result["horizon_start_at"] < result["issued_at"]:
        raise ForecastLedgerError("horizon_start_at cannot precede issued_at")
    if result["horizon_end_at"] <= result["horizon_start_at"]:
        raise ForecastLedgerError("horizon_end_at must be later than horizon_start_at")

    result["evaluation"] = _validate_evaluation(result.get("evaluation"))
    if result["evaluation"]["timeframe"] != result["timeframe"].strip().upper():
        raise ForecastLedgerError("evaluation.timeframe must match forecast timeframe")
    result["instrument"] = result["instrument"].strip().upper()
    result["timeframe"] = result["timeframe"].strip().upper()
    result["model_version"] = result["model_version"].strip()
    result["evidence_refs"] = _validate_evidence_refs(
        result.get("evidence_refs", []),
        result["information_cutoff"],
        "evidence_refs",
    )
    if kind == "FORECAST":
        scenario = result.get("scenario")
        if not isinstance(scenario, dict):
            raise ForecastLedgerError("FORECAST records require a scenario object")
        for field in ("scenario_id", "hypothesis", "statement"):
            if not isinstance(scenario.get(field), str) or not scenario[field].strip():
                raise ForecastLedgerError(f"scenario.{field} must be a non-empty string")
        if not isinstance(scenario.get("trigger"), (dict, list, str)) or not scenario.get("trigger"):
            raise ForecastLedgerError("scenario.trigger must describe an explicit condition")
        if not isinstance(scenario.get("invalidation"), (dict, list, str)) or not scenario.get("invalidation"):
            raise ForecastLedgerError("scenario.invalidation must describe invalidation")
        if "no_trade_reason" in result:
            raise ForecastLedgerError("FORECAST records cannot contain no_trade_reason")
    else:
        reason = result.get("no_trade_reason")
        if not isinstance(reason, str) or not reason.strip():
            raise ForecastLedgerError("NO_TRADE records require no_trade_reason")
        if result.get("scenario") is not None:
            raise ForecastLedgerError("NO_TRADE records cannot contain an active scenario")

    # Keep optional version/provenance fields structured, not silently coerced.
    for field in ("methodology_versions", "context_refs", "assumptions", "limitations"):
        if field in result and not isinstance(result[field], (dict, list)):
            raise ForecastLedgerError(f"{field} must be an object or list")
    return result


def validate_outcome_record(outcome: dict, forecast: dict) -> dict:
    """Validate an outcome separately; never mutate the original forecast."""
    if not isinstance(outcome, dict):
        raise ForecastLedgerError("Outcome record must be an object")
    result = dict(outcome)
    if result.get("schema_version", OUTCOME_SCHEMA_VERSION) != OUTCOME_SCHEMA_VERSION:
        raise ForecastLedgerError("Unsupported outcome schema_version")
    result["schema_version"] = OUTCOME_SCHEMA_VERSION
    result["outcome_id"] = _validate_id(result.get("outcome_id"), "outcome_id")
    result["forecast_id"] = _validate_id(result.get("forecast_id"), "forecast_id")
    if result["forecast_id"] != forecast["forecast_id"]:
        raise ForecastLedgerError("Outcome forecast_id does not match the stored forecast")
    status = result.get("outcome_status")
    if not isinstance(status, str) or status not in _OUTCOME_STATUSES:
        raise ForecastLedgerError(
            f"outcome_status must be one of {', '.join(sorted(_OUTCOME_STATUSES))}"
        )
    result["observed_at"] = _parse_timestamp(result.get("observed_at"), "observed_at")
    result["evaluated_at"] = _parse_timestamp(result.get("evaluated_at"), "evaluated_at")
    if result["observed_at"] < forecast["issued_at"]:
        raise ForecastLedgerError("Outcome cannot be observed before forecast issuance")
    if result["evaluated_at"] < result["observed_at"]:
        raise ForecastLedgerError("evaluated_at cannot precede observed_at")
    if result["evaluated_at"] < forecast["horizon_end_at"]:
        raise ForecastLedgerError("Outcome cannot be finalized before the forecast horizon ends")
    if not isinstance(result.get("result"), dict):
        raise ForecastLedgerError("Outcome result must be an object with the measured result")
    if result["result"].get("evaluation") != forecast.get("evaluation"):
        raise ForecastLedgerError("Outcome must use the evaluation rule frozen in the forecast")
    result["evidence_refs"] = _validate_evidence_refs(
        result.get("evidence_refs", []), result["evaluated_at"], "evidence_refs"
    )
    return result


def _envelope(payload: dict) -> dict:
    digest = hashlib.sha256(_canonical_json(payload)).hexdigest()
    return {"payload": payload, "payload_sha256": digest}


def _reject_json_constant(value: str):
    raise ForecastLedgerError(f"Non-standard JSON constant is not accepted: {value}")


def _reject_duplicate_json_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ForecastLedgerError(f"Duplicate JSON object key in ledger record: {key}")
        result[key] = value
    return result


def _read_envelope(path: Path) -> dict:
    try:
        envelope = json.loads(
            path.read_text(encoding="utf-8"),
            parse_constant=_reject_json_constant,
            object_pairs_hook=_reject_duplicate_json_pairs,
        )
    except (OSError, json.JSONDecodeError, ForecastLedgerError) as exc:
        raise ForecastLedgerError(f"Cannot read immutable ledger record {path}: {exc}") from exc
    if not isinstance(envelope, dict) or not isinstance(envelope.get("payload"), dict):
        raise ForecastLedgerError(f"Malformed ledger envelope: {path}")
    expected = hashlib.sha256(_canonical_json(envelope["payload"])).hexdigest()
    if envelope.get("payload_sha256") != expected:
        raise ForecastLedgerError(f"Ledger payload hash mismatch: {path}")
    return envelope["payload"]


def _write_immutable(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = _canonical_json(_envelope(payload))
    try:
        with path.open("xb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        existing = _read_envelope(path)
        if _canonical_json(existing) == _canonical_json(payload):
            return path
        raise LedgerConflictError(f"Immutable record already exists with different content: {path}")
    except OSError as exc:
        raise ForecastLedgerError(f"Cannot persist immutable ledger record {path}: {exc}") from exc
    return path


def record_forecast(root: str | Path, record: dict) -> Path:
    """Persist an immutable forecast/no-trade record; identical retries are idempotent."""
    validated = validate_forecast_record(record)
    return _write_immutable(
        Path(root) / "forecasts" / f"{validated['forecast_id']}.json",
        validated,
    )


def load_forecast(root: str | Path, forecast_id: str) -> dict:
    safe_id = _validate_id(forecast_id, "forecast_id")
    path = Path(root) / "forecasts" / f"{safe_id}.json"
    payload = _read_envelope(path)
    validated = validate_forecast_record(payload)
    if validated != payload:
        raise ForecastLedgerError(f"Stored forecast is not normalized: {path}")
    return payload


def record_outcome(root: str | Path, outcome: dict) -> Path:
    """Persist a later, immutable outcome linked to an existing forecast."""
    if not isinstance(outcome, dict):
        raise ForecastLedgerError("Outcome record must be an object")
    forecast = load_forecast(root, outcome.get("forecast_id", ""))
    validated = validate_outcome_record(outcome, forecast)
    return _write_immutable(
        Path(root) / "outcomes" / validated["forecast_id"] / f"{validated['outcome_id']}.json",
        validated,
    )


def load_outcomes(root: str | Path, forecast_id: str) -> list[dict]:
    safe_id = _validate_id(forecast_id, "forecast_id")
    directory = Path(root) / "outcomes" / safe_id
    if not directory.exists():
        return []
    records = []
    for path in sorted(directory.glob("*.json")):
        payload = _read_envelope(path)
        forecast = load_forecast(root, safe_id)
        validated = validate_outcome_record(payload, forecast)
        if validated != payload:
            raise ForecastLedgerError(f"Stored outcome is not normalized: {path}")
        records.append(payload)
    return records


def list_forecasts(root: str | Path) -> list[dict]:
    """Return forecasts in deterministic ID order; no outcome is folded into them."""
    directory = Path(root) / "forecasts"
    if not directory.exists():
        return []
    records = []
    for path in sorted(directory.glob("*.json")):
        payload = _read_envelope(path)
        validated = validate_forecast_record(payload)
        if validated != payload:
            raise ForecastLedgerError(f"Stored forecast is not normalized: {path}")
        records.append(payload)
    return records
