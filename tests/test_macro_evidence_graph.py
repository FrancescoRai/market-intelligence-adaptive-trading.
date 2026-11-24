from copy import deepcopy

import pytest

from market_intelligence.macro_data import stable_observation_id
from market_intelligence.macro_evidence_graph import build_macro_evidence_graph
from market_intelligence.macro_features import build_treasury_curve_features


CUTOFF = "2026-11-24T12:00:00+00:00"
AVAILABLE = "2026-11-24T10:00:00+00:00"


def observation(series_id, value):
    record = {
        "schema_version": "macro-observation/0.1.0",
        "source_id": "SRC-TREASURY-DAILY-RATES-XML-2026-A",
        "series_id": series_id,
        "observation_date": "2026-11-23",
        "value": str(value),
        "unit": "PERCENT_PER_ANNUM",
        "source_record_id": f"2026-11-23:{series_id}",
        "retrieved_at": AVAILABLE,
        "available_at": AVAILABLE,
        "published_at": None,
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
        "point_in_time_eligible": True,
        "temporal_integrity_status": "FIRST_SEEN_SNAPSHOT_ONLY",
        "epistemic_class": "OBSERVATION",
    }
    record["observation_id"] = stable_observation_id(record)
    return record


def macro_context():
    records = [
        observation("TREASURY_NOMINAL_2Y", "4.00"),
        observation("TREASURY_NOMINAL_10Y", "4.50"),
        observation("TREASURY_REAL_10Y", "2.00"),
    ]
    context = build_treasury_curve_features(records, as_of=CUTOFF)
    return context


def test_macro_evidence_graph_links_calculations_to_exact_source_observations():
    graph = build_macro_evidence_graph(macro_context())

    assert graph["schema_version"] == "macro-evidence-graph/0.2.0"
    assert graph["instrument"] == "US_MACRO"
    assert graph["timeframe"] == "DAILY"
    assert graph["node_count"] == 5
    assert graph["edge_count"] == 4
    assert {node["epistemic_class"] for node in graph["nodes"]} == {
        "OBSERVATION", "CALCULATION",
    }
    assert {edge["relation"] for edge in graph["edges"]} == {"DERIVED_FROM"}
    assert all(edge["basis"] == "EXPLICIT_OBSERVATION_ID_DEPENDENCY" for edge in graph["edges"])


def test_macro_evidence_graph_is_deterministic_for_identical_context():
    context = macro_context()

    assert build_macro_evidence_graph(context) == build_macro_evidence_graph(context)


def test_macro_evidence_graph_rejects_missing_dependency_instead_of_guessing():
    context = macro_context()
    context["features"][0]["derived_from_observation_ids"] = ["missing-observation"]

    with pytest.raises(ValueError, match="references missing observation"):
        build_macro_evidence_graph(context)


def test_macro_evidence_graph_rejects_future_observation():
    context = macro_context()
    context["source_observations"][0]["available_at"] = "2026-11-24T12:01:00+00:00"

    with pytest.raises(ValueError, match="after as_of"):
        build_macro_evidence_graph(context)


def test_macro_evidence_graph_rejects_feature_available_before_dependency():
    context = macro_context()
    context["features"][0]["available_at"] = "2026-11-24T09:59:00+00:00"

    with pytest.raises(ValueError, match="precedes a dependency"):
        build_macro_evidence_graph(context)


def test_macro_evidence_graph_rejects_duplicate_observation_identity():
    context = macro_context()
    context["source_observations"].append(deepcopy(context["source_observations"][0]))

    with pytest.raises(ValueError, match="duplicate macro observation_id"):
        build_macro_evidence_graph(context)


def test_macro_evidence_graph_does_not_infer_direction_or_causality():
    graph = build_macro_evidence_graph(macro_context())

    assert graph["relationship_policy"] == {
        "directional_interpretation": "NOT_INFERRED",
        "causality": "NOT_INFERRED",
        "feature_dependencies": "EXPLICIT_ONLY",
        "release_publication": "VERIFIED_PUBLISHER_PAGE_AND_FIRST_SEEN_AFTER_RELEASE",
    }



def test_macro_evidence_graph_rejects_observation_identity_tampering():
    context = macro_context()
    context["source_observations"][0]["value"] = "99.99"

    with pytest.raises(ValueError, match="identity does not match"):
        build_macro_evidence_graph(context)


def test_macro_evidence_graph_rejects_feature_source_lineage_mismatch():
    context = macro_context()
    context["features"][0]["source_ids"] = ["UNRELATED_SOURCE"]

    with pytest.raises(ValueError, match="source_ids do not match"):
        build_macro_evidence_graph(context)



def test_macro_evidence_graph_rejects_first_seen_basis_mismatch():
    context = macro_context()
    context["source_observations"][0]["availability_basis"] = "SOURCE_PUBLICATION_TIME"

    with pytest.raises(ValueError, match="invalid availability_basis"):
        build_macro_evidence_graph(context)


def test_macro_evidence_graph_rejects_non_string_dependency_ids():
    context = macro_context()
    context["features"][0]["derived_from_observation_ids"] = [{"id": "not-an-id"}]

    with pytest.raises(ValueError, match="source observation ID dependencies"):
        build_macro_evidence_graph(context)



def release_verification(**overrides):
    record = {
        "schema_version": "macro-release-verification/0.2.0",
        "verification_id": "a" * 64,
        "event_id": "BEA_PCE:2026-09",
        "event_version_id": "BEA_PCE:2026-09:external-calendar-version-1",
        "event_version_source_id": "SRC-BEA-RELEASE-CALENDAR-MANUAL-REFERENCE",
        "event_version_link_status": "EXTERNAL_REFERENCE_UNVERIFIED",
        "publisher_statement_kind": "EMBARGO_NOTICE",
        "release_type": "PERSONAL_INCOME_OUTLAYS",
        "publisher": "BEA",
        "publisher_source_id": "SRC-BEA-OFFICIAL-RELEASE-PAGE-2026-A",
        "source_url": "https://www.bea.gov/news/2026/personal-income-and-outlays-september-2026",
        "reference_period": "2026-09",
        "scheduled_at": "2026-10-29T12:30:00+00:00",
        "publisher_declared_release_at": "2026-10-29T12:30:00+00:00",
        "first_seen_at": AVAILABLE,
        "last_verified_at": AVAILABLE,
        "available_at": AVAILABLE,
        "actual_published_at": None,
        "verification_status": "VERIFIED_PUBLISHED",
        "public_data_eligible": True,
        "evidence_sha256": "b" * 64,
    }
    record.update(overrides)
    return record


def test_macro_evidence_graph_includes_only_point_in_time_verified_release_nodes():
    context = macro_context()
    context["release_verifications"] = [release_verification()]

    graph = build_macro_evidence_graph(context)
    release_nodes = [
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_RELEASE_VERIFICATION"
    ]

    assert len(release_nodes) == 1
    assert release_nodes[0]["available_at"] == AVAILABLE
    assert release_nodes[0]["payload"]["actual_published_at"] is None
    assert graph["source_coverage"]["macro_release_verifications"] == {
        "eligible_rows": 1,
        "included_nodes": 1,
        "not_public_eligible_rows": 0,
    }


def test_macro_evidence_graph_excludes_embargoed_release_from_public_context():
    context = macro_context()
    context["release_verifications"] = [release_verification(
        verification_id="c" * 64,
        verification_status="EMBARGOED_OR_EARLY_ACCESS",
        public_data_eligible=False,
        available_at=None,
        publisher_declared_release_at="2026-11-24T10:30:00+00:00",
    )]

    graph = build_macro_evidence_graph(context)

    assert not any(
        node["node_type"] == "MACRO_RELEASE_VERIFICATION"
        for node in graph["nodes"]
    )
    assert graph["source_coverage"]["macro_release_verifications"]["not_public_eligible_rows"] == 1


def test_macro_evidence_graph_rejects_release_observed_after_as_of():
    context = macro_context()
    context["release_verifications"] = [release_verification(
        first_seen_at="2026-11-24T12:01:00+00:00",
        last_verified_at="2026-11-24T12:01:00+00:00",
        available_at="2026-11-24T12:01:00+00:00",
    )]

    with pytest.raises(ValueError, match="release verification after as_of"):
        build_macro_evidence_graph(context)


def test_macro_evidence_graph_rejects_inferred_actual_publication_timestamp():
    context = macro_context()
    context["release_verifications"] = [release_verification(
        actual_published_at="2026-10-29T12:30:00+00:00",
    )]

    with pytest.raises(ValueError, match="cannot infer actual_published_at"):
        build_macro_evidence_graph(context)



def test_macro_evidence_graph_exposes_release_event_version_and_statement_kind():
    context = macro_context()
    context["release_verifications"] = [release_verification()]
    graph = build_macro_evidence_graph(context)
    node = next(
        item for item in graph["nodes"]
        if item["node_type"] == "MACRO_RELEASE_VERIFICATION"
    )

    assert node["payload"]["event_version_id"] == "BEA_PCE:2026-09:external-calendar-version-1"
    assert node["payload"]["event_version_link_status"] == "EXTERNAL_REFERENCE_UNVERIFIED"
    assert node["payload"]["publisher_statement_kind"] == "EMBARGO_NOTICE"


def test_macro_evidence_graph_rejects_verified_event_link_without_source_id():
    context = macro_context()
    context["release_verifications"] = [release_verification(
        event_version_link_status="VERIFIED_LOCAL_SCHEDULE_VERSION",
        event_version_source_id=None,
    )]

    with pytest.raises(ValueError, match="requires event_version_source_id"):
        build_macro_evidence_graph(context)
