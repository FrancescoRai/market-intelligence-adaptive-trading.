# Source code

The local application now includes the first Data Foundation and Market Intelligence Engine slices.

## CLI entry points

- `python -m market_intelligence status`: initializes SQLite metadata storage and reports runtime paths.
- `python -m market_intelligence mt5-check`: checks the read-only Python-to-MT5 connection and prints sanitized status only.
- `python -m market_intelligence sync-candles --symbol SYMBOL --timeframe M15 --bars 1000`: downloads closed broker OHLC, validates it, and stores daily Parquet partitions.
- `python -m market_intelligence import-candles-csv --input FILE --symbol SYMBOL --timeframe M15 --source-id ID --provider NAME --timestamps-are-bar-open`: archives operator-supplied CSV exports as a separate immutable dataset generation; returns the root for `runtime-shadow`/`analyze` `--market-data-root` use.
- `python -m market_intelligence analyze-features --symbol SYMBOL --timeframe M15`: validates archived OHLC, calculates quantitative features, causal swing points, structure breaks, previous UTC day/week/month levels, EQH/EQL liquidity pools and lifecycle events, heuristic regime labels, and a versioned Market State snapshot.\n- `python -m market_intelligence analyze-mtf --symbol SYMBOL --timeframes W1,D1,H4,H1,M15,M5,M1`: builds point-in-time multi-timeframe context from previously calculated feature archives; conflicts are reported, never resolved by majority vote.\n- `python -m market_intelligence analyze-features --symbol SYMBOL --timeframe M15 --sessions-config config/sessions.json`: optionally adds completed session high/low levels using explicit timezone-aware definitions.

## MIE output files

Under `data/market/features/<symbol>/<timeframe>/`:

- `feature_bars.parquet`
- `swing_events.parquet`
- `structure_events.parquet`
- `previous_period_levels.parquet`
- `market_state.json`\n- `multi_timeframe_context.json` (at the symbol feature root)\n- `session_levels.parquet`

## Current implementation boundaries

- MT5 integration remains read-only. No order placement or account modification exists.
- OHLC input is expected to contain closed candles. MT5 timestamps identify candle opens.
- Swing events are usable only from `confirmed_at`, not from `pivot_time`.
- Structure breaks are timestamped when the relevant closed candle becomes observable at the next bar open.
- Regime labels: TREND, RANGE, COMPRESSION, EXPANSION, TRANSITION and UNKNOWN. Lookback/threshold parameters are configurable and must be validated per instrument/timeframe.\n- Equal High/Low liquidity pools are clustered using optional tick-size and ATR tolerances; their lifecycle emits ACTIVE interactions as TESTED, then terminal SWEPT or BROKEN states. INVALIDATED is not inferred without a separately specified rule.\n- Session ranges require an explicit JSON configuration (`config/sessions.example.json` is only a placeholder); timezone conversion uses IANA zones and handles DST. A session is published only after an observed bar open at/after its configured end.\n- Previous day/week/month levels currently use UTC calendar periods. They are not broker-session-aware levels; session definitions and broker holiday calendars remain future work.
- Multi-timeframe context schema is versioned at `0.1.0`; each timeframe contributes only bars whose close is provably available at `as_of`, using the next bar open. Conflicting directional evidence is retained rather than voted.\n- Market State schema is currently `0.7.0` (the earlier `0.3.0` description below records the initial reference-level integration); `reference_levels` aggregates previous-period and completed session levels while preserving source-specific metadata and filtering each record by `available_at <= as_of`. The legacy `liquidity_levels` field remains available. Regime labels use a transparent heuristic based on directional efficiency and ATR ratio; thresholds are provisional, not calibrated. Direction and session remain `UNKNOWN`; volatility state is a simple companion label.
- CFD tick volume is not represented as centralized underlying-market volume.
- SQLite stores operational metadata; Parquet stores bars and quantitative outputs.
- No LLM is required for these commands.

## Setup

From the repository root on Windows:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[mt5]"
python -m market_intelligence status
python -m market_intelligence mt5-check
```

The implementation and tests have been committed but are not yet declared locally executed or validated. No CI/GitHub Actions are used.


## Additional MIE modules
- `fvg.py`: standalone causal three-candle bullish/bearish FVG detector; event available at the next bar open after the third candle.
- `ipda.py`: point-in-time classification of candidate liquidity levels relative to an explicitly supplied dealing range.
- `fvg.py` is wired into `analyze-features` and Market State as a geometric, point-in-time primitive. `ipda.py` remains a standalone candidate-level classifier and is not yet wired into the CLI or Market State pipeline. Tests are authored but not executed.
- Knowledge contracts and PDF corpus workflow: see `docs/05_KNOWLEDGE_METHODOLOGY_ENGINE.md`.

## Methodology ontology
- `methodology.py`: cross-methodology concept taxonomy and contracts for source-backed rules and point-in-time applicability assessments.
- The seed taxonomy spans structure, liquidity, imbalance, supply/demand, range/time, Wyckoff, volume, price action, quantitative methods, risk, macro and intermarket. All seed entries start as `UNMAPPED`.
- IPDA is one methodology lens, not the scope of the knowledge engine. See `docs/05_KNOWLEDGE_METHODOLOGY_ENGINE.md`.

## PDF Source Registry
- Optional dependency: `pip install -e ".[pdf]"`.
- `pdf_registry.py` records SHA-256, metadata, page count, page-level text and OCR-required coverage into atomic JSON reports.
- It does not yet batch-import the 86 Library PDFs, perform OCR, interpret figures/tables, or extract semantic concepts/case studies.


## Causal FVG integration
- The shared three-candle FVG primitive is now part of `analyze-features`: the CLI writes `fvg_events.parquet` and includes point-in-time eligible events in `market_state.json` under `fair_value_gaps`.
- Availability is the next candle open after the third candle, the first observable point at which its completed OHLC is known. Market State filters each event by `available_at <= as_of`.
- This is a geometric base primitive only. It does not imply AMD qualification, BPR pairing, mitigation, a trade setup, or an order signal.
- Market State schema: `0.4.0`. Tests added but not executed.

- The CLI also persists `fvg_interactions.parquet` and includes the point-in-time event stream under `fvg_interactions` in Market State. First observed events are zone interaction, midpoint reached, far edge reached, and close beyond far edge; each is emitted once per FVG and becomes available only at the next observed bar open.
- These are geometric observations, not labels such as mitigated/invalidated and not strategy decisions. The detector never emits an order signal.


## Evidence Graph Engine

- `evidence_graph.py` assembla un grafo point-in-time con ID stabili, provenienza, detector version, event/availability time ed epistemic class.
- Fonti attualmente integrate: swing points, structure events, FVG, FVG interactions e liquidity pools.
- Relazioni esplicite: FVG interaction → FVG (`INTERACTS_WITH`); structure break → swing level (`BREAKS_LEVEL_DEFINED_BY`). Se il riferimento non è univoco, il collegamento viene omesso.
- Non inferisce supporto/contrasto, confluence, probabilità o trade signals. Nessuna relazione per sola vicinanza di tempo/prezzo.
- `analyze-features` incorpora il grafo nel Market State con cutoff identico. Market State schema `0.5.0`.
- Test aggiunti ma NON ESEGUITI; nessun import, lint, replay, backtest, MT5 o ordine eseguito.


### Estensione Evidence Graph — liquidity lifecycle e reference levels (24 novembre 2026)

- Il grafo include ora `liquidity_state_events` e `reference_levels` oltre alle fonti della prima tranche.
- Gli eventi di stato liquidità sono disponibili dal proprio `event_time` e sono collegati al pool tramite `level_id` esplicito (`OBSERVES_LIQUIDITY_POOL_STATE`).
- Previous-period e session levels entrano come nodi `REFERENCE_LEVEL` con il rispettivo `available_at`.
- Gli ID dei nodi sono ora scoped per source collection, instrument e timeframe, così non collidono quando si aggregano grafi multi-strumento/timeframe.
- Aggiunti test per edge liquidità→pool e inclusione reference levels; NON ESEGUITI.


### Evidence Bundle Engine — dossier direzionali concorrenti (24 novembre 2026)

- Aggiunto `src/market_intelligence/evidence_bundle.py` con `build_directional_evidence_bundles()`: costruisce due dossier separati BULLISH e BEARISH a partire dai nodi dell'Evidence Graph.
- Ogni dossier distingue evidenze supporting, contrary, neutral e unclassified, mantiene node ID, provenienza, event/availability time, classe epistemica e versione detector.
- La classificazione usa soltanto `evidence_direction` o `resulting_trend` espliciti. Il campo geometrico `direction` di un FVG/area non viene interpretato come prova a favore di una previsione.
- La copertura distingue sorgenti fornite ma senza eventi da sorgenti non fornite; i record futuri vengono rifiutati. Le assenze non sono evidenza contraria.
- Nessun voto, score, probabilità o ranking viene prodotto: `assessment=NOT_ASSESSED`, score/probability null.
- `analyze-features` genera entrambi i dossier e li integra in `market_state.json`. Market State schema `0.6.0`.
- Test aggiunti in `tests/test_evidence_bundle.py` e aggiornati test graph/Market State/CLI. NON ESEGUITI.


### Scenario Engine — valutazione condizionale dichiarativa (24 novembre 2026)

- Aggiunto `src/market_intelligence/scenario_engine.py` con `evaluate_scenarios()`: valuta scenari definiti da configurazione contro nodi point-in-time dell'Evidence Graph.
- Ogni scenario dichiara ID, titolo, ipotesi BULLISH/BEARISH/NEUTRAL, timeframe, orizzonte, sorgenti obbligatorie, trigger e invalidazioni. Le condizioni usano campi espliciti e operatori controllati (`eq/neq/in/gt/gte/lt/lte`), senza `eval` o codice dinamico.
- Stati prodotti: `INSUFFICIENT_DATA`, `NOT_CONFIGURED`, `WAITING`, `WATCH`, `ACTIVE`, `INVALIDATED`. Se manca una sorgente usata da trigger/invalidation, il motore chiude su INSUFFICIENT_DATA.
- Il motore rifiuta evidenze future, richiede corrispondenza timeframe e non attribuisce probabilità, score, expected return o autorizzazione operativa.
- `config/scenarios.example.json` è intenzionalmente vuoto: nessuna regola metodologica è stata inventata. Configurazione opzionale tramite `analyze-features --scenarios-config`.
- CLI integra gli scenari in Market State; schema aggiornato a `0.7.0`. Test aggiunti in `tests/test_scenario_engine.py` e aggiornati test Market State/CLI, NON ESEGUITI.


### Multi-Timeframe Evidence Integration — unificazione dei dossier (24 novembre 2026)

- Aggiunta `merge_evidence_graphs()` in `evidence_graph.py`: unisce i grafi per timeframe mantenendo `timeframe` originale su ogni nodo, cutoffs sorgente e provenance.
- I nodi successivi al cutoff MTF vengono esclusi; gli archi sono mantenuti soltanto se entrambi gli estremi sono presenti. ID duplicati e mismatch di strumento/timeframe sono rifiutati.
- Il comando `analyze-mtf` è ora registrato nel CLI (prima esisteva la funzione ma non il subcommand nel parser). Legge i Market State dei timeframe richiesti, aggrega Evidence Graph e costruisce dossier BULLISH/BEARISH multi-timeframe.
- Nessun voto tra timeframe: l'allineamento resta descrittivo e i conflitti sono conservati. Le sorgenti prive di snapshot graph sono elencate separatamente; la copertura incompleta non viene trasformata in conferma.
- Test aggiunti per merge, cutoff, collisioni ID e wiring CLI, NON ESEGUITI.


## Multi-timeframe Scenario Engine — current runtime

- Evidence Graph schema: evidence-graph/0.2.0. Merged graphs expose source_coverage_by_timeframe and preserve each node's original timeframe.
- Scenario evaluation schema: scenario-evaluation/0.2.0. Existing single-timeframe rules remain supported; multi-timeframe rules declare timeframe=MULTI, a timeframes list, and an explicit timeframe on every trigger/invalidation condition.
- Multi-timeframe required source entries are pairs of source_collection and timeframe. Missing required timeframe/source returns INSUFFICIENT_DATA; evidence from one timeframe never satisfies another timeframe's condition.
- Run after the relevant per-timeframe feature archives have been prepared: python -m market_intelligence analyze-mtf --symbol XAUUSD --timeframes D1,H4,H1,M15 --scenarios-config config/scenarios.json.
- The CLI writes multi_timeframe_context.json (schema 0.2.0) with the merged graph, directional evidence bundles, scenario evaluations, coverage gaps and statuses.
- Scenario config loader accepts scenario-config/0.1.0 and scenario-config/0.2.0. The example remains empty until source-backed scenario rules are approved.
- Tests are authored but NOT EXECUTED. No local runtime validation, CI, MT5 connection or order is claimed. Market State schema remains 0.7.0; this MTF tranche does not change its schema.


## Macro Data Acquisition — first runtime adapter

- Canonical record: macro_data.py, schema macro-observation/0.1.0. Numeric values use Decimal; units/frequency/geography/source and observation_date are explicit.
- Official source candidate: U.S. Treasury Daily Treasury Interest Rate XML Feed. Adapter: treasury_rates.py. Nominal and real daily curves are queried by year and normalized as separate series.
- CLI: miat sync-treasury-rates --year 2026 --curve nominal --source-verified (or real). Without --source-verified the command is BLOCKED because the Source Registry remains DISCOVERED. The command is read-only and stores raw XML plus normalized JSON snapshots under data/macro/treasury_rates.
- The feed's observation date is not treated as a publication timestamp. published_at remains null; available_at is the first-seen retrieval time. No historical replay before that timestamp is permitted.
- Source Registry remains DISCOVERED until live endpoint/field/license/coverage verification. Tests are authored but NOT EXECUTED. No live data acquisition is claimed.


### Treasury macro context

- miat analyze-macro --as-of 2026-11-24T12:00:00Z verifies local raw XML hashes and observation identities before calculating features.
- Output: data/macro/macro_context.json.
- Features: 2s10s nominal slope and 10Y nominal-minus-real breakeven proxy, in basis points.
- Inputs must share the exact observation date and be available by the requested cutoff. No interpolation or forward-fill.
- The breakeven proxy is not pure expected inflation and does not establish a causal or directional relationship with Gold/Nasdaq.


Command invocation: miat analyze-macro --as-of 2026-11-24T12:00:00Z. It reads previously acquired Treasury snapshots only; it does not perform network acquisition. It verifies raw hashes and observation IDs before feature calculation.


### Macro Evidence Graph

- `macro_evidence_graph.py` costruisce un grafo `US_MACRO_DAILY` separato dai grafi price-action: nodi `MACRO_OBSERVATION` (`OBSERVATION`) e `MACRO_FEATURE` (`CALCULATION`), con archi `DERIVED_FROM` basati su observation ID espliciti.
- `analyze-macro` inserisce il grafo nel `data/macro/macro_context.json` e riporta i conteggi nodi/archi. Nessun network access aggiuntivo.
- Il builder rifiuta identità osservazione alterate, duplicati, timestamp oltre cutoff, dipendenze mancanti, date incoerenti, disponibilità feature anteriore agli input e source ID discordanti.
- Non fonde ancora macro daily con i grafi intraday/MTF; nessuna direzione, causalità o decisione viene inferita. Test NON ESEGUITI.


### BLS CPI and employment acquisition

- `bls_data.py` provides a read-only BLS Public Data API v1 adapter for the allowlisted CPI-U all-items SA (`CUSR0000SA0`) and total nonfarm employment SA (`CES0000000001`) series.
- CLI: `miat sync-bls-series --start-year 2020 --end-year 2026 --source-verified`. The manual source gate is required; without it no network request is made. Source Registry remains DISCOVERED.
- Raw response JSON and normalized snapshots are stored under `data/macro/bls` with SHA-256. Identical observations across snapshots are deduplicated; changed values are preserved as new first-seen observations.
- `analyze-macro` loads eligible BLS snapshots and includes them as OBSERVATION nodes in the separate US_MACRO_DAILY graph. No CPI/NFP features, consensus, surprise, or directional interpretation is produced yet.
- BLS API v1 has a documented one-day publication-to-API lag and does not expose release timestamps or vintage history in its response. `available_at` is first-seen retrieval time. Tests are authored but NOT EXECUTED.


### BLS macro features

- `bls_features.py` calculates CPI-U all-items SA month-over-month and year-over-year percent changes plus total nonfarm employment level change in thousands.
- Uses exact prior-month/12-month dependencies, revision-aware as-of selection, explicit missing-input status, and no interpolation.
- Feature available_at is the latest dependency availability. Dependencies point to observation_version_id, not only stable content identity.
- Payroll level change is not an official NFP consensus surprise; no consensus, forecast, or directional bias is generated.


### BLS economic release calendar

- `economic_calendar.py` supports only the official BLS CPI and Employment Situation schedule pages.
- Schedule timestamps are parsed as `America/New_York` and converted to UTC; the adapter validates the documented 08:30 Eastern Time PFEI release time.
- Raw HTML and normalized event snapshots are stored under `data/macro/release_calendar/bls` with SHA-256 and raw-to-normalized reconciliation.
- Schedule changes are preserved as first-seen versions; unchanged snapshots are deduplicated; later reversions remain distinct revisions.
- CLI: `miat sync-bls-release-calendar --release-type CPI --source-verified` or `--release-type EMPLOYMENT_SITUATION`. The manual gate is mandatory; Source Registry remains DISCOVERED.
- `analyze-macro` exposes upcoming BLS events known at the requested cutoff. `actual_published_at` remains null; scheduled time is not proof of actual publication.
- BEA calendar, actual publication detector, consensus provider and event-driven scenario scoring are not implemented yet. Tests authored but NOT EXECUTED.



## Forecast & No-Trade Ledger — first runtime slice

- forecast_ledger.py stores immutable FORECAST and NO_TRADE records as JSON files under a caller-supplied ledger root.
- Each record preserves instrument/timeframe, issued_at, information_cutoff, evaluation horizon, model version, scenario trigger/invalidation or no-trade reason, and evidence references with available_at.
- Evidence published/available after the declared cutoff is rejected. Time values must be timezone-aware ISO-8601 timestamps.
- Outcomes are separate immutable files under outcomes/<forecast_id>/; they cannot be recorded before the forecast horizon ends and never mutate the original forecast.
- Payload SHA-256 detects tampering. Identical retries are idempotent; reuse of an ID with different content is rejected.
- The ledger is connected to analyze-mtf through forecast_integration.py, behind the explicit --record-forecast-ledger opt-in. It requires scenario configuration and a predeclared evaluation object per scenario; explicit historical --as-of is rejected for live issuance. ACTIVE scenarios become conditional FORECAST records; other known states become scenario-specific NO_TRADE records. The integration does not calculate probabilities, Brier/log loss, win rate, expectancy or profit factor. Outcome evaluator and causal replay remain unimplemented.
- Contract tests are in tests/test_forecast_ledger.py; authored but NOT EXECUTED. No imports, lint, replay, backtest, CI, MT5 connection or order was run.



## Market History Context — first runtime slice

- market_history.py is called by analyze-mtf for each available timeframe.
- The command now accepts --history-days (default 90) and --history-timezone (default UTC).
- Historical context includes daily, weekly and monthly calendar-period summaries, using only bars whose close is proven available by the next observed bar open and the requested as_of cutoff.
- Each summary preserves OHLC, bar count, return, range and last regime/volatility fields when present.
- Results are written into multi_timeframe_context.json under historical_context.
- These are calendar periods, not broker sessions. Verified session calendars, holidays, historical analogues, Wyckoff/AMD interpretation and archived macro/news/options vintages are not included.
- Tests are in tests/test_market_history.py; CLI wiring coverage is in tests/test_cli.py. Authored but NOT EXECUTED.


## Scenario Engine → Forecast Ledger integration

- forecast_integration.py bridges configured multi-timeframe scenario results into immutable ledger records.
- scenario_engine.py preserves the exact trigger/invalidation definitions and the optional predeclared evaluation rule in each scenario result.
- analyze-mtf --record-forecast-ledger is an explicit opt-in. It requires --scenarios-config, a non-empty evaluation object for each scenario, and the default current cutoff; an explicit --as-of is rejected for live forecast issuance.
- Each ACTIVE scenario becomes a conditional FORECAST; WATCH, WAITING, INVALIDATED, INSUFFICIENT_DATA and NOT_CONFIGURED become scenario-specific NO_TRADE records. Unknown states fail closed.
- Each record stores all evidence node IDs and availability timestamps, the evidence graph hash, historical context hash, exact rules, evaluation definition, information cutoff and horizon.
- The complete batch is built and schema-validated before persistence. File writes are individually immutable/idempotent; there is no multi-file transaction.
- The integration does not place orders or calculate outcomes. The evaluation rule is frozen but not interpreted; an outcome evaluator and causal replay remain future work.
- Tests are in tests/test_forecast_integration.py and tests/test_cli.py; authored but NOT EXECUTED. No CLI command, import, lint, replay, backtest, CI, MT5 connection or order was run.


## Outcome Evaluator — first deterministic rule

- forecast_ledger.py accepts evaluation schema forecast-evaluation/0.1.0: closed_bar_threshold, timeframe, close field, comparator and finite threshold.
- outcome_evaluator.py selects the last bar whose close is provably available by the forecast horizon end, using the next observed bar open as availability time.
- Outcomes are CONDITION_MET, CONDITION_NOT_MET or INDETERMINATE. Missing eligible data is never treated as a failed condition.
- CLI: evaluate-forecast --forecast-id ID [--evaluated-at ISO-8601]. It reads the local features/<instrument>/<timeframe>/regime_bars.parquet archive and writes a separate immutable outcome.
- This is not profitability or strategy-performance evaluation. No entry/exit, stop/target, costs, spread, slippage, funding or edge are calculated; profitability_assessment remains NOT_EVALUATED.
- Tests are in tests/test_outcome_evaluator.py; authored but NOT EXECUTED. No CLI command, import, lint, replay, backtest, CI, MT5 connection or order was run.


## Causal Scenario Replay

- replay.py re-evaluates configured scenarios over historical cutoffs generated from the clock timeframe's next-bar opens.
- At every cutoff, it rebuilds the MTF context, filters archived evidence graph nodes by available_at, and evaluates the scenario definitions without voting.
- Replay reports include per-scenario statuses, timeframe availability, evidence node IDs, graph hashes, input file hashes and a deterministic replay_id.
- CLI: replay-scenarios --symbol SYMBOL --timeframes D1,H4,H1,M15 --start-at ISO --end-at ISO --clock-timeframe M15 --scenarios-config FILE.
- --step-bars and --max-snapshots bound replay density and report size. Reports are immutable/idempotent JSON files under data/replays.
- This is scenario-state replay, not a P&L backtest, execution simulation, probability or edge validation. It inherits the available_at semantics of the archived graph and cannot recreate missing historical macro/news/options vintages.
- Tests are in tests/test_replay.py and tests/test_cli.py; authored but NOT EXECUTED. No CLI command, import, lint, replay, backtest, CI, MT5 connection or order was run.


## Forecast Quality Report

- forecast_analytics.py groups immutable forecast/outcome records by record type, scenario and evaluation fingerprint.
- It reports pending records, latest outcome status, indeterminate outcomes and observed condition match fractions using only CONDITION_MET/CONDITION_NOT_MET.
- FORECAST and NO_TRADE groups remain separate. A condition met on a NO_TRADE record is not automatically interpreted as a bad no-trade decision.
- CLI: forecast-report [--output PATH]. The report is descriptive, not predictive probability or strategy performance.
- No P&L, win rate, expectancy, profit factor, drawdown, costs, spread or slippage are calculated.
- Tests are in tests/test_forecast_analytics.py and tests/test_cli.py; authored but NOT EXECUTED.

### Causal Scenario Replay — macro point-in-time extension

- `replay.py` optionally accepts the local Treasury/BLS observation archives and rebuilds a separate `US_MACRO_DAILY` Evidence Graph at each technical replay cutoff.
- Treasury curve features and BLS CPI/payroll level-change features are recalculated using only observations whose first-seen `available_at` is no later than the cutoff.
- Each replay snapshot stores macro graph scope, counts, node IDs, SHA-256, source coverage and latest features with explicit dependencies. The macro graph is never merged into technical evidence or converted into a directional vote.
- `replay-scenarios` loads local Treasury/BLS archives and hashes the archived files as replay inputs. It performs no network fetch.
- Tests cover empty archives, omitted macro domain and BLS observation visibility at its first-seen availability cutoff; authored but NOT EXECUTED.
- Limitations: Treasury/BLS only; first-seen system availability rather than original release timestamps; no missing historical vintage reconstruction; BLS release calendar, actual publication detector, consensus/surprise, news, geopolitics, options/flow and corporate events are not included. This remains scenario-state replay, not a P&L backtest or evidence of edge.

### Replay Episodic Memory — first partial slice

- Every replay cutoff now stores bullish/bearish Evidence Bundles with explicit supporting, contrary, neutral and unclassified evidence. No counts are votes or scores.
- `build_replay_episodes` groups contiguous states per scenario into deterministic `replay-episode/0.1.0` records linked to the source replay ID.
- Episodes preserve instrument/scenario/hypothesis/status, replay cutoff interval, available timeframes, technical evidence metadata and IDs, macro evidence IDs/hashes/features/dependencies, start/end trigger and invalidation analysis, and disagreement groups.
- Decision, outcome and review are explicitly NOT_RECORDED / NOT_EVALUATED. The schema is `PARTIAL_REPLAY_EPISODE`; it is not the complete HIME memory model.
- Replay cutoff intervals are not mislabeled as market-event valid time. Event time remains on evidence records; original availability/retrieval timestamps remain in source archives.
- Tests cover WAITING → ACTIVE segmentation and unclassified evidence preservation; authored but NOT EXECUTED.

### BLS release schedule in causal replay

- `replay-scenarios` loads verified local CPI and Employment Situation schedule snapshots from the BLS release-calendar archive.
- At each cutoff it selects the latest complete schedule snapshot per release type whose retrieval time is <= cutoff, preserving event removals as well as revisions.
- Replay snapshots and episodes preserve event/version IDs, scheduled UTC/local time, timezone, first-seen availability and schedule hashes.
- `actual_published_at` remains null and `actual_release_verified=false`; scheduled time is not treated as proof of publication.
- Raw HTML and normalized snapshot files are included in replay input hashes. No network acquisition occurs during replay.
- Tests cover schedule revision visibility at first-seen availability; authored but NOT EXECUTED.
- Scope is limited to BLS CPI and Employment Situation. No actual publication detector, consensus/expected, surprise, PCE, FOMC or BEA calendar integration is implemented.

### Exact Episodic Memory retrieval

- Module: `episodic_memory.py`.
- CLI: `search-replay-memory --symbol SYMBOL [--scenario-id ID] [--status STATUS] [--hypothesis BULLISH|BEARISH|NEUTRAL] [--start-at ISO] [--end-at ISO] [--limit N]`.
- Reads local `data/replays` reports only; exact filters, no vector embeddings or similarity ranking.
- Checks replay_id against canonical replay parameters and checks each episode's source replay ID.
- Integrity label explicitly says report contents are not cryptographically authenticated.
- Tests in `tests/test_episodic_memory.py` and `tests/test_cli.py`; authored but NOT EXECUTED.
- Scope is partial replay episodes only; complete decision/trade/outcome/review memory and historical case similarity are not implemented.

### Decision Memory and No-Trade Sessions

- `decision_memory.py` stores append-only `decision-record/0.1.0` and `no-trade-session/0.1.0` records.
- Decision records preserve valid time (`decision_at`), transaction time (`recorded_at`), information cutoff, actor, decision type, rationale, scenario/forecast/analysis/evidence references, disagreements, risk assessment and authorization observation.
- Forecast references are checked against the separate Forecast Ledger root for instrument and temporal consistency.
- `TRADE_CANDIDATE` is a decision annotation only; no order or execution action is performed.
- No-trade session execution verification distinguishes `NOT_VERIFIED`, `RECONCILED_ZERO` (evidence required), and `USER_ATTESTED_ZERO` (attester required). Missing data is never treated as zero executions.
- CLI: `record-decision --input FILE.json`; `close-no-trade-session --input FILE.json`.
- Tests in `tests/test_decision_memory.py` and `tests/test_cli.py`; authored but NOT EXECUTED.

- `APPROVED_EXTERNALLY` is observational metadata only and requires an approval reference, scope, and a linked evidence item available by the decision cutoff. It does not grant execution permission.
- Every normalized decision record states `execution_status=NOT_PERFORMED_BY_DECISION_MEMORY`.

- Exact local retrieval functions: `search_decisions` and `search_no_trade_sessions`.
- CLI: `search-decision-memory --symbol SYMBOL [--decision-type ...] [--scenario-id ...] [--start-at ISO] [--end-at ISO] [--limit N]`.
- CLI: `search-no-trade-sessions --symbol SYMBOL [--execution-verification NOT_VERIFIED|RECONCILED_ZERO|USER_ATTESTED_ZERO] [--start-at ISO] [--end-at ISO] [--limit N]`.
- Retrieval is exact relational filtering; no semantic/vector similarity ranking.

- Replay episode search accepts a Decision Memory root and returns query-time `decision_memory_linkage` using exact replay ID, scenario ID, instrument and decision cutoff interval.
- No-Trade Sessions are linked only through already-linked decision IDs and overlapping session intervals.
- The immutable replay report is not modified; no match is `NOT_RECORDED`, not proof that no decision occurred.

- Episode query views follow explicit Decision Memory `forecast_refs` into Forecast Ledger and Outcome Ledger, yielding an exact episode → decision → forecast → outcome chain.
- Outcomes remain separate immutable records; condition match statuses are not P&L, win rate, expectancy or edge.
