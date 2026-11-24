"""Read-only BLS Public Data API v1 adapter with first-seen snapshots.

The adapter intentionally does not reconstruct publication timestamps or
historical vintages. API retrieval time is a conservative system-availability
timestamp; revisions are preserved as separate snapshots.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import tempfile
import urllib.error
import urllib.request
from typing import Any

from .macro_data import MacroObservation, sha256_bytes, stable_observation_id


SOURCE_ID = "SRC-BLS-PUBLIC-DATA-API-V1-2026-A"
SOURCE_NAME = "U.S. Bureau of Labor Statistics — Public Data API v1"
API_URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
SNAPSHOT_SCHEMA_VERSION = "bls-snapshot/0.1.0"
MAX_RESPONSE_BYTES = 10 * 1024 * 1024
MAX_YEARS_PER_REQUEST = 10

# Explicitly scoped starter series; do not accept arbitrary series IDs until
# their survey, seasonal adjustment, units and release semantics are reviewed.
BLS_SERIES = {
    "CUSR0000SA0": {
        "label": "CPI-U, U.S. city average, all items, seasonally adjusted",
        "unit": "INDEX_1982_84_100",
        "frequency": "MONTHLY",
    },
    "CES0000000001": {
        "label": "All employees, total nonfarm, seasonally adjusted",
        "unit": "THOUSANDS_OF_JOBS",
        "frequency": "MONTHLY",
    },
}


class BLSFeedError(RuntimeError):
    """Raised when the BLS API response cannot be normalized safely."""


def observation_version_id(record: dict[str, Any]) -> str:
    """Identify one first-seen observation version, including its availability time."""
    stable_id = stable_observation_id(record)
    available_at = record.get("available_at")
    if not isinstance(available_at, str) or not available_at:
        raise ValueError("BLS observation available_at is required for version identity")
    return hashlib.sha256(
        f"{stable_id}:{available_at}".encode("utf-8")
    ).hexdigest()


def build_bls_request_payload(
    start_year: int,
    end_year: int,
    series_ids: tuple[str, ...] | list[str] = tuple(BLS_SERIES),
) -> dict[str, Any]:
    if any(isinstance(value, bool) or not isinstance(value, int) for value in (start_year, end_year)):
        raise ValueError("BLS start_year and end_year must be integers")
    if start_year < 1900 or end_year < start_year or end_year > 9999:
        raise ValueError("Invalid BLS year range")
    if end_year - start_year + 1 > MAX_YEARS_PER_REQUEST:
        raise ValueError("BLS API v1 supports at most 10 years per request")
    if not isinstance(series_ids, (tuple, list)) or not series_ids:
        raise ValueError("At least one BLS series ID is required")
    if not all(isinstance(item, str) and item for item in series_ids):
        raise ValueError("BLS series IDs must be non-empty strings")
    if len(set(series_ids)) != len(series_ids):
        raise ValueError("BLS series IDs must be unique")
    unknown = sorted(set(series_ids).difference(BLS_SERIES))
    if unknown:
        raise ValueError(f"Unreviewed BLS series IDs: {', '.join(unknown)}")
    return {
        "seriesid": list(series_ids),
        "startyear": str(start_year),
        "endyear": str(end_year),
    }


def fetch_bls_data(
    start_year: int,
    end_year: int,
    *,
    series_ids: tuple[str, ...] | list[str] = tuple(BLS_SERIES),
    timeout: float = 30.0,
) -> bytes:
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    request_payload = build_bls_request_payload(start_year, end_year, series_ids)
    request = urllib.request.Request(
        API_URL,
        data=json.dumps(request_payload, separators=(",", ":")).encode("utf-8"),
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "MarketIntelligenceAdaptiveTrading/0.1 (+https://github.com/FrancescoRai/market-intelligence-adaptive-trading)",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = response.read(MAX_RESPONSE_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise BLSFeedError(f"BLS API request failed: {exc}") from exc
    if len(payload) > MAX_RESPONSE_BYTES:
        raise BLSFeedError("BLS API response exceeds the 10 MiB safety limit")
    if not payload.strip():
        raise BLSFeedError("BLS API returned an empty response")
    return payload


def _response_series(response: dict[str, Any]) -> list[dict[str, Any]]:
    results = response.get("Results")
    if isinstance(results, dict):
        series = results.get("series")
        return series if isinstance(series, list) else []
    if isinstance(results, list):
        output = []
        for result in results:
            if not isinstance(result, dict):
                raise BLSFeedError("BLS API Results entries must be objects")
            series = result.get("series", [])
            if not isinstance(series, list):
                raise BLSFeedError("BLS API series payload must be a list")
            output.extend(series)
        return output
    raise BLSFeedError("BLS API response is missing Results")


def parse_bls_response(
    payload: bytes,
    *,
    start_year: int,
    end_year: int,
    retrieved_at: datetime,
    series_ids: tuple[str, ...] | list[str] = tuple(BLS_SERIES),
) -> tuple[list[MacroObservation], dict[str, Any]]:
    request_payload = build_bls_request_payload(start_year, end_year, series_ids)
    if retrieved_at.tzinfo is None or retrieved_at.utcoffset() is None:
        raise ValueError("retrieved_at must be timezone-aware")
    retrieved_at = retrieved_at.astimezone(timezone.utc)
    if not payload or len(payload) > MAX_RESPONSE_BYTES:
        raise BLSFeedError("Invalid BLS API payload size")
    try:
        response = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BLSFeedError(f"BLS API returned invalid JSON: {exc}") from exc
    if not isinstance(response, dict) or response.get("status") != "REQUEST_SUCCEEDED":
        message = response.get("message") if isinstance(response, dict) else None
        raise BLSFeedError(f"BLS API request was not successful: {message}")
    series_records = _response_series(response)
    by_id: dict[str, dict[str, Any]] = {}
    for item in series_records:
        if not isinstance(item, dict):
            raise BLSFeedError("BLS API series entries must be objects")
        series_id = item.get("seriesID")
        if series_id not in request_payload["seriesid"]:
            raise BLSFeedError(f"BLS API returned an unrequested series: {series_id}")
        if series_id in by_id:
            raise BLSFeedError(f"BLS API returned duplicate series: {series_id}")
        if not isinstance(item.get("data"), list):
            raise BLSFeedError(f"BLS API series {series_id} has no data list")
        by_id[series_id] = item

    missing_series = sorted(set(request_payload["seriesid"]).difference(by_id))
    if missing_series:
        raise BLSFeedError(f"BLS API omitted requested series: {', '.join(missing_series)}")

    observations: list[MacroObservation] = []
    seen_records: set[tuple[str, int, int]] = set()
    skipped_annual_average_rows = 0
    missing_value_rows = 0
    rows_seen = 0

    for series_id in request_payload["seriesid"]:
        spec = BLS_SERIES[series_id]
        for row in by_id[series_id]["data"]:
            if not isinstance(row, dict):
                raise BLSFeedError(f"BLS API row for {series_id} must be an object")
            rows_seen += 1
            try:
                year = int(row["year"])
            except (KeyError, TypeError, ValueError) as exc:
                raise BLSFeedError(f"Invalid BLS year for {series_id}") from exc
            if year < start_year or year > end_year:
                raise BLSFeedError(f"BLS API returned out-of-range observation year: {year}")
            period = row.get("period")
            if period == "M13":
                skipped_annual_average_rows += 1
                continue
            if not isinstance(period, str) or len(period) != 3 or not period.startswith("M"):
                raise BLSFeedError(f"Unexpected BLS monthly period for {series_id}: {period}")
            try:
                month = int(period[1:])
                observation_date = date(year, month, 1)
            except (TypeError, ValueError) as exc:
                raise BLSFeedError(f"Invalid BLS monthly period {year}/{period}") from exc
            identity = (series_id, year, month)
            if identity in seen_records:
                raise BLSFeedError(f"Duplicate BLS observation: {series_id} {year}/{period}")
            seen_records.add(identity)
            raw_value = row.get("value")
            if raw_value is None or str(raw_value).strip() in {"", "-", "N/A"}:
                missing_value_rows += 1
                continue
            try:
                numeric = Decimal(str(raw_value))
            except InvalidOperation as exc:
                raise BLSFeedError(
                    f"Invalid BLS numeric value for {series_id} {year}/{period}: {raw_value}"
                ) from exc
            if not numeric.is_finite():
                raise BLSFeedError(f"Non-finite BLS value for {series_id} {year}/{period}")
            footnotes = row.get("footnotes", [])
            if not isinstance(footnotes, list):
                raise BLSFeedError("BLS footnotes must be a list")
            notes = [
                f"BLS footnote {item.get('code', '')}: {item.get('text', '')}".strip()
                for item in footnotes
                if isinstance(item, dict) and (item.get("code") or item.get("text"))
            ]
            notes.extend([
                f"BLS API data retrieval date: {retrieved_at.date().isoformat()}.",
                "BLS API v1 retrieval time is first-seen system availability, not the release timestamp.",
                "BLS API documentation reports a one-day lag between publication and API availability.",
                "BLS API v1 returns observations and footnotes, not series metadata or historical vintage timestamps.",
                "BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov.",
            ])
            observation = MacroObservation(
                source_id=SOURCE_ID,
                source_name=SOURCE_NAME,
                source_url=API_URL,
                series_id=f"BLS_{series_id}",
                series_label=spec["label"],
                observation_date=observation_date,
                value=numeric,
                unit=spec["unit"],
                frequency=spec["frequency"],
                geography="US",
                retrieved_at=retrieved_at,
                available_at=retrieved_at,
                published_at=None,
                availability_basis="FIRST_OBSERVED_BY_SYSTEM",
                temporal_integrity_status="FIRST_SEEN_SNAPSHOT_ONLY",
                epistemic_class="OBSERVATION",
                raw_value=str(raw_value),
                source_record_id=f"{series_id}:{year}:{period}",
                notes=tuple(notes),
            )
            observations.append(observation)

    if not observations:
        raise BLSFeedError("BLS API response contained no usable monthly observations")
    observations.sort(key=lambda item: (item.series_id, item.observation_date))
    metadata = {
        "source_id": SOURCE_ID,
        "source_name": SOURCE_NAME,
        "source_url": API_URL,
        "api_version": "1.0",
        "start_year": start_year,
        "end_year": end_year,
        "requested_series_ids": list(request_payload["seriesid"]),
        "retrieved_at": retrieved_at.isoformat(),
        "rows_seen": rows_seen,
        "observations_written": len(observations),
        "skipped_annual_average_rows": skipped_annual_average_rows,
        "missing_value_rows": missing_value_rows,
        "publication_timestamp_available": False,
        "vintage_history_available_from_api_response": False,
        "point_in_time_policy": "FIRST_OBSERVED_BY_SYSTEM",
        "api_limits": {
            "daily_queries": 25,
            "series_per_query": 25,
            "years_per_query": 10,
        },
        "terms_notice": (
            "Cite the API retrieval date and state: BLS.gov cannot vouch for the data "
            "or analyses derived from these data after the data have been retrieved from BLS.gov."
        ),
    }
    return observations, metadata


def _atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_name = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", prefix=path.name + ".", suffix=".tmp",
            dir=path.parent, delete=False,
        ) as temporary:
            temporary.write(payload)
            temporary.flush()
            temporary_name = temporary.name
        os.replace(temporary_name, path)
    finally:
        if temporary_name and os.path.exists(temporary_name):
            os.unlink(temporary_name)


def write_bls_snapshot(
    raw_payload: bytes,
    observations: list[MacroObservation],
    metadata: dict[str, Any],
    output_dir: Path,
) -> tuple[Path, Path]:
    if metadata.get("source_id") != SOURCE_ID or metadata.get("source_url") != API_URL:
        raise ValueError("BLS snapshot metadata source identity mismatch")
    if not observations:
        raise ValueError("BLS snapshot requires at least one observation")
    payload_hash = sha256_bytes(raw_payload)
    retrieved_at = datetime.fromisoformat(metadata["retrieved_at"].replace("Z", "+00:00"))
    if retrieved_at.tzinfo is None or retrieved_at.utcoffset() is None:
        raise ValueError("BLS snapshot retrieved_at must be timezone-aware")
    if any(
        item.source_id != SOURCE_ID or item.retrieved_at != retrieved_at
        or item.series_id.removeprefix("BLS_") not in BLS_SERIES
        for item in observations
    ):
        raise ValueError("BLS snapshot observations do not match metadata source/retrieval")
    snapshot_identity = hashlib.sha256(
        f"{payload_hash}:{retrieved_at.isoformat()}".encode("utf-8")
    ).hexdigest()
    raw_name = f"bls_raw_{payload_hash}.json"
    snapshot_name = f"bls_snapshot_{snapshot_identity}.json"
    raw_path = output_dir / "raw" / raw_name
    snapshot_path = output_dir / snapshot_name
    normalized_records = []
    for observation in observations:
        record = observation.to_record()
        record["observation_id"] = stable_observation_id(record)
        record["observation_version_id"] = observation_version_id(record)
        normalized_records.append(record)
    snapshot = {
        "schema_version": SNAPSHOT_SCHEMA_VERSION,
        "source_id": SOURCE_ID,
        "source_url": API_URL,
        "retrieved_at": retrieved_at.isoformat(),
        "raw_payload_sha256": payload_hash,
        "raw_file": f"raw/{raw_name}",
        "metadata": metadata,
        "observations": normalized_records,
    }
    _atomic_write(raw_path, raw_payload)
    _atomic_write(
        snapshot_path,
        (json.dumps(snapshot, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8"),
    )
    return raw_path, snapshot_path


def load_bls_snapshots(
    root: Path,
    *,
    as_of: str | datetime | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if as_of is None:
        cutoff = None
    elif isinstance(as_of, str):
        cutoff = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
    else:
        cutoff = as_of
    if cutoff is not None:
        if cutoff.tzinfo is None or cutoff.utcoffset() is None:
            raise ValueError("BLS snapshot cutoff must be timezone-aware")
        cutoff = cutoff.astimezone(timezone.utc)

    if root.is_symlink():
        raise BLSFeedError("BLS snapshot root cannot be a symlink")
    if not root.exists():
        return [], {"snapshot_count": 0, "payload_hashes": [], "observation_count": 0}
    if not root.is_dir():
        raise BLSFeedError("BLS snapshot root must be a directory")
    root_resolved = root.resolve()
    records_by_identity: dict[str, dict[str, Any]] = {}
    payload_hashes = []
    snapshot_count = 0
    seen_snapshot_names = set()

    raw_root = root / "raw"
    if raw_root.is_symlink():
        raise BLSFeedError("BLS raw snapshot directory cannot be a symlink")

    for snapshot_path in sorted(root.glob("bls_snapshot_*.json")):
        if snapshot_path.is_symlink() or snapshot_path.resolve().parent != root_resolved:
            raise BLSFeedError(f"Unsafe BLS snapshot path: {snapshot_path.name}")
        try:
            snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise BLSFeedError(f"Cannot read BLS snapshot {snapshot_path.name}: {exc}") from exc
        if not isinstance(snapshot, dict) or snapshot.get("schema_version") != SNAPSHOT_SCHEMA_VERSION:
            raise BLSFeedError(f"Unsupported BLS snapshot schema: {snapshot_path.name}")
        if snapshot.get("source_id") != SOURCE_ID or snapshot.get("source_url") != API_URL:
            raise BLSFeedError(f"BLS snapshot source mismatch: {snapshot_path.name}")
        raw_retrieved_at = snapshot.get("retrieved_at")
        if not isinstance(raw_retrieved_at, str):
            raise BLSFeedError(f"BLS snapshot retrieved_at is missing: {snapshot_path.name}")
        try:
            retrieved_at = datetime.fromisoformat(raw_retrieved_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise BLSFeedError(f"BLS snapshot retrieved_at is invalid: {snapshot_path.name}") from exc
        if retrieved_at.tzinfo is None or retrieved_at.utcoffset() is None:
            raise BLSFeedError(f"BLS snapshot retrieved_at is not timezone-aware: {snapshot_path.name}")
        retrieved_at = retrieved_at.astimezone(timezone.utc)
        raw_hash = snapshot.get("raw_payload_sha256")
        raw_file = snapshot.get("raw_file")
        if not isinstance(raw_hash, str) or len(raw_hash) != 64:
            raise BLSFeedError(f"Invalid BLS raw payload hash: {snapshot_path.name}")
        expected_raw_file = f"raw/bls_raw_{raw_hash}.json"
        if raw_file != expected_raw_file:
            raise BLSFeedError(f"Unsafe BLS raw file reference: {snapshot_path.name}")
        relative = PurePosixPath(raw_file)
        if relative.is_absolute() or ".." in relative.parts:
            raise BLSFeedError(f"Unsafe BLS raw file reference: {snapshot_path.name}")
        raw_path = root / Path(*relative.parts)
        if raw_path.is_symlink() or raw_path.resolve().parent != (root / "raw").resolve():
            raise BLSFeedError(f"Unsafe BLS raw payload path: {raw_file}")
        try:
            raw_payload = raw_path.read_bytes()
        except OSError as exc:
            raise BLSFeedError(f"Missing BLS raw payload: {raw_file}") from exc
        if sha256_bytes(raw_payload) != raw_hash:
            raise BLSFeedError(f"BLS raw payload hash mismatch: {snapshot_path.name}")
        expected_snapshot_identity = hashlib.sha256(
            f"{raw_hash}:{retrieved_at.isoformat()}".encode("utf-8")
        ).hexdigest()
        if snapshot_path.name != f"bls_snapshot_{expected_snapshot_identity}.json":
            raise BLSFeedError(f"BLS snapshot filename identity mismatch: {snapshot_path.name}")

        observations = snapshot.get("observations")
        if not isinstance(observations, list):
            raise BLSFeedError(f"BLS observations must be a list: {snapshot_path.name}")
        metadata = snapshot.get("metadata")
        if (
            not isinstance(metadata, dict)
            or metadata.get("retrieved_at") != snapshot.get("retrieved_at")
            or metadata.get("source_id") != SOURCE_ID
            or metadata.get("source_url") != API_URL
        ):
            raise BLSFeedError(f"BLS snapshot metadata mismatch: {snapshot_path.name}")
        requested_ids = metadata.get("requested_series_ids")
        if (
            not isinstance(requested_ids, list)
            or not requested_ids
            or not all(isinstance(item, str) for item in requested_ids)
            or not set(requested_ids).issubset(BLS_SERIES)
        ):
            raise BLSFeedError(f"BLS snapshot requested series are invalid: {snapshot_path.name}")

        start_year = metadata.get("start_year")
        end_year = metadata.get("end_year")
        if (
            isinstance(start_year, bool) or not isinstance(start_year, int)
            or isinstance(end_year, bool) or not isinstance(end_year, int)
        ):
            raise BLSFeedError(f"BLS snapshot year range is invalid: {snapshot_path.name}")
        try:
            expected_observations, expected_metadata = parse_bls_response(
                raw_payload,
                start_year=start_year,
                end_year=end_year,
                retrieved_at=retrieved_at,
                series_ids=requested_ids,
            )
        except (BLSFeedError, ValueError) as exc:
            raise BLSFeedError(
                f"Cannot re-normalize BLS raw payload {snapshot_path.name}: {exc}"
            ) from exc
        expected_records = []
        for expected_observation in expected_observations:
            expected_record = expected_observation.to_record()
            expected_record["observation_id"] = stable_observation_id(expected_record)
            expected_record["observation_version_id"] = observation_version_id(expected_record)
            expected_records.append(expected_record)
        if expected_metadata != metadata or expected_records != observations:
            raise BLSFeedError(
                f"BLS normalized snapshot does not match raw payload: {snapshot_path.name}"
            )

        snapshot_is_known = cutoff is None or retrieved_at <= cutoff
        if snapshot_is_known:
            snapshot_count += 1
            payload_hashes.append(raw_hash)
            seen_snapshot_names.add(snapshot_path.name)
        for record in observations:
            if not isinstance(record, dict) or record.get("source_id") != SOURCE_ID:
                raise BLSFeedError(f"Invalid BLS observation in {snapshot_path.name}")
            if record.get("schema_version") != "macro-observation/0.1.0":
                raise BLSFeedError(f"BLS observation schema mismatch: {snapshot_path.name}")
            if record.get("source_url") != API_URL:
                raise BLSFeedError(f"BLS observation source URL mismatch: {snapshot_path.name}")
            if record.get("retrieved_at") != snapshot["retrieved_at"]:
                raise BLSFeedError(f"BLS observation retrieval timestamp mismatch: {snapshot_path.name}")
            if record.get("available_at") != record.get("retrieved_at"):
                raise BLSFeedError(f"BLS observation must use first-seen availability: {snapshot_path.name}")
            if record.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM":
                raise BLSFeedError(f"BLS observation availability basis mismatch: {snapshot_path.name}")
            if record.get("temporal_integrity_status") != "FIRST_SEEN_SNAPSHOT_ONLY":
                raise BLSFeedError(f"BLS observation temporal status mismatch: {snapshot_path.name}")
            if record.get("epistemic_class") != "OBSERVATION" or record.get("point_in_time_eligible") is not True:
                raise BLSFeedError(f"BLS observation epistemic/PIT status mismatch: {snapshot_path.name}")
            raw_series_id = record.get("series_id")
            if not isinstance(raw_series_id, str):
                raise BLSFeedError(f"BLS observation series_id is invalid: {snapshot_path.name}")
            series_id = raw_series_id.removeprefix("BLS_")
            spec = BLS_SERIES.get(series_id)
            if spec is None or series_id not in requested_ids:
                raise BLSFeedError(f"BLS observation series is not in snapshot request: {snapshot_path.name}")
            if (
                record.get("unit") != spec["unit"]
                or record.get("frequency") != spec["frequency"]
                or record.get("geography") != "US"
                or record.get("series_label") != spec["label"]
                or record.get("published_at") is not None
            ):
                raise BLSFeedError(f"BLS observation series metadata mismatch: {snapshot_path.name}")
            try:
                observation_date = date.fromisoformat(record["observation_date"])
                numeric_value = Decimal(str(record["value"]))
            except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
                raise BLSFeedError(f"BLS observation date/value invalid: {snapshot_path.name}") from exc
            if observation_date.day != 1 or not numeric_value.is_finite():
                raise BLSFeedError(f"BLS observation date/value invalid: {snapshot_path.name}")
            expected_source_record_id = (
                f"{series_id}:{observation_date.year}:M{observation_date.month:02d}"
            )
            if record.get("source_record_id") != expected_source_record_id:
                raise BLSFeedError(f"BLS observation source record identity mismatch: {snapshot_path.name}")
            if record.get("observation_id") != stable_observation_id(record):
                raise BLSFeedError(f"BLS observation identity mismatch: {snapshot_path.name}")
            if record.get("observation_version_id") != observation_version_id(record):
                raise BLSFeedError(f"BLS observation version identity mismatch: {snapshot_path.name}")
            if snapshot_is_known:
                version_id = record["observation_version_id"]
                existing = records_by_identity.get(version_id)
                if existing is not None and existing != record:
                    raise BLSFeedError(
                        f"Conflicting BLS records share an observation version: {version_id}"
                    )
                records_by_identity[version_id] = record

    records = sorted(records_by_identity.values(), key=lambda item: (
        item["observation_date"], item["series_id"], item["available_at"], item["observation_id"]
    ))
    return records, {
        "snapshot_count": snapshot_count,
        "payload_hashes": sorted(set(payload_hashes)),
        "observation_count": len(records),
        "snapshot_files": sorted(seen_snapshot_names),
    }
