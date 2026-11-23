"""Cross-methodology ontology and evidence-based applicability contracts.

The catalog is a discovery taxonomy, not a claim that every concept appears in
every source or is empirically valid. Source-backed definitions must be attached
before a concept can be treated as understood or applied.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass, field
from typing import Literal

KnowledgeState = Literal["UNMAPPED", "SOURCE_FOUND", "EXTRACTED", "CROSS_CHECKED",
                         "FORMALIZED", "IMPLEMENTED", "RESEARCH_VALIDATED"]
Applicability = Literal["APPLICABLE", "PARTIALLY_APPLICABLE", "NOT_APPLICABLE",
                        "INSUFFICIENT_DATA", "CONFLICTING_DEFINITIONS", "UNVALIDATED"]


@dataclass(frozen=True)
class ConceptDefinition:
    concept_id: str
    domain: str
    canonical_name: str
    aliases: tuple[str, ...] = ()
    related_concepts: tuple[str, ...] = ()
    methodology_tags: tuple[str, ...] = ()
    knowledge_state: KnowledgeState = "UNMAPPED"
    source_evidence_ids: tuple[str, ...] = ()
    notes: str = ""

    def validate(self) -> None:
        if not self.concept_id or not self.domain or not self.canonical_name:
            raise ValueError("Concept identity, domain and canonical name are required")
        if self.knowledge_state != "UNMAPPED" and not self.source_evidence_ids:
            raise ValueError("Mapped concepts require source evidence IDs")


@dataclass(frozen=True)
class MethodologyRule:
    rule_id: str
    methodology_id: str
    name: str
    prerequisites: tuple[str, ...]
    conditions: tuple[str, ...]
    invalidation_conditions: tuple[str, ...]
    evidence_ids: tuple[str, ...]
    counter_evidence_ids: tuple[str, ...] = ()
    instruments_validated: tuple[str, ...] = ()
    status: Literal["SOURCE_ONLY", "FORMALIZED", "IMPLEMENTED", "RESEARCH_VALIDATED"] = "SOURCE_ONLY"

    def validate(self) -> None:
        if not self.rule_id or not self.methodology_id or not self.name:
            raise ValueError("Rule identity and name are required")
        if not self.evidence_ids:
            raise ValueError("A methodology rule must cite at least one source evidence")
        if self.status == "RESEARCH_VALIDATED" and not self.instruments_validated:
            raise ValueError("Research-validated rule must name validated instruments")


@dataclass(frozen=True)
class MethodologyAssessment:
    assessment_id: str
    methodology_id: str
    instrument: str
    timeframe: str
    as_of: str
    applicability: Applicability
    supporting_evidence_ids: tuple[str, ...] = ()
    contradicting_evidence_ids: tuple[str, ...] = ()
    missing_inputs: tuple[str, ...] = ()
    active_conditions: tuple[str, ...] = ()
    invalidation_conditions: tuple[str, ...] = ()
    alternative_interpretations: tuple[str, ...] = ()
    empirical_validation_status: str = "NOT_VALIDATED"

    def validate(self) -> None:
        if not all((self.assessment_id, self.methodology_id, self.instrument,
                    self.timeframe, self.as_of)):
            raise ValueError("Assessment identity, market and point-in-time are required")
        if self.applicability == "APPLICABLE" and not self.supporting_evidence_ids:
            raise ValueError("APPLICABLE requires supporting evidence")
        if self.applicability == "INSUFFICIENT_DATA" and not self.missing_inputs:
            raise ValueError("INSUFFICIENT_DATA must specify missing inputs")


# Broad cross-market taxonomy. Items remain UNMAPPED until linked to actual
# source passages; the list deliberately spans techniques, context and risk.
SEED_CONCEPTS = (
    ("market_structure", "swing_high", "Swing High", ("pivot high",)),
    ("market_structure", "swing_low", "Swing Low", ("pivot low",)),
    ("market_structure", "hh_hl_lh_ll", "HH/HL/LH/LL", ("market structure sequence",)),
    ("market_structure", "bos", "Break of Structure", ("BOS",)),
    ("market_structure", "choch", "Change of Character", ("CHoCH",)),
    ("market_structure", "mss", "Market Structure Shift", ("MSS",)),
    ("liquidity", "eqh", "Equal Highs", ("EQH",)),
    ("liquidity", "eql", "Equal Lows", ("EQL",)),
    ("liquidity", "bsl", "Buy-Side Liquidity", ("BSL",)),
    ("liquidity", "ssl", "Sell-Side Liquidity", ("SSL",)),
    ("liquidity", "irl", "Internal Range Liquidity", ("IRL",)),
    ("liquidity", "erl", "External Range Liquidity", ("ERL",)),
    ("liquidity", "sweep", "Liquidity Sweep", ("stop run", "liquidity grab")),
    ("imbalance", "fvg", "Fair Value Gap", ("FVG", "imbalance")),
    ("imbalance", "volume_imbalance", "Volume Imbalance", ()),
    ("supply_demand", "order_block", "Order Block", ("OB",)),
    ("supply_demand", "breaker_block", "Breaker Block", ("breaker",)),
    ("supply_demand", "mitigation_block", "Mitigation Block", ()),
    ("supply_demand", "supply_zone", "Supply Zone", ()),
    ("supply_demand", "demand_zone", "Demand Zone", ()),
    ("range", "dealing_range", "Dealing Range", ()),
    ("range", "premium_discount", "Premium and Discount", ()),
    ("range", "equilibrium", "Equilibrium", ("midpoint", "50 percent level")),
    ("sessions", "session_high_low", "Session High/Low", ()),
    ("sessions", "killzone", "Kill Zone", ("trading session window",)),
    ("time", "amd", "Accumulation Manipulation Distribution", ("AMD", "Power of Three")),
    ("time", "quarterly_theory", "Quarterly Theory", ()),
    ("wyckoff", "accumulation", "Wyckoff Accumulation", ()),
    ("wyckoff", "distribution", "Wyckoff Distribution", ()),
    ("wyckoff", "spring_upthrust", "Spring / Upthrust", ()),
    ("wyckoff", "sc", "Selling Climax", ("SC",)),
    ("wyckoff", "bc", "Buying Climax", ("BC",)),
    ("wyckoff", "sos_sow", "Sign of Strength / Weakness", ("SOS", "SOW")),
    ("volume", "volume_profile", "Volume Profile", ()),
    ("volume", "poc", "Point of Control", ("POC",)),
    ("volume", "vah_val", "Value Area High/Low", ("VAH", "VAL")),
    ("volume", "vwap", "Volume Weighted Average Price", ("VWAP",)),
    ("price_action", "candlestick_patterns", "Candlestick Patterns", ()),
    ("price_action", "support_resistance", "Support and Resistance", ()),
    ("price_action", "trendlines_channels", "Trendlines and Channels", ()),
    ("price_action", "chart_patterns", "Classical Chart Patterns", ()),
    ("quantitative", "atr", "Average True Range", ("ATR",)),
    ("quantitative", "realized_volatility", "Realized Volatility", ()),
    ("quantitative", "momentum", "Momentum", ()),
    ("quantitative", "efficiency_ratio", "Directional Efficiency Ratio", ()),
    ("quantitative", "regime", "Market Regime", ()),
    ("risk", "position_sizing", "Position Sizing", ()),
    ("risk", "stop_loss", "Stop Loss and Invalidation", ()),
    ("risk", "expectancy", "Expectancy and R-Multiples", ()),
    ("risk", "drawdown", "Drawdown", ()),
    ("macro", "rates", "Interest Rates and Yields", ()),
    ("macro", "inflation", "Inflation Data", ()),
    ("macro", "central_banks", "Central Bank Policy", ()),
    ("macro", "economic_calendar", "Economic Calendar Events", ()),
    ("intermarket", "dxy", "US Dollar Index", ("DXY",)),
    ("intermarket", "real_yields", "Real Yields", ()),
    ("intermarket", "correlation", "Cross-Asset Correlation", ()),
)


def seed_concept_catalog() -> list[ConceptDefinition]:
    return [
        ConceptDefinition(
            concept_id=concept_id, domain=domain, canonical_name=name,
            aliases=aliases, knowledge_state="UNMAPPED",
            notes="Seed taxonomy only; source mapping and definition review required.",
        )
        for domain, concept_id, name, aliases in SEED_CONCEPTS
    ]


def catalog_summary(concepts: list[ConceptDefinition]) -> dict:
    for concept in concepts:
        concept.validate()
    domains: dict[str, int] = {}
    states: dict[str, int] = {}
    for concept in concepts:
        domains[concept.domain] = domains.get(concept.domain, 0) + 1
        states[concept.knowledge_state] = states.get(concept.knowledge_state, 0) + 1
    return {"schema_version": "methodology-ontology/0.1.0",
            "concept_count": len(concepts), "domain_counts": domains,
            "knowledge_state_counts": states,
            "concepts": [asdict(item) for item in concepts]}
