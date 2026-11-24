"""Point-in-time verification of official macro release pages.

A scheduled time, a publisher-declared embargo time and the system's first
observation are separate facts. This module never backdates availability.
"""
from __future__ import annotations

from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any


MAX_RESPONSE_BYTES = 4 * 1024 * 1024
EASTERN_TZ = ZoneInfo("America/New_York")
SCHEMA_VERSION = "macro-release-verification/0.2.0"
LEGACY_SCHEMA_VERSION = "macro-release-verification/0.1.0"

PUBLISHERS = {
    "BLS": {
        "source_id": "SRC-BLS-OFFICIAL-RELEASE-PAGE-2026-A",
        "host": "www.bls.gov",
        "path_prefixes": ("/news.release/", "/bls/news-release/"),
    },
    "BEA": {
        "source_id": "SRC-BEA-OFFICIAL-RELEASE-PAGE-2026-A",
        "host": "www.bea.gov",
        "path_prefixes": ("/news/",),
    },
}


class ReleaseVerificationError(RuntimeError):
    """Raised when a release page cannot be safely acquired or verified."""


class _VisibleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._suppressed = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style", "noscript"}:
            self._suppressed += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript"} and self._suppressed:
            self._suppressed -= 1

    def handle_data(self, data: str) -> None:
        if not self._suppressed and data.strip():
            self.parts.append(data)


_MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
}


def _utc(value: datetime, field: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")
    return value.astimezone(timezone.utc)


def _iso_utc(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ReleaseVerificationError(f"{field} must be a non-empty ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ReleaseVerificationError(f"{field} is not a valid ISO-8601 timestamp") from exc
    try:
        return _utc(parsed, field)
    except ValueError as exc:
        raise ReleaseVerificationError(str(exc)) from exc


def _canonical(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def _validate_source(publisher: str, source_url: str) -> urllib.parse.ParseResult:
    if publisher not in PUBLISHERS:
        raise ReleaseVerificationError(f"Unsupported publisher: {publisher}")
    parsed = urllib.parse.urlparse(source_url)
    spec = PUBLISHERS[publisher]
    if parsed.scheme != "https" or parsed.hostname != spec["host"]:
        raise ReleaseVerificationError("Release source must use the publisher's allowlisted HTTPS host")
    if not any(parsed.path.startswith(prefix) for prefix in spec["path_prefixes"]):
        raise ReleaseVerificationError("Release source path is outside the publisher allowlist")
    if parsed.username or parsed.password or parsed.port:
        raise ReleaseVerificationError("Release source URL cannot contain credentials or a custom port")
    return parsed


def _visible_text(payload: bytes) -> str:
    if not isinstance(payload, bytes) or not payload or len(payload) > MAX_RESPONSE_BYTES:
        raise ReleaseVerificationError("Release page payload is empty or exceeds the 4 MiB limit")
    try:
        html = payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ReleaseVerificationError("Release page is not valid UTF-8") from exc
    parser = _VisibleTextParser()
    parser.feed(html)
    parser.close()
    return " ".join(" ".join(parser.parts).split())


def _parse_time(value: str) -> tuple[int, int]:
    normalized = re.sub(r"\.", "", value).upper().strip()
    match = re.fullmatch(r"(\d{1,2}):(\d{2})\s*(AM|PM)", normalized)
    if not match:
        raise ReleaseVerificationError(f"Unsupported publisher release time: {value!r}")
    hour, minute = int(match.group(1)), int(match.group(2))
    if not 1 <= hour <= 12 or not 0 <= minute <= 59:
        raise ReleaseVerificationError(f"Invalid publisher release time: {value!r}")
    return hour % 12 + (12 if match.group(3) == "PM" else 0), minute


def _parse_declared_release(text: str, publisher: str) -> tuple[datetime | None, str | None]:
    if publisher == "BLS":
        pattern = re.compile(
            r"embargoed until\s+(\d{1,2}:\d{2}\s*[ap]\.?m\.?)\s*"
            r"\(?ET\)?\s+(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),\s*"
            r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})",
            re.IGNORECASE,
        )
        match = pattern.search(text)
        if not match:
            return None, None
        time_text, weekday, month_text, day_text, year_text = match.groups()
        stated_zone = "ET"
    elif publisher == "BEA":
        pattern = re.compile(
            r"embargoed until release at\s+(\d{1,2}:\d{2}\s*[ap]\.?m\.?)\s+"
            r"(EDT|EST),\s*(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday),\s*"
            r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})",
            re.IGNORECASE,
        )
        match = pattern.search(text)
        if not match:
            return None, None
        time_text, stated_zone, weekday, month_text, day_text, year_text = match.groups()
    else:
        raise ReleaseVerificationError(f"Unsupported publisher: {publisher}")

    month = _MONTHS.get(month_text.casefold())
    if month is None:
        raise ReleaseVerificationError(f"Unsupported publisher month: {month_text}")
    hour, minute = _parse_time(time_text)
    try:
        local = datetime(
            int(year_text), month, int(day_text), hour, minute, tzinfo=EASTERN_TZ
        )
    except ValueError as exc:
        raise ReleaseVerificationError("Invalid publisher-declared release date") from exc
    if local.strftime("%A").casefold() != weekday.casefold():
        raise ReleaseVerificationError("Publisher-declared weekday does not match its date")
    actual_zone = local.tzname()
    if stated_zone == "EDT" and actual_zone != "EDT":
        raise ReleaseVerificationError("Publisher EDT label conflicts with America/New_York")
    if stated_zone == "EST" and actual_zone != "EST":
        raise ReleaseVerificationError("Publisher EST label conflicts with America/New_York")
    return local.astimezone(timezone.utc), stated_zone


def verify_release_page(
    payload: bytes,
    *,
    publisher: str,
    event_id: str,
    release_type: str,
    expected_title: str,
    reference_period: str,
    reference_period_label: str,
    source_url: str,
    observed_at: datetime,
    scheduled_at: str | None = None,
    event_version_id: str | None = None,
    event_version_source_id: str | None = None,
    event_version_link_status: str | None = None,
    _schema_version: str = SCHEMA_VERSION,
) -> dict[str, Any]:
    """Verify a publisher page against one known release event.

    The returned available_at is first system observation, never a backdated
    publisher schedule or embargo timestamp.
    """
    _validate_source(publisher, source_url)
    if _schema_version not in {SCHEMA_VERSION, LEGACY_SCHEMA_VERSION}:
        raise ReleaseVerificationError("Unsupported release verification schema version")
    observed = _utc(observed_at, "observed_at")
    for field, value in (
        ("event_id", event_id), ("release_type", release_type),
        ("expected_title", expected_title), ("reference_period", reference_period),
        ("reference_period_label", reference_period_label),
    ):
        if not isinstance(value, str) or not value.strip():
            raise ReleaseVerificationError(f"{field} must be a non-empty string")

    text = _visible_text(payload)
    normalized = text.casefold()
    title_match = " ".join(expected_title.split()).casefold() in normalized
    period_match = " ".join(reference_period_label.split()).casefold() in normalized
    publication_statement_match = bool(
        re.search(r"\b(?:embargoed\s+until|released|reported|issued|announced)\b", normalized)
    )
    declared_at, declared_zone = _parse_declared_release(text, publisher)
    scheduled = _iso_utc(scheduled_at, "scheduled_at") if scheduled_at is not None else None
    raw_hash = hashlib.sha256(payload).hexdigest()
    publisher_statement_kind = (
        "EMBARGO_NOTICE" if declared_at is not None
        else "RELEASE_STATEMENT" if publication_statement_match
        else "NONE"
    )
    if event_version_id is None:
        event_version_id = "derived-unlinked:" + hashlib.sha256(_canonical({
            "event_id": event_id,
            "reference_period": reference_period,
            "scheduled_at": scheduled.isoformat() if scheduled else None,
        })).hexdigest()
        event_version_link_status = "UNLINKED"
    elif not isinstance(event_version_id, str) or not event_version_id.strip():
        raise ReleaseVerificationError("event_version_id must be a non-empty string")
    if event_version_source_id is not None and (
        not isinstance(event_version_source_id, str) or not event_version_source_id.strip()
    ):
        raise ReleaseVerificationError("event_version_source_id must be a non-empty string when supplied")
    if event_version_link_status is None:
        event_version_link_status = "EXTERNAL_REFERENCE_UNVERIFIED"
    if event_version_link_status not in {
        "VERIFIED_LOCAL_SCHEDULE_VERSION", "EXTERNAL_REFERENCE_UNVERIFIED", "UNLINKED",
    }:
        raise ReleaseVerificationError("Unsupported event_version_link_status")
    if event_version_link_status == "VERIFIED_LOCAL_SCHEDULE_VERSION" and not event_version_source_id:
        raise ReleaseVerificationError("Verified schedule linkage requires event_version_source_id")

    status = "INSUFFICIENT_EVIDENCE"
    reasons: list[str] = []
    if not title_match:
        reasons.append("EXPECTED_RELEASE_TITLE_NOT_FOUND")
    if not period_match:
        reasons.append("EXPECTED_REFERENCE_PERIOD_NOT_FOUND")

    if not title_match or not period_match:
        status = "SCHEDULE_MISMATCH"
    elif not publication_statement_match:
        status = "INSUFFICIENT_EVIDENCE"
        reasons.append("PUBLISHER_RELEASE_STATEMENT_NOT_FOUND")
    elif declared_at is not None and scheduled is not None:
        if abs((declared_at - scheduled).total_seconds()) > 60:
            status = "SCHEDULE_MISMATCH"
            reasons.append("PUBLISHER_DECLARED_TIME_DIFFERS_FROM_SCHEDULE")
        elif observed < declared_at:
            status = "EMBARGOED_OR_EARLY_ACCESS"
            reasons.append("PAGE_OBSERVED_BEFORE_PUBLISHER_DECLARED_RELEASE_TIME")
        else:
            status = "VERIFIED_PUBLISHED"
    elif declared_at is not None:
        status = (
            "EMBARGOED_OR_EARLY_ACCESS" if observed < declared_at
            else "VERIFIED_PUBLISHED"
        )
    elif scheduled is not None and observed >= scheduled:
        status = "VERIFIED_PUBLISHED"
        reasons.append("EXACT_PUBLISHER_PUBLICATION_TIME_NOT_AVAILABLE")
    else:
        reasons.append("NO_VERIFIABLE_PUBLICATION_TIME")

    public_eligible = status == "VERIFIED_PUBLISHED"
    record = {
        "schema_version": _schema_version,
        "event_id": event_id,
        "release_type": release_type,
        "publisher": publisher,
        "publisher_source_id": PUBLISHERS[publisher]["source_id"],
        "source_url": source_url,
        "expected_title": expected_title,
        "reference_period": reference_period,
        "reference_period_label": reference_period_label,
        "scheduled_at": scheduled.isoformat() if scheduled else None,
        "publisher_declared_release_at": declared_at.isoformat() if declared_at else None,
        "publisher_timezone_label": declared_zone,
        "first_seen_at": observed.isoformat(),
        "last_verified_at": observed.isoformat(),
        "available_at": observed.isoformat() if public_eligible else None,
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM" if public_eligible else "NOT_PUBLICLY_ELIGIBLE",
        "actual_published_at": None,
        "verification_status": status,
        "public_data_eligible": public_eligible,
        "verification_method": "OFFICIAL_PUBLISHER_PAGE_TITLE_PERIOD_RELEASE_STATEMENT_AND_TIME",
        "title_match": title_match,
        "reference_period_match": period_match,
        "publication_statement_match": publication_statement_match,
        "evidence_sha256": raw_hash,
        "evidence_bytes": len(payload),
        "warnings": reasons,
    }
    if _schema_version == SCHEMA_VERSION:
        record.update({
            "event_version_id": event_version_id,
            "event_version_source_id": event_version_source_id,
            "event_version_link_status": event_version_link_status,
            "publisher_statement_kind": publisher_statement_kind,
        })
    record["verification_id"] = hashlib.sha256(_canonical(record)).hexdigest()
    return record


class _PublisherRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject redirects before the redirected request is sent."""

    def __init__(self, publisher: str) -> None:
        super().__init__()
        self.publisher = publisher

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        try:
            _validate_source(self.publisher, newurl)
        except ReleaseVerificationError as exc:
            raise urllib.error.HTTPError(
                req.full_url,
                code,
                "Redirect target is outside the publisher allowlist",
                headers,
                fp,
            ) from exc
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_release_page(
    publisher: str,
    source_url: str,
    *,
    timeout: float = 30.0,
) -> tuple[bytes, str]:
    """Fetch an allowlisted publisher release page without following foreign redirects."""
    _validate_source(publisher, source_url)
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    request = urllib.request.Request(
        source_url,
        headers={
            "Accept": "text/html,application/xhtml+xml",
            "User-Agent": "MarketIntelligenceAdaptiveTrading/0.1",
        },
        method="GET",
    )
    try:
        opener = urllib.request.build_opener(_PublisherRedirectHandler(publisher))
        with opener.open(request, timeout=timeout) as response:
            final_url = response.geturl()
            payload = response.read(MAX_RESPONSE_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ReleaseVerificationError(f"Official release page request failed: {exc}") from exc
    _validate_source(publisher, final_url)
    if len(payload) > MAX_RESPONSE_BYTES:
        raise ReleaseVerificationError("Official release page exceeds the 4 MiB safety limit")
    if not payload.strip():
        raise ReleaseVerificationError("Official release page response is empty")
    return payload, final_url


def write_release_verification(
    record: dict[str, Any],
    payload: bytes,
    root: Path,
) -> Path:
    """Persist one immutable verification and its raw page in an atomic directory rename."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    if root.is_symlink():
        raise ReleaseVerificationError("Release verification root cannot be a symlink")
    if hashlib.sha256(payload).hexdigest() != record.get("evidence_sha256"):
        raise ReleaseVerificationError("Raw release page does not match verification evidence hash")
    if record.get("schema_version") != SCHEMA_VERSION:
        raise ReleaseVerificationError("Only current release verification records can be newly written")
    verification_id = record.get("verification_id")
    if not isinstance(verification_id, str) or not re.fullmatch(r"[a-f0-9]{64}", verification_id):
        raise ReleaseVerificationError("Invalid release verification identity")
    if hashlib.sha256(_canonical({k: v for k, v in record.items() if k != "verification_id"})).hexdigest() != verification_id:
        raise ReleaseVerificationError("Release verification identity does not match record")
    destination = root / verification_id
    if destination.exists():
        existing = load_release_verification(destination)
        if existing == record:
            return destination
        raise ReleaseVerificationError("Immutable release verification ID already exists")

    staging = root / f".staging-{uuid.uuid4().hex}"
    staging.mkdir(mode=0o700)
    try:
        raw_path = staging / "source.html"
        json_path = staging / "verification.json"
        with raw_path.open("xb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        with json_path.open("x", encoding="utf-8") as stream:
            json.dump(record, stream, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(staging, destination)
        try:
            descriptor = os.open(root, os.O_RDONLY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        except OSError:
            pass
    finally:
        if staging.exists():
            for item in staging.iterdir():
                item.unlink(missing_ok=True)
            staging.rmdir()
    return destination


def load_release_verification(directory: Path) -> dict[str, Any]:
    directory = Path(directory)
    if directory.is_symlink() or not directory.is_dir():
        raise ReleaseVerificationError(f"Unsafe release verification directory: {directory}")
    raw_path = directory / "source.html"
    record_path = directory / "verification.json"
    if raw_path.is_symlink() or record_path.is_symlink():
        raise ReleaseVerificationError("Release verification files cannot be symlinks")
    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
        payload = raw_path.read_bytes()
    except (OSError, json.JSONDecodeError) as exc:
        raise ReleaseVerificationError(f"Invalid release verification record: {directory}") from exc
    if not isinstance(record, dict) or record.get("schema_version") not in {
        SCHEMA_VERSION, LEGACY_SCHEMA_VERSION,
    }:
        raise ReleaseVerificationError("Unsupported release verification record")
    if hashlib.sha256(payload).hexdigest() != record.get("evidence_sha256"):
        raise ReleaseVerificationError("Release verification raw evidence hash mismatch")
    observed = _iso_utc(record.get("first_seen_at"), "first_seen_at")
    expected = verify_release_page(
        payload,
        publisher=record["publisher"],
        event_id=record["event_id"],
        release_type=record["release_type"],
        expected_title=record["expected_title"],
        reference_period=record["reference_period"],
        reference_period_label=record["reference_period_label"],
        source_url=record["source_url"],
        observed_at=observed,
        scheduled_at=record.get("scheduled_at"),
        event_version_id=record.get("event_version_id"),
        event_version_source_id=record.get("event_version_source_id"),
        event_version_link_status=record.get("event_version_link_status"),
        _schema_version=record["schema_version"],
    )
    if expected != record or directory.name != record.get("verification_id"):
        raise ReleaseVerificationError("Stored release verification does not match raw evidence")
    return record


def load_release_verifications(
    root: Path,
    *,
    as_of: str | datetime | None = None,
) -> list[dict[str, Any]]:
    root = Path(root)
    if root.is_symlink():
        raise ReleaseVerificationError("Release verification root cannot be a symlink")
    if not root.exists():
        return []
    if not root.is_dir():
        raise ReleaseVerificationError("Release verification root must be a directory")
    cutoff = _utc(as_of, "as_of") if isinstance(as_of, datetime) else (
        _iso_utc(as_of, "as_of") if as_of is not None else None
    )
    records = []
    for directory in sorted(root.iterdir()):
        if directory.name.startswith(".staging-"):
            continue
        if directory.is_symlink() or not directory.is_dir():
            raise ReleaseVerificationError(f"Unsafe release verification entry: {directory}")
        record = load_release_verification(directory)
        observed = _iso_utc(record["first_seen_at"], "first_seen_at")
        if cutoff is None or observed <= cutoff:
            records.append(record)
    return sorted(records, key=lambda item: (item["first_seen_at"], item["event_id"], item["verification_id"]))
