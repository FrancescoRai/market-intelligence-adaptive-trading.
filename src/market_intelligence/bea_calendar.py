"""Point-in-time snapshots of the official BEA release schedule."""
from __future__ import annotations

from datetime import datetime, time, timezone
from html.parser import HTMLParser
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json
import os
import tempfile
import urllib.error
import urllib.parse
import urllib.request

from .economic_calendar import ReleaseCalendarError, _utc, _version_id

SOURCE_ID = "SRC-BEA-RELEASE-SCHEDULE-HTML-2026-A"
SOURCE_NAME = "U.S. Bureau of Economic Analysis — Release Schedule"
SOURCE_URL = "https://www.bea.gov/news/schedule"
SCHEMA_VERSION = "bea-release-calendar-snapshot/0.1.0"
EASTERN_TZ = ZoneInfo("America/New_York")
MAX_RESPONSE_BYTES = 2 * 1024 * 1024


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.year = None
        self.rows = []
        self.row = None
        self.cell = None
        self.cells = []
        self.capture = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set((attrs.get("class") or "").split())
        if tag == "th":
            self.capture = "year"
            self.text = []
        elif tag == "tr":
            self.row = {"date": [], "time": [], "type": [], "title": []}
            self.cells = []
        elif tag == "td" and self.row is not None:
            self.cell = "date" if "scheduled-date" in classes else "title" if "release-title" in classes else "type"
        elif tag == "div" and self.cell == "date" and "release-date" in classes:
            self.capture = "date"
            self.text = []
        elif tag == "small" and self.cell == "date":
            self.capture = "time"
            self.text = []
        elif tag == "span" and self.cell == "type":
            self.capture = "type"
            self.text = []
        elif self.cell == "title" and tag not in {"td", "div"}:
            return

    def handle_data(self, data):
        if self.capture:
            self.text.append(data)
        elif self.cell == "title" and self.row is not None:
            self.row["title"].append(data)

    def handle_endtag(self, tag):
        if tag in {"th", "div", "small", "span"} and self.capture:
            value = " ".join(" ".join(self.text).split())
            if self.capture == "year":
                import re
                match = re.search(r"\b(20\d{2})\b", value)
                if match:
                    self.year = int(match.group(1))
            elif self.row is not None and self.capture in self.row:
                self.row[self.capture].append(value)
            self.capture = None
            self.text = []
        elif tag == "td":
            self.cell = None
        elif tag == "tr" and self.row is not None:
            date = " ".join(self.row["date"]).strip()
            time_value = " ".join(self.row["time"]).strip()
            title = " ".join(" ".join(self.row["title"]).split())
            kind = "".join(self.row["type"]).strip()
            if date or time_value or title:
                self.rows.append((date, time_value, kind, title))
            self.row = None


def _parse_date(value: str, year: int):
    from datetime import date
    import re
    match = re.fullmatch(r"([A-Za-z]+)\s+(\d{1,2})", value.strip())
    if not match:
        raise ReleaseCalendarError(f"Invalid BEA scheduled date: {value!r}")
    try:
        return date(year, datetime.strptime(match.group(1), "%B").month, int(match.group(2)))
    except ValueError as exc:
        raise ReleaseCalendarError(f"Invalid BEA scheduled date: {value!r}") from exc


def _parse_time(value: str) -> time:
    import re
    match = re.fullmatch(r"(\d{1,2}):(\d{2})\s*(AM|PM)", " ".join(value.upper().split()))
    if not match:
        raise ReleaseCalendarError(f"Invalid BEA scheduled time: {value!r}")
    hour, minute = int(match.group(1)), int(match.group(2))
    if not 1 <= hour <= 12 or minute > 59:
        raise ReleaseCalendarError(f"Invalid BEA scheduled time: {value!r}")
    return time(hour % 12 + (12 if match.group(3) == "PM" else 0), minute)


def parse_bea_release_schedule(payload: bytes, *, retrieved_at: datetime, source_url: str = SOURCE_URL):
    retrieved = _utc(retrieved_at, "retrieved_at")
    parsed_url = urllib.parse.urlparse(source_url)
    if parsed_url.scheme != "https" or parsed_url.hostname != "www.bea.gov" or parsed_url.path != "/news/schedule":
        raise ReleaseCalendarError("BEA schedule URL is not the allowlisted official endpoint")
    if not payload or len(payload) > MAX_RESPONSE_BYTES:
        raise ReleaseCalendarError("Invalid BEA schedule payload size")
    try:
        html = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ReleaseCalendarError("BEA schedule page is not UTF-8") from exc
    parser = _Parser()
    parser.feed(html)
    parser.close()
    if parser.year is None or not parser.rows:
        raise ReleaseCalendarError("BEA release schedule year or event rows were not found")
    events, seen = [], set()
    for date_text, time_text, kind, title in parser.rows:
        if not date_text and not title:
            continue
        if not date_text or not time_text or not title:
            raise ReleaseCalendarError("BEA schedule row is missing date, time or title")
        event_date = _parse_date(date_text, parser.year)
        event_time = _parse_time(time_text)
        key = (event_date.isoformat(), title)
        if key in seen:
            raise ReleaseCalendarError(f"Duplicate BEA schedule event: {key}")
        seen.add(key)
        local = datetime.combine(event_date, event_time)
        scheduled = local.replace(tzinfo=EASTERN_TZ).astimezone(timezone.utc)
        digest = hashlib.sha256((title.casefold()).encode("utf-8")).hexdigest()[:16]
        event_id = f"BEA:{event_date.isoformat()}:{digest}"
        events.append({
            "schema_version": "economic-release-event/0.1.0",
            "event_id": event_id,
            "event_version_id": _version_id(event_id, scheduled.isoformat(), retrieved.isoformat()),
            "source_id": SOURCE_ID,
            "source_name": SOURCE_NAME,
            "event_code": "BEA_SCHEDULED_RELEASE",
            "event_title": title,
            "provider": "BEA",
            "release_kind": kind or None,
            "reference_period": None,
            "scheduled_local": local.isoformat(),
            "scheduled_timezone": "America/New_York",
            "scheduled_at": scheduled.isoformat(),
            "schedule_source_url": source_url,
            "retrieved_at": retrieved.isoformat(),
            "available_at": retrieved.isoformat(),
            "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
            "epistemic_class": "OBSERVATION",
            "event_status": "SCHEDULED",
            "actual_published_at": None,
            "actual_release_verified": False,
        })
    if not events:
        raise ReleaseCalendarError("BEA release schedule contains no supported event rows")
    events.sort(key=lambda e: (e["scheduled_at"], e["event_id"]))
    return events, {"source_id": SOURCE_ID, "source_url": source_url, "retrieved_at": retrieved.isoformat(),
                    "rows_seen": len(events), "schedule_year": parser.year, "timezone": "America/New_York"}


def fetch_bea_release_schedule(*, timeout=30.0):
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    request = urllib.request.Request(SOURCE_URL, headers={"Accept": "text/html", "User-Agent": "MIATS/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            url, payload = response.geturl(), response.read(MAX_RESPONSE_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ReleaseCalendarError(f"BEA schedule request failed: {exc}") from exc
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "www.bea.gov" or parsed.path != "/news/schedule":
        raise ReleaseCalendarError("BEA schedule redirected outside the allowlisted endpoint")
    if len(payload) > MAX_RESPONSE_BYTES:
        raise ReleaseCalendarError("BEA schedule response exceeds the 2 MiB safety limit")
    return payload, url


def write_bea_release_snapshot(payload: bytes, events: list[dict], metadata: dict, root: Path):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    if root.is_symlink():
        raise ReleaseCalendarError("BEA calendar snapshot root cannot be a symlink")
    digest = hashlib.sha256(payload).hexdigest()
    retrieved = datetime.fromisoformat(metadata["retrieved_at"])
    stamp = retrieved.strftime("%Y%m%dT%H%M%S%fZ")
    raw_name, snap_name = f"raw-{stamp}-{digest[:12]}.html", f"snapshot-{stamp}-{digest[:12]}.json"
    raw_path, snap_path = root / raw_name, root / snap_name
    if raw_path.exists() or snap_path.exists():
        raise ReleaseCalendarError("BEA schedule snapshot already exists")
    snapshot = {"schema_version": SCHEMA_VERSION, "source_id": SOURCE_ID,
        "source_url": metadata["source_url"], "retrieved_at": metadata["retrieved_at"],
        "raw_filename": raw_name, "raw_sha256": digest, "metadata": metadata, "events": events}
    raw_temp = snap_temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=root, prefix=".bea-raw-", delete=False) as handle:
            raw_temp = Path(handle.name)
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=root,
                prefix=".bea-snapshot-", delete=False) as handle:
            snap_temp = Path(handle.name)
            json.dump(snapshot, handle, indent=2, ensure_ascii=False, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(raw_temp, raw_path)
        raw_temp = None
        os.replace(snap_temp, snap_path)
        snap_temp = None
    finally:
        for temporary in (raw_temp, snap_temp):
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return raw_path, snap_path


def load_bea_release_snapshots(root: Path, *, as_of: str | datetime | None = None):
    cutoff = None if as_of is None else _utc(datetime.fromisoformat(as_of.replace("Z", "+00:00")) if isinstance(as_of, str) else as_of, "as_of")
    root = Path(root)
    if root.is_symlink():
        raise ReleaseCalendarError("BEA calendar snapshot root cannot be a symlink")
    if not root.exists():
        return [], {"snapshot_count": 0, "event_version_count": 0, "current_schedule_events": []}
    result, current, files, hashes = {}, [], [], []
    last_schedule_by_event = {}
    last_seen = None
    for path in sorted(root.glob("snapshot-*.json")):
        if path.is_symlink() or not path.is_file():
            raise ReleaseCalendarError(f"Unsafe BEA snapshot path: {path}")
        snapshot = json.loads(path.read_text(encoding="utf-8"))
        if snapshot.get("schema_version") != SCHEMA_VERSION or snapshot.get("source_id") != SOURCE_ID or snapshot.get("source_url") != SOURCE_URL:
            raise ReleaseCalendarError(f"BEA snapshot identity mismatch: {path}")
        retrieved = _utc(datetime.fromisoformat(snapshot["retrieved_at"]), "retrieved_at")
        if cutoff is not None and retrieved > cutoff:
            continue
        if last_seen is not None and retrieved <= last_seen:
            raise ReleaseCalendarError("Ambiguous BEA schedule snapshot ordering")
        last_seen = retrieved
        raw_name = snapshot.get("raw_filename")
        raw_path = root / raw_name if isinstance(raw_name, str) else root / "invalid"
        if raw_path.is_symlink() or not raw_path.is_file() or raw_path.resolve().parent != root.resolve():
            raise ReleaseCalendarError(f"Missing or unsafe BEA raw payload: {path}")
        raw = raw_path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != snapshot.get("raw_sha256"):
            raise ReleaseCalendarError(f"BEA raw payload hash mismatch: {path}")
        stamp = retrieved.strftime("%Y%m%dT%H%M%S%fZ")
        if raw_name != f"raw-{stamp}-{digest[:12]}.html" or path.name != f"snapshot-{stamp}-{digest[:12]}.json":
            raise ReleaseCalendarError(f"BEA snapshot filename does not match retrieval/hash: {path}")
        events, metadata = parse_bea_release_schedule(raw, retrieved_at=retrieved)
        stored_events = snapshot.get("events")
        if isinstance(stored_events, list):
            stored_events = [dict(event) if isinstance(event, dict) else event for event in stored_events]
            # Early 0.1 snapshots joined the two visual BEA type spans with a
            # space ("N ews"/"D ata"). Accept only those known equivalent
            # labels while still comparing every other normalized field.
            legacy_kind_labels = {"N ews": "News", "D ata": "Data"}
            for event in stored_events:
                if isinstance(event, dict) and event.get("release_kind") in legacy_kind_labels:
                    event["release_kind"] = legacy_kind_labels[event["release_kind"]]
        if metadata != snapshot.get("metadata") or events != stored_events:
            raise ReleaseCalendarError(f"BEA snapshot does not match normalized source: {path}")
        current = events
        files.append(path.name); hashes.append(digest)
        for event in events:
            if last_schedule_by_event.get(event["event_id"]) == event["scheduled_at"]:
                continue
            last_schedule_by_event[event["event_id"]] = event["scheduled_at"]
            result[event["event_version_id"]] = event
    return sorted(result.values(), key=lambda e: (e["scheduled_at"], e["event_id"])), {
        "snapshot_count": len(files), "event_version_count": len(result), "snapshot_files": files,
        "raw_payload_hashes": hashes, "current_schedule_events": current,
        "as_of": cutoff.isoformat() if cutoff else None,
    }
