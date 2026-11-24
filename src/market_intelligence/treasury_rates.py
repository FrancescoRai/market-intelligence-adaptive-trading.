"""Read-only adapter for the U.S. Treasury official daily interest-rate XML feed.

The feed supplies observation dates but does not expose a verified publication
timestamp in this adapter. First-seen retrieval time is retained as a safe lower
bound for system knowledge; historical publication time is never inferred.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from .macro_data import MacroObservation, sha256_bytes, stable_observation_id


SOURCE_ID = "SRC-TREASURY-DAILY-RATES-XML-2026-A"
SOURCE_NAME = "U.S. Department of the Treasury — Daily Treasury Rates XML Feed"
BASE_URL = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml"
MAX_RESPONSE_BYTES = 10 * 1024 * 1024

CURVE_FIELDS = {
    "nominal": {
        "BC_1MONTH": ("1M", "1 month"),
        "BC_1_5MONTH": ("1_5M", "1.5 months"),
        "BC_2MONTH": ("2M", "2 months"),
        "BC_3MONTH": ("3M", "3 months"),
        "BC_4MONTH": ("4M", "4 months"),
        "BC_6MONTH": ("6M", "6 months"),
        "BC_1YEAR": ("1Y", "1 year"),
        "BC_2YEAR": ("2Y", "2 years"),
        "BC_3YEAR": ("3Y", "3 years"),
        "BC_5YEAR": ("5Y", "5 years"),
        "BC_7YEAR": ("7Y", "7 years"),
        "BC_10YEAR": ("10Y", "10 years"),
        "BC_20YEAR": ("20Y", "20 years"),
        "BC_30YEAR": ("30Y", "30 years"),
    },
    "real": {
        "TC_5YEAR": ("5Y", "5-year real yield"),
        "TC_7YEAR": ("7Y", "7-year real yield"),
        "TC_10YEAR": ("10Y", "10-year real yield"),
        "TC_20YEAR": ("20Y", "20-year real yield"),
        "TC_30YEAR": ("30Y", "30-year real yield"),
    },
}
AVAILABLE_FROM_YEAR = {"nominal": 1990, "real": 2003}


class TreasuryFeedError(RuntimeError):
    """Raised when the official Treasury feed cannot be safely consumed."""


def build_feed_url(year: int, curve: str) -> str:
    if curve not in CURVE_FIELDS:
        raise ValueError(f"Unsupported Treasury curve: {curve}")
    if isinstance(year, bool) or not isinstance(year, int):
        raise ValueError("year must be an integer")
    if not AVAILABLE_FROM_YEAR[curve] <= year <= 9999:
        raise ValueError(
            f"{curve} curve is documented from {AVAILABLE_FROM_YEAR[curve]}; got {year}"
        )
    params = {
        "data": "daily_treasury_yield_curve" if curve == "nominal" else "daily_treasury_real_yield_curve",
        "field_tdr_date_value": str(year),
    }
    return f"{BASE_URL}?{urllib.parse.urlencode(params)}"


def fetch_treasury_xml(year: int, curve: str, *, timeout: float = 30.0) -> tuple[bytes, str]:
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    url = build_feed_url(year, curve)
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/atom+xml, application/xml, text/xml",
            "User-Agent": "MarketIntelligenceAdaptiveTrading/0.1 (+local research client)",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = response.read(MAX_RESPONSE_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise TreasuryFeedError(f"Treasury feed request failed: {exc}") from exc
    if len(payload) > MAX_RESPONSE_BYTES:
        raise TreasuryFeedError("Treasury feed response exceeds the 10 MiB safety limit")
    if not payload.strip():
        raise TreasuryFeedError("Treasury feed returned an empty response")
    return payload, url


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].upper()


def _properties(entry: ET.Element) -> dict[str, str | None]:
    properties: dict[str, str | None] = {}
    for element in entry.iter():
        name = _local_name(element.tag)
        if name in {"PROPERTIES", "CONTENT", "ENTRY"}:
            continue
        if len(element) > 0:
            continue
        value = (element.text or "").strip()
        null_flag = next(
            (value for key, value in element.attrib.items() if _local_name(key) == "NULL"),
            None,
        )
        properties[name] = None if (null_flag or "").casefold() == "true" or value.casefold() in {"", "null", "n/a"} else value
    return properties


def parse_treasury_rates_xml(
    payload: bytes,
    *,
    year: int,
    curve: str,
    retrieved_at: datetime,
) -> tuple[list[MacroObservation], dict]:
    if curve not in CURVE_FIELDS:
        raise ValueError(f"Unsupported Treasury curve: {curve}")
    if isinstance(year, bool) or not isinstance(year, int):
        raise ValueError("year must be an integer")
    if retrieved_at.tzinfo is None or retrieved_at.utcoffset() is None:
        raise ValueError("retrieved_at must be timezone-aware")
    retrieved_at = retrieved_at.astimezone(timezone.utc)
    if not payload or len(payload) > MAX_RESPONSE_BYTES:
        raise TreasuryFeedError("Invalid Treasury XML payload size")
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as exc:
        raise TreasuryFeedError(f"Treasury feed returned invalid XML: {exc}") from exc

    entries = [element for element in root.iter() if _local_name(element.tag) == "ENTRY"]
    if not entries:
        raise TreasuryFeedError("Treasury XML contains no feed entries")

    field_map = CURVE_FIELDS[curve]
    observations: list[MacroObservation] = []
    rows_seen = 0
    missing_by_series = {series_id: 0 for series_id, _ in field_map.values()}
    seen_dates: set[date] = set()

    for entry in entries:
        values = _properties(entry)
        raw_date = values.get("NEW_DATE") or values.get("RECORD_DATE")
        entry_updated_at_raw = next(
            ((child.text or "").strip() for child in entry if _local_name(child.tag) == "UPDATED"),
            None,
        )
        if not raw_date:
            raise TreasuryFeedError("Treasury feed entry is missing NEW_DATE")
        try:
            observation_date = date.fromisoformat(raw_date[:10])
        except ValueError as exc:
            raise TreasuryFeedError(f"Invalid Treasury observation date: {raw_date}") from exc
        if observation_date.year != year:
            raise TreasuryFeedError(
                f"Treasury feed returned out-of-year observation {observation_date}"
            )
        if observation_date in seen_dates:
            raise TreasuryFeedError(f"Duplicate Treasury observation date: {observation_date}")
        seen_dates.add(observation_date)
        rows_seen += 1

        for field_name, (series_id, label) in field_map.items():
            raw_value = values.get(field_name)
            if raw_value is None:
                missing_by_series[series_id] += 1
                continue
            try:
                numeric = Decimal(raw_value)
            except InvalidOperation as exc:
                raise TreasuryFeedError(
                    f"Invalid numeric value for {field_name} on {observation_date}: {raw_value}"
                ) from exc
            if not numeric.is_finite():
                raise TreasuryFeedError(f"Non-finite Treasury value for {field_name}")
            observations.append(MacroObservation(
                source_id=SOURCE_ID,
                source_name=SOURCE_NAME,
                source_url=build_feed_url(year, curve),
                series_id=f"TREASURY_{curve.upper()}_{series_id}",
                series_label=label,
                observation_date=observation_date,
                value=numeric,
                unit="PERCENT_PER_ANNUM",
                frequency="BUSINESS_DAILY",
                geography="US",
                retrieved_at=retrieved_at,
                available_at=retrieved_at,
                published_at=None,
                availability_basis="FIRST_OBSERVED_BY_SYSTEM",
                temporal_integrity_status="FIRST_SEEN_SNAPSHOT_ONLY",
                epistemic_class="OBSERVATION",
                raw_value=raw_value,
                source_record_id=f"{observation_date.isoformat()}:{field_name}",
                source_record_updated_at_raw=entry_updated_at_raw,
                notes=(
                    "Official Treasury observation date; exact publication timestamp not supplied by this feed.",
                    "The Atom entry updated field is preserved as raw metadata and is not interpreted as publication time.",
                    "First-seen retrieval timestamp is a lower bound for system availability, not the original release time.",
                    "Not eligible for historical replay before retrieved_at.",
                ),
            ))

    if not observations:
        raise TreasuryFeedError("Treasury feed contained no usable rate observations")
    metadata = {
        "source_id": SOURCE_ID,
        "source_name": SOURCE_NAME,
        "source_url": build_feed_url(year, curve),
        "curve": curve,
        "year": year,
        "retrieved_at": retrieved_at.isoformat(),
        "feed_updated_at_raw": next(
            ((child.text or "").strip() for child in root if _local_name(child.tag) == "UPDATED"),
            None,
        ),
        "rows_seen": rows_seen,
        "observations_written": len(observations),
        "missing_values_by_series": missing_by_series,
        "publication_timestamp_available": False,
        "vintage_history_available": False,
        "historical_point_in_time_status": "NOT_RECONSTRUCTABLE_FROM_THIS_FEED_ALONE",
        "payload_sha256": sha256_bytes(payload),
    }
    return observations, metadata


def load_treasury_snapshots(
    root: Path,
    *,
    as_of: str | datetime | None = None,
) -> tuple[list[dict], dict]:
    """Load verified Treasury snapshots known by an optional point-in-time cutoff."""
    from .macro_data import MACRO_OBSERVATION_SCHEMA_VERSION, stable_observation_id

    if as_of is None:
        cutoff = None
    elif isinstance(as_of, str):
        cutoff = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
    else:
        cutoff = as_of
    if cutoff is not None:
        if cutoff.tzinfo is None or cutoff.utcoffset() is None:
            raise ValueError("Treasury snapshot cutoff must be timezone-aware")
        cutoff = cutoff.astimezone(timezone.utc)

    root = Path(root)
    snapshot_paths = sorted(root.rglob("snapshot-*.json")) if root.exists() else []
    records: list[dict] = []
    verified_snapshots = 0
    for snapshot_path in snapshot_paths:
        try:
            snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise TreasuryFeedError(f"Cannot read Treasury snapshot {snapshot_path}: {exc}") from exc
        if not isinstance(snapshot, dict) or snapshot.get("schema_version") != "treasury-rates-snapshot/0.1.0":
            raise TreasuryFeedError(f"Unsupported Treasury snapshot schema: {snapshot_path}")
        metadata = snapshot.get("metadata")
        raw_name = snapshot.get("raw_payload_file")
        observations = snapshot.get("observations")
        if not isinstance(metadata, dict) or not isinstance(observations, list):
            raise TreasuryFeedError(f"Malformed Treasury snapshot: {snapshot_path}")
        if metadata.get("source_id") != SOURCE_ID or metadata.get("curve") not in CURVE_FIELDS:
            raise TreasuryFeedError(f"Invalid Treasury snapshot source metadata: {snapshot_path}")
        if (
            isinstance(metadata.get("year"), bool)
            or not isinstance(metadata.get("year"), int)
        ):
            raise TreasuryFeedError(f"Invalid Treasury snapshot year: {snapshot_path}")
        try:
            retrieved_at = datetime.fromisoformat(
                str(metadata["retrieved_at"]).replace("Z", "+00:00")
            )
        except (KeyError, ValueError) as exc:
            raise TreasuryFeedError(f"Invalid Treasury snapshot retrieval time: {snapshot_path}") from exc
        if retrieved_at.tzinfo is None or retrieved_at.utcoffset() is None:
            raise TreasuryFeedError(f"Naive Treasury snapshot retrieval time: {snapshot_path}")
        retrieved_at = retrieved_at.astimezone(timezone.utc)
        snapshot_is_known = cutoff is None or retrieved_at <= cutoff
        if (
            not isinstance(raw_name, str)
            or Path(raw_name).name != raw_name
            or "/" in raw_name
            or "\\" in raw_name
        ):
            raise TreasuryFeedError(f"Unsafe raw payload reference in {snapshot_path}")
        raw_path = snapshot_path.parent / raw_name
        if raw_path.is_symlink():
            raise TreasuryFeedError(f"Raw payload reference cannot be a symlink: {raw_path}")
        try:
            raw_payload = raw_path.read_bytes()
        except OSError as exc:
            raise TreasuryFeedError(f"Missing Treasury raw payload {raw_path}: {exc}") from exc
        expected_hash = metadata.get("payload_sha256")
        if not isinstance(expected_hash, str) or sha256_bytes(raw_payload) != expected_hash:
            raise TreasuryFeedError(f"Treasury raw payload hash mismatch: {raw_path}")
        expected_observations, expected_metadata = parse_treasury_rates_xml(
            raw_payload,
            year=metadata["year"],
            curve=str(metadata["curve"]),
            retrieved_at=retrieved_at,
        )
        expected_records = []
        for expected_observation in expected_observations:
            expected_record = expected_observation.to_record()
            expected_record["observation_id"] = stable_observation_id(expected_record)
            expected_records.append(expected_record)
        if expected_metadata != metadata or expected_records != observations:
            raise TreasuryFeedError(
                f"Treasury normalized snapshot does not match raw XML: {snapshot_path}"
            )

        for record in observations:
            if not isinstance(record, dict):
                raise TreasuryFeedError(f"Invalid observation in {snapshot_path}")
            if record.get("schema_version") != MACRO_OBSERVATION_SCHEMA_VERSION:
                raise TreasuryFeedError(f"Unsupported macro observation schema in {snapshot_path}")
            if record.get("source_id") != SOURCE_ID:
                raise TreasuryFeedError(f"Unexpected source ID in {snapshot_path}")
            if metadata.get("source_url") != build_feed_url(
                metadata["year"], str(metadata.get("curve"))
            ):
                raise TreasuryFeedError(f"Unrecognized Treasury source URL in {snapshot_path}")
            if record.get("source_url") != metadata.get("source_url"):
                raise TreasuryFeedError(f"Source URL mismatch in {snapshot_path}")
            if record.get("available_at") != metadata.get("retrieved_at"):
                raise TreasuryFeedError(f"First-seen availability mismatch in {snapshot_path}")
            if record.get("retrieved_at") != metadata.get("retrieved_at"):
                raise TreasuryFeedError(f"Retrieval timestamp mismatch in {snapshot_path}")
            observation_date = record.get("observation_date")
            if not isinstance(observation_date, str):
                raise TreasuryFeedError(f"Invalid observation date in {snapshot_path}")
            try:
                observation_year = date.fromisoformat(observation_date).year
            except ValueError as exc:
                raise TreasuryFeedError(f"Invalid observation date in {snapshot_path}") from exc
            if observation_year != metadata.get("year"):
                raise TreasuryFeedError(f"Observation year mismatch in {snapshot_path}")
            expected_prefix = "TREASURY_NOMINAL_" if metadata.get("curve") == "nominal" else "TREASURY_REAL_"
            if not str(record.get("series_id", "")).startswith(expected_prefix):
                raise TreasuryFeedError(f"Series/curve mismatch in {snapshot_path}")
            if (
                record.get("temporal_integrity_status") != "FIRST_SEEN_SNAPSHOT_ONLY"
                or record.get("availability_basis") != "FIRST_OBSERVED_BY_SYSTEM"
                or record.get("published_at") is not None
                or record.get("point_in_time_eligible") is not True
                or record.get("epistemic_class") != "OBSERVATION"
            ):
                raise TreasuryFeedError(f"Unexpected temporal/epistemic status in {snapshot_path}")
            if record.get("observation_id") != stable_observation_id(record):
                raise TreasuryFeedError(f"Observation identity mismatch in {snapshot_path}")
            if snapshot_is_known:
                records.append(record)
        if snapshot_is_known:
            verified_snapshots += 1

    return records, {
        "snapshot_count": verified_snapshots,
        "observation_record_count": len(records),
        "as_of": cutoff.isoformat() if cutoff is not None else None,
        "snapshot_root": str(root),
        "raw_payload_hashes_verified": bool(verified_snapshots),
    }


def write_treasury_snapshot(
    payload: bytes,
    observations: list[MacroObservation],
    metadata: dict,
    output_dir: Path,
) -> tuple[Path, Path]:
    """Persist immutable raw XML and normalized JSON snapshot using atomic replace."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.fromisoformat(metadata["retrieved_at"]).astimezone(timezone.utc)
    file_stamp = stamp.strftime("%Y%m%dT%H%M%S.%fZ")
    raw_path = output_dir / f"raw-{file_stamp}.xml"
    snapshot_path = output_dir / f"snapshot-{file_stamp}.json"
    if raw_path.exists() or snapshot_path.exists():
        raise FileExistsError("Treasury snapshot timestamp collision; refusing to overwrite")

    records = []
    for observation in observations:
        record = observation.to_record()
        record["observation_id"] = stable_observation_id(record)
        records.append(record)

    snapshot = {
        "schema_version": "treasury-rates-snapshot/0.1.0",
        "metadata": metadata,
        "raw_payload_file": raw_path.name,
        "observations": records,
    }
    raw_temp = raw_path.with_suffix(raw_path.suffix + ".tmp")
    snapshot_temp = snapshot_path.with_suffix(snapshot_path.suffix + ".tmp")
    try:
        raw_temp.write_bytes(payload)
        snapshot_temp.write_text(
            json.dumps(snapshot, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        os.replace(raw_temp, raw_path)
        os.replace(snapshot_temp, snapshot_path)
    except Exception:
        raw_temp.unlink(missing_ok=True)
        snapshot_temp.unlink(missing_ok=True)
        raw_path.unlink(missing_ok=True)
        snapshot_path.unlink(missing_ok=True)
        raise
    return raw_path, snapshot_path
