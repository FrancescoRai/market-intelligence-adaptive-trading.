"""Canonical, point-in-time-aware records for macro and intermarket observations."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
from typing import Any


MACRO_OBSERVATION_SCHEMA_VERSION = "macro-observation/0.1.0"


def _aware_utc(value: datetime | None, field_name: str, *, required: bool = False) -> datetime | None:
    if value is None:
        if required:
            raise ValueError(f"{field_name} is required")
        return None
    if not isinstance(value, datetime):
        raise ValueError(f"{field_name} must be a datetime")
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must be timezone-aware")
    return value.astimezone(timezone.utc)


def _canonical_timestamp(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


@dataclass(frozen=True, slots=True)
class MacroObservation:
    """One source-backed macro/financial observation, not an interpretation."""

    source_id: str
    source_name: str
    source_url: str
    series_id: str
    series_label: str
    observation_date: date
    value: Decimal
    unit: str
    frequency: str
    geography: str
    retrieved_at: datetime
    available_at: datetime | None = None
    published_at: datetime | None = None
    vintage_start: date | None = None
    vintage_end: date | None = None
    revision_sequence: int | None = None
    availability_basis: str = "UNKNOWN"
    temporal_integrity_status: str = "UNVERIFIED"
    epistemic_class: str = "OBSERVATION"
    raw_value: str | None = None
    source_record_id: str | None = None
    source_record_updated_at_raw: str | None = None
    notes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for field_name in ("source_id", "source_name", "source_url", "series_id",
                           "series_label", "unit", "frequency", "geography"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} must be a non-empty string")
        if not isinstance(self.observation_date, date) or isinstance(self.observation_date, datetime):
            raise ValueError("observation_date must be a date")
        try:
            numeric = self.value if isinstance(self.value, Decimal) else Decimal(str(self.value))
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise ValueError("value must be a finite decimal number") from exc
        if not numeric.is_finite():
            raise ValueError("value must be a finite decimal number")
        object.__setattr__(self, "value", numeric)

        retrieved = _aware_utc(self.retrieved_at, "retrieved_at", required=True)
        available = _aware_utc(self.available_at, "available_at")
        published = _aware_utc(self.published_at, "published_at")
        object.__setattr__(self, "retrieved_at", retrieved)
        object.__setattr__(self, "available_at", available)
        object.__setattr__(self, "published_at", published)

        for field_name in ("vintage_start", "vintage_end"):
            vintage = getattr(self, field_name)
            if vintage is not None and (
                not isinstance(vintage, date) or isinstance(vintage, datetime)
            ):
                raise ValueError(f"{field_name} must be a date")
        if self.vintage_start and self.vintage_end and self.vintage_start > self.vintage_end:
            raise ValueError("vintage_start cannot be after vintage_end")
        if self.revision_sequence is not None and (
            isinstance(self.revision_sequence, bool)
            or not isinstance(self.revision_sequence, int)
            or self.revision_sequence < 0
        ):
            raise ValueError("revision_sequence must be a non-negative integer")
        if available is not None and available > retrieved:
            raise ValueError("available_at cannot be later than retrieved_at")
        if published is not None and published > retrieved:
            raise ValueError("published_at cannot be later than retrieved_at")
        if published is not None and available is not None and available < published:
            raise ValueError("available_at cannot precede published_at")
        if self.epistemic_class != "OBSERVATION":
            raise ValueError("MacroObservation epistemic_class must be OBSERVATION")
        if self.temporal_integrity_status == "FIRST_SEEN_SNAPSHOT_ONLY":
            if self.availability_basis != "FIRST_OBSERVED_BY_SYSTEM" or available is None:
                raise ValueError("First-seen records require FIRST_OBSERVED_BY_SYSTEM and available_at")
        if self.temporal_integrity_status == "PUBLICATION_TIME_VERIFIED":
            if (
                self.availability_basis != "SOURCE_PUBLICATION_TIME"
                or published is None
                or available is None
            ):
                raise ValueError(
                    "Verified publication records require published_at, available_at and SOURCE_PUBLICATION_TIME"
                )
        if self.source_record_updated_at_raw is not None and not isinstance(
            self.source_record_updated_at_raw, str
        ):
            raise ValueError("source_record_updated_at_raw must be a string or None")
        if not isinstance(self.notes, tuple) or not all(isinstance(item, str) for item in self.notes):
            raise ValueError("notes must be a tuple of strings")

    @property
    def point_in_time_eligible(self) -> bool:
        """True only when the system has a defensible first-known timestamp."""
        return self.available_at is not None and self.temporal_integrity_status in {
            "FIRST_SEEN_SNAPSHOT_ONLY",
            "PUBLICATION_TIME_VERIFIED",
        }

    def known_by(self, cutoff: datetime) -> bool:
        cutoff_utc = _aware_utc(cutoff, "cutoff", required=True)
        return bool(
            self.point_in_time_eligible
            and self.available_at is not None
            and self.available_at <= cutoff_utc
        )

    def to_record(self) -> dict[str, Any]:
        return {
            "schema_version": MACRO_OBSERVATION_SCHEMA_VERSION,
            "source_id": self.source_id,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "series_id": self.series_id,
            "series_label": self.series_label,
            "observation_date": self.observation_date.isoformat(),
            "value": str(self.value),
            "unit": self.unit,
            "frequency": self.frequency,
            "geography": self.geography,
            "retrieved_at": _canonical_timestamp(self.retrieved_at),
            "available_at": _canonical_timestamp(self.available_at),
            "published_at": _canonical_timestamp(self.published_at),
            "vintage_start": self.vintage_start.isoformat() if self.vintage_start else None,
            "vintage_end": self.vintage_end.isoformat() if self.vintage_end else None,
            "revision_sequence": self.revision_sequence,
            "availability_basis": self.availability_basis,
            "temporal_integrity_status": self.temporal_integrity_status,
            "point_in_time_eligible": self.point_in_time_eligible,
            "epistemic_class": self.epistemic_class,
            "raw_value": self.raw_value,
            "source_record_id": self.source_record_id,
            "source_record_updated_at_raw": self.source_record_updated_at_raw,
            "notes": list(self.notes),
        }


def stable_observation_id(record: dict[str, Any]) -> str:
    """Hash the normalized observation identity, excluding retrieval/run metadata."""
    identity = {
        "source_id": record["source_id"],
        "series_id": record["series_id"],
        "observation_date": record["observation_date"],
        "value": record["value"],
        "unit": record["unit"],
        "source_record_id": record.get("source_record_id"),
    }
    payload = json.dumps(identity, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()
