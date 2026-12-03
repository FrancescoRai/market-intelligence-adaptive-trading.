# MIATS — Stato operativo del runtime (26 novembre 2026; snapshot storico)

> Documento di orientamento operativo, non certificazione. Codice e test non sono stati eseguiti nell'ambiente Windows dell'utente durante questa sessione.

## Cosa esiste nel codice
- Data foundation: MT5 read-only adapter, sync OHLC, SQLite cursor/metadata, Parquet archive, quality checks e CLI.
- Technical/market context: feature quantitative, swing/structure, liquidity/session references, VWAP e profile proxies, Initial Balance, MTF aggregation.
- Evidence/intelligence: Evidence Graph, directional Evidence Bundles, Market State, scenario evaluation e Methodology Runtime (rules esplicite, source-grounded).
- Macro: Treasury/BLS observation snapshots, feature, BLS schedule snapshots, release verification envelope, consensus ledger, manually reviewed actual ledger, supplementary evidence, exact-cell table inspection/extraction primitives, macro graph.
- Historical/research: scenario replay, replay memory, Forecast Ledger, forecast outcome evaluation, lifecycle/analytics, pipeline orchestration, checkpoint/resume, provenance and reconciliation primitives.
- Decision: append-only Decision Memory, No-Trade Sessions.
- Risk: candidate sizing, portfolio snapshot gate, review-only pipeline and hash-linked review audit ledger.

## Cosa può fare, in termini pratici, se installato e alimentato
- Read and store MT5 candle data (subject to terminal, broker symbols, environment and configuration).
- Run configured local analyses over already stored datasets and generate descriptive snapshots/reports.
- Run MTF and scenario evaluation over input evidence graphs/snapshots, where contracts and configs are supplied.
- Process locally recorded macro snapshots, release/calendar and consensus/actual evidence under explicit point-in-time constraints.
- Record decisions, no-trade sessions, forecasts and outcome reviews; query and produce lifecycle/reconciliation reports.
- Produce a candidate sizing/exposure risk review when valid, fresh, complete snapshots and policies are supplied.

## What is NOT an autonomous workflow yet
- No single validated startup command runs an end-to-end daily/intraday intelligence cycle.
- No independently verified continuous market feed/scheduler/surveillance loop.
- No fully operational macro/news/geopolitical/intermarket coverage or provider set.
- The empty example scenarios/methodology configs do not encode a ready strategy. Rules need grounded, reviewed configurations.
- The risk review is not comprehensive (correlation, margin headroom, daily loss, drawdown, spread/slippage and execution controls are not fully covered).
- No backtest evidence, paper trading validation, live authorization or order execution.
- No test suite/runtime validation claimed here.

## Suggested first local smoke test sequence (Windows; confirm actual commands/help before use)
1. Install Python 3.11+, clone/update repository and create venv.
2. Install package in editable mode and optional MT5/dev extras.
3. Run `miat --help`, `miat status`, `miat mt5-check`.
4. Confirm terminal/account and broker-specific symbol names before sync.
5. Sync a small candle sample, then inspect quality report and archive.
6. Run one analysis for one symbol/timeframe, inspect outputs and timestamps.
7. Only then attempt multi-timeframe and configured review flows; keep all execution disabled.

## Confidence/status labels
- **Implemented in code:** source files and command/components are present.
- **Input/config dependent:** code needs caller snapshots, local archives or explicit config.
- **Runtime unverified:** tests and execution have not been run in the user's environment.
- **Not operational:** integrated continuous workflow, validated strategy, paper/live execution.

## Aggiornamento verificato — 3 dicembre 2026

- Suite completa Windows/Python 3.11: **1848 PASS, 0 FAIL, 0 ERROR**, due warning pandas fixture.
- Connettore MT5 read-only disponibile ma non collegato in questa sessione (`-10005` poi `-6`); feed broker e barre reali non verificati.
- `import-candles-csv` consente un archivio separato per export locale, con hash, provenance e candela finale esclusa. Fixture sintetico import→runtime produce un packet hash, ma il ciclo resta `BLOCKED` senza event/risk/portfolio evidence.
- La visione continua a non essere pronta: nessun dataset rappresentativo gold/Nasdaq, nessun paper cycle source-backed, BLS calendar HTTP 403 dalla workstation, niente export TradingView né corpus reale degli 86 PDF. Score registrato: 70%; live trading resta disabilitato.
- Runbook CSV: [MIATS_CSV_CANDLE_IMPORT.md](MIATS_CSV_CANDLE_IMPORT.md). Diagnostica MT5: [MIATS_MT5_CONNECTION_DIAGNOSTICS.md](MIATS_MT5_CONNECTION_DIAGNOSTICS.md).
- Aggiornamento integrità import: il runner shadow accetta ora direttamente la root `market_data_root` restituita, verifica raw/manifest/Parquet e registra `market_data_integrity=VERIFIED`; Parquet alterato blocca il runtime. Test completi aggiornati: **1849 PASS**, due FutureWarning fixture.
- Il supervisor `runtime-scheduler` ora può aggiornare i feed RSS/Atom configurati prima di ogni nuovo cutoff (`--news-feed-config-json`) e passare root OHLC personalizzata (`--market-data-root`). Journal registra config/feed/raw hashes; recovery riusa cutoff e contesto. Ingestione parziale marca il ciclo failed ma conserva il batch review-only e l'alert. Suite completa aggiornata: **1852 PASS**, due warning fixture.
- Batch e scheduler possono invocare opt-in il local reasoner Ollama con `--invoke-local-model --local-model <tag>`. Endpoint loopback validato, output consultivo e checkpoint lega i parametri LLM/root dati. La suite aggiornata passa **1853 test**; nuovo wiring è simulato in test, non ancora eseguito via scheduler contro Ollama reale.

