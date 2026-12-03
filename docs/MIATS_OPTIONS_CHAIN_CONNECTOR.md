# MIATS options-chain evidence connector

## Purpose and boundary

This connector imports a provider-supplied local options-chain snapshot, validates source/product identity, contract multiplier, venue, settlement, expiry, strike, call/put, open interest, volume and quote time, then archives it immutably by hash. The shadow runtime loads only snapshots received by its cutoff and for the requested instrument. The local analyst sees expiry and open-interest distributions with coverage/model metadata.

The contract implements descriptive P0/P1 evidence only:

- **P0:** open interest and volume by contract/expiry/strike; no participant direction.
- **P1:** provider Greeks included only with a declared model/version.

Dealer side remains `UNKNOWN`, dealer gamma `NOT_OBSERVED`, and `gex_status=NOT_COMPUTED`. Open interest does not identify which side is the dealer. No GEX, gamma flip, hedging flow, signal, cross-venue netting, or P&L is fabricated. This implements the repository's research boundaries in [dealer positioning/options research](27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md) and [options expiry research](30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md).

## Input and command

The input JSON uses schema `options-chain-input/0.1.0` and must include `provider_id`, HTTPS `source_url`, `instrument`, `underlying_symbol`, `venue`, `product_type`, `currency`, `multiplier`, `settlement`, timezone-aware `as_of`, and a `contracts` array. Every contract requires a unique `contract_id`, ISO `expiry`, `option_type` (`CALL`/`PUT`), positive `strike`, nonnegative `open_interest`, and quote timestamp no later than the snapshot cutoff. Optional Greeks require `greek_model`.

Import with:

```powershell
python -m market_intelligence options-snapshot-import `
  --input-json .\provider-options-snapshot.json `
  --output-dir .\data\options
```

Configure the output directory to match `settings.data_dir/options` for automatic inclusion in subsequent shadow packets. The importer accepts local provider files only; no real options vendor is configured or authenticated yet. Licensing, source first-seen semantics, data latency, contract adjustments, AM/PM settlement conventions and index/futures/ETF mapping must be reviewed per vendor before operational use.

## Verification state

Contract tests cover P0/P1 labels, identity, future quote blocking, expiry/OI aggregation, duplicate contracts, bid/ask consistency, immutable hash storage, cutoff filtering, CLI registration and AI evidence handoff. This does not claim that provider data is authenticated, that dealer positioning is known, or that options improve predictions.
