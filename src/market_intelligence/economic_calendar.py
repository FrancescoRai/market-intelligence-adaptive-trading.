"""Point-in-time snapshots of official BLS economic release schedules.

The schedule timestamp is a planned publication time, not proof of actual
publication. System availability is the first retrieval of each schedule
version. All supported BLS schedule pages state Eastern Time semantics.
"""
from __future__ import annotations

from datetime import datetime, time, timezone
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from zoneinfo import ZoneInfo
import hashlib
import json
import os
import re
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


SOURCE_ID = "SRC-BLS-RELEASE-SCHEDULE-HTML-2026-A"
SOURCE_NAME = "U.S. Bureau of Labor Statistics — Release Schedule"
SCHEMA_VERSION = "economic-release-event/0.1.0"
SNAPSHOT_SCHEMA_VERSION = "bls-release-calendar-snapshot/0.1.0"
EASTERN_TZ = ZoneInfo("America/New_York")
MAX_RESPONSE_BYTES = 2 * 1024 * 1024

BLS_RELEASES = {
    "CPI": {
        "url": "https://www.bls.gov/schedule/news_release/cpi.htm",
        "title": "Consumer Price Index",
        "event_code": "BLS_CPI",
        "expected_time": "08:30 AM",
    },
    "EMPLOYMENT_SITUATION": {
        "url": "https://www.bls.gov/schedule/news_release/empSit.htm",
        "title": "Employment Situation",
        "event_code": "BLS_EMPLOYMENT_SITUATION",
        "expected_time": "08:30 AM",
    },
}


class ReleaseCalendarError(RuntimeError):
    """Raised when an official release schedule cannot be parsed safely."""


class _ScheduleTableParser(HTMLParser):
    """Collect simple HTML table rows without external parser dependencies."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[str]] = []
        self._in_row = False
        self._in_cell = False
        self._row: list[str] = []
        self._cell: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag == "tr":
            self._in_row = True
            self._row = []
        elif tag in {"td", "th"} and self._in_row:
            self._in_cell = True
            self._cell = []

    def handle_data(self, data: str) -> None:
        if self._in_cell:
            self._cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"td", "th"} and self._in_cell:
            value = " ".join(" ".join(self._cell).split())
            self._row.append(value)
            self._cell = []
            self._in_cell = False
        elif tag == "tr" and self._in_row:
            if self._row:
                self.rows.append(self._row)
            self._row = []
            self._in_row = False
            self._in_cell = False


def _utc(value: datetime, field_name: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must be timezone-aware")
    return value.astimezone(timezone.utc)


_MONTH_NUMBERS = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}


def _month_number(value: str) -> int:
    key = value.strip().rstrip(".").casefold()
    try:
        return _MONTH_NUMBERS[key]
    except KeyError as exc:
        raise ReleaseCalendarError(f"Unsupported English month name: {value!r}") from exc


def _parse_reference_period(value: str) -> str:
    match = re.fullmatch(r"([A-Za-z]+)\s+(\d{4})", value.strip())
    if not match:
        raise ReleaseCalendarError(f"Invalid BLS reference month: {value!r}")
    month = _month_number(match.group(1))
    year = int(match.group(2))
    try:
        return datetime(year, month, 1).strftime("%Y-%m")
    except ValueError as exc:
        raise ReleaseCalendarError(f"Invalid BLS reference month: {value!r}") from exc


def _parse_release_date(value: str):
    match = re.fullmatch(
        r"([A-Za-z]{3,9})\.?\s+(\d{1,2}),\s*(\d{4})",
        value.strip(),
    )
    if not match:
        raise ReleaseCalendarError(f"Invalid BLS release date: {value!r}")
    month = _month_number(match.group(1))
    day = int(match.group(2))
    year = int(match.group(3))
    try:
        return datetime(year, month, day).date()
    except ValueError as exc:
        raise ReleaseCalendarError(f"Invalid BLS release date: {value!r}") from exc


def _parse_release_time(value: str) -> time:
    match = re.fullmatch(
        r"(\d{1,2})(?::(\d{2}))?\s*(AM|PM)",
        " ".join(value.strip().upper().split()),
    )
    if not match:
        raise ReleaseCalendarError(f"Invalid BLS release time: {value!r}")
    hour = int(match.group(1))
    minute = int(match.group(2) or "0")
    meridiem = match.group(3)
    if not 1 <= hour <= 12 or not 0 <= minute <= 59:
        raise ReleaseCalendarError(f"Invalid BLS release time: {value!r}")
    hour = hour % 12 + (12 if meridiem == "PM" else 0)
    return time(hour, minute)


def _event_id(event_code: str, reference_period: str) -> str:
    return f"{event_code}:{reference_period}"


def _version_id(event_id: str, scheduled_at: str, available_at: str) -> str:
    payload = f"{event_id}:{scheduled_at}:{available_at}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def parse_bls_release_schedule(
    payload: bytes,
    *,
    release_type: str,
    retrieved_at: datetime,
    source_url: str | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Parse one allowlisted BLS release schedule page into versioned events."""
    if release_type not in BLS_RELEASES:
        raise ValueError(f"Unsupported BLS release type: {release_type}")
    retrieved = _utc(retrieved_at, "retrieved_at")
    spec = BLS_RELEASES[release_type]
    canonical_url = source_url or spec["url"]
    parsed_url = urllib.parse.urlparse(canonical_url)
    if parsed_url.scheme != "https" or parsed_url.hostname != "www.bls.gov":
        raise ReleaseCalendarError("BLS schedule URL must use the allowlisted HTTPS host")
    if parsed_url.path != urllib.parse.urlparse(spec["url"]).path:
        raise ReleaseCalendarError("BLS schedule URL path does not match release type")
    if not payload or len(payload) > MAX_RESPONSE_BYTES:
        raise ReleaseCalendarError("Invalid BLS schedule payload size")
    try:
        html = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ReleaseCalendarError("BLS schedule page is not UTF-8") from exc

    parser = _ScheduleTableParser()
    parser.feed(html)
    parser.close()
    rows = []
    header_seen = False
    seen_periods: set[str] = set()
    for cells in parser.rows:
        normalized_cells = [" ".join(cell.split()) for cell in cells]
        lowered = [cell.casefold() for cell in normalized_cells]
        if lowered[:3] == ["reference month", "release date", "release time"]:
            header_seen = True
            continue
        if not header_seen or len(normalized_cells) < 3:
            continue
        reference_period = _parse_reference_period(normalized_cells[0])
        release_date = _parse_release_date(normalized_cells[1])
        release_time = _parse_release_time(normalized_cells[2])
        if (release_time.hour, release_time.minute) != (8, 30):
            raise ReleaseCalendarError(
                f"Unexpected {release_type} release time {normalized_cells[2]!r}; "
                f"expected {spec['expected_time']} Eastern Time"
            )
        if reference_period in seen_periods:
            raise ReleaseCalendarError(f"Duplicate BLS reference period: {reference_period}")
        seen_periods.add(reference_period)
        local_naive = datetime.combine(release_date, release_time)
        scheduled_local = local_naive.replace(tzinfo=EASTERN_TZ)
        scheduled_utc = scheduled_local.astimezone(timezone.utc)
        event_id = _event_id(spec["event_code"], reference_period)
        event = {
            "schema_version": SCHEMA_VERSION,
            "event_id": event_id,
            "event_version_id": _version_id(
                event_id, scheduled_utc.isoformat(), retrieved.isoformat()
            ),
            "source_id": SOURCE_ID,
            "source_name": SOURCE_NAME,
            "event_code": spec["event_code"],
            "event_title": spec["title"],
            "provider": "BLS",
            "reference_period": reference_period,
            "scheduled_local": local_naive.isoformat(),
            "scheduled_timezone": "America/New_York",
            "scheduled_at": scheduled_utc.isoformat(),
            "schedule_source_url": canonical_url,
            "retrieved_at": retrieved.isoformat(),
            "available_at": retrieved.isoformat(),
            "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
            "epistemic_class": "OBSERVATION",
            "event_status": "SCHEDULED",
            "actual_published_at": None,
            "actual_release_verified": False,
            "notes": [
                "Scheduled release time is published by BLS in Eastern Time.",
                "This record is a schedule observation, not confirmation that the release occurred.",
                "Schedule changes are represented as separate first-seen event versions.",
            ],
        }
        rows.append(event)

    if not header_seen:
        raise ReleaseCalendarError("BLS release schedule table header was not found")
    if not rows:
        raise ReleaseCalendarError("BLS release schedule contains no supported event rows")
    rows.sort(key=lambda item: (item["scheduled_at"], item["event_id"]))
    return rows, {
        "source_id": SOURCE_ID,
        "release_type": release_type,
        "source_url": canonical_url,
        "retrieved_at": retrieved.isoformat(),
        "rows_seen": len(rows),
        "timezone": "America/New_York",
        "schedule_time_semantics": "EASTERN_TIME",
    }


def fetch_bls_release_schedule(
    release_type: str,
    *,
    timeout: float = 30.0,
) -> tuple[bytes, str]:
    if release_type not in BLS_RELEASES:
        raise ValueError(f"Unsupported BLS release type: {release_type}")
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    url = BLS_RELEASES[release_type]["url"]
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "text/html,application/xhtml+xml",
            "User-Agent": "MarketIntelligenceAdaptiveTrading/0.1 (+https://github.com/FrancescoRai/market-intelligence-adaptive-trading.)",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            final_url = response.geturl()
            payload = response.read(MAX_RESPONSE_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ReleaseCalendarError(f"BLS release schedule request failed: {exc}") from exc
    final = urllib.parse.urlparse(final_url)
    if final.scheme != "https" or final.hostname != "www.bls.gov":
        raise ReleaseCalendarError("BLS schedule redirected outside the allowlisted host")
    if len(payload) > MAX_RESPONSE_BYTES:
        raise ReleaseCalendarError("BLS schedule response exceeds the 2 MiB safety limit")
    if not payload.strip():
        raise ReleaseCalendarError("BLS schedule response is empty")
    return payload, final_url


def write_bls_release_snapshot(
    payload: bytes,
    events: list[dict[str, Any]],
    metadata: dict[str, Any],
    root: Path,
) -> tuple[Path, Path]:
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    if root.is_symlink():
        raise ReleaseCalendarError("BLS release calendar snapshot root cannot be a symlink")
    retrieved = datetime.fromisoformat(metadata["retrieved_at"].replace("Z", "+00:00"))
    raw_hash = hashlib.sha256(payload).hexdigest()
    stamp = retrieved.strftime("%Y%m%dT%H%M%S%fZ")
    raw_name = f"raw-{metadata['release_type'].lower()}-{stamp}-{raw_hash[:12]}.html"
    snapshot_name = f"snapshot-{metadata['release_type'].lower()}-{stamp}-{raw_hash[:12]}.json"
    raw_path = root / raw_name
    snapshot_path = root / snapshot_name
    if raw_path.exists() or snapshot_path.exists():
        raise ReleaseCalendarError("BLS release calendar snapshot already exists")

    snapshot = {
        "schema_version": SNAPSHOT_SCHEMA_VERSION,
        "source_id": SOURCE_ID,
        "release_type": metadata["release_type"],
        "source_url": metadata["source_url"],
        "retrieved_at": metadata["retrieved_at"],
        "raw_filename": raw_name,
        "raw_sha256": raw_hash,
        "metadata": metadata,
        "events": events,
    }
    raw_temp = snapshot_temp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", dir=root, prefix=".bls-release-raw-", delete=False
        ) as handle:
            raw_temp = Path(handle.name)
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=root,
            prefix=".bls-release-snapshot-", delete=False,
        ) as handle:
            snapshot_temp = Path(handle.name)
            json.dump(snapshot, handle, indent=2, ensure_ascii=False, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(raw_temp, raw_path)
        raw_temp = None
        os.replace(snapshot_temp, snapshot_path)
        snapshot_temp = None
    finally:
        for temporary in (raw_temp, snapshot_temp):
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return raw_path, snapshot_path


def load_bls_release_snapshots(
    root: Path,
    *,
    as_of: str | datetime | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Verify raw-to-normalized snapshots and return versions known by cutoff."""
    if as_of is None:
        cutoff = None
    elif isinstance(as_of, str):
        cutoff = datetime.fromisoformat(as_of.replace("Z", "+00:00"))
    else:
        cutoff = as_of
    if cutoff is not None:
        cutoff = _utc(cutoff, "as_of")
    root = Path(root)
    if root.is_symlink():
        raise ReleaseCalendarError("BLS release calendar snapshot root cannot be a symlink")
    if not root.exists():
        return [], {"snapshot_count": 0, "event_version_count": 0, "raw_payload_hashes": []}
    if not root.is_dir():
        raise ReleaseCalendarError("BLS release calendar snapshot root must be a directory")
    root_resolved = root.resolve()
    by_version: dict[str, dict[str, Any]] = {}
    last_schedule_by_event: dict[str, str] = {}
    latest_snapshot_events_by_type: dict[str, list[dict[str, Any]]] = {}
    last_snapshot_time_by_type: dict[str, datetime] = {}
    snapshot_count = 0
    hashes = []
    names = []
    schedule_snapshots = []
    for snapshot_path in sorted(root.glob("snapshot-*.json")):
        if snapshot_path.is_symlink() or not snapshot_path.is_file():
            raise ReleaseCalendarError(f"Unsafe BLS release snapshot path: {snapshot_path}")
        try:
            snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ReleaseCalendarError(f"Invalid BLS release snapshot: {snapshot_path}") from exc
        if not isinstance(snapshot, dict) or snapshot.get("schema_version") != SNAPSHOT_SCHEMA_VERSION:
            raise ReleaseCalendarError(f"Unsupported BLS release snapshot schema: {snapshot_path}")
        if snapshot.get("source_id") != SOURCE_ID:
            raise ReleaseCalendarError(f"BLS release source identity mismatch: {snapshot_path}")
        release_type = snapshot.get("release_type")
        if not isinstance(release_type, str) or release_type not in BLS_RELEASES:
            raise ReleaseCalendarError(f"Unknown BLS release type: {snapshot_path}")
        source_url = snapshot.get("source_url")
        if not isinstance(source_url, str) or source_url != BLS_RELEASES[release_type]["url"]:
            raise ReleaseCalendarError(f"BLS release source URL mismatch: {snapshot_path}")
        retrieved_raw = snapshot.get("retrieved_at")
        if not isinstance(retrieved_raw, str):
            raise ReleaseCalendarError(f"BLS release retrieval timestamp missing: {snapshot_path}")
        try:
            retrieved_at = _utc(
                datetime.fromisoformat(retrieved_raw.replace("Z", "+00:00")),
                "snapshot retrieved_at",
            )
        except ValueError as exc:
            raise ReleaseCalendarError(
                f"BLS release retrieval timestamp invalid: {snapshot_path}"
            ) from exc
        raw_filename = snapshot.get("raw_filename")
        if (
            not isinstance(raw_filename, str)
            or PurePosixPath(raw_filename).name != raw_filename
            or Path(raw_filename).name != raw_filename
            or not raw_filename.startswith(f"raw-{release_type.lower()}-")
            or not raw_filename.endswith(".html")
        ):
            raise ReleaseCalendarError(f"Unsafe BLS release raw filename: {snapshot_path}")
        raw_path = root / raw_filename
        if raw_path.is_symlink() or not raw_path.is_file() or raw_path.resolve().parent != root_resolved:
            raise ReleaseCalendarError(f"Missing or unsafe BLS release raw payload: {snapshot_path}")
        raw_payload = raw_path.read_bytes()
        raw_hash = hashlib.sha256(raw_payload).hexdigest()
        if raw_hash != snapshot.get("raw_sha256"):
            raise ReleaseCalendarError(f"BLS release raw payload hash mismatch: {snapshot_path}")
        stamp = retrieved_at.strftime("%Y%m%dT%H%M%S%fZ")
        expected_snapshot_name = (
            f"snapshot-{release_type.lower()}-{stamp}-{raw_hash[:12]}.json"
        )
        expected_raw_filename = (
            f"raw-{release_type.lower()}-{stamp}-{raw_hash[:12]}.html"
        )
        if snapshot_path.name != expected_snapshot_name or raw_filename != expected_raw_filename:
            raise ReleaseCalendarError(
                f"BLS release snapshot filename does not match its retrieval/hash: {snapshot_path}"
            )
        metadata = snapshot.get("metadata")
        events = snapshot.get("events")
        if not isinstance(metadata, dict) or not isinstance(events, list):
            raise ReleaseCalendarError(f"BLS release snapshot structure invalid: {snapshot_path}")
        expected_events, expected_metadata = parse_bls_release_schedule(
            raw_payload,
            release_type=release_type,
            retrieved_at=retrieved_at,
            source_url=source_url,
        )
        if metadata != expected_metadata or events != expected_events:
            raise ReleaseCalendarError(
                f"BLS release normalized snapshot does not match raw HTML: {snapshot_path}"
            )
        if snapshot.get("retrieved_at") != retrieved_at.isoformat():
            raise ReleaseCalendarError(f"BLS release retrieval timestamp mismatch: {snapshot_path}")
        snapshot_is_known = cutoff is None or retrieved_at <= cutoff
        if snapshot_is_known:
            previous_retrieval = last_snapshot_time_by_type.get(release_type)
            if previous_retrieval is not None and retrieved_at <= previous_retrieval:
                raise ReleaseCalendarError(
                    f"Ambiguous BLS schedule snapshot ordering for {release_type}"
                )
            last_snapshot_time_by_type[release_type] = retrieved_at
            snapshot_count += 1
            hashes.append(raw_hash)
            names.append(snapshot_path.name)
            latest_snapshot_events_by_type[release_type] = events
            schedule_snapshots.append({
                "release_type": release_type,
                "retrieved_at": retrieved_at.isoformat(),
                "source_url": source_url,
                "snapshot_file": snapshot_path.name,
                "raw_sha256": raw_hash,
                "events": events,
            })
            for event in events:
                event_id = event["event_id"]
                scheduled_at = event["scheduled_at"]
                # Repeated snapshots of an unchanged schedule are provenance
                # refreshes, not new event revisions. A later reversion after
                # an intervening change remains a distinct first-seen version.
                if last_schedule_by_event.get(event_id) == scheduled_at:
                    continue
                last_schedule_by_event[event_id] = scheduled_at
                version_id = event["event_version_id"]
                existing = by_version.get(version_id)
                if existing is not None and existing != event:
                    raise ReleaseCalendarError("Conflicting BLS release event versions")
                by_version[version_id] = event

    result = sorted(by_version.values(), key=lambda item: (
        item["scheduled_at"], item["event_id"], item["available_at"]
    ))
    return result, {
        "snapshot_count": snapshot_count,
        "event_version_count": len(result),
        "raw_payload_hashes": sorted(set(hashes)),
        "snapshot_files": sorted(names),
        "schedule_snapshots": sorted(
            schedule_snapshots,
            key=lambda item: (item["retrieved_at"], item["release_type"]),
        ),
        "current_schedule_events": sorted(
            (
                event
                for event_list in latest_snapshot_events_by_type.values()
                for event in event_list
            ),
            key=lambda item: (item["scheduled_at"], item["event_id"]),
        ),
        "as_of": cutoff.isoformat() if cutoff is not None else None,
    }
