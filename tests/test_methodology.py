import pytest
from market_intelligence.methodology import (
    ConceptDefinition, MethodologyAssessment, MethodologyRule, seed_concept_catalog,
)


def test_seed_catalog_covers_multiple_domains_and_stays_unmapped():
    concepts = seed_concept_catalog()
    domains = {item.domain for item in concepts}
    assert {"liquidity", "market_structure", "wyckoff", "volume",
            "price_action", "risk", "macro", "intermarket"} <= domains
    assert all(item.knowledge_state == "UNMAPPED" for item in concepts)


def test_mapped_concept_requires_source_evidence():
    item = ConceptDefinition("fvg", "imbalance", "Fair Value Gap",
                             knowledge_state="EXTRACTED")
    with pytest.raises(ValueError):
        item.validate()


def test_methodology_rule_requires_traceable_evidence():
    item = MethodologyRule("r1", "IPDA", "Range delivery", (), (), (), ())
    with pytest.raises(ValueError):
        item.validate()


def test_insufficient_data_requires_explicit_missing_inputs():
    item = MethodologyAssessment("a1", "WYCKOFF", "XAUUSD", "H1",
        "2026-01-01T00:00:00Z", "INSUFFICIENT_DATA")
    with pytest.raises(ValueError):
        item.validate()
