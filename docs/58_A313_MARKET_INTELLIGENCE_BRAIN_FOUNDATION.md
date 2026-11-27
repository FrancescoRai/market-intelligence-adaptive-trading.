# A313 — Market Intelligence Brain Foundation (integration batch)

This batch creates and connects three foundational components to the existing offline intelligence cycle.

## 1. Hierarchical horizon coverage
`horizon_coverage.py` defines coverage groupings:
- Monthly: MN1
- Weekly: W1
- Daily: D1
- Strategic: MN1/W1/D1
- Tactical: H4/H1
- Operational: M30/M15/M5/M1

The cycle currently derives availability only from its actual Parquet inventory. Missing horizons remain unavailable; the coverage labels do not imply predictive skill.

## 2. Cross-domain relationships
`cross_domain_relationships.py` consumes explicit source-supplied relationship observations embedded in normalized domain records. It enforces a freshness window, preserves source/evidence identifiers and labels the relation as non-causal. It does not calculate correlations from mismatched time series or infer relationships from narrative.

## 3. Local reasoner request contract
`local_reasoner_contract.py` builds a provider-neutral request envelope, including instructions to cite supplied evidence, separate observation/interpretation/hypothesis/forecast/unknown, expose missing inputs, produce alternatives with trigger/invalidation, and not authorize execution. A response validator checks claim classes, evidence IDs, and trigger/invalidation presence. No model is loaded or invoked yet.

## Integration
The offline cycle now embeds:
- Global Market Context
- Explicit Cross-domain relationship observations and a persisted report
- Hierarchical timeframe coverage
- Provider-neutral reasoner request

## Tests
Tests cover horizon partial coverage, relationship freshness/explicit metadata, and response evidence-reference validation. Tests were authored but not run.

## Remaining major implementation
Market-data feed acquisition/monitoring, structured options/GEX, Fed and economic calendar provider adapters, global news/geopolitical ingestion, local model runtime selection and invocation, prompt/context reduction, report UX, robust point-in-time macro event dataset, empirically validated cross-market calculations, level/structure synthesis, calibrated forecasting, paper/shadow loop and risk gate remain unimplemented or only partial. No live trading or order authorization.
