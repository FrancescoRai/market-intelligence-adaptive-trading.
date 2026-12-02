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

    assert graph["schema_version"] == "macro-evidence-graph/0.5.0"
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
        "supplementary_release_evidence": "MANUALLY_REVIEWED_OFFICIAL_PAGE_LINKED_TO_EXACT_PARENT_RELEASE; NOT_A_SEPARATE_RELEASE_VERIFICATION",
        "consensus": "POINT_IN_TIME_OBSERVATION_ONLY; NO_DIRECTIONAL_INTERPRETATION",
        "actuals": "MANUALLY_REVIEWED_TRANSCRIPTION_OR_EXACT_FINGERPRINTED_PUBLISHER_TABLE_CELL_WITH_PRIMARY_OR_SUPPLEMENTARY_PROVENANCE; NO_FUZZY_MATCHING",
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



def _release_schedule_event(**overrides):
    event = {
        "schema_version": "economic-release-event/0.1.0",
        "event_id": "BLS_CPI:2026-11",
        "event_version_id": "bls-version-nov-2026",
        "source_id": "SRC-BLS-RELEASE-SCHEDULE-HTML-2026-A",
        "event_code": "BLS_CPI",
        "event_title": "Consumer Price Index",
        "reference_period": "2026-11",
        "scheduled_at": "2026-12-10T13:30:00Z",
        "retrieved_at": "2026-11-24T09:00:00Z",
        "available_at": "2026-11-24T09:00:00Z",
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
        "epistemic_class": "OBSERVATION",
        "event_status": "SCHEDULED",
        "schedule_source_url": "https://www.bls.gov/schedule/news_release/cpi.htm",
    }
    event.update(overrides)
    return event


def _consensus_observation(**overrides):
    from market_intelligence.consensus_ledger import validate_consensus_observation

    record = {
        "schema_version": "macro-consensus-observation/0.1.0",
        "event_id": "BLS_CPI:2026-11",
        "event_version_id": "bls-version-nov-2026",
        "event_version_source_id": "SRC-BLS-RELEASE-SCHEDULE-HTML-2026-A",
        "metric_id": "CPI_U_ALL_ITEMS_MOM_SA",
        "measure_definition": "CPI-U all items month-over-month seasonally adjusted",
        "unit": "PERCENT",
        "reference_period": "2026-11",
        "seasonal_adjustment": "SA",
        "rate_basis": "MOM",
        "release_stage": "INITIAL",
        "value": "0.2",
        "forecast_type": "PROVIDER_CONSENSUS",
        "provider_id": "PROVIDER-EXAMPLE",
        "source_family_id": "SURVEY-FAMILY-EXAMPLE",
        "source_edition_id": "edition-2026-12-10-0900",
        "aggregation_method": "MEDIAN",
        "source_reference": "https://provider.example/research/cpi-consensus",
        "source_family_count": 12,
        "provider_updated_at": "2026-11-24T08:59:00Z",
        "first_seen_at": "2026-11-24T09:00:00Z",
        "available_at": "2026-11-24T09:00:00Z",
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
        "event_version_link_status": "VERIFIED_LOCAL_SCHEDULE_VERSION",
        "historical_availability_basis": "CURRENT_SYSTEM_CAPTURE",
        "scheduled_at": "2026-12-10T13:30:00Z",
        "source_payload_sha256": "c" * 64,
        "source_payload_hash_basis": "NORMALIZED_INPUT_FIELDS",
    }
    record.update(overrides)
    normalized = validate_consensus_observation(record)
    normalized["cutoff_verified"] = True
    return normalized


def test_macro_graph_links_consensus_and_release_verification_to_exact_schedule_version():
    context = macro_context()
    release_schedule_event = _release_schedule_event(
        event_id="BLS_CPI:2026-10",
        event_version_id="bls-version-oct-2026",
        reference_period="2026-10",
        scheduled_at="2026-11-10T13:30:00Z",
        retrieved_at="2026-10-30T09:00:00Z",
        available_at="2026-10-30T09:00:00Z",
    )
    consensus_schedule_event = _release_schedule_event()
    context["release_calendar_events"] = [
        release_schedule_event, consensus_schedule_event,
    ]
    context["release_verifications"] = [release_verification(
        publisher="BLS",
        publisher_source_id="SRC-BLS-OFFICIAL-RELEASE-PAGE-2026-A",
        source_url="https://www.bls.gov/news.release/cpi.htm",
        release_type="CPI",
        event_id="BLS_CPI:2026-10",
        event_version_id="bls-version-oct-2026",
        event_version_source_id="SRC-BLS-RELEASE-SCHEDULE-HTML-2026-A",
        event_version_link_status="VERIFIED_LOCAL_SCHEDULE_VERSION",
        reference_period="2026-10",
        scheduled_at="2026-11-10T13:30:00+00:00",
        publisher_declared_release_at="2026-11-10T13:30:00+00:00",
    )]
    context["consensus_observations"] = [_consensus_observation()]

    graph = build_macro_evidence_graph(context)
    schedule_node = next(
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_RELEASE_SCHEDULE_VERSION"
        and node["payload"]["event_version_id"] == "bls-version-nov-2026"
    )
    consensus_node = next(
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_CONSENSUS_OBSERVATION"
    )
    assert consensus_node["payload"]["point_in_time_eligible"] is True
    assert consensus_node["payload"]["value"] == "0.2"
    assert consensus_node["payload"]["source_reference"] == "https://provider.example/research/cpi-consensus"
    assert any(
        edge["source_node_id"] == consensus_node["node_id"]
        and edge["target_node_id"] == schedule_node["node_id"]
        and edge["relation"] == "EXPECTATION_FOR_EVENT_VERSION"
        for edge in graph["edges"]
    )
    assert graph["source_coverage"]["macro_consensus_observations"]["pre_release_verified_nodes"] == 1


def test_macro_graph_rejects_consensus_not_verified_at_cutoff():
    context = macro_context()
    record = _consensus_observation()
    record["cutoff_verified"] = False
    context["consensus_observations"] = [record]

    with pytest.raises(ValueError, match="not verified available at the graph cutoff"):
        build_macro_evidence_graph(context)



def test_macro_graph_rejects_calendar_version_first_seen_after_consensus():
    context = macro_context()
    late_schedule = _release_schedule_event(
        retrieved_at="2026-11-24T09:30:00Z",
        available_at="2026-11-24T09:30:00Z",
    )
    context["release_calendar_events"] = [late_schedule]
    context["consensus_observations"] = [_consensus_observation()]

    with pytest.raises(ValueError, match="calendar version not yet available at first_seen_at"):
        build_macro_evidence_graph(context)



def _macro_actual_observation(**overrides):
    from market_intelligence.macro_actual_ledger import validate_macro_actual_observation

    record = {
        "schema_version": "macro-actual-observation/0.1.0",
        "release_verification_id": "a" * 64,
        "event_id": "BEA_PCE:2026-09",
        "event_version_id": "BEA_PCE:2026-09:external-calendar-version-1",
        "metric_id": "PCE_PRICE_INDEX_MOM_SA",
        "measure_definition": "Personal consumption expenditures price index month-over-month seasonally adjusted",
        "unit": "PERCENT",
        "reference_period": "2026-09",
        "publisher_release_reference_period": "2026-09",
        "seasonal_adjustment": "SA",
        "rate_basis": "MOM",
        "release_stage": "INITIAL",
        "value": "0.3",
        "publisher": "BEA",
        "publisher_source_id": "SRC-BEA-OFFICIAL-RELEASE-PAGE-2026-A",
        "source_reference": "https://www.bea.gov/news/2026/personal-income-and-outlays-september-2026",
        "source_evidence_sha256": "b" * 64,
        "extraction_method": "MANUAL_VERIFIED_TRANSCRIPTION",
        "extractor_version": "manual-transcription/0.1.0",
        "epistemic_class": "OBSERVATION",
        "first_seen_at": "2026-11-24T11:00:00Z",
        "available_at": "2026-11-24T11:00:00Z",
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
    }
    record.update(overrides)
    normalized = validate_macro_actual_observation(record)
    normalized["cutoff_verified"] = True
    return normalized


def test_macro_graph_links_actual_to_exact_verified_release_and_raw_evidence():
    context = macro_context()
    context["release_verifications"] = [release_verification()]
    context["actual_observations"] = [_macro_actual_observation()]

    graph = build_macro_evidence_graph(context)
    actual_node = next(
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_ACTUAL_OBSERVATION"
    )
    release_node = next(
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_RELEASE_VERIFICATION"
    )
    assert actual_node["payload"]["value"] == "0.3"
    assert actual_node["payload"]["release_stage"] == "INITIAL"
    assert actual_node["payload"]["source_evidence_sha256"] == "b" * 64
    assert any(
        edge["source_node_id"] == actual_node["node_id"]
        and edge["target_node_id"] == release_node["node_id"]
        and edge["relation"] == "EXTRACTED_FROM_VERIFIED_RELEASE"
        for edge in graph["edges"]
    )
    assert graph["source_coverage"]["macro_actual_observations"]["initial_prints"] == 1


def test_macro_graph_rejects_actual_with_mismatched_raw_release_hash():
    context = macro_context()
    context["release_verifications"] = [release_verification()]
    context["actual_observations"] = [
        _macro_actual_observation(source_evidence_sha256="c" * 64)
    ]

    with pytest.raises(ValueError, match="provenance conflicts with its verified release"):
        build_macro_evidence_graph(context)


def test_macro_graph_rejects_actual_not_available_at_cutoff():
    context = macro_context()
    context["release_verifications"] = [release_verification()]
    context["actual_observations"] = [_macro_actual_observation(
        first_seen_at="2026-11-24T12:01:00Z",
        available_at="2026-11-24T12:01:00Z",
    )]

    with pytest.raises(ValueError, match="macro actual availability must equal first_seen_at and be <= as_of"):
        build_macro_evidence_graph(context)


def test_macro_graph_links_revision_to_immediately_preceding_actual():
    context = macro_context()
    context["release_verifications"] = [
        release_verification(),
        release_verification(
            verification_id="c" * 64,
            event_id="BEA_PCE:2026-10",
            event_version_id="BEA_PCE:2026-10:external-calendar-version-1",
            reference_period="2026-10",
            source_url="https://www.bea.gov/news/2026/personal-income-and-outlays-october-2026",
            evidence_sha256="d" * 64,
            scheduled_at="2026-11-24T11:15:00+00:00",
            publisher_declared_release_at="2026-11-24T11:15:00+00:00",
            first_seen_at="2026-11-24T11:20:00+00:00",
            last_verified_at="2026-11-24T11:20:00+00:00",
            available_at="2026-11-24T11:20:00+00:00",
        ),
    ]
    initial = _macro_actual_observation()
    revision = _macro_actual_observation(
        release_verification_id="c" * 64,
        event_id="BEA_PCE:2026-10",
        event_version_id="BEA_PCE:2026-10:external-calendar-version-1",
        publisher_release_reference_period="2026-10",
        source_reference="https://www.bea.gov/news/2026/personal-income-and-outlays-october-2026",
        source_evidence_sha256="d" * 64,
        release_stage="REVISION_1",
        revision_number=1,
        supersedes_actual_observation_id=initial["actual_observation_id"],
        value="0.2",
        first_seen_at="2026-11-24T11:30:00Z",
        available_at="2026-11-24T11:30:00Z",
    )
    revision = validate_actual_fixture_revision(revision)
    context["actual_observations"] = [initial, revision]

    graph = build_macro_evidence_graph(context)
    assert graph["source_coverage"]["macro_actual_observations"]["revisions"] == 1
    assert any(edge["relation"] == "REVISES" for edge in graph["edges"])


def validate_actual_fixture_revision(record):
    from market_intelligence.macro_actual_ledger import validate_macro_actual_observation

    normalized = validate_macro_actual_observation({
        key: value for key, value in record.items()
        if key != "cutoff_verified"
    })
    normalized["cutoff_verified"] = True
    return normalized



def test_macro_graph_rejects_actual_linked_to_unlinked_release_identity():
    context = macro_context()
    context["release_verifications"] = [release_verification(
        event_version_link_status="UNLINKED",
    )]
    context["actual_observations"] = [_macro_actual_observation()]

    with pytest.raises(ValueError, match="explicit, non-unlinked release event version"):
        build_macro_evidence_graph(context)



def test_macro_graph_preserves_exact_table_cell_extraction_evidence():
    context = macro_context()
    context["release_verifications"] = [release_verification()]
    context["actual_observations"] = [_macro_actual_observation(
        extraction_method="PUBLISHER_HTML_TABLE_EXACT_CELL",
        extractor_version="macro-release-tables/0.1.0",
        table_id="tbl_001_" + "a" * 16,
        table_fingerprint="a" * 64,
        table_caption="Table A",
        table_ordinal=1,
        row_index=2,
        column_index=2,
        header_row_index=1,
        row_label="All items",
        column_header="September 2026",
        raw_cell_text="0.3",
        numeric_prefix="",
        numeric_suffix="",
    )]

    graph = build_macro_evidence_graph(context)
    actual = next(
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_ACTUAL_OBSERVATION"
    )
    assert actual["payload"]["extraction_method"] == "PUBLISHER_HTML_TABLE_EXACT_CELL"
    assert actual["payload"]["table_extraction"]["table_fingerprint"] == "a" * 64
    assert actual["payload"]["table_extraction"]["row_label"] == "All items"



def test_macro_graph_rejects_exact_table_value_mismatch():
    context = macro_context()
    context["release_verifications"] = [release_verification()]
    mismatched = _macro_actual_observation()
    mismatched.update({
        "extraction_method": "PUBLISHER_HTML_TABLE_EXACT_CELL",
        "extractor_version": "macro-release-tables/0.1.0",
        "table_id": "tbl_001_" + "a" * 16,
        "table_fingerprint": "a" * 64,
        "table_caption": "Table A",
        "table_ordinal": 1,
        "row_index": 2,
        "column_index": 2,
        "header_row_index": 1,
        "row_label": "All items",
        "column_header": "September 2026",
        "raw_cell_text": "0.5",
        "numeric_prefix": "",
        "numeric_suffix": "",
    })
    context["actual_observations"] = [mismatched]

    with pytest.raises(ValueError, match="does not match its exact publisher table cell"):
        build_macro_evidence_graph(context)



def test_macro_evidence_graph_links_supplementary_page_to_exact_parent_release():
    context = macro_context()
    parent = release_verification()
    context["release_verifications"] = [parent]
    context["supplementary_release_evidence"] = [{
        "schema_version": "macro-supplementary-release-evidence/0.1.0",
        "supplementary_evidence_id": "c" * 64,
        "parent_release_verification_id": parent["verification_id"],
        "event_id": parent["event_id"],
        "event_version_id": parent["event_version_id"],
        "publisher": parent["publisher"],
        "publisher_source_id": parent["publisher_source_id"],
        "parent_reference_period": parent["reference_period"],
        "source_url": "https://www.bea.gov/news/2026/personal-income-and-outlays-september-2026/table",
        "evidence_role": "SUPPLEMENTARY_RELEASE_TABLE",
        "expected_page_title": "Table 2. Personal Income and Its Disposition",
        "expected_reference_period_label": "September 2026",
        "expected_page_marker": "Personal consumption expenditures",
        "source_review_status": "MANUALLY_CONFIRMED_OFFICIAL_SUPPLEMENT",
        "linkage_basis": "PARENT_RELEASE_VERIFICATION_ID_AND_EVENT_VERSION_ID",
        "first_seen_at": "2026-11-24T11:00:00+00:00",
        "available_at": "2026-11-24T11:00:00+00:00",
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
        "evidence_sha256": "d" * 64,
        "evidence_bytes": 1024,
    }]

    graph = build_macro_evidence_graph(context)
    supplementary = next(
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_SUPPLEMENTARY_RELEASE_EVIDENCE"
    )
    parent_node = next(
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_RELEASE_VERIFICATION"
    )
    edge = next(
        edge for edge in graph["edges"]
        if edge["relation"] == "SUPPLEMENTARY_EVIDENCE_FOR_RELEASE"
    )

    assert edge["source_node_id"] == supplementary["node_id"]
    assert edge["target_node_id"] == parent_node["node_id"]
    assert graph["source_coverage"]["macro_supplementary_release_evidence"]["included_nodes"] == 1


def test_macro_evidence_graph_rejects_supplementary_page_for_wrong_parent():
    context = macro_context()
    parent = release_verification()
    context["release_verifications"] = [parent]
    context["supplementary_release_evidence"] = [{
        "schema_version": "macro-supplementary-release-evidence/0.1.0",
        "supplementary_evidence_id": "c" * 64,
        "parent_release_verification_id": "f" * 64,
        "event_id": parent["event_id"],
        "event_version_id": parent["event_version_id"],
        "publisher": parent["publisher"],
        "publisher_source_id": parent["publisher_source_id"],
        "parent_reference_period": parent["reference_period"],
        "source_url": "https://www.bea.gov/news/2026/personal-income-and-outlays-september-2026/table",
        "evidence_role": "SUPPLEMENTARY_RELEASE_TABLE",
        "expected_page_title": "Table 2",
        "expected_reference_period_label": "September 2026",
        "expected_page_marker": "Personal consumption expenditures",
        "source_review_status": "MANUALLY_CONFIRMED_OFFICIAL_SUPPLEMENT",
        "linkage_basis": "PARENT_RELEASE_VERIFICATION_ID_AND_EVENT_VERSION_ID",
        "first_seen_at": "2026-11-24T11:00:00+00:00",
        "available_at": "2026-11-24T11:00:00+00:00",
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
        "evidence_sha256": "d" * 64,
        "evidence_bytes": 1024,
    }]

    with pytest.raises(ValueError, match="parent release node"):
        build_macro_evidence_graph(context)



def _supplementary_bea_record(parent, evidence_id="c" * 64):
    return {
        "schema_version": "macro-supplementary-release-evidence/0.1.0",
        "supplementary_evidence_id": evidence_id,
        "parent_release_verification_id": parent["verification_id"],
        "event_id": parent["event_id"],
        "event_version_id": parent["event_version_id"],
        "publisher": parent["publisher"],
        "publisher_source_id": parent["publisher_source_id"],
        "parent_reference_period": parent["reference_period"],
        "source_url": "https://www.bea.gov/news/2026/personal-income-and-outlays-september-2026/table",
        "evidence_role": "SUPPLEMENTARY_RELEASE_TABLE",
        "expected_page_title": "Table 2. Personal Income and Its Disposition",
        "expected_reference_period_label": "September 2026",
        "expected_page_marker": "Personal consumption expenditures",
        "source_review_status": "MANUALLY_CONFIRMED_OFFICIAL_SUPPLEMENT",
        "linkage_basis": "PARENT_RELEASE_VERIFICATION_ID_AND_EVENT_VERSION_ID",
        "first_seen_at": "2026-11-24T10:30:00+00:00",
        "available_at": "2026-11-24T10:30:00+00:00",
        "availability_basis": "FIRST_OBSERVED_BY_SYSTEM",
        "evidence_sha256": "d" * 64,
        "evidence_bytes": 1024,
    }


def test_macro_graph_links_actual_to_supplementary_page_and_parent_release():
    context = macro_context()
    parent = release_verification()
    supplementary = _supplementary_bea_record(parent)
    context["release_verifications"] = [parent]
    context["supplementary_release_evidence"] = [supplementary]
    context["actual_observations"] = [_macro_actual_observation(
        schema_version="macro-actual-observation/0.2.0",
        value="0.3",
        extraction_method="PUBLISHER_HTML_TABLE_EXACT_CELL",
        extractor_version="macro-release-tables/0.1.0",
        table_id="tbl_001_" + "e" * 16,
        table_fingerprint="e" * 64,
        table_caption="Table 2. Personal Income and Its Disposition",
        table_ordinal=1,
        row_index=2,
        column_index=1,
        header_row_index=0,
        row_label="PCE price index",
        column_header="September 2026",
        raw_cell_text="0.3",
        numeric_prefix="",
        numeric_suffix="",
        supplementary_evidence_id=supplementary["supplementary_evidence_id"],
        source_reference=supplementary["source_url"],
        source_evidence_sha256=supplementary["evidence_sha256"],
        first_seen_at="2026-11-24T11:00:00+00:00",
        available_at="2026-11-24T11:00:00+00:00",
    )]

    graph = build_macro_evidence_graph(context)
    actual_node = next(
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_ACTUAL_OBSERVATION"
    )
    supplementary_node = next(
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_SUPPLEMENTARY_RELEASE_EVIDENCE"
    )
    parent_node = next(
        node for node in graph["nodes"]
        if node["node_type"] == "MACRO_RELEASE_VERIFICATION"
    )

    assert any(
        edge["source_node_id"] == actual_node["node_id"]
        and edge["target_node_id"] == parent_node["node_id"]
        and edge["relation"] == "EXTRACTED_FROM_VERIFIED_RELEASE"
        for edge in graph["edges"]
    )
    assert any(
        edge["source_node_id"] == actual_node["node_id"]
        and edge["target_node_id"] == supplementary_node["node_id"]
        and edge["relation"] == "EXTRACTED_FROM_SUPPLEMENTARY_RELEASE_EVIDENCE"
        for edge in graph["edges"]
    )


def test_macro_graph_rejects_actual_with_mismatched_supplementary_hash():
    context = macro_context()
    parent = release_verification()
    supplementary = _supplementary_bea_record(parent)
    context["release_verifications"] = [parent]
    context["supplementary_release_evidence"] = [supplementary]
    context["actual_observations"] = [_macro_actual_observation(
        schema_version="macro-actual-observation/0.2.0",
        value="0.3",
        extraction_method="PUBLISHER_HTML_TABLE_EXACT_CELL",
        extractor_version="macro-release-tables/0.1.0",
        table_id="tbl_001_" + "e" * 16,
        table_fingerprint="e" * 64,
        table_caption="Table 2",
        table_ordinal=1,
        row_index=2,
        column_index=1,
        header_row_index=0,
        row_label="PCE price index",
        column_header="September 2026",
        raw_cell_text="0.3",
        numeric_prefix="",
        numeric_suffix="",
        supplementary_evidence_id=supplementary["supplementary_evidence_id"],
        source_reference=supplementary["source_url"],
        source_evidence_sha256="f" * 64,
        first_seen_at="2026-11-24T11:00:00+00:00",
        available_at="2026-11-24T11:00:00+00:00",
    )]

    with pytest.raises(ValueError, match="provenance conflicts with its supplementary evidence"):
        build_macro_evidence_graph(context)
