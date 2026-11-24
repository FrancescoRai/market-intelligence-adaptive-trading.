from datetime import datetime, timezone
import json
import urllib.error
import urllib.request

import pytest

from market_intelligence.release_verification import (
    ReleaseVerificationError,
    _PublisherRedirectHandler,
    load_release_verifications,
    verify_release_page,
    write_release_verification,
)


BLS_URL = "https://www.bls.gov/news.release/cpi.htm"
BEA_URL = "https://www.bea.gov/news/2026/personal-income-and-outlays-september-2026"
BLS_SCHEDULED = "2026-11-10T13:30:00+00:00"
BEA_SCHEDULED = "2026-10-29T12:30:00+00:00"


def bls_page():
    return b"""<!doctype html><html><head><title>CPI</title></head><body>
    <p>Transmission of material in this release is embargoed until
    8:30 a.m. (ET) Tuesday, November 10, 2026</p>
    <h1>Consumer Price Index</h1><h2>CONSUMER PRICE INDEX - OCTOBER 2026</h2>
    <p>The Consumer Price Index increased in October 2026.</p>
    </body></html>"""


def bea_page():
    return b"""<!doctype html><html><body>
    <p>EMBARGOED UNTIL RELEASE AT 8:30 a.m. EDT, Thursday, October 29, 2026</p>
    <h1>Personal Income and Outlays, September 2026</h1>
    <p>Estimates released today by the U.S. Bureau of Economic Analysis.</p>
    </body></html>"""


def test_bls_release_is_verified_without_backdating_availability():
    observed = datetime(2026, 11, 10, 13, 31, tzinfo=timezone.utc)
    record = verify_release_page(
        bls_page(),
        publisher="BLS",
        event_id="BLS_CPI:2026-10",
        release_type="CPI",
        expected_title="Consumer Price Index",
        reference_period="2026-10",
        reference_period_label="October 2026",
        source_url=BLS_URL,
        observed_at=observed,
        scheduled_at=BLS_SCHEDULED,
    )

    assert record["verification_status"] == "VERIFIED_PUBLISHED"
    assert record["public_data_eligible"] is True
    assert record["publisher_declared_release_at"] == BLS_SCHEDULED
    assert record["first_seen_at"] == "2026-11-10T13:31:00+00:00"
    assert record["available_at"] == record["first_seen_at"]
    assert record["actual_published_at"] is None


def test_bls_page_observed_before_embargo_is_not_publicly_eligible():
    observed = datetime(2026, 11, 10, 13, 29, 59, tzinfo=timezone.utc)
    record = verify_release_page(
        bls_page(),
        publisher="BLS",
        event_id="BLS_CPI:2026-10",
        release_type="CPI",
        expected_title="Consumer Price Index",
        reference_period="2026-10",
        reference_period_label="October 2026",
        source_url=BLS_URL,
        observed_at=observed,
        scheduled_at=BLS_SCHEDULED,
    )

    assert record["verification_status"] == "EMBARGOED_OR_EARLY_ACCESS"
    assert record["public_data_eligible"] is False
    assert record["available_at"] is None


def test_bea_release_verification_parses_publisher_embargo_time():
    observed = datetime(2026, 10, 29, 12, 31, tzinfo=timezone.utc)
    record = verify_release_page(
        bea_page(),
        publisher="BEA",
        event_id="BEA_PCE:2026-09",
        release_type="PERSONAL_INCOME_OUTLAYS",
        expected_title="Personal Income and Outlays",
        reference_period="2026-09",
        reference_period_label="September 2026",
        source_url=BEA_URL,
        observed_at=observed,
        scheduled_at=BEA_SCHEDULED,
    )

    assert record["verification_status"] == "VERIFIED_PUBLISHED"
    assert record["publisher_timezone_label"] == "EDT"
    assert record["publisher_declared_release_at"] == BEA_SCHEDULED
    assert record["available_at"] == observed.isoformat()


def test_bea_rejects_timezone_abbreviation_conflicting_with_dst():
    bad_page = bea_page().replace(b"EDT", b"EST")
    observed = datetime(2026, 10, 29, 12, 31, tzinfo=timezone.utc)
    with pytest.raises(ReleaseVerificationError, match="EST label conflicts"):
        verify_release_page(
            bad_page,
            publisher="BEA",
            event_id="BEA_PCE:2026-09",
            release_type="PERSONAL_INCOME_OUTLAYS",
            expected_title="Personal Income and Outlays",
            reference_period="2026-09",
            reference_period_label="September 2026",
            source_url=BEA_URL,
            observed_at=observed,
            scheduled_at=BEA_SCHEDULED,
        )


def test_release_title_or_period_mismatch_fails_closed():
    observed = datetime(2026, 11, 10, 13, 31, tzinfo=timezone.utc)
    record = verify_release_page(
        bls_page(),
        publisher="BLS",
        event_id="BLS_CPI:2026-09",
        release_type="CPI",
        expected_title="Consumer Price Index",
        reference_period="2026-09",
        reference_period_label="September 2026",
        source_url=BLS_URL,
        observed_at=observed,
        scheduled_at=BLS_SCHEDULED,
    )

    assert record["verification_status"] == "SCHEDULE_MISMATCH"
    assert record["public_data_eligible"] is False
    assert "EXPECTED_REFERENCE_PERIOD_NOT_FOUND" in record["warnings"]


def test_official_publisher_allowlist_rejects_foreign_host_and_path():
    observed = datetime(2026, 11, 10, 13, 31, tzinfo=timezone.utc)
    with pytest.raises(ReleaseVerificationError, match="allowlisted HTTPS host"):
        verify_release_page(
            bls_page(),
            publisher="BLS",
            event_id="BLS_CPI:2026-10",
            release_type="CPI",
            expected_title="Consumer Price Index",
            reference_period="2026-10",
            reference_period_label="October 2026",
            source_url="https://example.com/news.release/cpi.htm",
            observed_at=observed,
            scheduled_at=BLS_SCHEDULED,
        )
    with pytest.raises(ReleaseVerificationError, match="outside the publisher allowlist"):
        verify_release_page(
            bls_page(),
            publisher="BLS",
            event_id="BLS_CPI:2026-10",
            release_type="CPI",
            expected_title="Consumer Price Index",
            reference_period="2026-10",
            reference_period_label="October 2026",
            source_url="https://www.bls.gov/other/cpi.htm",
            observed_at=observed,
            scheduled_at=BLS_SCHEDULED,
        )


def test_release_without_embargo_time_uses_first_seen_after_schedule():
    payload = b"<html><body><h1>Consumer Price Index</h1><p>October 2026</p><p>The Consumer Price Index for October 2026 was released today.</p></body></html>"
    observed = datetime(2026, 11, 10, 13, 31, tzinfo=timezone.utc)
    record = verify_release_page(
        payload,
        publisher="BLS",
        event_id="BLS_CPI:2026-10",
        release_type="CPI",
        expected_title="Consumer Price Index",
        reference_period="2026-10",
        reference_period_label="October 2026",
        source_url=BLS_URL,
        observed_at=observed,
        scheduled_at=BLS_SCHEDULED,
    )

    assert record["verification_status"] == "VERIFIED_PUBLISHED"
    assert record["publisher_declared_release_at"] is None
    assert record["actual_published_at"] is None
    assert record["available_at"] == observed.isoformat()
    assert "EXACT_PUBLISHER_PUBLICATION_TIME_NOT_AVAILABLE" in record["warnings"]


def test_release_verification_storage_is_immutable_and_point_in_time(tmp_path):
    observed = datetime(2026, 11, 10, 13, 31, tzinfo=timezone.utc)
    record = verify_release_page(
        bls_page(),
        publisher="BLS",
        event_id="BLS_CPI:2026-10",
        release_type="CPI",
        expected_title="Consumer Price Index",
        reference_period="2026-10",
        reference_period_label="October 2026",
        source_url=BLS_URL,
        observed_at=observed,
        scheduled_at=BLS_SCHEDULED,
    )
    root = tmp_path / "release_verifications"
    destination = write_release_verification(record, bls_page(), root)

    assert destination.name == record["verification_id"]
    before = load_release_verifications(
        root, as_of="2026-11-10T13:30:30+00:00"
    )
    after = load_release_verifications(
        root, as_of="2026-11-10T13:32:00+00:00"
    )
    assert before == []
    assert after == [record]
    assert write_release_verification(record, bls_page(), root) == destination

    raw_path = destination / "source.html"
    raw_path.write_bytes(bls_page() + b"tampered")
    with pytest.raises(ReleaseVerificationError, match="raw evidence hash mismatch"):
        load_release_verifications(root)


def test_release_verification_rejects_naive_observation_time():
    with pytest.raises(ValueError, match="observed_at must be timezone-aware"):
        verify_release_page(
            bls_page(),
            publisher="BLS",
            event_id="BLS_CPI:2026-10",
            release_type="CPI",
            expected_title="Consumer Price Index",
            reference_period="2026-10",
            reference_period_label="October 2026",
            source_url=BLS_URL,
            observed_at=datetime(2026, 11, 10, 13, 31),
            scheduled_at=BLS_SCHEDULED,
        )



def test_release_page_without_publisher_publication_statement_is_not_verified():
    payload = b"<html><body><h1>Consumer Price Index</h1><p>October 2026</p></body></html>"
    observed = datetime(2026, 11, 10, 13, 31, tzinfo=timezone.utc)
    record = verify_release_page(
        payload,
        publisher="BLS",
        event_id="BLS_CPI:2026-10",
        release_type="CPI",
        expected_title="Consumer Price Index",
        reference_period="2026-10",
        reference_period_label="October 2026",
        source_url=BLS_URL,
        observed_at=observed,
        scheduled_at=BLS_SCHEDULED,
    )

    assert record["verification_status"] == "INSUFFICIENT_EVIDENCE"
    assert record["public_data_eligible"] is False
    assert "PUBLISHER_RELEASE_STATEMENT_NOT_FOUND" in record["warnings"]


def test_foreign_redirect_is_rejected_before_following():
    handler = _PublisherRedirectHandler("BLS")
    request = urllib.request.Request(BLS_URL)

    with pytest.raises(urllib.error.HTTPError, match="outside the publisher allowlist"):
        handler.redirect_request(
            request,
            None,
            302,
            "Found",
            {},
            "https://example.com/redirected-release",
        )



def test_release_verification_classifies_publisher_statement_and_derives_explicit_unlinked_version():
    observed = datetime(2026, 11, 10, 13, 31, tzinfo=timezone.utc)
    record = verify_release_page(
        bls_page(),
        publisher="BLS",
        event_id="BLS_CPI:2026-10",
        release_type="CPI",
        expected_title="Consumer Price Index",
        reference_period="2026-10",
        reference_period_label="October 2026",
        source_url=BLS_URL,
        observed_at=observed,
        scheduled_at=BLS_SCHEDULED,
    )

    assert record["schema_version"] == "macro-release-verification/0.2.0"
    assert record["event_version_id"].startswith("derived-unlinked:")
    assert record["event_version_link_status"] == "UNLINKED"
    assert record["publisher_statement_kind"] == "EMBARGO_NOTICE"


def test_release_verification_preserves_exact_calendar_version_reference():
    observed = datetime(2026, 11, 10, 13, 31, tzinfo=timezone.utc)
    record = verify_release_page(
        bls_page(),
        publisher="BLS",
        event_id="BLS_CPI:2026-10",
        release_type="CPI",
        expected_title="Consumer Price Index",
        reference_period="2026-10",
        reference_period_label="October 2026",
        source_url=BLS_URL,
        observed_at=observed,
        scheduled_at=BLS_SCHEDULED,
        event_version_id="bls-event-version-exact",
        event_version_source_id="SRC-BLS-RELEASE-SCHEDULE-HTML-2026-A",
        event_version_link_status="VERIFIED_LOCAL_SCHEDULE_VERSION",
    )

    assert record["event_version_id"] == "bls-event-version-exact"
    assert record["event_version_source_id"] == "SRC-BLS-RELEASE-SCHEDULE-HTML-2026-A"
    assert record["event_version_link_status"] == "VERIFIED_LOCAL_SCHEDULE_VERSION"
    assert record["publisher_statement_kind"] == "EMBARGO_NOTICE"
