# Market Intelligence & Adaptive Trading

Repository privato per il sistema personale di Market Intelligence & Adaptive Trading.

**Repository:** `FrancescoRai/market-intelligence-adaptive-trading.`  
**Branch:** `main`  
**Fase:** Data Foundation + Market Intelligence runtime in sviluppo (Market State 0.10.0 / MTF 0.3.0 / Evidence Graph 0.3.0 / VWAP 0.1.0 / Methodology Runtime 0.1.0); MT5 read-only, nessuna execution.

## Lettura obbligatoria a ogni nuova chat
1. [Master Architecture](docs/00_MASTER_ARCHITECTURE.md)
2. [Pacchetto documentale ufficiale](docs/00_PACCHETTO_DOCUMENTALE_UFFICIALE.md)
3. [Prompt Master di sviluppo](docs/01_PROMPT_MASTER_SVILUPPO.md)
4. [Specifica completa](docs/02_SPECIFICA_COMPLETA_DEL_SISTEMA.md)
5. [Registro di avanzamento](docs/03_REGISTRO_AVANZAMENTO.md)
6. [Handoff nuove chat](docs/04_HANDOFF_NUOVE_CHAT.md)

## Regole Git
- Commit diretti su `main`.
- Nessuna PR, branch di lavoro, merge request, GitHub Actions o workflow CI.
- Ogni sessione aggiorna obbligatoriamente Registro e Handoff.
- Non dichiarare completato/testato ciò che non è stato realmente verificato.

## Perimetro iniziale
XAUUSD e Nasdaq CFD; MT5 primo adapter; ambiente Windows locale; approccio zero-cost-first. Nessun live trading senza validazione e autorizzazione esplicita. Il Risk Engine deve essere deterministico e indipendente dall'AI.

## Struttura prevista
- `docs/`: documenti e governance.
- `src/`: codice applicativo Python in sviluppo, con Data Foundation MT5 read-only v0.1.0.
- `config/`: configurazioni non segrete.
- `tests/`: test locali, da eseguire manualmente senza CI.
- `data/`: dati operativi locali, esclusi dal versionamento.

Non inserire token, password, credenziali, dati personali o database operativi.


## Knowledge & Methodology Engine
- Specifica: [Knowledge & Methodology Engine](docs/05_KNOWLEDGE_METHODOLOGY_ENGINE.md).
- Contratti iniziali: `knowledge.py`; prima lente IPDA IRL/ERL: `ipda.py`.
- Corpus Library censito: 86 PDF pertinenti al trading; non ancora importati/studiati integralmente dal runtime locale.

## Blueprint operativo
- [Blueprint operativo — Market Intelligence e integrazione dei tre indicatori](docs/11_BLUEPRINT_OPERATIVO_MARKET_INTELLIGENCE.md). Questo documento definisce il ruolo di TrendSurfer Pro, AMD e Contrarian Level Strength PRO nel sistema complessivo, la pipeline comune, le regole anti-overtrading e il piano d'implementazione. Consultarlo prima di aggiungere nuovi detector o adapter.

## Cross-methodology intelligence
The Knowledge & Methodology Engine is designed to process all concepts, rules, methods and case studies found in the complete trading corpus—not only IPDA. The initial cross-domain ontology is in `src/market_intelligence/methodology.py`; unverified seed concepts remain UNMAPPED until grounded in source evidence. See `docs/05_KNOWLEDGE_METHODOLOGY_ENGINE.md`.


## Tracciabilità sorgenti Pine
- [Matrice di tracciabilità dei tre Pine Script](docs/13_MATRICE_TRACCIABILITA_PINE.md). Matrice delle primitive e delle differenze metodologiche, con confronto cross-source delle sei famiglie (sezioni 5.22–5.40); restano review finale e gate pre-adapter.


## Catalogo generale delle metodologie e Reference Map
- [Catalogo metodologie e Reference Map](docs/19_CATALOGO_METODOLOGIE_E_REFERENCE_MAP.md): tassonomia ampia di Price Action/S&R, Wyckoff, ICT/SMC/PD Arrays, CRT, IPDA, VWAP, Volume/Market Profile, livelli istituzionali, order flow, macro/intermarket e altre famiglie. Definisce schede metodologiche, Reference Registry, anti-double-counting e roadmap corpus 86 PDF.

## Price Action e Reference Map
- [Specifica Price Action e Reference Map](docs/20_PRICE_ACTION_REFERENCE_MAP.md): livelli/zone/range, supporti e resistenze, PDH/PDL, sessioni, Opening Range/Initial Balance, VWAP, Volume/Market Profile, futures/options references, lifecycle e confluence.

## Operating Intelligence e Macro Surveillance
- [Specifica Operating Intelligence, Macro Research e Market Surveillance](docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md): briefing mattutini/settimanali, sorveglianza intraday, macro/news/geopolitica, previsioni condizionate degli eventi economici e Forecast Ledger.

## Paper execution e risultati
- [Contratto Paper Execution](docs/PAPER_EXECUTION_ENGINE.md): simulazione OHLC causale, costi, liquidità esplicita, fill parziali, uscite protettive, recovery e limiti.
- `miat-paper-execution performance --orders-db .\data\order_intents.sqlite --journal-db .\data\paper_execution.sqlite --as-of 2026-12-02T10:30:00Z` produce un report point-in-time degli esiti e delle posizioni aperte, raggruppato per strumento/lato. Il PnL rimane in unità native prezzo×quantità; non è denaro di conto né un risultato di edge validato.
- [Acceptance gates pesati MIATS](docs/MIATS_ACCEPTANCE_GATES.md): criteri di verifica e calcolo trasparente del progresso verso il 70%.

## AI locale su Windows
- [Installazione e invocazione MIATS con Ollama](docs/MIATS_LOCAL_AI_SETUP.md): modello Qwen validato localmente, comando runtime, timeout CPU e confini advisory.

## Import dati di mercato
- [Import OHLC CSV isolato](docs/MIATS_CSV_CANDLE_IMPORT.md): acquisizione di export esterni in dataset immutabili, con hash, timezone esplicita, candela finale esclusa e nessuna fusione con l'archivio MT5.


## Analisi dettagliata indicatori
- [Analisi dettagliata Contrarian Level Strength PRO v20 FIX](docs/15_ANALISI_DETTAGLIATA_CONTRARIAN.md) — prima scomposizione statica, ancora da verificare numericamente e completare.

- [Analisi dettagliata TrendSurfer Pro 8.6](docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md) — audit statico esteso fino a TS-G131; inventario completo dei 268 input (sezione 71), con mappatura dei principali call-site. La verifica di ogni dipendenza/call-site e la validazione realtime restano soggette a review e replay.


## Contratto integrato della Market Intelligence
- [Contratto di integrazione della Market Intelligence](docs/17_CONTRATTO_INTEGRAZIONE_MARKET_INTELLIGENCE.md): collega il ruolo operativo dei tre sorgenti Pine alla sorveglianza macro/intermarket, ricerca internet, social sentiment, Scenario Intelligence, Forecast Ledger e Adaptive Methodology Router. Specifica target, non funzionalità già implementate.


## Piano test causali
- [Piano test causali cross-source](docs/18_PIANO_TEST_CAUSALI_CROSS_SOURCE.md): 97 casi specificati; prima tranche di test scritti per FVG e sessioni con mappatura di copertura in §12. Test non eseguiti; copertura parziale.

### Stato audit TrendSurfer e cross-source — 23 novembre 2026

Audit statico TrendSurfer esteso fino a **TS-G131**. Coperti Master Trend, Butterworth, VIDYA, KCandle, Order Blocks, BPR, Sweep, sessioni/rejection, TP, Trade Manager, Entry Router, filter mask, alert, Telegram delivery, Triangle Signals, Volume Strength, Time Filters, presentation/data gates e alert settings. Documenti di dettaglio: docs/16 sezioni 47–71 (indice input 268 completo); matrice: docs/13 sezioni 5.22–5.42 (v0.2, parziale); contratto adapter/delivery e cross-source: docs/17 sezioni 14.2–33.

Revisione incrociata in prima stesura completata per tutte le sei famiglie: Liquidity/Sweep, FVG/BPR, Levels/Ranges/Order Blocks, Trend/Momentum, Rejection/Acceptance, Volatilità/Sessioni/Volume. La fase corrente è la review complessiva, la chiusura delle decisioni residue e la definizione del gate pre-adapter. La validazione causale/replay e il gate pre-adapter restano aperti. Nessuna modifica runtime; test scritti ma non eseguiti; nessuna verifica TradingView, backtest, webhook, Actions/CI o ordine. Non creare adapter/runtime prima del gate di audit completo.


## Catalogo metodologico e corpus 86 PDF
- [Catalogo generale metodologie e Reference Map](docs/19_CATALOGO_METODOLOGIE_E_REFERENCE_MAP.md): perimetro ampio del KME, non limitato ai tre Pine.
- [Price Action e Market Reference Map](docs/20_PRICE_ACTION_REFERENCE_MAP.md): specifica funzionale di livelli, zone, range, VWAP, Profile e riferimenti istituzionali.
- [Inventario corpus 86 PDF](docs/21_INVENTARIO_CORPUS_86_PDF.md): 86 file candidati censiti nella Libreria; non equivale a studio completo.
- [Prima analisi source-backed](docs/22_ANALISI_FONTI_PRICE_ACTION_WYCKOFF_ICT_CRT.md): prime evidenze con riferimenti pagina per Price Action, Wyckoff, ICT/SMC, CRT e VPOC/VWAP.

La roadmap procede in parallelo su qualità tecnica delle primitive e ampiezza metodologica/macro/research. I test FVG/session/liquidity sono manutenzione tecnica limitata, non la misura della completezza della Market Intelligence.


## Matrice comparativa delle metodologie
- [Matrice comparativa Price Action, Wyckoff, ICT/SMC e CRT](docs/23_MATRICE_COMPARATIVA_PRICE_ACTION_METODOLOGIE.md): confronto source-backed di reference, range, eventi, sequenze, primitive condivisibili e semantiche non equivalenti. Stato preliminare, non validazione empirica.

## Institutional intelligence & data capabilities
- [Institutional Market Structure, Positioning & Execution](docs/24_INSTITUTIONAL_MARKET_STRUCTURE_POSITIONING_EXECUTION.md): partecipanti, microstruttura, inventory/hedging, opzioni, COT, execution e intermarket.
- [Data Capability Matrix MT5/Broker/Institutional](docs/25_DATA_CAPABILITY_MATRIX_MT5_BROKER_INSTITUTIONAL.md): separa API disponibili, feed effettivi, provider esterni e inferenze consentite.

## Microstruttura ed execution istituzionale
- [Microstructure & Institutional Execution Research](docs/26_MICROSTRUCTURE_AND_INSTITUTIONAL_EXECUTION_RESEARCH.md): tassonomia di quote, book, order flow, liquidità, price impact, VPIN, execution algorithms, capability e validazione.

## Dealer positioning, options e price discovery
- [Dealer Positioning, Options Hedging & Price Discovery](docs/27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md): inventory dealer, OI/GEX, gamma hedging, OTC internalisation, futures price discovery e auction/NOII.

## Institutional positioning, capital flows e intermarket
- [Institutional Positioning, Capital Flows & Intermarket](docs/28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md): COT point-in-time, categorie, funding/leverage, capital flows, relazioni cross-asset condizionali e Market Profile.

- [Auction Market Theory & Market Profile](docs/29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md): TPO vs Volume Profile, value migration, Initial Balance, acceptance/rejection, session/composite profiles e distinzione dalle aste formali di venue.

- [Financial Plumbing, Fed Operations, Treasury Supply & Options Expiry](docs/30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md): repo, riserve, TGA, dealer capacity, Treasury auctions, options expiry, settlement e hedging.


## Knowledge Acquisition & Research Library
- [Knowledge Acquisition, Research Library & Evidence-Grounded Intelligence](docs/31_KNOWLEDGE_ACQUISITION_RESEARCH_LIBRARY_EVIDENCE_GROUNDED_INTELLIGENCE.md): architettura della conoscenza persistente, corpus tecnico e istituzionale, Source Registry, estrazione/review, Knowledge Records, Evidence Ledger, retrieval ibrido, Knowledge Graph, gap e criteri di completezza. Le 86 fonti censite non sono considerate integralmente studiate; i domini Fed/Treasury/options richiedono una Research Library specialistica strutturata.


## Research Acquisition & Curated Bibliography
- [Research Acquisition Roadmap & Curated Source Bibliography](docs/32_RESEARCH_ACQUISITION_ROADMAP_CURATED_SOURCE_BIBLIOGRAPHY.md): programma di ricerca autonomo per individuare fonti tecniche e istituzionali senza richiedere all'utente di procurare libri; include domini A–I, fonti seed ufficiali, priorità P0–P3, Research Gap Register e regole di acquisizione legale.


## Source Registry & Research Gap Register
- [Source Registry & Research Gap Register](docs/33_SOURCE_REGISTRY_AND_RESEARCH_GAP_REGISTER.md): schema unificato di provenienza/stato delle fonti, seed istituzionali conservativi e lacune di ricerca prioritarie per i nove domini A–I. Gli stati DISCOVERED/SOURCES_IDENTIFIED non attestano acquisizione o assimilazione.


## Riconciliazione corpus 86 PDF
- [Riconciliazione corpus 86 PDF](docs/34_RICONCILIAZIONE_CORPUS_86_PDF.md): verifica dei 86 record SRC-001…SRC-086, unicità degli ID, metadati inventariati e collegamenti Library esplicitamente presenti. Non attesta download, hash o review completa.


## Dossier source-backed Price Action
- [Dossier Galen Woods — How to Trade with Price Action](docs/35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md): review parziale PDF pp.2–50 per definizioni PA, OHLC, swing, S/R, test, pattern bar e limiti epistemici. Non è validazione empirica.


## Dossier Price Action — aggiornamento 23 novembre 2026
- [Dossier Galen Woods — How to Trade with Price Action](docs/35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md): review testuale estesa alle PDF pp.2–143; copre bar/candlestick/chart patterns, strategie contestuali, S/R multi-origine, canali e registrazione ex-ante/ex-post. Visual review non sistematica; nessuna validazione empirica o edge dimostrato.


## Dossier comparativo fonti Price Action, candlestick e Wyckoff
- [Dossier Defendi, Nison e Wyckoff](docs/36_DOSSIER_COMPARATIVO_FONTI_DEFENDI_NISON_WYCKOFF.md): prime review page-level di tre fonti Library già disponibili. Defendi pp.2–18, Nison pp.1–18, Villahermosa/Wyckoff pp.2–18. Stato iniziale, non review completa né validazione.


### Review comparativa — seconda tranche
- Docs/36 ora include Defendi pp.19–45, Nison pp.19–40 e Villahermosa/Wyckoff pp.19–45. Regole principali: reversal signal ≠ inversione confermata; Wyckoff range può restare non classificato; pattern e Spring/sweep non sono equivalenti; definizioni e feed devono essere espliciti.


### Review comparativa — terza tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.46–70, Nison pp.41–65 e Villahermosa/Wyckoff pp.46–70: Gann/Fibonacci/armonici; Hammer/Hanging Man/Engulfing; ordini passivi/aggressivi, cause/effect ed effort/result. Review ancora parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — quarta tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.71–90, Nison pp.66–85 e Villahermosa/Wyckoff pp.71–90: timeframe/session data contract, P&F/Kagi/Heikin Ashi, Stars/Doji Stars/Shooting Star e classificazione Wyckoff ambigua. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — quinta tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.91–110, Nison pp.86–105 e Villahermosa/Wyckoff pp.91–110: Heikin Ashi ricorsivo, trendline/SR/volume, Harami/Tweezers/Belt-Hold e lifecycle Wyckoff PS/PSY/SC/BC. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — sesta tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.111–130, Nison pp.106–125 e Villahermosa/Wyckoff pp.111–130: canali/breakout/pullback, pattern candlestick reversal/continuation e sequenza Wyckoff Automatic Rally/Reaction, Secondary Test e Phase B. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — settima tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.131–150, Nison pp.126–145 e Villahermosa/Wyckoff pp.131–150: gap/lap, pattern grafici, continuation windows e Shakeout/Spring/UTAD. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — ottava tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.151–170, Nison pp.146–165 e Villahermosa/Wyckoff pp.151–170: pattern grafici, triangoli/wedge, Doji/windows e sequenza Wyckoff breakout/SOS/SOW/confirmation. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — nona tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.171–190, Nison pp.166–185 (estrazione parziale) e Villahermosa/Wyckoff pp.171–190: continuation patterns, oscillatori/medie mobili e fasi Wyckoff A–E con LPS/LPSY. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — decima tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.191–210, Nison pp.166–185 (rilettura correttiva) e Villahermosa/Wyckoff pp.191–210: medie/RSI/MACD, Doji/tri-star e confluence anti-double-counting, context/structure/trading areas e significant bar. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — undicesima tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.211–220, Nison pp.186–195 e Villahermosa/Wyckoff pp.211–220: MACD histogram/crossover, confluence candlestick e trendline, reversal significant-bar, position sizing, order semantics e stop/trailing policies. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — dodicesima tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.221–230, Nison pp.196–205 e Villahermosa/Wyckoff pp.221–230: Stochastic Fast/Slow, trendline non standard, stop, Spring/Upthrust, take-profit, liquidity zones, Volume Profile/VPOC/VWAP e caveat sui case studies. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — tredicesima tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.231–240, Nison pp.206–215 e Villahermosa/Wyckoff pp.231–240: Bollinger Bands, DMI/ADX, Change of Polarity, scouting parties, gerarchia Wyckoff e ambiguità Phase B/C. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — quattordicesima tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.241–250, Nison pp.216–225 e Villahermosa/Wyckoff pp.241–248. Review testuale Wyckoff completata (248/248); restano visual review e validazione non eseguite. Aggiunti Parabolic SAR, Market Breadth, Change of Polarity, retracement e research leads.


### Review comparativa — quindicesima tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.251–260 e Nison pp.226–235: A/D breadth family, New High–New Low, moving averages, MACD e dipendenze tra derivazioni. Review parziale; nessuna validazione empirica o edge dimostrato.


### Review comparativa — sedicesima tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.261–270 e Nison pp.236–245: McClellan/Summation, Hindenburg Omen, TRICK vs TRIN, RSI, Stochastic e Momentum. Review ancora parziale, nessuna validazione empirica.


### Review comparativa — diciassettesima tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.271–280 e Nison pp.246–255: TRIN, Put/Call, breadth su medie, Momentum, OBV e tick volume. Review parziale, nessuna validazione empirica.


### Review comparativa — diciottesima tranche (23 novembre 2026)
- Docs/36 esteso con Defendi pp.281–290 e Nison pp.256–265: BPI/P&F breadth, VIX/VXN, futures OI, Elliott Wave e Market Profile/TPO. Review parziale, nessuna validazione empirica.


## Audit repository e crosswalk runtime
- [Audit repository: documentazione ↔ runtime ↔ test](docs/37_AUDIT_REPOSITORY_RUNTIME_CROSSWALK.md): prima tranche di audit statico dell'albero Python e dei test, gap e backlog subordinato ai gate. Stato: audit in corso; nessun adapter Pine autorizzato.


## Risk Engine — prima specifica runtime
- [Deterministic Risk Engine: Position Sizing Contract](docs/38_RISK_ENGINE_POSITION_SIZING_CONTRACT.md): contratto iniziale per il solo calcolo deterministico della size candidata. Non equivale ad approvazione del trade né ad autorizzazione all'esecuzione; definisce input, formula, fail-closed, costi, unità e test richiesti.


- [Risk Input Snapshots: Account, Instrument & Open Exposure](docs/39_RISK_INPUT_SNAPSHOTS_CONTRACT.md): contratto read-only per account snapshot, specifiche monetarie dello strumento e posizioni aperte; include freshness, provenienza, distinzione query fallita/lista vuota e regole fail-closed.


Implementazione iniziale dei Risk Input Snapshots: `src/market_intelligence/risk_snapshots.py` contiene normalizzatori puri e immutabili; `MT5Adapter.read_risk_snapshots()` acquisisce in sola lettura account, posizioni e specifiche di tutti i simboli coinvolti. I metadati valuta/unità tick devono essere forniti esplicitamente per simbolo: in assenza, lo snapshot è PARTIAL e non può alimentare il sizing. Test scritti in `tests/test_risk_snapshots.py`, `tests/test_mt5_risk_snapshots.py` e `tests/test_storage_instruments.py`; nessuno eseguito.


- [Risk Snapshot Persistence: Append-only Capture Contract](docs/40_RISK_SNAPSHOT_PERSISTENCE_CONTRACT.md): definisce snapshot immutabili, capture group, hash canonici, idempotenza, atomicità, protezione append-only, query storiche e retention. Specifica non implementata; nessuna migrazione SQLite v4 finché A-015 non è validato.


## Risk Engine — candidate position sizing

- Contratto: [docs/38_RISK_ENGINE_POSITION_SIZING_CONTRACT.md](docs/38_RISK_ENGINE_POSITION_SIZING_CONTRACT.md).
- Implementazione pura: `src/market_intelligence/risk_engine.py`; test scritti in `tests/test_risk_engine.py` (NON ESEGUITI).
- Calcola soltanto una size candidata da snapshot account/strumento e policy/proposta esplicite. La policy è vincolata a account_scope e finestra temporale valida alla proposed_at; l'approval_reference è solo audit metadata. Non legge MT5/storage, non controlla l'esposizione completa, non approva né esegue ordini.


- [Risk Gate: Portfolio Exposure & Pre-Trade Admission](docs/41_RISK_GATE_PORTFOLIO_ADMISSION_CONTRACT.md): definisce l'ammissione pre-trade su esposizioni aperte, pending orders, margine post-trade, daily loss e drawdown. Contratto architetturale non implementato; docs/17 §32.4 resta aperto.


- [Pending Order Exposure Snapshot](docs/42_PENDING_ORDER_EXPOSURE_SNAPSHOT_CONTRACT.md): definisce ordini pendenti, stati query/coverage, partial fill, OCO/bracket, rischio potenziale e freshness. Contratto non implementato; docs/17 §32.4 resta aperto.


- [Margin Estimation Contract](docs/43_MARGIN_ESTIMATION_CONTRACT.md): definisce stima broker-specifica del margine incrementale/post-trade, valute e conversioni, netting/hedging, pending-order reserve, scenari, freshness e fail-closed. Solo specifica: nessun estimator runtime o chiamata MT5; docs/17 §32.4 resta NON CHIUSO.


- [Daily Risk Ledger & Equity High-Water Mark](docs/44_DAILY_RISK_LEDGER_CONTRACT.md): specifica event sourcing append-only per P&L realizzato/non realizzato, costi, cash flow, trading-day calendar, daily loss, HWM/drawdown e riconciliazione point-in-time. Solo contratto: nessun runtime o accesso MT5; docs/17 §32.4 resta NON CHIUSO.



## Market Intelligence pipeline — FVG integration

The shared causal three-candle FVG detector is now wired into `analyze-features`. The command persists `fvg_events.parquet` and includes only events available by the Market State cutoff in the `fair_value_gaps` collection. This is a source-agnostic geometric primitive, not an AMD adapter, BPR detector, trade signal or execution instruction. Market State schema is now `0.4.0`; deterministic tests were added but not executed.


### FVG interaction lifecycle

The analysis pipeline now also tracks first observed interactions with each FVG: zone interaction, midpoint reached, far edge reached, and close beyond the far edge. It persists `fvg_interactions.parquet` and exposes the point-in-time-filtered event stream in Market State. Events become available at the next observed bar open after the interaction candle; only the first occurrence of each event type is emitted per FVG. These are observations, not semantic mitigation/invalidation labels or trade signals. Tests were added and remain unexecuted.


## Evidence Graph Engine — prima integrazione runtime (24 novembre 2026)

- Nuovo modulo `src/market_intelligence/evidence_graph.py`: grafo deterministico e point-in-time per swing, structure events, FVG, FVG interactions e liquidity pools.
- `analyze-features` costruisce il grafo con lo stesso cutoff temporale di Market State; il grafo è incorporato in `market_state.json` e i conteggi nodi/archi sono riportati nel riepilogo CLI.
- Collegamenti ammessi in questa tranche: `INTERACTS_WITH` via `fvg_id` e `BREAKS_LEVEL_DEFINED_BY` via `level_pivot_time`. Nessuna relazione basata solo su prossimità.
- Supporto/contrasto, probabilità, score di confluenza e decisioni operative NON sono inferiti. Il grafo conserva evidenza e lineage, non genera segnali.
- Market State schema aggiornato a `0.5.0`. Test deterministici aggiunti, NON ESEGUITI.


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


## Stato runtime — 24 novembre 2026

La pipeline Market Intelligence include ora Market State 0.7.0, Evidence Graph 0.2.0, Evidence Bundle e Scenario Engine 0.2.0. Il comando analyze-mtf può valutare scenari configurati tramite --scenarios-config sul grafo unificato. Ogni condizione dichiara il proprio timeframe; la copertura delle sorgenti è mantenuta per timeframe; i dati mancanti producono INSUFFICIENT_DATA. Nessun voto tra timeframe, probabilità, score o autorizzazione operativa.

La configurazione config/scenarios.example.json resta intenzionalmente vuota: non sono state inventate regole metodologiche. I test sono scritti ma NON ESEGUITI. Il gate docs/17 §32.4 resta aperto e gli adapter metodologici sono bloccati. MT5 resta read-only; nessun ordine o backtest è stato eseguito.


### Macro Data Acquisition — prima tranche (24 novembre 2026)

È presente il contratto MacroObservation 0.1.0 e un adapter read-only per il feed ufficiale U.S. Treasury Daily Interest Rate XML (curve nominali e reali). Comando: sync-treasury-rates. La prima acquisizione archivia raw XML e snapshot normalizzato con hash e provenienza. Il feed non è trattato come fonte di publication timestamp/vintage storico: available_at è first-seen retrieval time e published_at resta null. Source Registry ancora DISCOVERED; test scritti ma NON ESEGUITI; nessun download live dichiarato.


Il comando analyze-macro legge soltanto snapshot Treasury locali con raw payload hash verificato e produce due feature descrittive: 2s10s nominal slope e 10Y breakeven proxy. Richiede date identiche e disponibilità al cutoff; non interpola e non produce bias direzionali. Il feed non ricostruisce release timestamp/vintage storici. Test scritti ma NON ESEGUITI.


Comando locale di analisi: analyze-macro --as-of ISO-8601. Verifica gli snapshot Treasury locali e produce 2s10s nominal slope e 10Y breakeven proxy nel file data/macro/macro_context.json. I test restano non eseguiti; nessun download live dichiarato.


### Macro Evidence Graph — lineage delle feature Treasury (24 novembre 2026)

`analyze-macro` ora include nel `macro_context.json` un grafo separato `US_MACRO_DAILY`: osservazioni Treasury `OBSERVATION`, feature curve `CALCULATION` e archi `DERIVED_FROM` sugli ID esatti degli input. Il grafo verifica identità, provenienza, cutoff e dipendenze; non produce direzione o causalità e non è ancora fuso nei grafi intraday/MTF. Test aggiunti ma NON ESEGUITI.


### BLS CPI & Employment — official observation adapter (24 novembre 2026)

`bls_data.py` acquisisce due serie BLS allowlisted (CPI-U all items SA e total nonfarm employment SA) via API v1. `sync-bls-series` è bloccato senza `--source-verified`; salva raw JSON e snapshot hashati. `analyze-macro` aggiunge gli snapshot BLS locali al Macro Evidence Graph. API v1 non fornisce release timestamp/vintage e ha un giorno di lag documentato; `available_at` resta first-seen retrieval. Nessun consenso, surprise o segnale è generato. Source Registry DISCOVERED; test NON ESEGUITI.


### BLS Macro Feature Engine — CPI/payroll calculations (24 novembre 2026)

`bls_features.py` calcola CPI-U SA m/m e y/y e variazione m/m del livello total nonfarm in migliaia, con dipendenze esplicite da observation_version_id e selezione revision-aware al cutoff. Le feature sono CALCULATION, non consensus surprise o segnali. `analyze-macro` le include nel Macro Evidence Graph. Test scritti ma NON ESEGUITI.


### BLS Release Calendar Engine (24 novembre 2026)

`economic_calendar.py` acquisisce le pagine ufficiali BLS CPI ed Employment Situation, converte gli orari Eastern Time in UTC, conserva snapshot raw/normalized e versioni schedule first-seen. `sync-bls-release-calendar` richiede `--source-verified`; `analyze-macro` espone le prossime release note al cutoff in `release_calendar`. L'orario programmato non è prova di pubblicazione effettiva. BEA schedule e actual publication detection non sono ancora implementati; Source Registry DISCOVERED; test NON ESEGUITI.

## Replay macro-aware ed Episodic Memory — 24 novembre 2026

Il comando `replay-scenarios` ricostruisce, a ogni cutoff storico, il grafo tecnico e un Macro Evidence Graph Treasury/BLS separato, usando soltanto osservazioni disponibili al cutoff. Il report conserva inoltre Evidence Bundles bullish/bearish e una prima memoria episodica delle transizioni di stato. Gli episodi sono marcati `PARTIAL_REPLAY_EPISODE`: decisione, outcome e review non vengono inventati. Test scritti ma NON ESEGUITI; nessun replay/backtest/runtime/CI/MT5/ordine è stato eseguito.

Il replay usa snapshot completi del calendario BLS per release type: una revisione o rimozione diventa visibile solo dal timestamp di acquisizione dello snapshot. `scheduled_at` resta distinto da `actual_published_at`, che non viene inferito.

La prima ricerca relazionale della memoria episodica è disponibile come `miat search-replay-memory --symbol SYMBOL`, con filtri esatti per scenario, stato, ipotesi e cutoff. Opera solo sui report locali e non usa similarity ranking; gli episodi restano parziali e non inventano decisioni o outcome.

## Decision Memory e No-Trade Sessions

Il runtime dispone dei comandi locali:

```bash
miat record-decision --input decision.json
miat close-no-trade-session --input no-trade-session.json
```

I record sono append-only sotto `data/decisions` e `data/no_trade_sessions`. Le decisioni conservano valid time, transaction time, cutoff informativo, motivazione, scenari/forecast/evidenze, divergenze, risk assessment e osservazione dell'autorizzazione esterna. Un'autorizzazione esterna deve essere collegata a evidenza disponibile al cutoff; non viene concessa dal sistema.

Una sessione `NO_TRADE_DECLARED` non dimostra da sola che non siano avvenute esecuzioni. La verifica resta `NOT_VERIFIED`, salvo riconciliazione documentata o attestazione esplicita. Nessuno dei due comandi invia ordini.

Esempi di payload (dimostrativi, da sostituire con dati e timestamp reali):
- `examples/decision_memory/no_trade_decision.example.json`
- `examples/decision_memory/no_trade_session.example.json`

Il secondo esempio collega la sessione alla decisione del primo e usa `NOT_VERIFIED`: non afferma che l'assenza di esecuzioni sia stata riconciliata.

Per consultare i record senza similarity ranking:
```bash
miat search-decision-memory --symbol NAS100 --decision-type NO_TRADE --scenario-id amd_distribution --limit 50
miat search-no-trade-sessions --symbol NAS100 --execution-verification NOT_VERIFIED
```
I filtri sono relazionali ed esatti. Il risultato mantiene esplicito se la sessione è NOT_VERIFIED, RECONCILED_ZERO o USER_ATTESTED_ZERO.

La ricerca `search-replay-memory` include anche i collegamenti esatti ai record Decision Memory e alle No-Trade Sessions quando coincidono replay ID, scenario, strumento e intervallo temporale. Il collegamento è query-time e non modifica i report storici immutabili.

Quando una decisione collegata contiene `forecast_refs`, la vista dell'episodio include anche il Forecast Ledger e gli outcome associati. Il collegamento è esplicito tramite ID; gli outcome di condizione non vengono interpretati come redditività o edge.

I record Decision Memory usano un hash SHA-256 per rilevare mismatch del payload, ma non una firma digitale: autore, approvazioni esterne, attestazioni e riconciliazioni non sono autenticati indipendentemente.


### Macro Release Verification, Consensus & Surprise — design baseline

See [docs/45 — Macro Release Verification, Consensus & Surprise Contract](docs/45_MACRO_RELEASE_VERIFICATION_CONSENSUS_SURPRISE_CONTRACT.md). The system distinguishes scheduled events from verified publisher releases, first-seen availability, consensus snapshots and comparable actual-minus-consensus calculations. BEA and FOMC official sources are under evaluation; no consensus provider is selected and no paid provider has been activated.

## Macro release verification — prima tranche runtime (24 novembre 2026)

- `src/market_intelligence/release_verification.py`: verifica candidata delle pagine BLS/BEA con host/path allowlist, publisher statement, embargo time, first-seen availability e raw evidence hash.
- CLI `verify-macro-release --input FILE.json --source-verified`; i record eleggibili sono caricati da `analyze-macro` nel Macro Evidence Graph.
- Static remediation applicata a regex, redirect e timestamp first-seen. Test aggiunti ma NON ESEGUITI.
- Limiti: niente acquisizione live, BEA schedule adapter, consensus ledger, surprise engine o `actual_published_at` verificato; Finance Calendar non selezionato.
- Dettagli e gap residui: `docs/45_MACRO_RELEASE_VERIFICATION_CONSENSUS_SURPRISE_CONTRACT.md`, `docs/37_AUDIT_REPOSITORY_RUNTIME_CROSSWALK.md`.


## Macro release verification — envelope v0.2 (24 novembre 2026)

- Release verification ora conserva `event_version_id`, source ID, stato del linkage e tipo di dichiarazione publisher.
- BLS: la CLI verifica il riferimento contro una versione esatta dell'archivio calendario locale; BEA: riferimento esterno esplicitamente non verificato fino al calendario BEA runtime.
- Compatibilità di lettura mantenuta per record immutabili v0.1; il Macro Evidence Graph espone i campi nuovi.
- Test aggiunti ma NON ESEGUITI; nessuna acquisizione live.
- Dettagli: `docs/45_MACRO_RELEASE_VERIFICATION_CONSENSUS_SURPRISE_CONTRACT.md`, A-060 in `docs/37_AUDIT_REPOSITORY_RUNTIME_CROSSWALK.md`.


## Provider-neutral consensus ledger — 24 November 2026

- Added immutable consensus/estimate snapshots with Decimal value normalization, event-version and metric semantics, provider/source-family provenance, first-seen availability and cutoff-derived eligibility.
- Added local-file CLI ingestion gated by `--source-verified`; no live provider fetch or paid integration.
- `analyze-macro` now includes consensus observations and exact schedule-version relationships in Macro Evidence Graph v0.3.
- Historical availability without proof is not treated as pre-release data.
- Next: official actual-release observation ledger/extraction adapter. Decimal surprise waits until actual and consensus comparability is enforceable.
- Tests authored but NOT EXECUTED. Details: `docs/45_MACRO_RELEASE_VERIFICATION_CONSENSUS_SURPRISE_CONTRACT.md`, A-061 in `docs/37_AUDIT_REPOSITORY_RUNTIME_CROSSWALK.md`.


**Provenienza:** ogni snapshot consenso richiede `source_reference`. Il CLI locale calcola SHA-256 dei campi normalizzati, non dichiara di aver acquisito l'HTTP raw del provider. `first_seen_at` è assegnato dal sistema; `provider_updated_at` è soltanto un timestamp dichiarato dalla fonte.


**Hardening point-in-time:** i valori consensus sono accettati come stringhe decimali (float rifiutati) e una versione calendario collegata deve essere già stata osservata dal sistema al momento del first_seen del record. Test aggiunti ma NON ESEGUITI.


**Official macro actuals:** added an immutable actual-value ledger, linked to public verified release records. First ingestion is manual reviewed transcription, not automatic extraction; the CLI assigns availability locally and does not backdate. First prints and revisions are separate, linked records. Macro Evidence Graph now represents actuals and revision chains. Surprise calculation remains blocked until automatic publisher extraction and strict actual/consensus comparability are implemented.


**Period semantics:** the actual ledger keeps the measured reference period distinct from the publisher release's own reference period. This allows a later release to carry revisions for an earlier month without misidentifying the event. The CLI derives the publisher release period from the verified source record.


**Exact macro table extraction:** added a local table inspector and exact-cell parser for verified publisher HTML. It requires a table fingerprint, row/column coordinates and exact labels; preserves raw cell text and numeric affixes; rejects fuzzy/changed selectors. The actual ledger and graph keep extraction lineage. Source-specific CPI/PCE/employment mappings are not yet activated, and separate BLS Employment table pages need supplementary-evidence linking. Synthetic tests authored but NOT EXECUTED; no live release page was parsed.


**Next implementation slice:** supplementary official release evidence for separate table pages (needed for BLS Employment Summary Table B), then reviewed CPI/BEA source-specific selector packs based on real locally inspected HTML snapshots. Do not invent table fingerprints or coordinates. Add archived HTML fixtures and deterministic tests before building the actual↔consensus metric crosswalk. Decimal surprise remains blocked until comparability is proven.


## Supplementary macro release evidence
- Il runtime archivia pagine ufficiali supplementari già acquisite localmente, collegate a una release verificata e ispezionabili tramite `inspect-macro-release-tables --supplementary-evidence-id`. La registrazione richiede `record-macro-supplementary-evidence --source-verified`; non esegue fetch di rete. L'estrazione actual da pagine supplementari resta in sviluppo.

- `extract-macro-actual` può usare anche una pagina supplementary già archiviata tramite `supplementary_evidence_id`; l'actual conserva hash e URL della pagina realmente letta e il link al parent release.


## Market Intelligence runtime — 24 novembre 2026

- Market State 0.9.0 incorpora contesto multi-timeframe e valutazioni metodologiche con cutoff coerente.
- Methodology Runtime 0.1.0 valuta regole source-backed esplicite, mantenendo evidenze favorevoli/contrarie, varianti e dati mancanti. Non crea regole metodologiche né probabilità.
- Test A-068/A-069 aggiunti ma NON ESEGUITI. Nessuna validazione runtime, replay, backtest, CI/Actions, MT5 o execution.


## Methodology Runtime CLI

- `analyze-features --methodologies-config config/methodologies.example.json`
- `analyze-mtf --methodologies-config config/methodologies.example.json`

Il template è vuoto: popolare le regole solo dopo estrazione e review delle fonti. Il runtime conserva evidenze a favore/contro e stati di applicabilità senza voto, probabilità o autorizzazione operativa.


## VWAP references

- `analyze-features --sessions-config sessions.json` calcola Session VWAP usando le finestre IANA esplicite del file sessioni e il campo MT5 `tick_volume`.
- Il volume è dichiarato `BROKER_TICK_VOLUME`, mai rinominato exchange volume. La provenienza resta marcata non verificata indipendentemente.
- Le serie session VWAP entrano in `vwap_references.parquet`, Evidence Graph e Market State. Anchored VWAP è disponibile come primitive Python con anchor esplicito; non ha ancora un'opzione CLI.
- Test scritti ma NON ESEGUITI.


## Session bar-volume profile proxy — 24 novembre 2026

- Primitive: `build_session_bar_volume_profile()` in `src/market_intelligence/volume_profile.py`.
- CLI: `analyze-features --profile-config config/volume_profile.example.json --sessions-config <sessioni.json>`.
- Produces `bar_volume_profile.parquet`, Evidence Graph nodes and Market State references for POC/value area bins.
- The mandatory namespace is `BAR_VOLUME_PROXY_AT_PRICE`: completed-bar volume is assigned to one representative price. It is not trade-level Volume-at-Price and not TPO/Market Profile. With MT5 it uses broker-specific tick volume.
- Tests authored but NOT EXECUTED. See A-072 in `docs/03_REGISTRO_AVANZAMENTO.md` and implementation limits in docs/29.

**Configurazione:** il `tick_size` nel JSON è un esempio e deve essere sostituito con il tick size corretto dello specifico simbolo/feed; non riutilizzare automaticamente il valore tra XAUUSD, NQ/CFD o broker diversi. Il profilo è una proxy OHLC e non un profilo trade-level.

## Session TPO proxy — 24 novembre 2026

- Primitive: `build_session_bar_range_tpo()` in `src/market_intelligence/tpo_profile.py`.
- CLI: `analyze-features --tpo-config config/tpo_profile.example.json --sessions-config <sessioni.json>`.
- Output: `bar_range_tpo.parquet`; Evidence Graph `TPO_PROFILE_BIN`; Market State espone separatamente i TPO bins.
- Namespace obbligatorio: `BAR_RANGE_TPO_PROXY`. I bin compresi nel range OHLC sono attribuiti al bracket; non si conosce il percorso trade-level. Non è TPO exchange-grade e non certifica acceptance/rejection.
- TPO e bar-volume proxy restano due misure separate. Test scritti ma NON ESEGUITI.

## Initial Balance sessionale — 24 novembre 2026

- Primitive: `build_session_initial_balance()` in `src/market_intelligence/initial_balance.py`.
- CLI: `analyze-features --initial-balance-config config/initial_balance.example.json --sessions-config <sessioni.json>`.
- Output: `initial_balance.parquet`; Evidence Graph `INITIAL_BALANCE`; Market State pubblica IB High/Low/Mid/Range e stato di copertura.
- La finestra IB e il timeframe barra sono espliciti. COMPLETE richiede tutte le barre attese e prova di chiusura tramite la successiva apertura; gap e barre mancanti non vengono interpolati.
- È una misura descrittiva, non un segnale e non prova acceptance/rejection. Test scritti ma NON ESEGUITI.


## Stato operativo reale del runtime
- [Stato operativo runtime](docs/50_STATO_OPERATIVO_RUNTIME.md): panoramica delle capacità implementate, input/config necessari, workflow non ancora autonomi e sequenza smoke test locale. Non è una dichiarazione di test/runtime verificati.


## Market Review Archive aggregation
- `miat market-review-aggregate --symbol XAUUSD`: aggregates persisted review records descriptively, reports classifications, coverage and scenario status distributions, latest record and malformed archive entries; no edge or performance inference.


## Repository-wide completion audit — 28 November 2026
- Current static architecture/status audit: [docs/410_REPOSITORY_WIDE_ARCHITECTURE_AND_COMPLETION_AUDIT.md](docs/410_REPOSITORY_WIDE_ARCHITECTURE_AND_COMPLETION_AUDIT.md).
- Repository inventory at audit snapshot: 309 runtime modules, 320 test files, 322 Markdown files.
- Current bottleneck: canonical end-to-end integration, source/data reality, risk semantics, replay/paper acceptance and PC validation—not adding standalone modules.
- Audit is static and selective; no test execution or local runtime verification. Live trading remains disabled.


## Canonical integrated runtime shadow cycle — 28 November 2026

The supported end-to-end local review path is now the same runner behind both `miat runtime-shadow-cycle` and `miat-runtime-shadow`. The latter is a compatibility entrypoint; it no longer invokes a reduced pipeline.

```powershell
miat runtime-shadow-cycle --symbol EURUSD --timeframes M15,H1,H4,D1 --output .\data\runtime_shadow_cycle\EURUSD\review.json
```

Cross-domain inputs are local JSON snapshots; the runtime does not fetch external feeds. The following explicit contracts are accepted by the canonical runner:

- `--event-calendar-json`: object envelope with `source`, timezone-aware `source_as_of`, positive source-specific `max_source_age_seconds`, `complete: true`, and an `events` array. A plain array or a missing calendar is diagnostic/incomplete, never proof that no event risk exists. An empty clean calendar must be an explicitly complete provider snapshot.
- `--portfolio-snapshot-json`: object with `observed_at`, positive `max_age_seconds`, `account_equity`, `positions`, and approved `limits`.
- `--portfolio-stress-json`: object with `observed_at`, positive `max_age_seconds`, `exposures`, and `scenarios`.
- `--candidate-risk-inputs-json`: validated deterministic Risk Engine input bundle. A market candidate cannot pass risk review when snapshots/policy components are missing or outside the information cutoff.
- `--methodology-evidence-json`: source-backed methodology evidence array.
- `--forecast-templates-json`: explicit `forecast-template/0.1.0` array. A template freezes the selected scenario's exact trigger/invalidation, timeframe, model version, hypothesis, horizon and measurable evaluation rule. A candidate must supply exactly one valid template for its selected scenario; absent or invalid templates block candidate admission. Without one, ATR envelopes remain analysis-only and are never represented as calibrated or ledger-persisted forecasts.

Local Ollama reasoning is opt-in and advisory only:

```powershell
miat runtime-shadow-cycle --symbol EURUSD --invoke-local-model --local-model <installed-local-model-tag>
```

The reasoner endpoint is constrained to loopback HTTP, proxies and redirects are disabled, and cited evidence IDs are validated. Its output cannot modify the decision, risk review, admission gates or execution permissions.

For `TRADE_CANDIDATE`, admission requires explicit passing quality/freshness/event controls, selected-scenario lifecycle and forecast linkage, deterministic candidate risk, portfolio risk and stress, evidence synthesis, and successful decision-memory persistence. A scenario-specific append-only Forecast Ledger write and read-back are mandatory for every candidate; a missing/invalid template blocks admission. Failed candidates are persisted/surfaced as `DEFER` while original market classification and scenario references remain available for audit. `REVIEW_ONLY_READY` is never an order authorization.

**Validation status:** regression tests were added/updated but not executed, per PC-validation constraint. No local Windows/Ollama/MT5 runtime, replay, sustained paper cycle or broker integration has been certified. Order submission and live trading remain disabled.


## A411 — Decision Research Runtime & Causal Source Integrity — 28 November 2026

- [A411 implementation note](docs/411_DECISION_RESEARCH_RUNTIME_AND_CAUSAL_SOURCE_INTEGRITY.md).
- A396–A409 research utilities are composed in the canonical shadow packet and local analyst dossier after final gates; they are descriptive only and never modify risk, admission, decisions or execution.
- Decision Memory replay conflicts are retained as append-only revision events with verified parent/proposal hashes and read-back; the original decision remains immutable.
- New decision reference prices require a timezone-aware causal tuple (bar time, availability, information cutoff); legacy records without bar time remain readable without payload rewriting.
- Scenario/evidence features require bar time before availability; swings require pivot time before confirmation/availability; base OHLC quality and continuity reject timezone-naive timestamps.
- Duplicate-scenario and event-overlap research utilities are hardened for malformed inputs and timezone-aware intervals.
- Decision outcome attribution requires cutoff-valid reference availability and excludes duplicate bar timestamps. Forecast outcome tracking uses explicit source/issue/publication ordering, starts outcome windows at forecast publication availability, and treats a bar close as observable only at the next bar open; no fixed-duration close is assumed across sessions.
- Regression tests authored/updated but NOT EXECUTED. PC Windows, Ollama, MT5, replay and sustained paper operation are not certified. Order submission and live trading remain disabled.


## Aggiornamento operativo — 2 dicembre 2026

Il runtime dispone ora di un ciclo di revisione integrato per singolo strumento,
di una sorveglianza multi-strumento, di un primo livello di intelligence
multi-asset su rendimenti allineati e correlazioni, e di un journal SQLite
append-only per gli Order Intent. Sono disponibili le CLI registrate:
`miat-operational-review`, `miat-multi-review`, `miat-order-intents`.

Queste capacità sono in sviluppo e hanno test contrattuali scritti ma non
eseguiti. La correlazione usa soltanto serie esplicite fornite dal chiamante;
non è ancora un feed multi-asset autonomo. La selezione resta review-only.
Nessuna execution, broker order o live trading è abilitata.

- A406: il journal ordini lega ora anche l'identificativo della riga DB allo snapshot e alla sequenza eventi; mismatch dell'identità persistita viene segnalato come INVALID. Test authored NOT RUN.


## A407 — Deterministic Paper Execution Simulation

A local OHLC paper-entry simulator is available as miat-paper-execution. It replays only orders already queued at bar open, applies explicit spread/slippage/commission assumptions, requires caller-supplied executable quantity, supports partial fills, and records append-only hash-chained execution events.

See docs/PAPER_EXECUTION_ENGINE.md. This is simulation only: no broker API, MT5 order routing, protective-exit management, PnL or live trading is connected. Tests are authored but not executed.


## A408 — Contract- and Currency-Normalized Portfolio Exposure

A read-only portfolio exposure engine now supports explicit FOREX and LINEAR_CFD contract models. It aggregates open positions, filled paper quantities, residual paper orders and broker-pending orders into signed and gross exposure by currency, with account-currency conversion only from fresh, provenance-tagged FX snapshots.

The exposure result requires explicit position coverage (complete snapshot or verified absence), paper-order coverage (order store plus fill journal for paper lifecycle states, or verified absence), and broker pending-order coverage (complete snapshot with matching order count, or verified absence). It rejects stale or incomplete evidence, ambiguous FX pairs, unsupported contract modes and cross-store inconsistencies.

The engine is connected to the multi-asset intelligence pipeline. Missing portfolio evidence defers the cross-asset shortlist and marks the multi-instrument batch LIMITED. It does not calculate stop-risk, margin, VaR, PnL or trading permission. No broker connection, MT5 order routing or live trading is enabled. See docs/PORTFOLIO_CONTRACT_EXPOSURE.md. Tests authored: 18 unit cases plus 2 integration cases; NOT RUN in this session.
