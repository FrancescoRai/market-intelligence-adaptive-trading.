from copy import deepcopy

import pytest

from market_intelligence.macro_supplementary_evidence import (
    SupplementaryReleaseEvidenceError,
    load_supplementary_release_evidence,
    record_supplementary_release_evidence,
)


PARENT = {
    "schema_version": "macro-release-verification/0.2.0",
    "verification_id": "a" * 64,
    "event_id": "BLS_EMPLOYMENT_SITUATION:2026-10",
    "event_version_id": "BLS_EMPLOYMENT_SITUATION:2026-10:v1",
    "event_version_source_id": "SRC-BLS-RELEASE-CALENDAR-2026-A",
    "event_version_link_status": "VERIFIED_LOCAL_SCHEDULE_VERSION",
    "verification_status": "VERIFIED_PUBLISHED",
    "public_data_eligible": True,
    "publisher": "BLS",
    "publisher_source_id": "SRC-BLS-OFFICIAL-RELEASE-PAGE-2026-A",
    "reference_period": "2026-10",
    "available_at": "2026-11-24T10:00:00+00:00",
    "source_url": "https://www.bls.gov/news.release/empsit.htm",
}

HTML = b"""
<html><head><title>Employment Situation - October 2026</title></head>
<body>
<h1>Table B. Establishment Data</h1>
<p>October 2026</p>
<table><tr><th>Measure</th><th>October 2026</th></tr>
<tr><th>Total nonfarm</th><td>119</td></tr></table>
</body></html>
"""

METADATA = {
    "source_url": "https://www.bls.gov/news.release/empsit.b.htm",
    "evidence_role": "SUPPLEMENTARY_RELEASE_TABLE",
    "expected_page_title": "Table B. Establishment Data",
    "expected_reference_period_label": "October 2026",
    "expected_page_marker": "Total nonfarm",
}


def test_supplementary_evidence_round_trips_with_exact_parent_and_raw_hash(tmp_path):
    destination = record_supplementary_release_evidence(
        tmp_path / "supplementary",
        parent_verification=PARENT,
        payload=HTML,
        metadata=METADATA,
    )

    record, payload = load_supplementary_release_evidence(
        destination, parent_verification=PARENT
    )

    assert payload == HTML
    assert record["parent_release_verification_id"] == PARENT["verification_id"]
    assert record["event_id"] == PARENT["event_id"]
    assert record["event_version_id"] == PARENT["event_version_id"]
    assert record["evidence_sha256"]
    assert record["available_at"] == record["first_seen_at"]
    assert record["source_review_status"] == "MANUALLY_CONFIRMED_OFFICIAL_SUPPLEMENT"


def test_supplementary_evidence_rejects_unlinked_or_non_public_parent(tmp_path):
    parent = deepcopy(PARENT)
    parent["event_version_link_status"] = "UNLINKED"

    with pytest.raises(SupplementaryReleaseEvidenceError, match="public verified parent"):
        record_supplementary_release_evidence(
            tmp_path / "supplementary",
            parent_verification=parent,
            payload=HTML,
            metadata=METADATA,
        )


def test_supplementary_evidence_rejects_non_allowlisted_publisher_url(tmp_path):
    metadata = {**METADATA, "source_url": "https://example.com/empsit.b.htm"}

    with pytest.raises(SupplementaryReleaseEvidenceError, match="allowlisted HTTPS host"):
        record_supplementary_release_evidence(
            tmp_path / "supplementary",
            parent_verification=PARENT,
            payload=HTML,
            metadata=metadata,
        )


def test_supplementary_evidence_rejects_page_without_reviewed_markers(tmp_path):
    metadata = {**METADATA, "expected_page_marker": "Nonexistent marker"}

    with pytest.raises(SupplementaryReleaseEvidenceError, match="expected_page_marker"):
        record_supplementary_release_evidence(
            tmp_path / "supplementary",
            parent_verification=PARENT,
            payload=HTML,
            metadata=metadata,
        )


def test_supplementary_evidence_rejects_parent_identity_mismatch_on_load(tmp_path):
    destination = record_supplementary_release_evidence(
        tmp_path / "supplementary",
        parent_verification=PARENT,
        payload=HTML,
        metadata=METADATA,
    )
    different_parent = deepcopy(PARENT)
    different_parent["event_version_id"] = "different-version"

    with pytest.raises(SupplementaryReleaseEvidenceError, match="conflicts with its parent"):
        load_supplementary_release_evidence(
            destination, parent_verification=different_parent
        )


def test_supplementary_evidence_rejects_raw_page_tampering(tmp_path):
    destination = record_supplementary_release_evidence(
        tmp_path / "supplementary",
        parent_verification=PARENT,
        payload=HTML,
        metadata=METADATA,
    )
    (destination / "source.html").write_bytes(HTML + b"<!-- tampered -->")

    with pytest.raises(SupplementaryReleaseEvidenceError, match="raw evidence hash mismatch"):
        load_supplementary_release_evidence(
            destination, parent_verification=PARENT
        )



def test_supplementary_evidence_rejects_primary_page_reused_with_query_string(tmp_path):
    metadata = {
        **METADATA,
        "source_url": "https://www.bls.gov/news.release/empsit.htm?view=table",
    }

    with pytest.raises(SupplementaryReleaseEvidenceError, match="separate publisher page"):
        record_supplementary_release_evidence(
            tmp_path / "supplementary",
            parent_verification=PARENT,
            payload=HTML,
            metadata=metadata,
        )


def test_supplementary_evidence_cannot_be_observed_before_parent_release(tmp_path):
    parent = deepcopy(PARENT)
    parent["available_at"] = "2099-01-01T00:00:00+00:00"

    with pytest.raises(SupplementaryReleaseEvidenceError, match="before its parent release"):
        record_supplementary_release_evidence(
            tmp_path / "supplementary",
            parent_verification=parent,
            payload=HTML,
            metadata=METADATA,
        )
