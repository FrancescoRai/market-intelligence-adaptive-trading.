# A312 — Global Market Context Bridge

## Implementation
Added `global_market_context.py`, a deterministic point-in-time composition layer for local normalized snapshots across 11 domains: equities, rates, central banks, macro, options, positioning, intermarket, news/geopolitics, sentiment, commodities and crypto.

Each domain archive is stored at `data/global_context/<domain>/*.json`. Each file contains an `observations` list; each observation carries `observed_at`, `available_at`, `source`, optional `observation_id`, `values` object and optional provenance. Only records available by the requested cutoff are included.

## Offline cycle integration
The offline intelligence cycle now loads, persists and embeds the domain context snapshot in its packet, with explicit coverage, missing domains, archive issues and hash. Empty/missing domain archives are transparent and do not manufacture context.

## Data envelope example
```json
{
  "observations": [{
    "observation_id": "example-1",
    "source": "reviewed-source",
    "observed_at": "2026-11-27T12:00:00Z",
    "available_at": "2026-11-27T12:00:00Z",
    "values": {"metric": 1.23},
    "provenance": "provider/source reference"
  }]
}
```

## Limits
This is not yet feed acquisition or AI reasoning. It is the point-in-time normalized bridge; providers, schema-specific parsers, cross-domain causal relations, options/GEX analysis and local reasoning model orchestration remain follow-up work. No directional score or trading signal is generated. Live trading remains disabled.
