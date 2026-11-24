from datetime import datetime, timezone
import json

import pytest

from market_intelligence.consensus_ledger import (
    ConsensusLedgerError,
    load_consensus_observations,
    record_consensus_observation,
    validate_consensus_observation,
)


def consensus_record(**overrides):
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
        "value": "0.2000",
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
        "source_payload_sha256": "a" * 64,
        "source_payload_hash_basis": "NORMALIZED_INPUT_FIELDS",
    }
    record.update(overrides)
    return record


def test_consensus_snapshot_is_immutable_and_cutoff_scoped(tmp_path):
    record = consensus_record()
    first = record_consensus_observation(tmp_path, record)
    second = record_consensus_observation(tmp_path, record)
    assert first == second

    visible = load_consensus_observations(
        tmp_path, as_of="2026-11-24T09:01:00Z"
    )
    assert len(visible) == 1
    assert visible[0]["cutoff_verified"] is True
    assert visible[0]["point_in_time_status"] == "PRE_RELEASE_VERIFIED"
    assert visible[0]["point_in_time_eligible"] is True
    assert visible[0]["value"] == "0.2000"
    assert visible[0]["source_family_count"] == 12

    before_capture = load_consensus_observations(
        tmp_path, as_of="2026-11-24T08:59:59Z"
    )
    assert before_capture == []


def test_consensus_after_scheduled_release_is_not_pre_release_eligible():
    record = validate_consensus_observation(consensus_record(
        first_seen_at="2026-12-10T13:31:00Z",
        available_at="2026-12-10T13:31:00Z",
        provider_updated_at="2026-12-10T13:30:30Z",
    ))
    assert record["point_in_time_status"] == "AFTER_SCHEDULED_RELEASE"
    assert record["point_in_time_eligible"] is False


def test_unverified_event_reference_is_not_pre_release_eligible():
    record = validate_consensus_observation(consensus_record(
        event_version_link_status="EXTERNAL_REFERENCE_UNVERIFIED",
    ))
    assert record["point_in_time_status"] == "PRE_RELEASE_TIME_ONLY"
    assert record["point_in_time_eligible"] is False


def test_historical_provider_value_without_availability_proof_is_not_eligible():
    record = validate_consensus_observation(consensus_record(
        historical_availability_basis="HISTORICAL_AVAILABILITY_UNVERIFIED",
    ))
    assert record["point_in_time_status"] == "HISTORICAL_AVAILABILITY_UNVERIFIED"
    assert record["point_in_time_eligible"] is False


def test_consensus_rejects_backdated_available_at():
    with pytest.raises(ConsensusLedgerError, match="must equal first_seen_at"):
        validate_consensus_observation(consensus_record(
            available_at="2026-11-24T08:00:00Z",
        ))


def test_consensus_rejects_provider_update_after_first_seen():
    with pytest.raises(ConsensusLedgerError, match="cannot be later than first_seen_at"):
        validate_consensus_observation(consensus_record(
            provider_updated_at="2026-11-24T09:00:01Z",
        ))


def test_consensus_rejects_non_finite_decimal_values():
    with pytest.raises(ConsensusLedgerError, match="finite decimal"):
        validate_consensus_observation(consensus_record(value="NaN"))


def test_consensus_requires_source_id_for_verified_event_link():
    with pytest.raises(ConsensusLedgerError, match="requires event_version_source_id"):
        validate_consensus_observation(consensus_record(
            event_version_source_id=None,
        ))


def test_consensus_cutoff_flag_cannot_be_forged_in_persisted_record():
    with pytest.raises(ConsensusLedgerError, match="derived at query time"):
        validate_consensus_observation(consensus_record(cutoff_verified=True))


def test_consensus_payload_tampering_is_detected(tmp_path):
    path = record_consensus_observation(tmp_path, consensus_record())
    envelope = json.loads(path.read_text(encoding="utf-8"))
    envelope["payload"]["value"] = "999"
    path.write_text(json.dumps(envelope), encoding="utf-8")

    with pytest.raises(ConsensusLedgerError, match="payload hash mismatch"):
        load_consensus_observations(tmp_path, as_of="2026-11-24T09:01:00Z")



def test_consensus_requires_traceable_source_reference():
    with pytest.raises(ConsensusLedgerError, match="source_reference"):
        validate_consensus_observation(consensus_record(source_reference=None))



def test_consensus_rejects_binary_float_value_input():
    with pytest.raises(ConsensusLedgerError, match="decimal string"):
        validate_consensus_observation(consensus_record(value=0.2))
