import json

import pytest

from market_intelligence.macro_actual_ledger import (
    MacroActualLedgerConflict,
    MacroActualLedgerError,
    load_macro_actual_observations,
    record_macro_actual_observation,
    validate_macro_actual_observation,
)


def actual_record(**overrides):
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
    }
    record.update(overrides)
    return record


def test_actual_ledger_assigns_first_seen_and_preserves_decimal_string(tmp_path):
    path = record_macro_actual_observation(tmp_path, actual_record())
    records = load_macro_actual_observations(
        tmp_path, as_of="2099-01-01T00:00:00Z"
    )

    assert len(records) == 1
    record = records[0]
    assert path.stem == record["actual_observation_id"]
    assert record["value"] == "0.3"
    assert record["release_stage"] == "INITIAL"
    assert record["revision_number"] == 0
    assert record["first_seen_at"] == record["available_at"]
    assert record["availability_basis"] == "FIRST_OBSERVED_BY_SYSTEM"
    assert record["cutoff_verified"] is True


def test_actual_ledger_rejects_caller_supplied_availability(tmp_path):
    with pytest.raises(MacroActualLedgerError, match="system-assigned availability"):
        record_macro_actual_observation(tmp_path, actual_record(
            first_seen_at="2026-10-29T12:31:00Z",
            available_at="2026-10-29T12:31:00Z",
            availability_basis="FIRST_OBSERVED_BY_SYSTEM",
        ))


def test_actual_ledger_rejects_binary_float_value():
    with pytest.raises(MacroActualLedgerError, match="decimal string"):
        validate_macro_actual_observation(actual_record(value=0.3))


def test_actual_ledger_requires_exact_official_publisher_source():
    with pytest.raises(MacroActualLedgerError, match="official publisher HTTPS host"):
        validate_macro_actual_observation(actual_record(
            source_reference="https://example.com/fake-release",
        ))


def test_actual_ledger_requires_verified_release_evidence_hash():
    with pytest.raises(MacroActualLedgerError, match="source_evidence_sha256"):
        validate_macro_actual_observation(actual_record(
            source_evidence_sha256="not-a-hash",
        ))


def test_actual_ledger_revision_must_extend_initial_print(tmp_path):
    initial_path = record_macro_actual_observation(tmp_path, actual_record())
    initial_id = initial_path.stem

    revision_path = record_macro_actual_observation(
        tmp_path,
        actual_record(
            release_stage="REVISION_1",
            supersedes_actual_observation_id=initial_id,
            event_id="BEA_PCE:2026-10",
            event_version_id="BEA_PCE:2026-10:external-calendar-version-1",
            publisher_release_reference_period="2026-10",
            release_verification_id="c" * 64,
            source_evidence_sha256="c" * 64,
            source_reference="https://www.bea.gov/news/2026/personal-income-and-outlays-october-2026",
            value="0.2",
        ),
    )
    records = load_macro_actual_observations(
        tmp_path, as_of="2099-01-01T00:00:00Z"
    )
    assert len(records) == 2
    revision = next(item for item in records if item["release_stage"] == "REVISION_1")
    assert revision["supersedes_actual_observation_id"] == initial_id
    assert revision["revision_number"] == 1
    assert revision["value"] == "0.2"
    assert revision_path.stem == revision["actual_observation_id"]


def test_actual_ledger_rejects_revision_without_predecessor(tmp_path):
    with pytest.raises(MacroActualLedgerError, match="predecessor does not exist"):
        record_macro_actual_observation(
            tmp_path,
            actual_record(
                release_stage="REVISION_1",
                supersedes_actual_observation_id="actual_missing",
                value="0.2",
            ),
        )


def test_actual_ledger_rejects_revision_that_changes_metric_semantics(tmp_path):
    initial_path = record_macro_actual_observation(tmp_path, actual_record())
    with pytest.raises(MacroActualLedgerError, match="changes the identity or semantics"):
        record_macro_actual_observation(
            tmp_path,
            actual_record(
                release_stage="REVISION_1",
                supersedes_actual_observation_id=initial_path.stem,
                unit="INDEX",
            ),
        )


def test_actual_ledger_rejects_duplicate_initial_print(tmp_path):
    record_macro_actual_observation(tmp_path, actual_record())
    with pytest.raises(MacroActualLedgerConflict, match="record already exists for this event metric release stage"):
        record_macro_actual_observation(tmp_path, actual_record(value="0.4"))


def test_actual_ledger_detects_payload_tampering(tmp_path):
    path = record_macro_actual_observation(tmp_path, actual_record())
    envelope = json.loads(path.read_text(encoding="utf-8"))
    envelope["payload"]["value"] = "99"
    path.write_text(json.dumps(envelope), encoding="utf-8")

    with pytest.raises(MacroActualLedgerError, match="payload hash mismatch"):
        load_macro_actual_observations(tmp_path)



def test_actual_ledger_cutoff_excludes_values_not_yet_transcribed(tmp_path):
    record_macro_actual_observation(tmp_path, actual_record())
    assert load_macro_actual_observations(
        tmp_path, as_of="2000-01-01T00:00:00Z"
    ) == []



def test_actual_ledger_accepts_fingerprinted_exact_table_extraction():
    record = validate_macro_actual_observation(actual_record(
        first_seen_at="2026-10-29T12:31:00Z",
        available_at="2026-10-29T12:31:00Z",
        availability_basis="FIRST_OBSERVED_BY_SYSTEM",
        value="0.5",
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
        raw_cell_text="0.5",
        numeric_prefix="",
        numeric_suffix="",
    ))
    assert record["extraction_method"] == "PUBLISHER_HTML_TABLE_EXACT_CELL"
    assert record["value"] == "0.5"
    assert record["table_fingerprint"] == "a" * 64



def test_actual_ledger_rejects_value_that_differs_from_raw_table_cell():
    with pytest.raises(MacroActualLedgerError, match="do not match the raw publisher table cell"):
        validate_macro_actual_observation(actual_record(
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
            raw_cell_text="0.5",
            numeric_prefix="",
            numeric_suffix="",
        ))



def test_actual_ledger_rejects_table_id_not_bound_to_fingerprint():
    with pytest.raises(MacroActualLedgerError, match="table_id does not match"):
        validate_macro_actual_observation(actual_record(
            value="0.5",
            extraction_method="PUBLISHER_HTML_TABLE_EXACT_CELL",
            extractor_version="macro-release-tables/0.1.0",
            table_id="tbl_001_" + "b" * 16,
            table_fingerprint="a" * 64,
            table_caption="Table A",
            table_ordinal=1,
            row_index=2,
            column_index=2,
            header_row_index=1,
            row_label="All items",
            column_header="September 2026",
            raw_cell_text="0.5",
            numeric_prefix="",
            numeric_suffix="",
        ))



def test_actual_ledger_accepts_supplementary_id_for_exact_cell_extraction():
    record = validate_macro_actual_observation(actual_record(
        schema_version="macro-actual-observation/0.2.0",
        first_seen_at="2026-10-29T12:31:00Z",
        available_at="2026-10-29T12:31:00Z",
        availability_basis="FIRST_OBSERVED_BY_SYSTEM",
        value="0.5",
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
        raw_cell_text="0.5",
        numeric_prefix="",
        numeric_suffix="",
        supplementary_evidence_id="c" * 64,
    ))

    assert record["supplementary_evidence_id"] == "c" * 64


def test_actual_ledger_rejects_supplementary_id_for_manual_transcription():
    with pytest.raises(MacroActualLedgerError, match="only for exact publisher table extraction"):
        validate_macro_actual_observation(actual_record(
            supplementary_evidence_id="c" * 64,
        ))
