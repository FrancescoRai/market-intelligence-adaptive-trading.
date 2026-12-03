# MIATS point-in-time news connector

## Current implementation

`news-rss-ingest` fetches operator-configured RSS/Atom feeds over HTTPS, stores immutable snapshots under the feed ID and raw payload SHA-256, preserves publisher time separately from the system first-seen availability time, and rejects future evidence during runtime loading. Repeated copies of the same publisher item are deduplicated by feed/story identity while retaining the earliest first-seen time. The runtime exposes headline/summary claims to the local analyst with a requirement to verify primary sources. It does not crawl arbitrary sites or social networks and does not infer sentiment, causality, or trade signals.

## Initial official feed registry

`examples/official_news_feeds.json` contains three reviewed official feeds:

- Federal Reserve Board monetary policy press releases: `https://www.federalreserve.gov/feeds/press_monetary.xml`.
- BLS latest releases: `https://www.bls.gov/feed/bls_latest.rss`.
- BEA news releases: `https://apps.bea.gov/rss/rss.xml`.

Their publisher pages document RSS feeds and distribution: [Federal Reserve RSS directory](https://www.federalreserve.gov/feeds/feeds.htm), [BLS RSS help](https://www.bls.gov/help/hlp_rss.htm), and [BEA developer resources](https://www.bea.gov/resources/for-developers). Feed endpoints and accessibility may change; verify before relying on them.

## Run

```powershell
python -m market_intelligence news-rss-ingest `
  --feed-config-json .\examples\official_news_feeds.json `
  --output-dir .\data\news_feeds
```

The runtime reads from `settings.data_dir/news_feeds`. Configure the ingestion output to that directory, then run `runtime-shadow-cycle` or `runtime-scheduler`. The CLI is read-only and writes only local source snapshots.

`runtime-scheduler run --news-feed-config-json <file>` optionally performs a refresh before each new review cycle and fixes that cycle's `as_of` only after ingestion completes. This preserves first-seen causality and makes newly fetched stories eligible in the same cycle. A partial/failed refresh still permits a review-only market batch on available cutoff-eligible snapshots, but the scheduler marks the cycle failed, records an alert and preserves the exact missing feed IDs; review must account for potentially older eligible snapshots. The hash-chained scheduler journal records the feed-config SHA-256, feed IDs and raw payload hashes without persisting the configured URLs. Resume reuses the already recorded cutoff/source-sync context and does not fetch again.

## Verification state and limitations

Fixture tests cover RSS and Atom parsing, first-seen vs. publication timestamps, SHA-256 integrity, content-addressed writes, deduplication, cutoff filtering, HTTPS/public-host checks, redirect policy, malformed XML/DTD rejection, and CLI wiring. At the 3 December 2026 implementation check, Federal Reserve and BEA endpoints responded in this environment; the BLS endpoint returned HTTP 403. No production provider schedule, automated retry policy, article full-text extraction, quality review, or external news-source reliability scoring has been completed. Do not silently substitute another endpoint when a feed fails.

## Runtime follow-up — 3 December 2026

- `news-rss-ingest` persisted one local snapshot each for Fed (15 articles) and BEA (51 articles) under `data/news_feeds`; those runtime data files are not tracked by Git. BLS again returned HTTP 403 and remains missing. The connector now reports HTTP status codes rather than hiding them behind a generic retrieval error.
- The loader exposes deterministic `NEWS-<story_id>` evidence IDs, derived from the validated content-addressed records without changing the immutable snapshot. The local model was given one current BEA publisher claim and cited its exact ID while labeling it unverified and declining to infer market direction without price data.
- This verifies one fetch/parse/persist/load/model pass, not scheduled retention, robust feed coverage, a financial transmission analysis, or predictive value. Continue to treat publisher entries as leads and verify primary-source pages.
