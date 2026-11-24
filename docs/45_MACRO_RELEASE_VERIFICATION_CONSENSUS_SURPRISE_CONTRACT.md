# Macro Release Verification, Consensus & Surprise Contract

**Document status:** first publisher-verification runtime slice implemented; consensus and surprise pending  
**Date:** 24 November 2026  
**Scope:** official release verification, point-in-time consensus capture, numerical surprise calculation and integration boundaries.

## 1. Purpose

The Macro Intelligence Engine must distinguish four different facts:

1. A release was scheduled.
2. The publisher actually made the release available.
3. The system first observed the release.
4. A numerical result and a pre-release expectation were available to the system.

These facts must never be collapsed into one `released` boolean or one timestamp.

This contract is source-agnostic at the normalized boundary. Publisher-specific acquisition and parsing remain isolated adapters.

## 2. Temporal model

Every release record must preserve separate fields:

- `scheduled_at`: publisher calendar expectation; not proof of publication.
- `publisher_declared_release_at`: exact timestamp stated by the publisher (for example, an embargo-until notice); not independently proof that the page was public at that instant.
- `first_seen_at`: first successful observation by this system.
- `last_verified_at`: most recent successful source verification.
- `available_at`: when the evidence became available to this system. For system-observed pages this is `first_seen_at`, never backdated.
- `actual_published_at`: nullable. Populate only when the publisher exposes a verifiable actual publication timestamp under a documented source contract. Do not copy `scheduled_at`, an embargo timestamp or a provider's snapshot time into this field.

When a publisher states an exact release/embargo time but the system only observes the page later, preserve the declared instant and the observation instant separately. The actual public-availability interval is bounded by those observations; do not invent a more precise timestamp.

## 3. Release verification record

Target schema: `macro-release-verification/0.2.0` (reader compatibile con record immutabili `0.1.0`).

Required identity and evidence:

- stable `event_id` and `event_version_id`;
- `publisher_source_id`, `publisher_name`, `release_type`;
- `reference_period` and expected release title/label;
- expected schedule reference and optional `scheduled_at`;
- canonical HTTPS `source_url`, allowlisted host and path;
- `publisher_declared_release_at`, timezone and source statement kind, nullable;
- `first_seen_at`, `last_verified_at`, `available_at`, availability basis;
- SHA-256 of the exact raw response bytes and a durable raw-source locator;
- verification method, matched title/period, warnings and limitations;
- `verification_status` and `public_data_eligible`.

Allowed verification states:

- `VERIFIED_PUBLISHED`: allowlisted publisher page is retrievable and the release identity/reference period match; retrieval is not before any declared embargo/release time.
- `EMBARGOED_OR_EARLY_ACCESS`: matching content is visible to the acquisition process before the publisher-declared release instant; numerical content is not eligible for public market replay.
- `NOT_YET_OBSERVED`: no matching public release evidence was obtained.
- `SCHEDULE_MISMATCH`: source release date/time or identity conflicts with the scheduled event.
- `SOURCE_UNAVAILABLE`: request failed, timed out, redirected outside the allowlist or returned an invalid response.
- `INSUFFICIENT_EVIDENCE`: a page exists but title, reference period, publication statement or other required evidence cannot be established.

A page's existence, a calendar status of `released`, elapsed schedule time, a search-engine crawl date or a provider snapshot timestamp alone is insufficient to verify publication.

## 4. Initial official publisher scope

### BLS

Existing schedule support remains limited to CPI and Employment Situation until additional release pages are reviewed. Actual-release verification should use the corresponding official news-release pages, not the schedule table or the delayed BLS API alone.

BLS states that economic news releases appear on its homepage within seconds of their official release time. PFEI release times are generally 08:30 America/New_York. A page's embargo notice and matching reference month are useful publisher evidence; the system's first retrieval remains its own `available_at`.

Official references:
- https://www.bls.gov/about-bls/dissemination.htm
- https://www.bls.gov/news.release/cpi.htm
- https://www.bls.gov/news.release/empsit.htm
- https://www.bls.gov/schedule/news_release/cpi.htm
- https://www.bls.gov/schedule/news_release/empSit.htm

### BEA

Add the BEA release schedule as a separate official publisher source. It covers GDP estimates, Personal Income and Outlays/PCE, international trade and other national accounts releases. Schedule entries and linked release articles are distinct evidence records.

BEA release pages may include an explicit `EMBARGOED UNTIL RELEASE AT ...` statement. Parse and preserve this publisher-declared timestamp, title, release stage and reference period; never infer exact public availability from the schedule alone.

Official references:
- https://www.bea.gov/news/schedule
- https://www.bea.gov/news/schedule/full
- https://www.bea.gov/news/

### Federal Reserve

FOMC meetings, statements, implementation notes, press conferences, SEP materials and minutes are central-bank policy events, not ordinary numerical macro surprises. Preserve event type and document type separately. Minutes have their own later publication event and must not inherit the statement's release timestamp.

Official references:
- https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
- https://www.federalreserve.gov/monetarypolicy/materials/
- https://www.federalreserve.gov/faqs/federal-open-market-committee-fomc-not-public.htm

## 5. Consensus observation contract

Target schema: `macro-consensus-observation/0.1.0`.

A consensus observation must identify:

- event and exact metric;
- measure definition, unit, reference period;
- seasonal adjustment, rate basis and release stage where applicable;
- value as a decimal string/Decimal;
- `forecast_type`: `SURVEY_CONSENSUS`, `PROVIDER_CONSENSUS` or `MODEL_ESTIMATE`;
- provider/source identity, aggregation method, traceable `source_reference` and source-family count when available;
- source edition/record ID and payload hash;
- provider update time, `first_seen_at`, `available_at` and `cutoff_verified`;
- historical basis and any limitation on original pre-release availability.

A model estimate is never silently substituted for market consensus. A provider's median/blend is not described as a survey consensus unless its underlying survey definition supports that claim. Source-family count is not the same as the number of individual forecasters.

Persist successive consensus snapshots append-only. A final pre-release snapshot may be frozen for surprise calculation, but earlier snapshots must remain available for reconstructing consensus evolution.

Historical provider data with unknown or unverified `available_at` is not eligible for point-in-time replay, even if the provider returns a historical value today.

## 6. Surprise calculation

Target schema: `macro-surprise/0.1.0`.

The raw surprise is:

`surprise = actual - consensus`

The calculation is permitted only when actual and consensus have matching:

- metric identity and definition;
- reference period;
- unit and scale;
- seasonal-adjustment basis;
- rate basis (for example m/m, y/y, q/q SAAR);
- release stage where stage changes the measure.

Use Decimal arithmetic. No implicit conversion, interpolation or forward-fill.

Keep distinct:
- raw surprise;
- absolute/relative surprise when mathematically meaningful and denominator rules are declared;
- standardized surprise only when a point-in-time historical distribution with stable metric definitions is available;
- prior-period revision and revised-prior delta.

If actual or consensus is missing, incompatible or not point-in-time eligible, return `NOT_COMPUTABLE` with explicit reasons. Do not substitute zero.

A surprise is a measurement, not a bullish/bearish instruction. Directional interpretation belongs to a later context model and must account for market expectations, policy reaction, cross-asset response and regime.

## 7. Finance Calendar provider evaluation

`Finance Calendar` is a candidate provider, not an approved dependency.

Public documentation reviewed on 24 November 2026 describes:
- Free Developer as schedule-only (10 requests/day, 100/month; no numerical actual/consensus/history);
- Starter at USD 4.99/month (250 requests/day, 5,000/month) with recorded figures, history and integration routes;
- forecast coverage across 60 headline measures in 10 economies;
- a forecast blend updated hourly and frozen at release, with measure/unit/update time/source-family count;
- historical public survey aggregates that are explicitly distinct from event-matched market consensus;
- source-edition and first-print metadata whose coverage and availability clocks vary by measure.

The API launched on 31 August 2026. Its short operating history, per-series coverage, first-print qualification, exact pre-release availability, field provenance, service health, source rights and plan limits require independent review. A provider `released` status does not by itself prove an actual value was captured.

No account, subscription, API key or live request is authorized by this document. Keep the provider in `DISCOVERED / EVALUATION_PENDING` until a deliberate source approval. If later adopted, retain source attribution and publisher rights and do not treat provider data as the sole source of official actuals.

References:
- https://www.financecalendar.com/api/
- https://www.financecalendar.com/api/reference/
- https://www.financecalendar.com/api/coverage/
- https://www.financecalendar.com/api/terms/

## 8. Integration boundaries

- Release verification, official observation, consensus and surprise are separate records.
- Macro Evidence Graph nodes must retain epistemic class and exact source/metric IDs.
- Macro daily context remains separate from intraday technical graphs until explicit mapping, freshness, timezone, market-session and horizon policies are approved.
- Scenario Engine may consume macro observations only through explicit, versioned conditions; no automatic direction or trade authorization.
- Risk Engine remains deterministic and independent of provider narratives or LLM outputs.
- No macro release adapter may place orders, authorize orders or bypass the Risk Gate.

## 9. Deterministic acceptance criteria

Tests must cover:
1. matching BLS/BEA page with declared release time and exact reference period;
2. early/embargoed page observed before declared time;
3. schedule/page timestamp mismatch;
4. wrong publisher host, redirect or path;
5. title or reference-period mismatch;
6. missing/ambiguous embargo time;
7. DST transitions for America/New_York;
8. duplicate observation and changed source content;
9. immutable first-seen snapshots and as-of retrieval;
10. consensus snapshots before and after release;
11. null consensus/actual and explicit zero values;
12. unit, seasonal-adjustment, period and release-stage mismatch;
13. revision to prior values without overwriting the original record;
14. raw surprise vs standardized surprise eligibility;
15. provider historical values with unknown availability rejected from point-in-time replay.

Tests may be authored but must not be executed while the current operating restriction remains active.

## 10. Current status

- BLS schedule: existing runtime, CPI and Employment Situation only.
- BLS/BEA publisher-page verification: first runtime slice implemented in `release_verification.py`; the adapter is allowlisted by publisher host/path and requires explicit `--source-verified`.
- The verifier preserves scheduled time, publisher-declared embargo/release time, first system observation, available_at, raw HTML hash and verification status. It does not backdate availability.
- `verify-macro-release --input FILE.json --source-verified` fetches and stores one release-page observation. `analyze-macro` loads eligible records into the separate Macro Evidence Graph.
- BLS and BEA official page parsing is still a candidate adapter, not a completed publisher certification. No live acquisition has been performed and Source Registry status remains subject to manual review.
- `actual_published_at` remains null; the runtime records first-seen public availability, not a publisher timestamp that the source contract does not expose.
- Runtime envelope `0.2.0`: `event_version_id`, `event_version_source_id`, `event_version_link_status` e `publisher_statement_kind` sono ora presenti. I record `0.1.0` restano leggibili senza riscrivere gli archivi.
- BEA schedule ingestion and Federal Reserve event/document verification remain unimplemented.
- Consensus provider: none selected. Finance Calendar remains DISCOVERED / EVALUATION_PENDING.
- Consensus observation ledger and Decimal surprise engine: not implemented.
- Tests are authored but NOT EXECUTED. No live source acquisition, account, API key or paid provider activation performed.

### 10.1 Runtime implementation and static remediation — 24 November 2026

The first implementation tranche added:

- `src/market_intelligence/release_verification.py`;
- CLI command `verify-macro-release`, gated by `--source-verified`;
- local immutable raw-page and verification-record storage;
- Macro Evidence Graph nodes with first-seen cutoff checks;
- contract and CLI tests in `tests/test_release_verification.py` and `tests/test_cli.py`.

Static review then found and corrected three defects before any test execution:
1. doubled backslashes in regular-expression patterns prevented reliable parsing of publisher times and publication statements;
2. foreign redirects could be followed before the final URL allowlist check;
3. the CLI captured `observed_at` before the network fetch rather than after successful acquisition.

The parser now recognizes the explicit BLS/BEA embargo statement as publisher evidence, and the no-embargo path requires a publisher release statement rather than treating elapsed schedule time alone as proof. Redirect targets are checked before following them.

Relevant commits:
- `2ff77df795e29756a3a905d74df7aba8cc446ad5` — first point-in-time release verifier;
- `d392c12d3c7a9a20f13032a9549b5a6283e0a18d` — Macro Evidence Graph integration;
- `f6dee35b1b43a635321edd18b2fef3101309f46a` — CLI integration;
- `2124c2372285a862a4edf3be7687756aa1c80da2` — regex and redirect remediation;
- `4df5573ec4129bc23b1409a0af6134afadebd3bd` — release verification test cases;
- `db490143fd81346edaa73d0fb77003ceaeab2811` — first-seen timestamp moved after successful fetch;
- `d6b6d7259052d27b1324aa3adb8bf85ac0c685bd` — CLI ordering assertion.

All tests remain authored but NOT EXECUTED. This update is a static repository review, not runtime validation.


### 10.2 Runtime envelope and calendar-version linkage — 24 November 2026

The release-verification record is now emitted as `macro-release-verification/0.2.0`. It adds:
- `event_version_id`: exact calendar version identity when available; otherwise a deterministic `derived-unlinked:` identity that is explicitly not represented as a calendar match;
- `event_version_source_id`: source registry identity for the referenced calendar version;
- `event_version_link_status`: `VERIFIED_LOCAL_SCHEDULE_VERSION`, `EXTERNAL_REFERENCE_UNVERIFIED` or `UNLINKED`;
- `publisher_statement_kind`: `EMBARGO_NOTICE`, `RELEASE_STATEMENT` or `NONE`.

The BLS CLI path now requires the supplied event version to resolve to exactly one locally archived schedule event and checks event ID, release type, reference period and source ID. If an input schedule time is also supplied, it must match the selected version. The selected schedule version supplies the canonical `scheduled_at`.

BEA can currently retain an explicit external calendar reference, but its linkage remains `EXTERNAL_REFERENCE_UNVERIFIED` because a BEA schedule adapter and local event-version archive do not yet exist. This is intentionally visible and must not be described as verified linkage.

The graph exposes these fields. Legacy `0.1.0` records are read as `LEGACY_UNLINKED` / `LEGACY_UNCLASSIFIED`; they are not silently upgraded or backfilled. New writes use `0.2.0`.

Two deterministic test cases were authored for classification and exact version preservation. Tests remain NOT EXECUTED. No live acquisition was performed.


### 10.3 CLI input contract for exact event linkage

The JSON input to `verify-macro-release` must now include `event_version_id` and `event_version_source_id` in addition to publisher, event ID, release type, expected title, reference period/label and source URL.

For BLS, the version ID must already exist in the local BLS release-calendar archive. The CLI resolves that exact version and validates its event ID, release code, reference period and source ID. The selected version supplies `scheduled_at`; an optional caller-supplied value must match exactly.

For BEA, the supplied version/source pair is retained as an external reference and marked `EXTERNAL_REFERENCE_UNVERIFIED`. It is not promoted to verified calendar linkage until a BEA schedule adapter provides an independently loaded version archive.

A record created directly through the Python verifier without a calendar reference receives a deterministic `derived-unlinked:` ID and `UNLINKED` status. This preserves the schema's identity field without implying that a calendar event was found.


### 10.4 Provider-neutral Consensus Observation Ledger — 24 November 2026

Added `src/market_intelligence/consensus_ledger.py` with immutable, append-only macro consensus/estimate snapshots. Each record preserves event and exact event-version references, metric identity/definition, unit, reference period, seasonal adjustment, rate basis, release stage, Decimal value, forecast type, provider, source family, source edition, aggregation method, optional source-family count, provider update timestamp, first system observation, availability, and source-payload hash/basis.

The ledger assigns `first_seen_at` and `available_at` at local ingestion time and requires them to match. Caller-supplied availability/cutoff flags are rejected. `cutoff_verified` is derived only when loading against an explicit `as_of`. Historical values without independently verified historical availability are marked `HISTORICAL_AVAILABILITY_UNVERIFIED`; they cannot become pre-release eligible merely because their value is present in a file.

The `record-consensus-observation` CLI is a local-file ingestion command, not a provider fetch. It requires `--source-verified`. BLS event references are resolved against the exact local schedule version; other calendar references remain `EXTERNAL_REFERENCE_UNVERIFIED`. Provider selection, API integration, licenses and costs remain unimplemented/not activated.

`analyze-macro` loads the ledger at its point-in-time cutoff. Macro Evidence Graph schema advanced to `0.3.0` and now includes schedule-version nodes, consensus-observation nodes and explicit `EXPECTATION_FOR_EVENT_VERSION` / `VERIFIES_EVENT_VERSION` edges when the exact local event version is verified. The graph independently checks the cutoff and pre-release eligibility metadata; it does not infer direction or trading decisions.

Tests were authored for immutable storage, Decimal preservation, cutoff filtering, after-release and historical-unverified states, provenance tampering, graph linkage and CLI wiring. Tests remain NOT EXECUTED.

### 10.5 Required dependency before surprise calculations

Do not implement or publish a numerical surprise merely because a consensus record exists. The next prerequisite is a separate Official Macro Actual Observation Ledger / extraction adapter linked to the exact verified publisher release and metric definition. It must preserve first print versus later revision, unit, seasonal adjustment, rate basis, reference period, release stage, raw evidence hash and availability. Only after actual and consensus records pass strict comparability may a Decimal surprise be computed. Prior revision delta remains a separate calculation. No implicit unit conversion, directional bias or automatic trade signal.


### 10.6 Provenance precision for the first consensus CLI

`source_reference` is required so a snapshot can be traced to a provider page, endpoint, document or local source artifact. The current local-file CLI computes `source_payload_sha256` over canonical normalized input fields and labels the basis `NORMALIZED_INPUT_FIELDS`; it does not claim to have captured or hashed the provider's raw HTTP response. Future provider adapters may use `RAW_PROVIDER_RESPONSE` only when the exact response bytes are available and hashed by the adapter. `provider_updated_at` remains a source-declared timestamp; it does not replace system `first_seen_at` and does not prove historical availability.

`source_family_count` is optional metadata about the number of independent source families represented by an aggregate, not the number of providers or quotes. The ledger preserves `source_family_id` so downstream aggregation/ablation can avoid treating correlated providers as independent evidence.


### 10.7 Additional causal and Decimal safeguards

Consensus `value` is now required as a decimal string at the ingestion boundary; binary float input is rejected rather than silently converted. The graph independently recomputes point-in-time status from timestamps, historical-availability basis and event-version linkage. A linked schedule version must itself have been available no later than the consensus/release record's `first_seen_at`; a schedule snapshot first observed later cannot be used to retroactively validate the earlier record. Tests for both conditions were authored and remain NOT EXECUTED.


### 10.8 Official Macro Actual Observation Ledger v0.1

Added `src/market_intelligence/macro_actual_ledger.py` with immutable, append-only records for official macro values. Schema `macro-actual-observation/0.1.0` preserves event and event-version identity, the release-verification ID, metric definition, unit, reference period, seasonal adjustment, rate basis, exact decimal-string value, publisher/source, source URL, raw publisher-page evidence hash, extraction method/version, first-seen time and availability.

The first ingestion path is deliberately `MANUAL_VERIFIED_TRANSCRIPTION`, not automatic HTML extraction. `record-macro-actual --input ... --source-verified` accepts a reviewed transcription only when its referenced release verification is `VERIFIED_PUBLISHED`, public-data eligible, schema v0.2, explicitly linked to a non-unlinked event version, and matches the event ID, event-version ID and reference period. Publisher identity, source URL and raw evidence hash are derived from the immutable release-verification record; they cannot be supplied by the caller. The ledger assigns `first_seen_at` and `available_at` at local ingestion and rejects caller-supplied availability values. This is intentionally conservative: a later transcription is not backdated to the publisher's earlier release time.

First print and revisions are separate immutable records: `INITIAL`, `REVISION_1`, `REVISION_2`, etc. Each revision must point to the immediately preceding actual record, retain the same metric definition/unit/reference period/seasonal adjustment/rate basis, and become available later. A revision may be published in a later release event, so its `event_id`, `event_version_id`, release verification and raw evidence hash may differ from the initial print; the chain is anchored to the same publisher, metric and reference period. The graph links every actual to the exact verified release page and links revisions to their explicit predecessor.

`analyze-macro` loads the ledger at its `as_of` cutoff. Macro Evidence Graph v0.3 now contains `MACRO_ACTUAL_OBSERVATION` nodes and `EXTRACTED_FROM_VERIFIED_RELEASE` / `REVISES` edges. It independently checks release identity, publisher, reference period, source URL, raw evidence hash and cutoff. No surprise, directional interpretation or trade signal is produced.

The current scope does not include automatic metric extraction, publisher-specific table parsers, semantic mapping between actual and consensus metric IDs, or numeric surprise calculation. Those remain blocked until extraction adapters are built and actual/consensus comparability is formally validated. Tests were authored, NOT EXECUTED.


### 10.9 Distinguish the metric reference period from the publishing release period

The actual ledger now stores both `reference_period` and `publisher_release_reference_period`. `reference_period` identifies the period measured by the actual value; `publisher_release_reference_period` is copied from the publisher release-verification record and identifies the report/event that exposed the value. They may differ when a later monthly release revises a prior period. The CLI derives the publisher period from the verified release record; the caller cannot override it. The graph checks the derived field against the linked release node. Revision-chain identity remains anchored to publisher + metric definition + unit + measured reference period + seasonal/rate basis, while each revision keeps its own publishing event/version, release-verification ID, source URL and raw evidence hash.


### 10.10 Exact publisher HTML table inspection and extraction

Added `src/market_intelligence/macro_release_tables.py`. `inspect-macro-release-tables --verification-id ...` reads the immutable `source.html` from a public verified release and returns table ordinal, content fingerprint, caption, dimensions and a bounded cell preview. `extract-macro-actual --input ... --source-verified` then selects one cell by the exact table fingerprint, row/column coordinates and exact expected row/column labels. It rejects a changed table fingerprint, mismatched labels, nested tables and non-numeric/ambiguous cell text. Basic `rowspan`/`colspan` are expanded into a stable cell grid. Numeric values are parsed with Decimal-compatible syntax; currency/percent affixes are preserved as metadata and are not converted.

The actual ledger accepts `PUBLISHER_HTML_TABLE_EXACT_CELL` and stores the table fingerprint, coordinates, labels, raw cell text, numeric affixes and extractor version. Both the ledger and Macro Evidence Graph independently check that the normalized value/affixes match the preserved raw cell text. The raw publisher-page hash must still match the exact verified release record. No fuzzy row/column matching is used.

This is a deterministic extraction primitive, not yet a fully autonomous publisher adapter: table/row/column selectors and metric semantics must be reviewed and supplied for each release. No CPI, Employment Situation or BEA selector catalog is yet activated; no real release HTML has been run through the parser in this session. BLS Employment Summary Table B is a separate page from the main release and needs a linked supplementary-evidence artifact before it can be consumed under the same release verification. The parser currently reads the verified release's captured primary page only.

Official format references reviewed for adapter design: BLS CPI release Table A exposes seasonally adjusted month-over-month changes by category; BLS Employment Situation Summary Table B exposes establishment/payroll changes in thousands and preliminary markers; BEA Personal Income and Outlays exposes a monthly summary table with PCE price index rows. These formats are not yet configured as production selectors.


### 10.11 Supplementary release evidence dependency — implemented in A-064

A supplementary release-evidence store is now present and linked to the parent `verification_id` and exact event version. It supports separately served official pages such as BLS Employment Summary Table B. The local archive command requires explicit source review, validates the same publisher allowlist and exact visible-page markers, preserves raw HTML/hash and assigns first-seen availability. The evidence is represented in Macro Evidence Graph as a child of the exact parent release.

A-065 has now extended `extract-macro-actual` to read a selected supplementary page. The actual keeps the parent release/event identity while its source URL and raw hash identify the supplementary HTML actually parsed. Macro Evidence Graph links the actual to both the parent release and the supplementary evidence node. The next work is real locally captured CPI/BEA HTML inspection and versioned selectors using observed fingerprints/coordinates. Do not hardcode guessed table IDs.


### 10.12 Explicit raw-cell confirmation

The exact-cell CLI input now requires `expected_cell_text` as well as the table fingerprint, coordinates and exact row/column labels. The extracted raw cell must match this reviewed text byte-for-text after the parser's whitespace normalization; otherwise extraction is rejected. This gives the operator a final explicit value check before `--source-verified` persists the actual. The actual numeric value is still derived by the parser, never copied from the expected text field.


### 10.13 A-064 supplementary page archive and graph linkage

The new `macro-supplementary-release-evidence/0.1.0` record is immutable and stores the parent release verification ID, exact event/version identity, publisher/source ID, supplementary URL, evidence role, reviewed page title/reference-period/marker, raw HTML SHA-256 and first-seen availability. The CLI archives only a local HTML file and requires `--source-verified`; no network fetch is performed.

The Macro Evidence Graph adds `MACRO_SUPPLEMENTARY_RELEASE_EVIDENCE` and `SUPPLEMENTARY_EVIDENCE_FOR_RELEASE`. This relationship is manual source review and must not be described as a second release verification or as proof of `actual_published_at`. A-065 subsequently adds dual-provenance exact-cell extraction from this page type; source-specific selector packs remain pending. Tests authored, NOT EXECUTED.

### 10.14 A-065 exact-cell extraction from supplementary pages

`extract-macro-actual` accepts an optional `supplementary_evidence_id`. When present, it loads and revalidates the supplementary raw HTML against the parent release, then runs the same exact fingerprint/coordinate/label selector. The actual record retains the parent `release_verification_id` and event version, while `source_reference` and `source_evidence_sha256` identify the actual supplementary page parsed.

Actual ledger schema advances to `macro-actual-observation/0.2.0`, with legacy v0.1.0 read compatibility. Supplementary actual provenance requires v0.2.0. Macro Evidence Graph advances to v0.5.0 and emits both `EXTRACTED_FROM_VERIFIED_RELEASE` (parent relationship) and `EXTRACTED_FROM_SUPPLEMENTARY_RELEASE_EVIDENCE` (raw page relationship).

No real publisher page has yet been processed and no production selector pack exists. Tests authored, NOT EXECUTED.