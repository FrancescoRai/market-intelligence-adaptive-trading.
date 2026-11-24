from datetime import date, datetime, timezone
from decimal import Decimal

import pytest

from market_intelligence.macro_data import MacroObservation, stable_observation_id


def observation(**overrides):
    values = {
        "source_id": "SRC-TEST",
        "source_name": "Test source",
        "source_url": "https://example.invalid/data",
        "series_id": "TEST_RATE",
        "series_label": "Test rate",
        "observation_date": date(2026, 11, 23),
        "value": Decimal("4.125"),
        "unit": "PERCENT_PER_ANNUM",
        "frequency": "BUSINESS_DAILY",
        "geography": "US",
        "retrieved_at": datetime(2026, 11, 24, 12, tzinfo=timezone.utc),
        "available_at": datetime(2026, 11, 24, 12, tzinfo=timezone.utc),
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
        "temporal_integrity_status": "FIRST_SEEN_SNAPSHOT_ONLY",
    }
    values.update(overrides)
    return MacroObservation(**values)


def test_macro_observation_preserves_first_seen_time_without_inventing_release_time():
    item = observation(published_at=None)

    assert item.published_at is None
    assert item.point_in_time_eligible is True
    assert item.known_by(datetime(2026, 11, 24, 12, 1, tzinfo=timezone.utc))
    assert not item.known_by(datetime(2026, 11, 24, 11, 59, tzinfo=timezone.utc))
    assert item.to_record()["availability_basis"] == "FIRST_OBSERVED_BY_SYSTEM"


def test_macro_observation_without_available_at_is_not_point_in_time_eligible():
    item = observation(available_at=None, temporal_integrity_status="OBSERVATION_DATE_ONLY")

    assert item.point_in_time_eligible is False
    assert item.known_by(datetime(2026, 11, 25, tzinfo=timezone.utc)) is False


def test_macro_observation_rejects_naive_timestamps():
    with pytest.raises(ValueError, match="timezone-aware"):
        observation(retrieved_at=datetime(2026, 11, 24, 12))


def test_macro_observation_rejects_availability_after_retrieval():
    with pytest.raises(ValueError, match="later than retrieved_at"):
        observation(
            available_at=datetime(2026, 11, 24, 12, 1, tzinfo=timezone.utc)
        )


def test_macro_observation_rejects_non_finite_values():
    with pytest.raises(ValueError, match="finite decimal"):
        observation(value=Decimal("NaN"))


def test_stable_observation_id_does_not_depend_on_retrieval_timestamp():
    first = observation().to_record()
    second = observation(
        retrieved_at=datetime(2026, 11, 25, 12, tzinfo=timezone.utc),
        available_at=datetime(2026, 11, 25, 12, tzinfo=timezone.utc),
    ).to_record()

    assert stable_observation_id(first) == stable_observation_id(second)



def test_macro_observation_rejects_first_seen_status_without_first_seen_basis():
    with pytest.raises(ValueError, match="FIRST_OBSERVED_BY_SYSTEM"):
        observation(availability_basis="UNKNOWN")


def test_macro_observation_rejects_publication_availability_before_release():
    with pytest.raises(ValueError, match="cannot precede published_at"):
        observation(
            retrieved_at=datetime(2026, 11, 24, 12, 2, tzinfo=timezone.utc),
            published_at=datetime(2026, 11, 24, 12, 1, tzinfo=timezone.utc),
            available_at=datetime(2026, 11, 24, 12, tzinfo=timezone.utc),
            availability_basis="SOURCE_PUBLICATION_TIME",
            temporal_integrity_status="PUBLICATION_TIME_VERIFIED",
        )
