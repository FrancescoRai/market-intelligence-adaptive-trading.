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

    assert graph["schema_version"] == "macro-evidence-graph/0.1.0"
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
