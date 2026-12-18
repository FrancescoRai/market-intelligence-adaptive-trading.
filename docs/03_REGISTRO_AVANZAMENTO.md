# REGISTRO UFFICIALE DI AVANZAMENTO
Ultimo aggiornamento: 2026-11-24  
Stato complessivo: **FASE 1 — Data Foundation e Market Intelligence iniziale; sviluppo e audit in parallelo**.

## Regole
Aggiornare questo file a ogni sessione, anche senza modifiche al codice. Associare ogni modifica a file e commit verificabili. Non marcare come testato ciò che è soltanto progettato o letto staticamente.

## Stato iniziale
| Area | Stato | Nota |
|---|---|---|
| Repository privato | Verificato | Branch main |
| Master Architecture | Baseline v0.3 | Da confrontare con tutte le fonti |
| Pacchetto 00–10 | Consolidamento iniziale | Non è ancora audit di completezza |
| Prompt Master | Baseline v0.3 | Governance e continuità |
| Specifica completa | Baseline v0.3 | Requisiti end-to-end |
| Contratti JSON/API/DB | Non iniziati | Bloccanti per implementazione |
| Codice applicativo | Non iniziato | Non autorizzato in questa fase |
| Test/backtest | Non iniziati | Nessuna CI/Actions |

## 2026-11-23 — Repository e baseline documentale
- Obiettivo: predisporre fonte centrale per documenti, codice e continuità tra chat.
- Repository: `FrancescoRai/market-intelligence-adaptive-trading.` (privato), branch `main`.
- File previsti nella baseline: README, Master Architecture, Pacchetto Documentale, Prompt Master, Specifica Completa, Registro e Handoff.
- Decisioni: repository privato; commit diretti; no PR/Actions; local-first; no live senza validazione/autorizzazione; Risk Engine deterministico; LLM event-driven.
- Verifiche: repository, proprietario, visibilità e branch verificati via GitHub. Contenuti documentali da confrontare con le fonti originali.
- Non eseguito: sviluppo, installazione, test, backtest, validazione quantitativa o trading live.
- Limite: la baseline è un consolidamento sintetico, non la trascrizione completa delle specifiche sorgenti.

## Decision log
| ID | Decisione | Stato |
|---|---|---|
| D-001 | Repository privato come fonte di verità | Approvata |
| D-002 | Commit diretti su main, senza PR | Approvata |
| D-003 | No GitHub Actions/CI | Approvata |
| D-004 | Local-first e zero-cost-first | Approvata |
| D-005 | XAUUSD e Nasdaq CFD iniziali | Approvata |
| D-006 | MT5 primo adapter | Approvata |
| D-007 | Risk Engine deterministico separato dall'AI | Approvata |
| D-008 | No live senza validazione e autorizzazione | Approvata |
| D-009 | SQLite + Parquet + DuckDB | Provvisoria |

## Template obbligatorio per ogni sessione
### YYYY-MM-DD — Titolo
- Obiettivo:
- Stato iniziale / commit:
- Attività:
- File creati/modificati:
- Decisioni:
- Verifiche eseguite:
- Verifiche non eseguite:
- Problemi/rischi/dipendenze:
- Commit:
- Stato finale:
- Prossima azione:


## 2026-11-23 — Prima pubblicazione su GitHub
- Obiettivo: popolare il repository dopo l'inizializzazione README.
- File pubblicati: `docs/00_MASTER_ARCHITECTURE.md`, `docs/00_PACCHETTO_DOCUMENTALE_UFFICIALE.md`, `docs/01_PROMPT_MASTER_SVILUPPO.md`, `docs/02_SPECIFICA_COMPLETA_DEL_SISTEMA.md`, `docs/03_REGISTRO_AVANZAMENTO.md`, `docs/04_HANDOFF_NUOVE_CHAT.md`.
- Modalità: commit diretti sul branch `main`; nessuna PR e nessuna Actions.
- Commit dei file (in ordine): `cb2ce26d5414195188675db353c490d8ce7c11e5`, `718fd8d0375abb94847a09f4ad240fe2dae2b958`, `8a9f61003a5f30b25503960f88d43103d18c359b`, `0fdee308a0ce4418cdd38197a9d4baf54565506d`, `5d5c337d69913a18112b0fa047e232861ce794e5`, `091d8b543007ff82eb985336a966cac40dbda04e`.
- Verifiche: creazione file confermata dalle risposte GitHub; verifica finale di lettura da eseguire.
- Limite: i documenti sono baseline sintetiche v0.3; non equivalgono ancora al confronto integrale delle nove fonti originali. Nessun codice applicativo o test creato.

- Integrazione repository: README aggiornato; aggiunto `.gitignore`; predisposte directory `src/`, `config/`, `tests/` tramite README segnaposto. Commit: `3b2e08bc72c6ef4589ae8e1db342c253a29305c2`, `d205efaf2b1bdb97094b50217a9adb017e504243`, `4476c7e3d898b4cfcee369551348806cc1a0b7ea`, `3986ef6b04a5e275da103fcc1e960da558539c5c`, `949c748f81a29c5d3f914d2571a9370bb79018a3`, handoff `f4f230140e4b2c4a385c77cfa17306fc260100f5`.


## 2026-11-23 — Revisione analitica della Master Architecture v0.4
- Richiesta: integrare le specifiche sorgenti nei documenti esplicitando ogni sezione, evitando riepiloghi generici.
- Fonti consultate in questa sessione: Specifica Tecnica Madre `Testo incollato.txt`; specifiche sorgenti specialistiche rese disponibili tra gli allegati; repository attuale.
- Modifica: ampliata `docs/00_MASTER_ARCHITECTURE.md` da baseline sintetica a struttura analitica in 15 sezioni: missione, obiettivi/esclusioni, principi, responsabilità dei componenti, motori quantitativi, agenti, contratti, memoria, cicli/timeframe, apprendimento, stack, fasi/criteri, principi e questioni aperte.
- Commit: `cac65202d0ad86c85490fecaaed6dce3546a10ae`.
- Decisione documentale: mantenere visibile il conflitto tra PostgreSQL/pgvector della Specifica Madre e SQLite/Parquet/DuckDB della specifica Local Runtime; la seconda resta scelta provvisoria, non risoluzione tecnica definitiva.
- Non completato: espansione analitica dei documenti specialistici 01–08; confronto completo di tutte le sezioni delle nove fonti; verifica integrale di tutti i documenti del repository.
- Non eseguito: codice, test, CI/Actions, backtest, demo o live trading.
- Stato finale: Master Architecture v0.4 pubblicata su `main`; pacchetto complessivo ancora in revisione.
- Prossima attività: sviluppare il documento specialistico MIE e proseguire motore per motore, mantenendo riferimenti alle sezioni sorgenti e aggiornando Registro e Handoff a ogni batch.


## 2026-11-23 — Specifica specialistica MIE v0.4
- Creato `docs/01_MARKET_INTELLIGENCE_ENGINE.md` dalla fonte originale `Testo incollato (2).txt`.
- Riportate 15 sezioni: missione, pipeline, gerarchia informativa, market state, multi-timeframe, liquidity/target, methodology intelligence, scenario engine, temporal integrity, output contract, acceptance criteria, esclusioni, piano fasi e TBD.
- Commit: `55994bd1be257a56f4b50f0e68eefcb5c629c477`.
- Nessun parametro non presente nella fonte è stato inventato; i dettagli mancanti sono elencati come TBD.
- Prossima attività: specifica analitica Macro & Historical Intelligence Engine dalla fonte `Testo incollato (5).txt`, poi Knowledge, Memory, Research, Risk/Execution, Governance e Local Runtime.


## Aggiornamento documentale — 23 novembre 2026

- Importato in repository `docs/PACCHETTO_DOCUMENTALE_INTEGRALE_00-10.md`.
- Fonte: `Trading note.pdf`, 177 pagine.
- Contenuto: trascrizione Markdown integrale con separatori di pagina e sezioni 00–10; non un riassunto.
- Commit di importazione: `00abb849e1891c095fe5f3b0f455cbfe5c1bf6c2`.
- Indice aggiornato per indicare il pacchetto integrale.
- Stato: fonte completa presente nel repository; riallineamento dei singoli documenti specialistici e verifica incrociata restano attività successive. Non dichiarare chiusa la documentazione.


## 2026-11-23 — Separazione dei documenti sorgente 00–10

- Creati su `main` gli undici file Markdown autonomi `docs/00_*_SOURCE.md`–`docs/10_*_SOURCE.md`, estratti dal pacchetto integrale e suddivisi per intervalli di pagina del PDF `Trading note.pdf`.
- Il Documento 00 conserva entrambe le versioni presenti nella fonte (pagine 1–55); i documenti 01–10 mantengono i rispettivi intervalli: 56–72, 73–90, 91–102, 103–112, 113–127, 128–137, 138–146, 147–157, 158–168 e 169–177.
- Il pacchetto integrale `docs/PACCHETTO_DOCUMENTALE_INTEGRALE_00-10.md` resta invariato e costituisce la copia di riferimento completa.
- Indice ufficiale e Handoff aggiornati con i percorsi dei nuovi file.
- Nessun codice, test, CI/Actions, backtest o operatività demo/live avviati.
- Stato: separazione documentale eseguita; verifica di integrità e confronto incrociato ancora da eseguire. Non dichiarare chiusa la documentazione.


## 2026-11-23 — Avvio implementazione Data Foundation (v0.1.0)

- Superata la fase di sola preparazione documentale: avviata l'implementazione applicativa concreta.
- Aggiunto packaging Python con `pyproject.toml` e package `src/market_intelligence`.
- Implementati settings locali, inizializzazione SQLite e schema iniziale per strumenti e sincronizzazioni.
- Implementato adapter MT5 in sola lettura: connessione, contesto terminale/conto, lettura metadati strumento e acquisizione OHLC.
- Implementato salvataggio OHLC in Parquet e CLI: `status`, `mt5-check`, `sync-candles`.
- Aggiunto `.env.example` senza credenziali.
- Confine di sicurezza: nessuna funzione di invio ordini, modifica posizioni o calcolo rischio è presente in questa prima slice.
- Feed etichettato `MT5_BROKER_CFD`; nessuna rappresentazione del tick volume CFD come volume centralizzato.
- Dipendenze: Python 3.11+, pandas, pyarrow; MetaTrader5 opzionale su Windows. SQLite usa la libreria standard.
- Non eseguiti test o runtime sul PC dell'utente; non dichiarare la slice verificata in ambiente reale.
- Prossimo passo: installazione ed esecuzione locale della CLI, verifica collegamento MT5 e conferma dei simboli esatti del broker; quindi completare il ciclo di acquisizione incrementale e controlli qualità.


## 2026-11-23 — Data Foundation: qualità e archiviazione incrementale

- Adapter MT5 aggiornato: acquisizione a partire dalla posizione 1, così da escludere la candela ancora in formazione.
- Archiviazione Parquet organizzata in partizioni giornaliere per simbolo/timeframe; download sovrapposti vengono uniti per timestamp, mantenendo l'ultima versione ricevuta della candela.
- Aggiunto `quality.py`: validazione deterministica di schema, timestamp, duplicati, ordinamento, valori numerici, coerenza OHLC, tick volume e provenienza.
- CLI `sync-candles` ora applica il controllo qualità prima di scrivere i dati e restituisce il report nel risultato.
- Aggiunti test locali per dati validi, range OHLC errato, timestamp duplicati, tick volume negativo, simboli misti, batch vuoto e merge Parquet sovrapposto.
- Test non eseguiti: nessuna GitHub Actions/CI; l'esecuzione locale resta da fare sul PC Windows.
- Precisazione: il meccanismo attuale è un refresh con finestra sovrapposta e merge idempotente, non ancora un download incrementale basato su cursore/ultimo timestamp.
- Prossimo passo: eseguire installazione e test locali; poi implementare cursor di sincronizzazione e controlli di copertura/gap specifici per timeframe, prima di avviare il Market Intelligence Engine.


## 2026-11-23 — Data Foundation: cursore persistente e diagnostica gap

- SQLite esteso con tabella `sync_cursors`, chiave composta da source/symbol/timeframe; il cursore memorizza l'ultimo timestamp chiuso archiviato.
- La CLI legge il cursore prima del download e lo aggiorna soltanto dopo archiviazione Parquet e registrazione della sincronizzazione riuscite.
- Per M1–D1 il fetch usa il cursore per stimare una finestra MT5 ridotta, mantenendo un overlap di due barre per riconciliare aggiornamenti tardivi. Il recupero usa ancora la posizione delle barre MT5, non un range temporale esatto.
- W1/MN1 mantengono il comportamento a finestra `--bars`: durata settimanale/mensile non viene approssimata con secondi fissi.
- Aggiunta diagnostica gap candidate per M1–D1. I salti sono solo candidati, non gap confermati: manca ancora un calendario sessioni/holiday specifico per simbolo e broker. Il semplice filtro weekend evita il caso comune venerdì-lunedì, ma non sostituisce il calendario.
- Aggiunti test per persistenza/monotonicità cursore, salto intraday e chiusura weekend.
- Corretto anche il salvataggio dei metadati strumento includendo `observed_at` nell'INSERT SQLite.
- Test e runtime non eseguiti; nessuna CI/Actions avviata.
- Commit di questa tranche: `fa18ada75bc65796fb4e5feac64d88ad2644ad8a`, `251ee3c99385ce3a1c68a005421835a13340cc30`, `d3d98f99dd54b8c558ac8c3aa741ead1c3a482c5`, `e4dac53299afb76c8215e2c0544f7776ecba10fe`, `a0d1ee618fbd2877f3ecd77e9c3d6664fd6c6b42`, `9064eac6a3196aa650f46b8157916c583cc91a9c`, `ad5d26b98ca593622b8b43a99862ea8eb501e919`.
- Prossimo passo: aggiungere test mirati del fetch incrementale con MT5 simulato e rafforzare la diagnostica di copertura; poi avviare la prima slice del Market Intelligence Engine.


## 2026-11-23 — Prima slice Market Intelligence Engine

- Aggiunto `src/market_intelligence/features.py` con calcolo deterministico di true range, ATR a media mobile, volatilità realizzata su log-return, range e body delle candele.
- Implementato rilevamento swing high/low con finestre sinistra/destra esplicite. Ogni evento conserva `pivot_time` e `confirmed_at`: in replay e analisi causale l'evento è utilizzabile soltanto da `confirmed_at`, mai retrodatato al pivot.
- Aggiunto comando CLI `analyze-features` che legge OHLC Parquet, calcola feature e salva `feature_bars.parquet` e `swing_events.parquet`.
- Parametri iniziali configurabili e versionabili; non sono soglie di trading né parametri calibrati.
- Aggiunti test per conferma ritardata swing, warm-up ATR, timestamp duplicati e input OHLC non valido; test adapter MT5 simulato aggiunti nella suite qualità.
- Corretto il fixture del test swing per evitare un secondo pivot non intenzionale.
- Non eseguiti test o runtime; nessuna CI/Actions.
- Commit: `ae234f3d75a2bbf0a117955b3188e16b6828389f`, `875217c84d86f80ac865f527fc2c3ba3daccb089`, `3de3a67933507acae64a7a34f7cb6c64bb3dff14`, `16e9d056d2db33ca6f72adbd5a1dae761183781f`, `ea7c42ba947d476216354385feeaf88ca755aaaf`, `35661b837e54f78eaf0cde76eaec5f6710ad93fe`, `337e55ad369bc484279ce167e29f6fec8df572f0`.
- Prossimo sviluppo: swing structure state (HH/HL/LH/LL), break of structure e change of character con timestamp di conferma; poi livelli PDH/PDL e session highs/lows, mantenendo distinzione tra fatto e interpretazione.


## 2026-11-23 — MIE: struttura swing e primi break strutturali

- Aggiunto `structure.py`: classificazione swing high/low in FIRST_HIGH/FIRST_LOW, HH, HL, LH, LL, EQH ed EQL.
- Aggiunto rilevamento di close-crossing degli ultimi swing confermati, con etichette iniziali BULLISH/BEARISH_INITIAL_BREAK e successive BOS/CHoCH rispetto allo stato direzionale precedente.
- Correzione temporale importante: i timestamp OHLC MT5 identificano l'apertura della candela. Uno swing che richiede barre a destra diventa disponibile soltanto all'apertura successiva alla chiusura dell'ultima barra di conferma. `confirmed_at` è stato spostato a quel momento; la candela finale non può confermare un pivot.
- Anche i break sono timestampati all'apertura della barra successiva, quando la close che ha superato il livello è effettivamente conoscibile.
- CLI `analyze-features` ora salva anche `structure_events.parquet` e classifica gli swing.
- Test aggiunti per classificazione HH/HL, break causale e swing non ancora confermato.
- Test non eseguiti; nessun runtime MT5 verificato.
- Commit: `3f862dca8e58eebfb87175ece4a0d7afe73938aa`, `09493a3f4fc4b744b758b2514e7d57f87d2ba1e5`, `215aa6a5b1683fbe1de30935cfef1ba0f060cd20`, `bfd70e8a96ddc3c42a88c46b8c07c9dad7cf0711`, `d9d85f32553335e90183d879b99c9336894f4f03`.
- Prossimo sviluppo: testare l'intera pipeline feature/structure e costruire un Market State snapshot versionato, poi livelli PDH/PDL e session ranges.


## 2026-11-23 — MIE: liquidity levels e Market State v0.1

- Aggiunto `liquidity.py` per Previous Day High/Low, Previous Week High/Low e Previous Month High/Low.
- I livelli sono calcolati esclusivamente da periodi completati e diventano disponibili al primo timestamp osservato del periodo successivo. Ogni livello conserva ID, tipo, prezzo, periodo di riferimento, available_at, timeframe e fonte.
- Confine dichiarato: le finestre sono periodi di calendario UTC, non sessioni di trading del broker. Non sono ancora implementati PDH/PDL secondo rollover broker, session highs/lows o calendario festività.
- Aggiunto `market_state.py`: snapshot JSON versionato schema 0.1.0 con strumento, broker, as_of, qualità dati, OHLC, feature, swing confermati, eventi strutturali, livelli disponibili, incertezze e informazioni mancanti.
- Regime, direzione, volatilità e sessione restano UNKNOWN: nessuna classificazione viene inventata in assenza dei relativi moduli.
- CLI `analyze-features` ora produce anche `previous_period_levels.parquet` e `market_state.json`.
- Riscritti in forma pulita i moduli `features.py` e `structure.py` per correggere difetti di formattazione/accesso alle righe rilevati durante l'ispezione statica. La verifica esecutiva resta rinviata alla fase concordata.
- Aggiunti test per livelli daily/weekly, disponibilità temporale, duplicati e snapshot con filtro degli eventi futuri.
- Aggiornato `src/README.md` con comandi, output e limiti.
- Test non eseguiti; nessuna CI/Actions e nessun runtime MT5 verificato.
- Commit principali: `09f02ae2d3f35c240483a05c382620f6c9268651`, `0254716d49e68529a608850790c822fc72f9da9d`, `859abceabe64db8b123d831cc97eeb0b12225b47`, `c6096a218964d418c86eeaa00fde14ecfe913db9`, `a2ca264e8ad74f5535571c0939f6b937e702ee9c`, `7f7ec29f81859f342730bebd6e511eb47cea534a`, `23172c4f73e2b84f1f0484f43ed63b382c821bb8`.
- Prossimo sviluppo: costruire Market Regime Detection deterministico (Trend/Range/Compression/Expansion/Transition/Unknown) con feature esplicite e nessuna soglia presentata come calibrata; poi livelli swing/equal highs-lows e gestione stati active/tested/swept/broken.


## 2026-11-23 — MIE: primo classificatore di regime

- Aggiunto `regime.py` con classificazione deterministica euristica: TREND, RANGE, COMPRESSION, EXPANSION, TRANSITION, UNKNOWN.
- Metriche: directional efficiency su lookback configurabile e rapporto tra ATR corrente e baseline mediana. Le soglie sono esplicite, configurabili e dichiarate euristiche iniziali, non calibrate e non utilizzabili come probabilità.
- Il warm-up insufficiente produce UNKNOWN; non viene forzata una classificazione.
- Market State integra il regime disponibile al timestamp `as_of`; direction resta UNKNOWN e la sessione resta UNKNOWN. Volatility state è una descrizione accessoria derivata dal rapporto ATR, non una previsione.
- CLI `analyze-features` applica ora il quality gate anche ai Parquet prima di avviare il MIE e salva `regime_bars.parquet`.
- Aggiornato `src/README.md` con il nuovo output e i limiti delle euristiche.
- Test aggiunti per warm-up e validazione parametri. Test non eseguiti; nessuna CI/Actions.
- Commit: `9eea8e8666f78facd46973496e8bdbddddd1f8e4`, `23bc4ad817a89e31281fe5986478a104f7129c34`, `87b858e1d949f438ee5482d5c6ba88fe36e4137f`, `dad80dad4790bd92f42ff8cc221b22601894e248`, `b539e1be49aba50932b5e1e4eea8ab82bebffe7e`, `47290e9a91faad5d149247df45c0354d842646fd`, `6a451408cc43238fda70cbdfdedc64b293b684c0`.
- Prossimo sviluppo: Liquidity Level State Machine (active/tested/swept/broken/invalidated), equal highs/lows con tolleranza basata su tick size/ATR e conteggio test, poi MTF alignment e livelli/sessioni broker-aware.


## 2026-11-23 — MIE: regime classifier e storico snapshot immutabile

- Aggiunto `regime.py`: regime euristico deterministico basato su directional efficiency e rapporto ATR/baseline. Stati: TREND, RANGE, COMPRESSION, EXPANSION, TRANSITION, UNKNOWN.
- Parametri lookback esposti nella CLI; soglie iniziali esplicite, non calibrate. Warm-up insufficiente restituisce UNKNOWN.
- Market State integra regime e stato volatilità derivati entro `as_of`; direzione e sessione restano UNKNOWN.
- Aggiunta tabella SQLite `market_state_snapshots`, con snapshot JSON immutabili, ID SHA-256, indice per strumento/tempo e deduplicazione per contenuto. Il file `market_state.json` resta la vista latest, mentre SQLite conserva la cronologia.
- CLI `analyze-features` applica quality gate anche allo storico Parquet prima dell'elaborazione e registra ogni snapshot nel database.
- Test aggiunti per regime, warm-up, parametri, persistenza/deduplicazione e recupero ultimo snapshot. Test non eseguiti.
- Aggiornato `src/README.md`.
- Commit: `9eea8e8666f78facd46973496e8bdbddddd1f8e4`, `23bc4ad817a89e31281fe5986478a104f7129c34`, `87b858e1d949f438ee5482d5c6ba88fe36e4137f`, `dad80dad4790bd92f42ff8cc221b22601894e248`, `b539e1be49aba50932b5e1e4eea8ab82bebffe7e`, `47290e9a91faad5d149247df45c0354d842646fd`, `6a451408cc43238fda70cbdfdedc64b293b684c0`, `567196114652f2361aa0b0beefac39115981e9f7`, `164e60bb92ea5f5eb039ce256abd9bfa3038b824`, `5bd2c4aa0147c2df1f6befc23c9b77fec15dabc9`, `06ee02d9ba9726fe30fc87890627ad591b4ebe39`, `81cd14f1c4dd68bf6f9eb5d86edf998ff6a0ee03`.
- Prossimo: liquidity state machine per swing levels (active/tested/swept/broken/invalidated), equal highs/lows con tolleranze esplicite; quindi multi-timeframe context e session calendar.


## 2026-11-23 — MIE: liquidity pools e lifecycle

- Esteso `liquidity.py` con clustering di swing high/low vicini per produrre pool candidate EQH/EQL. La tolleranza usa il massimo tra tick-size configurato e ATR al momento della conferma; senza questi input il clustering è esatto.
- I pool richiedono almeno due swing confermati e diventano disponibili solo alla conferma del membro più recente.
- Aggiunta state tracking causale: ACTIVE → TESTED → SWEPT oppure BROKEN. Il test/sweep/break viene timestampato all'apertura successiva alla candela che lo ha prodotto.
- `INVALIDATED` non viene assegnato automaticamente: serve una regola esplicita per non confonderlo con SWEPT o BROKEN.
- CLI integra i pool e gli eventi nel Market State e salva `swing_liquidity_pools.parquet` e `liquidity_state_events.parquet`. Aggiunti parametri `--tick-size`, `--liquidity-tolerance-ticks`, `--liquidity-tolerance-atr`.
- Test aggiunti per cluster EQH, tolleranze, transizioni TESTED/SWEPT e close oltre il livello (BROKEN).
- Test non eseguiti; nessuna CI/Actions e nessuna verifica MT5 reale.
- Commit: `871a6fdea73549ab10067c4032ea316048754fa7`, `b57702059f32d3e521a3d6ae0a48e5bb5ce130fc`, `ec592cdc67605d8119c6ba069b43170cc6e34b69`, `c44ecf8c61dff91282b2a6ffea22416ab1002188`.
- Prossimo: MTF context builder causale, con allineamento per timestamp di disponibilità e conservazione separata delle letture di ciascun timeframe.


## 2026-11-23 — MIE: contesto multi-timeframe causale

- Aggiunto `multi_timeframe.py`: seleziona per ciascun timeframe l'ultima candela la cui chiusura è dimostrabilmente disponibile entro `as_of`. Il timestamp di disponibilità è l'apertura della candela successiva; l'ultima barra senza successiva resta esclusa.
- Integra regime, directional efficiency, volatility ratio e ultimo evento strutturale già disponibile per timeframe.
- L'allineamento direzionale restituisce CONSISTENT_DIRECTIONAL_EVIDENCE, CONFLICTING_TIMEFRAME_EVIDENCE o INSUFFICIENT_DIRECTIONAL_EVIDENCE. Nessun majority vote e nessun timeframe prevale automaticamente.
- Aggiunto comando `analyze-mtf` con default W1,D1,H4,H1,M15,M5,M1 e timestamp `--as-of` opzionale.
- Output `multi_timeframe_context.json` con timeframe mancanti espliciti.
- Test aggiunti per causalità, ultima barra non confermata, conflitti e duplicati.
- Test non eseguiti; nessuna CI/Actions o verifica locale.
- Commit: `ad9f44bfd9ce2d3bd055be425c95bf2745e6ae7b`, `d92d3cd9fe433fbe57e107ced9d28749140b2fd6`, `ae9747d1f4325c7c6cb57ab603bc6a6117a6885c`.
- Prossimo: framework session range configurabile (senza assumere fusi/ore broker) e consolidare MIE output contract con evidenze, interpretazioni, contraddizioni e missing data.


## 2026-11-23 — MIE: session ranges configurabili e timezone-aware

- Aggiunto `sessions.py` per calcolare session high/low da finestre esplicite timezone-aware, con supporto a sessioni overnight e fusi IANA (DST gestito dal database timezone).
- Nessun orario broker viene assunto. La configurazione richiede timezone, start ed end per ogni sessione.
- Un range viene pubblicato soltanto quando esiste una barra osservata all'apertura pari o successiva alla fine della sessione; le sessioni incomplete restano non pubblicate.
- Aggiunto `config/sessions.example.json` come esempio da non usare come calendario reale senza verifica del broker/strumento.
- CLI `analyze-features` accetta `--sessions-config` e integra i livelli sessione nello snapshot Market State e nel file `session_levels.parquet`.
- Test aggiunti per range, sessione overnight, sessione incompleta e timezone invalido.
- Test non eseguiti; nessuna CI/Actions o verifica locale.
- Commit: `44d1ac74506018a79270ddcbea142fb7566a98bc`, `8cadb6422518142d04d0013133fc2fed84f71c9f`, `d908f76b413c366fd5164ca180e43887c84aebb9`, `8f85a1ff8a9442aa62646b5272d4db4974ac9082`, `de6ffe16f0015bec5afb1bb20d685bb7ce041e94`.
- Prossimo: MIE output contract con Facts/Measurements/Events/Interpretations/Hypotheses/Conditions, poi Market State per timeframe e livelli sessione broker-specifici una volta note le specifiche.


## 2026-11-23 — Knowledge & Methodology Engine e IPDA IRL/ERL

- Inventario Libreria: 87 PDF complessivi; 84 nella cartella TRADING 📈, più Trading note.pdf e Sistema Istituzionale di Trading Oro-Nasdaq.pdf pertinenti al progetto; un PDF EdilMotion è estraneo. Corpus iniziale trading: 86 PDF. Il conteggio non certifica importazione o lettura nel runtime locale.
- Consultate evidenze sorgente per IPDA: Market Maker Secrets e manuale Basic CRT descrivono Dealing Range, IRL, ERL, BSL/SSL e imbalance. Le definizioni restano legate alle rispettive fonti, non fuse in una regola universale.
- Creato `docs/05_KNOWLEDGE_METHODOLOGY_ENGINE.md`: ruoli di lettura, pipeline ingestion/OCR/estrazione/casi studio, provenienza, stati, retrieval, confronto metodologie, criteri di accettazione e specifica IRL/ERL.
- Creato `src/market_intelligence/knowledge.py`: contratti iniziali DocumentRecord e KnowledgeEvidence; stato VERIFIED richiede hash, provenienza estrazione, timestamp e copertura completa.
- Creato `src/market_intelligence/ipda.py`: classificazione IRL/ERL/BSL/SSL relativa a un dealing range disponibile; esclude livelli e range non ancora conoscibili ad as_of.
- Creato `tests/test_ipda.py`; test aggiunti ma NON eseguiti.
- Commit: `2d500e4` IPDA; `f14be40` knowledge contracts; `3adf363` test IPDA; `21bb581` specifica KME.
- Limiti: non è ancora implementata l'ingestion locale degli 86 PDF, OCR, estrazione automatica dei casi studio, knowledge graph, retrieval o briefing agenti. La Libreria ChatGPT non equivale al corpus locale.
- Prossimo lavoro: costruire source registry/import pipeline e report copertura per file/pagina; poi estrazione strutturata di definizioni/regole/casi studio; integrare IRL/ERL con dealing range causali e FVG.


## 2026-11-23 — FVG/imbalance causale (prima slice)

- Creato `src/market_intelligence/fvg.py`: rilevamento FVG bullish/bearish a tre candele; disponibilità solo all'apertura successiva alla chiusura della terza candela; conserva estremi, midpoint, timestamp e provenienza.
- Creato `tests/test_fvg.py` con casi bullish, bearish, pattern non ancora confermato e timestamp duplicati.
- Commit: `f6dae3d` modulo FVG; `013b6e1` test.
- Stato: modulo standalone, non ancora integrato nella CLI, Market State, lifecycle mitigation/fill o classificazione IPDA. Test non eseguiti.
- Prossimo passo: integrazione FVG nel pipeline MIE e snapshot; collegamento al dealing range per classificazione IRL/ERL, mantenendo la distinzione tra feature geometrica e interpretazione metodologica.

## 2026-11-23 — Ontologia trasversale di concetti e metodologie

- Chiarimento architetturale: IPDA è solo un esempio; la stessa pipeline KME si applica a TUTTI i concetti delle fonti, senza dipendere dagli esempi nominati dall'utente.
- Creato `src/market_intelligence/methodology.py`: catalogo seme trasversale e contratti per ConceptDefinition, MethodologyRule e MethodologyAssessment. Domini coperti: struttura, liquidità, imbalance, supply/demand, range/tempo, Wyckoff, volume, price action, quantitativo, risk, macro e intermarket.
- Tutte le voci seme partono da `UNMAPPED`: non si presume che siano presenti nei PDF, non si inventano definizioni e non si dichiara applicabilità senza evidenze.
- Le valutazioni distinguono APPLICABLE, PARTIALLY_APPLICABLE, NOT_APPLICABLE, INSUFFICIENT_DATA, CONFLICTING_DEFINITIONS e UNVALIDATED.
- Creato `tests/test_methodology.py`; test aggiunti ma NON eseguiti.
- Commit: `44eb584` ontologia/contratti; `45fab04` test.
- Prossimo passo: ampliare l'estrazione e il Source Registry perché il catalogo venga popolato automaticamente dalle fonti reali; poi collegare i concetti ai detector quantitativi e ai casi studio. Non limitarsi a IPDA o a una lista statica di esempi.


## 2026-11-23 — Source Registry PDF: prima implementazione

- Creato `src/market_intelligence/pdf_registry.py`: SHA-256 streaming, metadati, page count, estrazione pagina per pagina, copertura e marcatura OCR_REQUIRED; report JSON atomico.
- Aggiunta dipendenza opzionale `pdf = ["pypdf>=5.0"]` in `pyproject.toml`.
- Creato `tests/test_pdf_registry.py`; test aggiunti ma NON eseguiti.
- Commit: `f9800ab` registry; `32f9e80` test; `97465d0` dipendenza.
- Non ancora realizzato: import batch degli 86 PDF nel runtime, OCR, interpretazione immagini/tabelle, estrazione concetti/casi studio, indicizzazione e retrieval.
- Nota: i file della Libreria ChatGPT non sono automaticamente disponibili sul filesystem locale del programma; serve una procedura esplicita di trasferimento/esportazione.


## 2026-11-23 — Recupero sorgenti Pine e matrice di tracciabilità v0.1

- Recuperata dalla Libreria ChatGPT la fonte primaria `Sistema Istituzionale di Trading Oro-Nasdaq.pdf` (67 pagine); copia materializzata per analisi statica, SHA-256 `0ffb602f8f2ff4434ee50e0b8e1803008e3965028ba8dc963fcdc4408ad40cdc`.
- Identificati i tre blocchi Pine: Contrarian Level Strength PRO v20 FIX (pp. 17–21, Pine v5), AMD (pp. 35–38, Pine v6) e TrendSurfer Pro 8.6 (pp. 38–57, Pine v6; dashboard indica anche v.8.67).
- Creato `docs/13_MATRICE_TRACCIABILITA_PINE.md` con inventario per famiglie, funzioni TrendSurfer individuate, primitive candidate, collegamenti ai moduli MIE esistenti, discrepanze e prossima tranche. Documento esplicitamente PARZIALE: non è ancora la scomposizione completa funzione per funzione.
- Confermata staticamente la presenza di primitive già implementate: feature OHLC/ATR SMA/swing, structure, regime euristico, liquidity levels/pools, session levels, FVG base, IPDA lens e KME ontology. Non è stata dichiarata equivalenza con le formule Pine.
- Rischi emersi: ATR Pine vs ATR SMA attuale; order flow CLS è un proxy OHLC e non bid/ask delta; FVG AMD include soglia/retest/mitigazione non coperti dal detector base; Master Trend TrendSurfer riusa filtri e detector e non deve essere contato come evidenza indipendente; score/probabilità originali non calibrati; TrendSurfer title 8.6 vs dashboard 8.67.
- Commit matrice: `dbb728c7e520a756f830eb796f78489f0287ae7b`.
- Non eseguiti: test, CI/Actions, runtime, backtest; nessun adapter o codice runtime modificato.
- Prossimo passo: completare la matrice analitica per ciascun blocco (input, formula, output, stato, chiamanti/dipendenze, available_at, repaint/look-ahead, primitive, adapter, test e limiti), poi definire il contratto evento comune. Nessun adapter prima del completamento della tracciabilità.


## 2026-11-23 — Specifica Operating Intelligence e Macro Surveillance

- Formalizzata la visione di prodotto come sistema di sorveglianza e analisi multi-dominio: macro, banche centrali, inflazione/lavoro, rendimenti, USD, intermarket, geopolitica, news, calendario economico, prezzo/struttura/liquidità e metodologie.
- Creato `docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md`: briefing mattutino/settimanale, sorveglianza intraday, dossier pre/post CPI/PCE/NFP/FOMC, scenari condizionati, analoghi storici, Forecast Ledger point-in-time, provenance, gestione conflitti, ruoli AI/deterministico, criteri di validazione.
- Estesi Blueprint 11 e Prompt 12 per rendere questo requisito non negoziabile; README e Handoff aggiornati.
- Principio: il sistema deve massimizzare accuratezza misurabile e spiegabilità, ma non può garantire il 100%; nessuna probabilità senza calibrazione, nessuna previsione macro direzionale automatica, nessun ordine reale.
- Questa è una specifica di prodotto, non una dichiarazione di implementazione. Non sono stati eseguiti test, Actions, CI, runtime o backtest.
- Commit: specifica 14 `bf11480`; Blueprint `6c7f68f`; Prompt `0a6f35f`.


## 2026-11-23 — Contrarian: scomposizione tecnica prima tranche

- Creato `docs/15_ANALISI_DETTAGLIATA_CONTRARIAN.md` con ricostruzione statica dei parametri, preset, selezione livelli, arrivo, forza, proxy order-flow OHLC-volume, MACD divergence, compression/extension, touch quality, reaction/sweep, MTF, bias, decision tree, score, gestione stato simulato, statistiche, alert e dashboard.
- Rilevati rischi specifici: order-flow è un proxy OHLC-volume; pivot MACD devono essere disponibili solo alla conferma e l'accoppiamento pivot prezzo/istogramma va verificato; touch quality conta close vicini e non interazioni distinte; eventi concomitanti vengono compressi nella stringa reaction; OF/sweep precedono i filtri di forza/qualità; score e percentuali long/short non sono probabilità calibrate; target e invalidazione nella stessa barra hanno priorità win; gestione trade non simula esecuzione reale.
- Commit analisi Contrarian: `37b1859`.
- Nessuna modifica runtime, nessun test eseguito.
- Prossimo passo: verifica ulteriore delle dipendenze e confronto numerico con Pine, poi passare ad AMD; non implementare ancora adapter.


## 2026-11-23 — Specifica analisi temporale ricorsiva e scenari swing

- Formalizzato che ogni briefing deve collegare analisi giornaliera, settimanale, mensile e regime storico: il report settimanale ricostruisce tutta la settimana appena conclusa (lunedì include il venerdì); il report mensile ricostruisce tutto il mese e i cambiamenti macro/intermarket.
- Ogni analisi dichiara cutoff, fuso, periodo/sessioni, fonti e dati mancanti; confronta il nuovo quadro con i briefing precedenti senza cancellare gli snapshot point-in-time.
- Aggiunta la valutazione di scenari swing pre-evento (CPI/PCE/NFP/FOMC) distinguendo dato atteso, pricing, reazione iniziale, follow-through e reversal.
- Chiarito che il posizionamento istituzionale è un'ipotesi da corroborare con fonti indipendenti (COT con ritardo, futures OI/volumi, opzioni, flussi/ETF e price-volume); non si deduce l'identità o l'intenzione degli operatori dal solo grafico.
- Rafforzato il passaggio di challenge/falsificazione: evidenze contrarie, indipendenza delle prove, invalidazione, possibilità di contraddire utente e sistema, no-trade.
- Specifica documentale soltanto; nessuna modifica runtime, nessun test/Actions/CI/backtest eseguito.


## 2026-11-23 — External Research, sentiment retail e Router adattivo

- Formalizzato confronto esterno con studi, economisti, strategist, trader e community: ricerca per stress-test delle ipotesi, fonti datate/citate, distinzione fatti/interpretazioni/previsioni e valutazione di credibilità e limiti.
- Specificato un modulo retail/social sentiment separato (Reddit e altre piattaforme candidate); Finnhub candidato per news/calendario/dati secondo endpoint disponibili. API, copertura, termini, costi, latenza e retention da verificare; nessuna disponibilità gratuita presunta.
- Il sentiment contrarian è ipotesi da validare out-of-sample, non segnale automatico né prova di posizionamento istituzionale. Distinguere sentiment retail, analisti, COT, OI, opzioni e flussi.
- Formalizzato Adaptive Methodology & Opportunity Router: framework diversi possono coesistere su timeframe diversi; confronto, conflitti e doppio conteggio gestiti centralmente; un solo Risk/Position Manager deterministico conserva autorità sul rischio.
- Richiamato il problema dei vecchi placeholder (es. retail LONG 82% e valori macro/news statici): non sono dati reali e vanno esclusi da ogni inferenza.
- Aggiornati blueprint e specifica operativa esistenti; nessun nuovo documento creato. Modifica documentale soltanto, nessun test/Actions/CI/backtest.


## 2026-11-23 — AMD: scomposizione tecnica prima tranche

- Ricostruiti parametri e flusso AMD dal Pine v6 (PDF pp. 35–38): rolling range highest/lowest su accLen, soglia ATR×accWidth, finestra manLook, sweep di un bordo, FVG 3-candele con soglia ATR, close di rientro, EMA Master, ingresso immediato o retest.
- Mappata la sovrapposizione con primitive repository: FVG base già causale, ATR attuale SMA vs Pine ta.atr/RMA, regime euristico non equivalente al range AMD, session engine IANA/DST preferibile all'offset fisso UTC.
- Rilevati punti da verificare: array fvgZones senza var (possibile perdita di persistenza tra barre), range rolling che ridefinisce continuamente il perimetro, pending setup senza scadenza/invalidation, pending rimossi anche se ingresso bloccato, limite piramidazione che non conta pending, ambiguità intrabar BE/trailing, ATR trailing variabile, statistiche BE incluse nel totale wins.
- Aggiunti AMD-G01…AMD-G12 alla matrice 13, con requisiti e limiti. Stato: prima tranche statica, non replica completa né validazione TradingView.
- Nessun adapter, nessuna modifica runtime, nessun test/Actions/CI/backtest eseguito.



## 2026-11-23 — AMD: verifica causale approfondita

- Verificata la dichiarazione Pine dell'array `fvgZones`: priva di `var`, a differenza di `activeTrades` e `pendingSetups`. Rilievo G01 promosso da sospetto a difetto statico ad alta confidenza: l'array non mantiene il lifecycle FVG tra barre successive.
- Aggiunti G13–G18: il pattern FVG può includere candele anteriori allo sweep; BE/trailing aggiornano lo stop usando high/low della stessa barra prima del test di uscita; maxPyramid non somma pending pur dichiarando di farlo; BE è incluso tra le vittorie; offset UTC fisso e priorità esclusiva TF1/TF2/TF3; retest assegna un prezzo teorico al bordo senza prova del fill intrabar.
- Distinta la conferma temporale del FVG dalla sequenza temporale delle tre candele che lo compongono. Il MIE dovrà conservare first/middle/third candle time e manipulation available_at.
- Nessun runtime modificato, nessun adapter, nessun test/TradingView/Actions/CI/backtest avviato.



## 2026-11-23 — TrendSurfer: prima tranche di audit

- Avviata scomposizione dettagliata del Pine TrendSurfer Pro 8.6 (pp. 38–57): filtri globali, MT Candles, Volatility Score, ATR Mode, Butterworth, VIDYA/volume, liquidity sweep, BPR, Order Block, Master Trend e sessioni.
- Registrate criticità: doppio conteggio tra Master Trend e filtri componenti; volume classificato per colore candela non equivale a order flow; BPR pairing non verifica esplicitamente il tipo del FVG precedente; BPR HTF richiede verifica point-in-time di request.security; sessioni con offset fisso; ATR Mode è un filtro unilaterale.
- Creato `docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md` come prima tranche; matrice 13 aggiornata senza dichiarare completata la scomposizione funzione-per-funzione.
- Nessun adapter, runtime, test, CI/Actions o backtest eseguito.


## 2026-11-23 — TrendSurfer: seconda tranche audit (Sweep, BPR, Sessioni, TP, Trade Manager)

- Ricostruiti i due detector Sweep: wick breach + close reclaim sulla stessa barra e close oltre livello seguita da close di rientro entro lookback. Separati semanticamente; i pivot sono retrodatati ma disponibili solo dopo le barre right.
- Verificato che il Liquidity Sweep Master aggiorna lastSweepBar soltanto dopo i filtri direzionali/temporali/volatilità/BPR/ATR/MT/SuperTrend. È una finestra temporale da evento qualificato, non un indicatore continuo della liquidità.
- Approfondito BPR: pairing geometrico c1–c4 senza controllo esplicito della direzione opposta; possibile pairing con più vecchi FVG; mitigazione wick/close e soglia di penetrazione; HTF via request.security senza contratto esplicito di barra HTF chiusa/lookahead nel blocco estratto.
- Ricostruito Session Engine: tre range configurabili (default 15 minuti), high/low/midline, linee estese in barre, external rejection in due fasi (break poi retest/reclaim) e midline rejection distinta. UTC offset fisso non gestisce DST.
- Scomposto TP consensus (minimo cinque componenti), anomalous TP, line rejection/first touch e uscite basate su TP normali post-entry. Cinque conferme non sono cinque prove indipendenti per via delle correlazioni.
- Analizzato Trade Manager: partial fixed RR o a TP, BE e trailing efficaci dalla barra successiva secondo commento sorgente; SL prevale quando TP e SL sono entrambi toccati nella stessa barra. Rimane una simulazione OHLC senza costi/fill realistici.
- Aggiunti TS-G01…TS-G14 alla matrice 13 e sezioni 12–18 a docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md.
- Nessuna modifica runtime, nessun adapter, test, TradingView, backtest, CI/Actions o ordine avviato. Audit TrendSurfer ancora incompleto: restano OB completo, funzioni secondarie, input/call site e alert.


## 2026-11-23 — TrendSurfer: audit Order Block

- Ricostruiti input e algoritmo: z-score della variazione close, impulso + breakout delle close, selezione della candela base per minimo low (bullish) o massimo high (bearish), filtro EMA, overlap, invalidazione, expiry e rejection.
- Scostamento rilevante: il tooltip promette l'ultima candela opposta, ma il codice seleziona l'estremo high/low senza controllo del colore. La box è retrodatata alla base candle, mentre birth_bar/available_at è la barra impulso.
- prevent_overlap confronta soltanto zone attive della stessa direzione; touch non mitiga la zona; invalidazione solo con close oltre il bordo esterno o età massima.
- Rejection richiede wick estremo dentro la zona e distanza close-extreme superiore alla soglia; non è una misura wick-only. La funzione non impone esplicitamente barstate.isconfirmed, mentre gli alert sono once_per_bar_close.
- Aggiunti TS-G15…TS-G22 alla matrice 13 e sezioni 19–20 al documento 16.
- Nessuna modifica runtime, adapter, test, TradingView, backtest, CI/Actions o ordini. Restano da chiudere input/call site, funzioni secondarie, alert e revisione incrociata finale.


## 2026-11-23 — TrendSurfer: TP, K-Candle, livelli PD e alert

- Precisato il TP System: otto componenti potenziali (RSI, MACD, Stochastic, Bollinger, SuperTrend, CCI, EMA, Price Action), cinque attive di default; soglia hard-coded 5. Corretto il riepilogo precedente che parlava genericamente di dieci famiglie. In default il quorum richiede tutte le cinque componenti attive, correlate e non indipendenti.
- Ricostruite le condizioni direzionali: RSI >55/<45; Stochastic cross con K>80/<20; SuperTrend direction; CCI ±100; Price Action close rispetto a close[5]. MACD/Bollinger/EMA crossover disattivi di default. TP anomalo può bypassare MT filter; label TP1/TP2 sono contatori, non target R.
- K-Candle: engulfing del body open/close, filtro EMA e zone golden ricavate dal range della candela. Non equivale a engulfing wick completo.
- PDH/PDL/PDC provengono dalla barra giornaliera precedente con [1] e lookahead_on; touch alert su intersezione OHLC e once_per_bar.
- Distinti master filters applicati ai vari call site e alertcondition/alert() con frequenze diverse; introdotto requisito filter mask, provisional/confirmed, event identity e deduplica.
- Aggiunti TS-G23…TS-G28 alla matrice 13 e sezioni 21–22 al documento 16.
- Nessuna modifica runtime, nessun adapter, test, TradingView, backtest, CI/Actions o ordine avviato. Proseguire con revisione esaustiva di input/call site, funzioni secondarie e coerenza finale.


## 2026-11-23 — TrendSurfer: entry-mode router e session LTF

- Ricostruito il router dei trigger del Trade Manager: Master Trend, MT line rejection/first touch, OB, VIDYA, Butterworth, session rejection, EMA750, anomalous TP/line, SuperTrend, First MT/Stochastic Candle, BPR Out e Liquidity Sweep.
- Rilevata la mappatura contrarian delle anomalous TP: entry long da tpBearAnomaly e short da tpBullAnomaly; marker TP e direzione proposta non coincidono.
- First Stochastic Candle è una transizione K sopra 52/sotto 48; First MT Candle è un cambio di stato della tabella, non il segnale Master Trend completo.
- MT Line First Touch non richiede close confirmation e assegna il prezzo della linea come entry teorica.
- Session engine ricostruisce i range con request.security_lower_tf a 1m sopra M1 fino a H1, quando disponibile; fallback al range della barra chart. La finestra usa overlap temporale della barra.
- Aggiunti TS-G29…TS-G34 alla matrice 13 e sezioni 23–24 al documento 16.
- Nessuna modifica runtime, adapter, test/TradingView/backtest/Actions/CI o ordini. Resta da completare inventario totale input/call site, verificare alert e svolgere revisione incrociata conclusiva.


## 2026-11-23 — Contratto integrato della Market Intelligence

- Creato docs/17_CONTRATTO_INTEGRAZIONE_MARKET_INTELLIGENCE.md per rendere esplicito il collegamento tra visione prodotto e futura implementazione: pipeline end-to-end, ruoli specifici TrendSurfer/AMD/Contrarian, contratto evidenze point-in-time, macro/intermarket, ricerca esterna, social listening, Router adattivo, scenari, Research Challenge e Forecast Ledger.
- Ribadito che i tre indicatori non sono strategie da votare: adapter futuri producono evidenze con provenance e dipendenze; il sistema deve evitare doppio conteggio e può concludere WAIT/NO_OPPORTUNITY.
- Formalizzati i requisiti di ricerca web e confronto con fonti ufficiali, accademiche, professionali e community; Reddit/Finnhub restano provider candidati da valutare per endpoint, copertura, termini, latenza, storico e costo. Sentiment retail distinto da COT/OI/opzioni/flussi e ipotesi contrarian da validare out-of-sample.
- Il documento collega i requisiti già presenti in docs/11 e docs/14 senza dichiarare tali capacità implementate. Nessuna modifica runtime, nessun provider connesso, nessun test/Actions/CI/backtest eseguito.


## 2026-11-23 — TrendSurfer: catalogo default e gate operativi

- Documentata la configurazione predefinita effettiva: filtri orari 06–14/14–22/22–06 con UTC+1 fisso, distinti dalle session range di 15 minuti; EMA750 e MT Candles master attivi, altri master filter in gran parte disattivi.
- Separati detector, display, master filter ed entry mode: BPR può essere mostrato senza essere gate dei segnali; sweep può essere rilevato senza attivare Sweep Master Filter.
- Ricostruito TP quorum: cinque moduli attivi per default e soglia cinque, quindi quorum completo dei moduli attivi, ma non cinque evidenze indipendenti.
- Registrati default Trade Manager: entry Master Trend, TP RR fisso, SL percent 0.1%, RR 3, BE/trailing/partial/overlap disattivati e display trade off. Sono default del codice, non parametri validati.
- Aggiunti TS-G35…TS-G38 alla matrice e sezione 25 al documento 16. Audit ancora statico; nessun runtime, test, TradingView, backtest, Actions/CI o ordine avviato.


## 2026-11-23 — TrendSurfer: PD levels, triangoli e Volume Strength

- Analizzati PDH/PDL/PDC: daily precedente via request.security con indice [1] e lookahead_on, aggiornati a timeframe.change("D"); il confine è provider/simbolo-specifico. Il touch usa intersezione OHLC.
- Rilevata discrepanza: tooltip dichiara alert a bar close ma alert.freq_once_per_bar può emettere intrabar. Aggiunto TS-G39.
- Ricostruiti i triangoli: cambio stato colore della catena IIR/Butterworth, range EMA/Stochastic, direzione candela, volume relativo >5 e numerosi master filter. VolumeScaled = volume/SMA20 ×5, clamp 1–10.
- Separato Volume Strength 1–10: modulo indipendente, MA periodo 20, filtro default 7–10, EMA750 per il contesto direzionale; non è aggressor-side order flow.
- Aggiunti TS-G39…TS-G43 alla matrice 13 e sezioni 26–27 al documento 16. Nessun runtime/test/TradingView/backtest/Actions/CI/ordine avviato.


## 2026-11-23 — TrendSurfer: alert catalogue e storico eventi

- Catalogate le famiglie di alert: triangoli, Volume Strength, K-Candle, Master Trend/rejection, OB, TP, session rejection, EMA750, Butterworth, VIDYA, sweep, Volatility Score, BPR, PD levels e Trade Manager.
- Rilevata la possibilità di doppia delivery quando l'utente crea sia alertcondition sia alert() sullo stesso evento; frequenze once_per_bar e once_per_bar_close differenti e filtri non uniformi.
- Corretto il dettaglio: Volume Strength usa anch'esso once_per_bar_close; PD touch resta once_per_bar nonostante il tooltip bar-close.
- La Last Signal Table è aggiornata a close ma registra solo un sottoinsieme dei segnali: non è un event ledger.
- Aggiunti TS-G44…TS-G48 alla matrice e sezioni 28–29 al documento 16. Nessun test o alert TradingView creato/verificato.


## 2026-11-23 — TrendSurfer: inventario input

- Estratte 268 dichiarazioni input univoche dal blocco Pine TrendSurfer: 123 bool, 58 color, 44 int, 20 float, 15 string, 6 session, 2 timeframe.
- Ripartite in 17 gruppi: timezone, filtri globali/volatilità/ATR, Trade Manager, sweep, BPR/HTF, triangoli, Volume Strength, OB, Butterworth, VIDYA, K-Candle, time filters, VWAP/PD levels, Master Trend/dashboard, session engine, TP/chart, alert settings.
- Chiarito che input display e calcolo si sovrappongono: classificazione richiede call-site, non il solo nome. Hardcoded settings restano fuori dal conteggio.
- Aggiunti TS-G49…TS-G50 alla matrice e sezione 30 al documento 16. Nessun runtime/test/TradingView/backtest/Actions/CI/ordine avviato.


## 2026-11-23 — TrendSurfer: Telegram JSON wrapper

- Analizzato tgWrap: il Pine formatta ticker/timeframe/evento e, se attivo, produce JSON chat_id/text per Telegram. Non esegue direttamente richieste HTTP; la consegna dipende dal webhook TradingView configurato dall'utente.
- Il bot token è previsto soltanto nell'URL webhook protetto, non nel sorgente/input/messaggio. tgChatId è un identificativo di destinazione e non va committato come valore personale.
- L'escaping JSON è limitato a backslash e doppi apici: il MIE dovrà usare serializer standard e separare evento, payload e delivery provider.
- Aggiunti TS-G51…TS-G53 e sezioni 31–32. Nessun webhook/Telegram configurato o attivato; nessun runtime/test/CI/ordine.


## 2026-11-23 — TrendSurfer: entry, SL/TP e gate Trade Manager

- Ricostruita la costruzione entry: close per la maggior parte dei segnali, prezzo teorico della linea per le modalità First Touch; il ramo simulazione parte solo con showSweepRR=true (default false).
- Documentate le tre modalità SL: Percent (default 0.1%), Pips e Wick Buffer; pipSize dipende da syminfo.mintick e distinzione forex/non-forex, non necessariamente equivalente alle specifiche CFD/MT5.
- TP: RR fisso 3R default; Swing Mode usa swing precedente valido o fallback RR; modalità evento non hanno prezzo TP fisso e attendono evento normale post-entry.
- Registrati gate overlap e distinzione trade fuori time filter; aggiunti TS-G54…TS-G57 e sezioni 33–34.
- Nessuna modifica runtime, test, TradingView, backtest, CI/Actions o ordini.


## 2026-11-23 — TrendSurfer: parametri hardcoded

- Censiti i principali parametri hardcoded distinti dai 268 input: Master Trend EMA4/5/21/SMA50/EMA55/EMA89/EMA750 e RSI14; EMA25/EMA125; ATR Mode EMA(True Range,750); Butterworth length20/poles2; VIDYA length10/momentum20/ATR200/band_distance0; Stochastic K-Candle 10/3 distinto dal TP 14/3/3; volume SMA20×5; istanze SuperTrend differenti.
- Rilevata semantica VIDYA: band_distance=0.0 collassa upper/lower band sulla linea VIDYA; non replicare come canale con ampiezza positiva.
- Rilevata omonimia tra istanze ATR/Stochastic/SuperTrend/EMA: adapter dovrà identificare formula e ruolo, non deduplicare per nome.
- Aggiunti TS-G58…TS-G61 e sezioni 35–36. Nessuna modifica runtime o test eseguiti.


## 2026-11-23 — Crosswalk integrazione dei tre indicatori

- Estesa docs/17 con matrice cross-indicatori per trend, sweep/liquidità, FVG/BPR, livelli, rejection, volume, volatilità, sessioni, momentum e trade management.
- Formalizzata la regola anti-double-counting come grafo di evidenze primitive→eventi→adapter, non somma di voti; stesso break/sweep o FVG condiviso non è automaticamente prova indipendente.
- Chiarito che scenari swing macro e setup contrarian/trend intraday possono coesistere su timeframe diversi senza forzare una media direzionale; trigger, invalidazioni e conflitti restano espliciti.
- Nessuna modifica runtime; specifica architetturale documentale.


## 2026-11-23 — TrendSurfer: BPR pairing e lifecycle approfonditi

- Verificato nel sorgente che processBPRDetection non controlla la direzione opposta dei due FVG, nonostante tooltip/descrizione; può quindi generare BPR da FVG same-direction.
- Il loop può produrre più BPR per lo stesso nuovo FVG e riutilizza FVG sorgente finché non mitigati: richiesti source IDs e deduplica.
- Distinta la visibilità EMA della BPR dalla sua membership attiva: zone invisibili possono comunque passare al BPR Master Filter.
- Distinti lifecycle dei candidati FVG e BPR; bprCount limita box, non il pool FVG; nessuna expiry temporale esplicita dei candidati.
- HTF BPR con request.security senza lookahead esplicito: la barra HTF realtime può aggiornarsi prima del close. Aggiunti TS-G62…TS-G66 e sezioni 37–38.


## 2026-11-23 — TrendSurfer: Sweep inputs e coupling Trade Manager

- Mappati gli input Sweep e i call site: enableLiqSweep, lookback re-entry, pivot swing length, filtri locali EMA750/VIDYA/VWAP e display linee.
- Separati due pattern: breach+reclaim same-bar e delayed close re-entry dopo precedente close esterna.
- Confermato pivot causale: origine bar_index-N, available_at dopo N barre a destra.
- lastSweepBar si aggiorna soltanto per sweep finale che supera i filtri; Sweep Master Filter significa quindi N barre da sweep qualificato, non da qualunque breach.
- Trovato coupling Swing TP: usa pivot precedente, ma se il prezzo target ricade su fallback RR, tpBar può restare il pivot precedente e produrre linea Swing→TP fuorviante. Aggiunti TS-G67…TS-G71 e sezioni 39–40.


## 2026-11-23 — TrendSurfer: Trade Manager input map e timing alert

- Mappati gli input del Trade Manager distinguendo trigger/exit/risk, stop management, parziali, overlap, reporting, display e delivery.
- Confermato showSweepRR come gate della simulazione; show* in gran parte visuali, enableBE/trailing/partial cambiano lo stato simulato.
- Rilevato entry alert intrabar: sw_entry non ha conferma close globale e swOpenTrade invia alert once_per_bar; notifica già emessa non si annulla se il segnale si ritira prima del close.
- Trade Update usa high/low per misurare massima excursion R e once_per_bar; non prova close/fill. BE/trailing sono efficaci dalla barra successiva.
- Aggiunti TS-G72…TS-G74 e sezioni 41–42. Nessuna modifica runtime, nessun test/TradingView/backtest/Actions/CI.


## 2026-11-23 — TrendSurfer: TP System e consumer mapping

- Ricostruite le otto componenti TP hardcoded: RSI25, MACD12/26/9, Stochastic14/3/3, Bollinger20×2, SuperTrend ATR10×3, CCI20, EMA12/26, Price Action lookback5. Cinque ON e tre OFF per default; quorum 5 richiede tutte le cinque attive.
- Documentati filtri TP dedicati (time/VWAP/MT Candle con eccezione anomalous), non equivalenti ai master filters globali.
- Rilevata precedenza bullish se entrambi i lati raggiungono quorum, per `not tpBullSignal` nel ramo bear.
- Separati TP normal/anomalous: anomalous TP usato come entry contrarian incrociata, TP normal usato per exit event; contatori e consumer diversi.
- Aggiunti TS-G75…TS-G78 e sezioni 43–44. Nessuna modifica runtime/test/TradingView/backtest/CI.


## 2026-11-23 — TrendSurfer: Session Engine rejection semantics

- Verificato che showTokyoSession/showLondonSession/showNewYorkSession governano anche la chiamata a updateSessionLive e quindi la creazione dei livelli: toggle UI anche data gate.
- Approfondita ricostruzione sessione LTF 1m, fallback chart OHLC e conversione estensione minuti→barre.
- External Rejection richiede close break del bordo, flag persistente e successivo wick retest con corpo interamente oltre il livello.
- Midline Rejection è geometria wick/body sulla metà del range e non richiede breakout precedente.
- Il loop scansiona le linee recenti e restituisce solo il primo match, senza level/session ID. Aggiunti TS-G79…TS-G82 e sezioni 45–46.


## 2026-11-23 — TrendSurfer: timezone session mismatch

- Verificato getTimezoneString: con useUTC=true (default) usa UTC+1 fisso; syminfo.timezone viene usato solo con useUTC=false. L'offset fisso non segue DST.
- Rilevato mismatch con tooltip sessioni che dichiara adattamento automatico al timezone asset. La funzione impatta time filters, sessioni e statistiche.
- Aggiunto TS-G83 e nota in docs/16 sezione 46.1; la futura architettura deve usare timezone IANA/DST.


## 2026-11-23 — TrendSurfer: Master Trend, BF, VIDYA e KCandle

- Ricostruiti i tre livelli Master Trend: stato tabellare EMA/RSI, trigger crossover EMA4/5 con gate candle e Current Trend sintetico. Condividono input e non sono conferme indipendenti.
- Mappate MT Line Rejection e First Touch: la prima richiede wick/body hold e filtri ridotti; il secondo è intersezione OHLC intrabar con touch state per linea. Best MT Hour è simulazione RR1:1 con entry close, target/SL pari al range candela e ambiguità same-bar risolta come loss.
- Approfonditi Butterworth e VIDYA rejection, distinguendo detector toggle, master filter e display; volume VIDYA è volume candle-up/down accumulato tra trend flip, non order flow.
- Ricostruito KCandle body-engulfing e Stochastic 10/3/3; overlay Golden Area/linee, bar coloring e alert hanno dipendenze/toggle non uniformi.
- Rilevato che showKCandleLines gates anche alert e Golden Area è annidata; accumulatori VIDYA iniziano na fino al primo trend flip. Aggiunti TS-G84…TS-G96 e sezioni 47–52.
- Esteso docs/17 sezione 15: normalizzazione eventi, provenance e filter masks, collegamento al Router con macro/news/intermarket/social sentiment.
- Nessuna modifica runtime, test, TradingView, backtest, Actions/CI o ordini.


## 2026-11-23 — TrendSurfer: audit Order Blocks

- Ricostruito z-score di close change (SMA/std su 20), soglia ±1.5 e breakout di close rispetto ai close precedenti (lookback 5).
- Rilevato mismatch tooltip/algoritmo: base candle selezionata per lowest low/highest high, senza verificare che sia candela opposta; zona è intero high-low. Box retrodatata ma disponibile solo alla barra impulso.
- Mappati filtri di creazione e rejection, diversi tra loro; show_bullish_ob/show_bearish_ob gate di creazione; overlap prevention solo same-direction.
- Lifecycle invalidazione su close oltre bordo e expiry oltre 100 barre; rejection richiede estremo wick dentro la zona, non full traversal.
- Aggiunto TS-G97…TS-G104 e sezioni 53–54; docs/17 sezione 16 definisce provenance canonica delle zone e naming neutrale, senza inferenza di ordini istituzionali.
- Nessuna modifica runtime/test/TradingView/backtest/CI/ordine.

## 2026-11-23 — TrendSurfer: Order Blocks, BPR In/Out ed Entry Router

- Completata la scomposizione OB: z-score su variazione close, breakout su close precedenti, selezione zona tramite low minimo/high massimo (non “ultima candela opposta” come tooltip), doppio gate EMA, overlap same-direction, mitigazione close-through e scadenza age > max_age.
- Distinti gate di creazione OB e gate rejection: Volatility Score e MT Candle Master sono assenti in creazione ma presenti nella rejection. I toggle show bullish/bearish zones bloccano anche la creazione; show_rejections_ob blocca il detector.
- Rejection OB richiede wick endpoint dentro zona e bounce body/range threshold; evento aggregato perde ID e livelli della zona.
- Ricostruiti BPR In/Out come transizioni close-to-close, con filtri time/BPR EMA/MT Candle/SuperTrend; il Trade Manager BPR Out aggiunge un secondo gate passesAllMasterFilters e può respingere un evento Out valido.
- Mappata l'eterogeneità di filter inheritance delle modalità Entry Signal: non esiste una master filter mask universale. showSweepRR abilita la simulazione e non è solo display.
- Aggiunte docs/16 sezioni 53–54 (Order Blocks, TS-G97…TS-G104) e docs/13 sezione 5.24. Le analisi Master Filters e filter mask sono registrate separatamente in docs/16 sezioni 55–58 (TS-G105…TS-G114). BPR/Entry Router sono consolidati in docs/16 sezioni 59–61 (TS-G115…TS-G117) e docs/13 sezione 5.27. Nessuna modifica runtime, nessun test/TradingView/backtest/Actions/CI.

- Aggiornata anche docs/17 sezione 14.2: requisiti adapter per provenance e lifecycle OB, eventi BPR con source IDs, separazione event validity/entry eligibility e filter mask versionate per Entry Router.


## 2026-11-23 — TrendSurfer: Master Filters e filter mask

- Censita configurazione default dei Master Filters: EMA750 e MT Candles ON; VWAP, Butterworth, BPR, Sweep, SuperTrend, Volatility Score e ATR Mode OFF.
- Documentata formula/periodo adattivo Volatility Score (ATR14 vs SMA ATR, base period 5 con scaling a scatti per timeframe) e chiarito che è misura relativa, non probabilità né volatilità assoluta.
- Verificato che passesAllMasterFilters non è un filtro universale: ogni detector usa maschere differenti. passesSTMasterFilter passa se la linea è na; nel MIE unknown deve restare distinto da pass.
- Mappati Clean/Mobile e toggle Master Trend per separare compute, detector, display e statistiche.
- Aggiunti TS-G105…TS-G110 e sezioni 55–56; docs/17 sezione 17 formalizza filter_mask, unknown e config snapshot point-in-time.


## 2026-11-23 — TrendSurfer: matrice comparativa filter mask

- Confrontate le filter mask per Master Trend, MT rejection/first touch, SuperTrend flip, OB creation/rejection, BF/VIDYA rejection, session rejection, EMA750 rejection, Sweep, triangoli, Volume Strength, KCandle, BPR alerts e TP consumers.
- Evidenziato che detector, alert e Trade Manager possono valutare lo stesso tipo di evento con filtri diversi; SuperTrend flip esclude il proprio ST Master gate per evitare una condizione circolare.
- Aggiunta matrice TS-G111…TS-G114 in docs/13 e sezione 57 in docs/16; docs/17 sezione 18 separa raw observation, detector event, filter assessment, opportunity, alert e paper simulation.
- Questa matrice è la base per costruire filter mask versionate e non ereditate implicitamente.

## 2026-11-23 — TrendSurfer: consolidamento sezioni e alert delivery

- Riconciliata la documentazione concorrente che aveva prodotto sezioni duplicate e ID TS sovrapposti: mantenuta una sola sequenza sezioni 53–61 e finding IDs univoci fino a TS-G117.
- Completato audit Telegram delivery: tgWrap/tgJsonSW sono limitati agli alert del Trade Manager, non alle famiglie alert() indicator-level. Il sorgente Pine estratto contiene 26 alertcondition() e 40 alert() nel blocco TrendSurfer.
- Aggiornati docs/16 sezione 62–63 (TS-G118), docs/13 sezione 5.28 e docs/17 sezione 14.3 con separazione event → policy → formatter → provider, deduplica/idempotenza, serializer JSON e delivery log.
- Nessuna modifica runtime; nessun test, TradingView, backtest, webhook, Actions/CI o ordine è stato eseguito.

## 2026-11-23 — TrendSurfer: Triangle Signals e Volume Strength

- Distinta la catena IIR custom a sei stadi che genera il cambio colore dei triangoli dal filtro Butterworth usato come gate separato.
- Verificato che il segnale triangolo mantiene close>EMA750/close<EMA750 anche se il Master EMA750 è disattivato; volumeScaled > 5 resta obbligatorio anche con volume filter configurabile OFF.
- Distinti Triangle volume score (SMA20 hardcoded) e Volume Strength (SMA configurabile); la direzione Volume Strength deriva da close>=open e filtro EMA, non da aggressor-side data.
- Rilevato che showVolStrengthLabels e vsHideOnSignalBars partecipano al gate alert; separare compute/render/delivery. Volume/SMA senza fallback valido deve restare unknown.
- Aggiunte docs/16 sezioni 64–65, TS-G119…TS-G124; docs/13 sezione 5.29; docs/17 sezione 19. Nessuna modifica runtime o esecuzione test/TradingView/backtest/CI.

## 2026-11-23 — TrendSurfer: Time Filters, VWAP Breaking Candles e TP visuals

- Mappate le tre finestre orarie come OR; se tutti i toggle sono OFF isInTimeRange restituisce true. I background sono solo rendering e usano precedenza 1→2→3, diversa dall'eligibility OR.
- Verificato che VWAP Breaking Candles è solo barcolor (open/close attraversano VWAP), senza entry/alert autonomo e con priorità inferiore a KCandle.
- showEMA750Rejection, pur nel gruppo Chart Customization, abilita/disabilita il detector, label R, alert e modalità entry; la sua filter mask non include VWAP.
- Distinti TP label/color settings dai line extensions: tpAnomalyLineExtension determina anche la finestra di validità delle entry Anomalous TP Line Rejection/First Touch.
- Aggiunte docs/16 sezioni 66–68, TS-G125…TS-G130; docs/13 sezione 5.30; docs/17 sezione 20.
- Nessuna modifica runtime e nessuna esecuzione di test/TradingView/backtest/CI.

## 2026-11-23 — TrendSurfer: Alerts Settings input map

- Mappati tutti i 27 toggle Alerts Settings su detector/evento, default e canale Pine; distinti da enablePDAlert e dai tre alert del Trade Manager.
- Chiarito il confine tecnico: alertcondition() non codifica frequenza; la frequenza è scelta nella UI TradingView. Le chiamate alert() hanno invece frequenza esplicita nel sorgente.
- Aggiunte docs/16 sezioni 69–70, TS-G131; docs/13 sezione 5.31; docs/17 sezione 21.
- Nessuna modifica runtime, nessun test/TradingView/backtest/webhook/Actions/CI.

## 2026-11-23 — TrendSurfer: indice completo 268 input

- Aggiunto docs/16 sezione 71 l'indice completo di tutte le 268 dichiarazioni input univoche, con gruppo sorgente e sezioni di audit/call-site principali.
- Verificata la somma per gruppi = 268 e unicità dei nomi estratti dal blocco TrendSurfer del PDF.
- Collegato l'indice in docs/13 sezione 5.32. Restano la review finale incrociata dei tre sorgenti e la validazione semantica/temporale delle aree che richiedono TradingView; nessun runtime/test è stato eseguito.

## 2026-11-23 — Avvio revisione incrociata dei tre sorgenti

- Estesa docs/17 con sezioni 22–24: confronto delle primitive Trend/AMD/Contrarian, differenze semantiche, raw event → methodology interpretation, contratto canonico cross-methodology e gate pre-adapter.
- Confermato il principio: un solo raw price event può avere interpretazioni metodologiche multiple collegate; non contare le interpretazioni come conferme indipendenti.
- Collegata la crosswalk in docs/13 sezione 5.33. Questa è una specifica di audit/design, non implementazione adapter.

## 2026-11-23 — Decision register cross-source

- Aggiunta docs/17 sezione 25: per ciascuna famiglia indica primitive riutilizzabili, state machine da mantenere adapter-specifiche e output legacy da non importare.
- Formalizzato il criterio di condivisione: equivalenza di formula, unità, causalità, available_at, dati, missingness e lifecycle; un nome comune non basta.
- Collegata la decisione in docs/13 sezione 5.34. Nessun adapter o runtime implementato.

## 2026-11-23 — Cross-source audit 1/6: Liquidity, Swing e Sweep

- Confrontati i tre sorgenti: TrendSurfer usa pivot swing confermati e due pattern distinti (same-bar wick reclaim e delayed close re-entry); Contrarian usa il livello configurato nearest con wick breach + close reclaim sulla stessa barra; AMD usa i bordi di un range rolling di accumulazione e una prima escursione che avvia la manipulation, seguita da FVG.
- Stabilito che non esiste un singolo detector Sweep universale. Si condivide soltanto la misurazione OHLC-reference e si mantengono qualificazioni metodologiche distinte.
- Definita la tassonomia candidata: level_touch, wick_penetration, close_through, same_bar_reclaim, delayed_close_reentry, range_boundary_excursion, range_reentry_close e qualified_sweep.
- Formalizzati pivot origin vs available_at, livello nearest congelato per evento, range_id AMD, filtri per call-site, eventi simultanei e correlation groups.
- Rilevato caveat AMD: non è imposto che la prima candela del FVG sia successiva alla manipulation; il pattern resta candidate finché la sequenza non viene verificata.
- Aggiornati docs/17 sezione 26 e docs/13 sezione 5.35. Nessun codice runtime modificato e nessun test eseguito.

## 2026-11-23 — Cross-source audit 2/6: FVG e BPR

- Confrontata la primitive Python fvg.py con i FVG sorgente: base geometry 3-candle, TrendSurfer aggiunge middle-close filter per il FVG che alimenta BPR; AMD aggiunge soglia ATR, range boundary e precedente manipulation.
- Contrarian non ha un detector FVG/BPR primario: non attribuire al sorgente un evento che non genera.
- Definito FVG base parametrico con predicate versionati (geometria base, TrendSurfer BPR source, AMD ATR/context) e available_at causale; i Pine possono produrre stato provisional intrabar mentre fvg.py attende la barra successiva.
- Separati tre lifecycle: FVG source zone, BPR composite zone e AMD pending retest. BPR deve mantenere source_fvg_ids, pairing version, geometria, mitigazione e display validity distinti.
- Documentati pairing BPR same-direction possibile, multi-pair/source reuse, display EMA non validity, HTF provisional e difetto statico AMD-G01 da confermare su TradingView.
- Aggiornati docs/17 sezione 27 e docs/13 sezione 5.36. Nessun runtime modificato e nessun test eseguito.

## 2026-11-23 — Cross-source audit 3/6: Price Levels, Ranges e Order Blocks

- Confrontati i livelli CLS manuali/profilati (4×6, pesi, nearest dinamico), il range rolling AMD (highest/lowest, ATR width, first-side manipulation), i livelli TrendSurfer (PDH/PDL/PDC, session, swing, Master Trend line) e la zona OB derivata da impulso.
- Ispezionati i moduli esistenti liquidity.py e sessions.py: previous period levels, cluster swing pools e tracking ACTIVE/TESTED/SWEPT/BROKEN; session high/low con timezone IANA. Sono primitive utili, ma non un Reference Registry completo.
- Decisione architetturale: Reference Registry tipizzato con PointLevel, RangeReference e ZoneReference; identità/provenance comuni ma lifecycle distinti. OB non è un point level e accumulation range non è una coppia di livelli indipendenti.
- Formalizzati i limiti CLS nearest/ticker substring, AMD rolling range/available_at e TS OB selection/availability/close-through/expiry.
- Aggiornati docs/17 sezione 28 e docs/13 sezione 5.37. Nessun runtime modificato e nessun test eseguito.

## 2026-11-23 — Cross-source audit 4/6: Trend e Momentum

- Confrontato Master Trend TrendSurfer (stato tabellare, trigger crossover e Current Trend), indicatori BF/VIDYA/Stochastic/KCandle, contesto CLS (SuperTrend, MTF EMA e MACD divergence) e gate EMA750 AMD.
- Distinti primitive quantitative, context state, trigger event, filter assessment e methodology interpretation. Nessun trend score universale e nessuna somma di voti.
- Verificata la copertura runtime esistente: features.py/regime.py/structure.py hanno OHLC/TR/ATR SMA, realized volatility, range/body, swing causali, directional efficiency, ATR ratio e structure breaks; non c'è ancora un Feature Engine canonico EMA/RSI/Stochastic/MACD/SuperTrend/VIDYA/Butterworth.
- Definiti Feature Registry, condizioni di riuso matematico, correlation groups e policy HTF provisional/confirmed.
- Aggiornati docs/17 sezione 29 e docs/13 sezione 5.38. Nessun runtime modificato e nessun test eseguito.

## 2026-11-23 — Cross-source audit 5/6: Rejection e Acceptance

- Confrontate geometrie CLS (rejection, sweep con soglia ATR, fake break multi-bar), AMD (manipulation/FVG/retest) e TrendSurfer (MT/BF/VIDYA/EMA750/OB/session rejection, first touch e BPR In/Out).
- Definite primitive atomiche: wick_touch, wick_penetration, body_side, close_side, same_bar_reclaim, close_break, failed_break/reentry, break_retest_hold e zone_endpoint_inside.
- Chiarito che touch, rejection e acceptance non sono voti distinti; una close oltre il livello non basta a definire acceptance. Il MIE dovrà definire persistenza/retest/hold in modo esplicito.
- Preservati ID reference/zone/line, sequenze break→retest→hold, stati provisional/confirmed e filter mask distinte per detector/alert/entry.
- Aggiornati docs/17 sezione 30 e docs/13 sezione 5.39. Nessun runtime modificato e nessun test eseguito.

## 2026-11-23 — Cross-source audit 6/6: Volatilità, Sessioni e Volume

- Confrontate varianti ATR: AMD/CLS/TrendSurfer ATR14 Pine RMA, TrendSurfer Volatility Score ATR14/SMA adattiva, ATR Mode EMA(TrueRange,750), VIDYA ATR200; repository usa ATR SMA del True Range. Nessuna equivalenza automatica.
- Confrontate sessioni: AMD fixed UTC+2 e tre finestre 06–14/14–22/22–06; TrendSurfer fixed UTC+1 per time filters e finestre sessionali di 15 minuti; CLS senza session gate operativo identificato; sessions.py richiede IANA/DST.
- Confrontate volume: CLS relative volume e OHLC pressure proxy; TrendSurfer triangle score, Volume Strength e VIDYA candle-direction accumulation; AMD non usa volume nella sequenza principale; repository non ha ancora volume feature engine feed-aware.
- Definiti ATR Feature Registry, Session Engine IANA con profili legacy versionati e Volume Feature Registry (exchange/broker/tick/unknown), con missingness esplicita e fallback legacy separati.
- Aggiornati docs/17 sezione 31 e docs/13 sezione 5.40. Nessun runtime modificato e nessun test eseguito.

## 2026-11-23 — Review complessiva sei famiglie e gate pre-adapter

- Consolidata la prima review trasversale in docs/17 sezione 32: stato per famiglia, decisioni architetturali, contraddizioni/limiti sorgente e gate di approvazione.
- Definiti i test deterministici da scrivere (FVG/BPR, sweep, Registry, trend/momentum, rejection/acceptance, ATR, sessions, volume e causal ledger), senza eseguirli.
- Confermati i debiti aperti: validazione Pine/realtime, AMD-G01, ATR RMA vs SMA, volume feed, session profiles per provider, review completa call-site e corpus 86 PDF.
- Collegata la review in docs/13 sezione 5.41. Stato: sei famiglie in prima stesura, gate pre-adapter NON CHIUSO. Nessun runtime/adapter modificato; nessun test eseguito.

## 2026-11-23 — Piano test causali cross-source

- Creato docs/18 con 97 casi deterministici per FVG/BPR, sweep, reference registry/OB, trend/momentum, rejection/acceptance, volatilità/sessioni/volume ed event graph.
- Ogni caso dichiara condizioni fixture e risultato atteso; il piano separa parity statica da verifiche TradingView/realtime.
- Collegato in docs/17 §33 e docs/13 §5.42.
- Stato: piano scritto, test non implementati e non eseguiti. Nessuna modifica runtime/adapter; gate pre-adapter NON CHIUSO.


## 2026-11-23 — Prima tranche test causali sulle primitive esistenti

- Prima di scrivere nuovi test è stata verificata la suite esistente: erano già presenti test per FVG, feature/swing, previous-period liquidity, swing liquidity states e sessioni. Evitate duplicazioni.
- Esteso `tests/test_fvg.py`: uguaglianza dei bordi (nessun gap quando terza low/high coincide con il bordo della prima candela) e rifiuto di OHLC con high<low.
- Esteso `tests/test_sessions.py`: conversione IANA Europe/Rome attraverso il cambio DST primaverile, aggregazione dell'ora ripetuta al fall-back e attribuzione indipendente di sessioni sovrapposte.
- Corretta la fixture delle sessioni sovrapposte per riflettere il massimo della finestra EARLY.
- Aggiornato `docs/18_PIANO_TEST_CAUSALI_CROSS_SOURCE.md` §12 con mappatura Test ID → funzioni presenti e copertura parziale/bloccata. Non tutti i 97 casi sono implementati.
- File runtime invariati: nessuna modifica a `src/market_intelligence`; nessun adapter introdotto.
- Test scritti ma **NON ESEGUITI**, come richiesto. Nessuna Actions/CI, TradingView, replay, backtest o ordine.
- Commit test: `a5349e2f9b0177460f03da9f57203c840b820972` (FVG), `75a937ea4da4472527e72b299a02768c9ab76130` (sessioni), `8ce408aa2f56728186f2c77762084c2dc52b937d` (correzione fixture). Commit mappatura docs18: `91e138d634cb4deaa96104c8775dc8aa22a237e7`.
- Stato: prima tranche di test causali sulle primitive già implementate completata come scrittura; la copertura complessiva resta parziale e il gate pre-adapter rimane NON CHIUSO.
- Prossimo passo: proseguire con una seconda tranche soltanto su casi già supportati dai moduli esistenti (data/time invariants e liquidity state transitions), poi affrontare le decisioni aperte del Reference Registry. Non implementare BPR/AMD/TrendSurfer adapter in questa fase.


## 2026-11-23 — Seconda tranche test causali: liquidity state tracker

- Esteso `tests/test_liquidity_states.py` con due casi: interazioni antecedenti a `available_at` ignorate; simmetria per pool equal-low con transizione SWEPT → BROKEN.
- I test verificano il contratto della primitive MIE attuale, non la parity dei detector sweep dei tre Pine.
- Aggiornata la mappatura in docs/18 §12.
- Test scritti ma **NON ESEGUITI**. Nessuna modifica runtime, nessuna Actions/CI, nessun replay/backtest o ordine.
- Commit test: `8b99cec8e86b932e39b529b239ab416c978cb940`; commit mappatura: `764da7ac895a44ffa33522ad2d51faa8bf86058d`.
- Stato: copertura causale delle primitive esistenti ampliata; copertura cross-source complessiva ancora parziale; gate pre-adapter NON CHIUSO.
- Prossimo passo: audit delle decisioni ancora aperte in docs/17 §32 e identificazione dei test delle primitive effettivamente implementate. Nessun adapter fino alla chiusura del gate.


## 2026-11-23 — Estensione del perimetro: catalogo metodologie e Reference Map

- Rilevata e corretta una distorsione di priorità: i test tecnici sulle primitive FVG/session/liquidity non devono restringere la roadmap né diventare il focus esclusivo.
- Creato `docs/19_CATALOGO_METODOLOGIE_E_REFERENCE_MAP.md`: tassonomia iniziale ampia che include Price Action/S&R, struttura, Wyckoff e schematics, ICT/SMC/PD Arrays, CRT, IPDA, Auction Market Theory, Volume/Market Profile, VWAP, livelli istituzionali, supply/demand/OB, liquidità/microstruttura/order flow, volatilità, sessioni, indicatori, macro/intermarket/positioning/sentiment, risk ed evaluation.
- Il documento definisce livelli osservazione→primitive→pattern→interpretazione→contesto→scenari→opportunity→risk/validation, scheda obbligatoria per metodologia, stati separati di documentazione/implementazione/validazione, anti-double-counting, requisiti Reference Registry e roadmap di studio degli 86 PDF.
- Aggiornati docs/17 §34, docs/05, docs/11 per rendere il catalogo parte del contratto KME e del Blueprint; aggiornamento README e Handoff.
- Decisione: procedere in parallelo su qualità tecnica delle primitive e ampiezza metodologica. La fase successiva non sarà un'altra sequenza di test FVG: priorità a inventario corpus, Price Action/S&R e Reference Map (livelli multi-timeframe, sessioni, VWAP, Volume/Market Profile), poi Wyckoff, ICT/SMC/IPDA, CRT e gli altri domini.
- Limiti: tassonomia iniziale non equivale a inventario verificato degli 86 PDF; nessuna definizione è dichiarata universale o validata. VWAP/Volume Profile e livelli istituzionali non sono ancora implementati come registry condiviso.
- Nessuna modifica runtime; nessun adapter; test scritti ma non eseguiti; nessuna Actions/CI, replay, backtest o ordine.
- Commit: catalogo `a75a10b2df4154d1b50dad01641ae1248a988761`; docs17 `6d24db00f54ce5c401c1257de7b99fc0ca92aefe`; docs05 `3d202b75b268fbe39fb4aef1e515f0f0c58577b7`; docs11 `36c87dc46b92d18e8a1e630927c4391c7d85688c`.
- Stato: ampliamento del perimetro documentato; il catalogo richiede ancora estrazione e verifica contro fonti/corpus. Gate implementativo resta NON CHIUSO.


## 2026-11-23 — Specifica Price Action e Reference Map

- Creato `docs/20_PRICE_ACTION_REFERENCE_MAP.md` come approfondimento funzionale del catalogo generale.
- Formalizzate le classi PointLevel, ZoneReference, RangeReference, BenchmarkReference e ClusterReference; categorie Price Action/S&R, period/session, Opening Range/Initial Balance, VWAP, Volume/Market Profile, futures/options/positioning references.
- Definite interazioni atomiche prezzo-reference, lifecycle distinti, confluence/anti-double-counting, dimensioni descrittive della qualità S/R, output MIE e requisiti separati XAUUSD/Nasdaq CFD.
- Chiarito che “livello istituzionale” richiede una fonte/benchmark verificabile e che CFD tick volume non equivale a volume exchange.
- Collegati docs/19 e docs/17 §35. Documento funzionale, non implementazione.
- Nessuna modifica runtime, nessun adapter; test non scritti per questa specifica e nessun test eseguito.
- Commit: docs/20 `9082bdf23b2e8fcd58d7308faa8ed93a39786400`; docs/19 link `20515dd9c0e7a19ca0cd00802ac3224b8e954569`; docs/17 §35 `05fc21791bc419b75af78e33ad0ddf54267f2da5`.
- Prossimo passo: confronto delle definizioni Price Action/S&R presenti nelle fonti del corpus e costruzione della matrice fonte→definizione→variante→prerequisiti→invalidazione; poi dettaglio VWAP/Profile e i livelli per strumento/feed.


## 2026-11-23 — Inventario corpus 86 PDF e prima estrazione source-backed

- Verificata la Libreria personale: 87 PDF totali, 84 nella cartella `/TRADING 📈/` e 3 nella root. Escluso il PDF EdilMotion, restano 86 PDF candidati al corpus trading, coerenti con il conteggio concordato.
- Creato `docs/21_INVENTARIO_CORPUS_86_PDF.md` con 86 righe Source ID, nome e percorso; famiglia candidata basata sul titolo; stato iniziale UNREVIEWED; possibili duplicati/parti da verificare. Nessun hash o page count è stato dichiarato come calcolato.
- Eseguita ricerca semantica nella Libreria e lettura selettiva di fonti PA, Wyckoff, ICT/SMC, CRT e Wyckoff volume references.
- Creato `docs/22_ANALISI_FONTI_PRICE_ACTION_WYCKOFF_ICT_CRT.md` con riferimenti documento/pagina, estratti preliminari, varianti, differenze, limiti e decisioni architetturali.
- Evidenze iniziali: Price Action usa swing pivots e aree S/R; Wyckoff descrive linee orizzontali, role reversal, trendline e range ma avverte che gli schematics sono ideali e che non ogni range è accumulation/distribution; una fonte CRT presenta una specifica variante a tre candele con tempo/HTF POI; il glossario ICT contiene molti acronimi da formalizzare; una fonte Wyckoff tratta VPOC/VWAP/HVN/LVN/VAH/VAL ma le affermazioni su magnetismo/ordini pendenti restano claim attribuiti, non fatti universali.
- Aggiornati docs/19, docs/20, docs/05, docs/11 e docs/17 §36 per collegare l'inventario e la prima estrazione.
- Nessuna modifica runtime o adapter. Nessun test eseguito. La lettura integrale degli 86 PDF, deduplica/hash, OCR e schede source-backed complete restano da fare.
- Commit: docs/21 `5fe68c170234bfd701584b23321e5a1ff8d49def`; docs/22 `62229ca4469af744c3cc01c9b04cef4f80e59d40`; altri aggiornamenti documentali da verificare nei commit successivi.
- Prossimo passo: completare PA/S&R (Murphy, Price Action, Wyckoff classico) e Reference Map; dettagliare VWAP/Profile; parallelamente formalizzare Wyckoff, ICT/SMC e CRT con confronto multi-fonte. Poi ampliare la ricerca alle metodologie ancora non nominate. Non riprendere una sequenza esclusiva di test FVG.


## 2026-11-23 — Approfondimento page-level Price Action e Wyckoff

- Estesa la lettura diretta di `How To Trade Price Action.pdf` alle pp.126–134 (libro pp.117–125): round numbers, 52-week high/low, moving-average S/R, Fibonacci retracement, role reversal, livelli HTF, prior-session extremes, trendline/channel e range channels.
- Estesa la lettura diretta di `the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.pdf` alle pp.24–35 e 37–44: support/resistance da pivot, linee-asse, trendline, canali, breakout non conclusivo, range neutrale, schematics flessibili e varianti accumulation/distribution.
- Letto `IL METODO DI RICHARD WYCKOFF (1873-1934).pdf` pp.8–11: varianti senza eventi classici, ruolo di Phase C e requisiti di evidenza per classificare un range.
- Aggiornato docs/22 con classi reference aggiuntive e decisioni/test futuri derivati dalle fonti.
- Nessun runtime/adapter modificato; nessun test scritto o eseguito in questa tranche.
- Prossimo: completare i capitoli Price Action/S&R, approfondire VWAP/Profile/auction e poi Wyckoff schematics; procedere al confronto ICT/SMC e CRT tra tutte le fonti pertinenti.


## 2026-11-23 — CRT variants e tassonomia SMC Order Block

- Letto `ilide.info-basic-of-crt-pr...` pp.57–72: CRT 3-candle con HTF liquidity/PD Array, range candle, purge della seconda candela, rejection/body-close constraint, time confluence e DOL; la stessa fonte elenca cinque sottotipi CRT (3C, 2C aggressive, multi-candle, inside-bar, third-candle purge/revert).
- Letto `Smart Money Concept, 4.0 Pro...` pp.152–165, 177–178 e 208–209: OB classico, breaker, primary-impulse OB, micro-range OB, validation con imbalance/non-mitigated, POI composito OB/FVG/liquidity/congestion.
- Aggiornato docs/22 con methodology IDs candidati e requisiti distinti. Le definizioni restano attribuite agli autori; non sono regole universali o validate.
- Nessuna modifica runtime/adapter; nessun test scritto/eseguito in questa tranche.
- Prossimo: confrontare i 4 PDF CRT, più fonti ICT/SMC e i testi Price Action/S&R; completare la matrice delle varianti prima di implementare.


## 2026-11-23 — Matrice comparativa Price Action / Wyckoff / ICT-SMC / CRT

- Obiettivo: trasformare le prime evidenze source-backed in un confronto metodologico senza appiattire le definizioni.
- Fonti consultate in questa tranche: How To Trade Price Action PDF pp.114–134; Wyckoff in Depth pp.24–35 e 37–44; Il metodo di Richard Wyckoff pp.8–11; Smart Money Concept 4.0 Pro pp.152–165, 177–178 e 208–209; Basic of CRT pp.57–72. I riferimenti sono attribuiti ai documenti in docs/22 e docs/23.
- Creato docs/23_MATRICE_COMPARATIVA_PRICE_ACTION_METODOLOGIE.md: matrice di reference/range, eventi/sequenze, definizioni source-specific, primitive condivisibili, semantiche non equivalenti, contratto dell'evento e regole anti-double-counting.
- Aggiornati README, docs/19, docs/20 e docs/22 con i collegamenti e il ruolo della matrice.
- Decisione: condividere geometria ed eventi grezzi; mantenere interpretazioni, prerequisiti, sequenze, invalidazioni e versioni metodologiche separate. Un wick oltre un minimo non diventa automaticamente Spring, liquidity raid o CRT purge.
- Stato: matrice documentale preliminare; fonti del corpus ancora da completare; nessuna validazione empirica.
- Verifiche: commit di creazione docs/23 = 5167812b777493685c0ab2674e5e10f43a35f9cd. Nessuna modifica runtime/adapter; nessun test scritto o eseguito.
- Prossimo passo: completare le fonti Price Action/S&R (Murphy, Defendi, Nison, Ross e testi dedicati), poi aggiornare la matrice con differenze, prerequisiti, invalidazioni e controesempi verificati.


## 2026-11-23 — Correzione riferimenti pagina Price Action

- Durante la verifica della matrice docs/23 è stata uniformata la distinzione tra indice pagina PDF e numerazione stampata nel libro How To Trade Price Action.
- I riferimenti della sezione S/R ora indicano le pagine PDF 123–134 e, tra parentesi, le pagine libro 114–125; market bias PDF pp.114–117 (libro pp.105–108).
- Commit di correzione docs/23: 877f4f90351d984f7c87b6dae927a54b95326f89.
- Nessun cambiamento di interpretazione, runtime, adapter o test.


## 2026-11-23 — Estensione Price Action source-backed con G. Defendi

- Recuperata e letta direttamente la fonte Library G. Defendi, L'analisi tecnica e i mercati finanziari, PDF pp.101–129.
- Nuovo Source ID: SRC-PA-02. Le pagine trattano S/R statici/dinamici, volume durante formazione e test, otto casistiche volumetriche, trendline/canali/return line, breakout e pullback.
- Integrati docs/22 §17 e docs/23 con la comparazione della seconda fonte Price Action.
- Aggiornato docs/21 §10 con i Library IDs e gli stati parziali di SRC-PA-01 e SRC-PA-02. Hash SHA-256 non calcolati; nessuna fonte dichiarata REVIEWED/VERIFIED.
- Decisione: le inferenze di Defendi su apertura/chiusura di posizioni e pressione compratori/venditori restano interpretazioni source-specific; volume aggregato non prova aggressor side né identità degli operatori.
- Commit: docs/23 3681183270254954c29d75b300feed006350f95f; docs/22 054ea55bbeb9356305cd92369d20178aeeedd2cc; docs/21 543276a2aa58c31f00de2e379bcd5e33ba411abf.
- Nessuna modifica runtime/adapter; nessun test scritto o eseguito.


## Nota di perimetro audit Markdown — 23 novembre 2026

La lettura incrociata dei documenti operativi centrali e delle sezioni rilevanti per la milestone (README, Master Architecture, MIE, KME, Blueprint, Operating Intelligence, contratto MIE, catalogo, Reference Map, inventario e analisi fonti) è stata avviata e utilizzata per la matrice docs/23. Non dichiarare completato l'audit integrale di ogni file Markdown del repository: i documenti archivistici SOURCE 00–10 e il pacchetto integrale richiedono ancora una lettura sistematica e un controllo di coerenza con i documenti operativi correnti.


## 2026-11-23 — Price Action: seconda fonte S/R — Steve Nison

- Ricerca Library ha identificato il testo interno come Steve Nison, Japanese Candlestick Charting Techniques (1991), file ultimatecandlestickbible.pdf, Library ID libfile_80534675c3f88191bc91b758f0a46a8d.
- Evidenze recuperate: pagine stampate 185–193 (trendline da almeno due reaction lows/highs; forza della linea associata a test riusciti, volume e durata); pp.201–207 (change of polarity e ruolo di numero test e volume/open interest).
- Aggiornati docs/22 §18, docs/23 §2/4/6 e docs/21 §11; docs/20 collega le implicazioni al contratto Reference Map.
- Limiti: paginazione PDF e figure non verificate; esiste un altro file Library Nison dal titolo simile, non dichiarato duplicato senza hash/confronto. Fonte parziale, non REVIEWED/VERIFIED.
- Decisione: test count, durata, volume e open interest sono feature separate; niente score arbitrario. Change of polarity richiede lifecycle e osservazioni successive, non flip al primo break.
- Commit docs/23 24ca470030f1c9905bb8ae7c6e145d80412ebd48; docs/22 1461d857d626cc52268b3a9c1ee5afc743a5fb3d; docs/21 68145cdbaf6bb3195f1284fed904204354646fa4; docs/20 a6013f8520c61bb30e73b15ac69973a18d41944b.
- Nessuna modifica runtime/adapter; nessun test scritto o eseguito.

## 2026-11-23 — Estensione istituzionale della Market Intelligence

- Creata docs/24_INSTITUTIONAL_MARKET_STRUCTURE_POSITIONING_EXECUTION.md: framework istituzionale su partecipanti/mandati, microstruttura, inventory e hedging, opzioni/dealer positioning, futures/COT, execution benchmark, macro/intermarket, data tiers e point-in-time.
- Consultate fonti Library: Defendi, L'analisi tecnica e i mercati finanziari, PDF pp.293–299 e 332–337; I consigli dei grandi trader, PDF pp.263–266; estratto preliminare su VWAP da Advanced Techniques in Day Trading.
- Registrate le fonti in docs/21 e le evidenze in docs/22 §19; aggiornati docs/19 (tassonomia), docs/20 (Institutional Reference & Benchmark Map) e docs/23 §8 (confronto tra pattern e lettura istituzionale).
- Decisioni: “istituzionale” non equivale a “smart money”; COT è ritardato e specifico per report/mercato; OI non è direzionale; options OI non rivela da solo il segno dealer gamma; VWAP è anche execution benchmark ma non prova presenza o intenzione istituzionale; correlazioni intermarket sono condizionate dal regime.
- Limiti: le fonti sono estratti parziali; nessuna review completa o validazione empirica. Nessun provider o feed L2/L3/options flow è stato assunto disponibile.
- Commit docs/24: 7364b44fd51aa362711c95c7c088f26c91f4052b; docs/19: 0b25afa260136433edbd978550e1775a7607cf4e; docs/20: 9192b4b6f0fc167bd99d52ba11e6f0458ce33e56; docs/21: e8a71fb5134185d6a47e24e8953c73be1b851b65; docs/22: e74f38eadb2976a9853dfa7a7daa4bf8142f595c; docs/23: f2b0f0e265c4aaa3fec1d602d182eb001531b311.
- Nessuna modifica runtime/adapter; nessun test eseguito; nessuna GitHub Actions/CI avviata; nessun ordine o deployment.

## 2026-11-23 — Data capability audit MT5 e fonti istituzionali ufficiali

- Creato docs/25_DATA_CAPABILITY_MATRIX_MT5_BROKER_INSTITUTIONAL.md: capacità API vs disponibilità broker, semantica dei feed, DOM, MBO, aggressor flow, OI, futures, opzioni, COT, VWAP/Profile e checklist di verifica read-only.
- Verificata documentazione ufficiale MetaQuotes: Python API include copy_rates/copy_ticks, symbol_info, market_book_add/get/release. Il DOM è broker/feed-dependent; snapshot book non equivale a MBO, exchange consolidated depth o identity/intent.
- Verificate fonti CFTC: Disaggregated COT per commodity fisiche e TFF per financial futures hanno tassonomie differenti. L'OI long aggregato è uguale allo short aggregato; nel combined report le opzioni sono espresse in futures-equivalent via delta factors.
- Correzione temporale importante: CFTC release schedule descrive pubblicazione tipica venerdì 15:30 ET su dati del martedì, ma il comunicato 9316-26 (27 ottobre 2026) annuncia piano semi-settimanale entro fine anno per dati lunedì/mercoledì con rollout riferito ai mercati agricoli. Non generalizzare il piano ai TFF finanziari/metalli senza conferma ufficiale.
- Verificati i riferimenti CME: GC 100 oz, MGC 10 oz; NQ $20 × Nasdaq-100, tick 0.25. CFD broker resta strumento separato.
- Aggiornati docs/24 (tassonomie COT e capability), docs/19 (link matrix), docs/17 §38 (capability contract), README (nuovi documenti) e handoff.
- Commit docs/25: a3a577ec9b3c14765b1ae2e886c2d27f09e78496; docs/24: 433f78c626c9b7736f8870acd268ebf1ba588eba; docs/19: ceccc841ebe2d8e00bc8e32bf18d6c118481a876; docs/17: 46dceed01a81a19f10e22fa3f809617a7bac0e79; README: bee4155188abbe7a5071436dd4e2c507733e7176.
- Nessun accesso al terminale broker in questa fase, quindi nessuna capability reale è stata dichiarata AVAILABLE_VERIFIED. Nessun runtime/adapter, test, CI/Actions, ordine o deployment.

### Tranche documentale — Microstruttura ed execution istituzionale

- Creato docs/26_MICROSTRUCTURE_AND_INSTITUTIONAL_EXECUTION_RESEARCH.md: distinzione market structure/microstructure; tassonomia quote, spread, depth, order flow, imbalance, resiliency, absorption e adverse selection; misure Amihud/Kyle; cautela su VPIN; execution VWAP/TWAP/POV, arrival price e implementation shortfall; execution quality ledger; capability L0–L6; mapping specifico XAUUSD/Nasdaq; anti-double-counting e piano di validazione futuro.
- Fonti consultate: BIS su struttura OTC/internalizzazione FX; FCA su ruolo HFT/dealer nel mercato FX; CME su limiti della depth isolata; SEC su execution quality; ricerca accademica su liquidità FX e limiti VPIN.
- Aggiornati docs/17 §39, docs/19, docs/24 §14 e README con collegamenti e vincoli coerenti.
- Distinzione fondamentale: market structure descrive prezzo/asta; market microstructure descrive meccanica di quote, ordini, trade e matching. OHLC non dimostra order flow, absorption o intenzione istituzionale.
- Nessuna capability broker verificata in questa tranche; nessuna soglia operativa, provider, strategia o edge approvato.
- Nessuna modifica runtime/adapter, test eseguito, CI/Actions, ordine o deployment. Gate docs/17 pre-adapter ancora aperto.

### Tranche documentale — Dealer positioning, opzioni, auction e price discovery

- Creato docs/27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md: ruoli dealer/market maker/HFT, internalizzazione OTC FX, OI e limiti di attribuzione, livelli positioning P0–P4, GEX/DEX/gamma flip come stime model-based, gamma/vanna/charm hedging condizionale, 0DTE, futures/OTC price discovery, Nasdaq Opening/Closing Cross e NOII, data contract, Router, anti-double-counting e validazione futura.
- Fonti: BIS Triennial 2025 e internalizzazione FX; FCA OP63 su HFT/dealer e price discovery FX; Cboe analisi SPX 0DTE; Harris & Shafer su determinanti OI; Nasdaq Trader su Opening/Closing Cross e NOII; CME su price discovery e MBP book.
- Regola: OI aggregato non identifica dealer side; GEX/DEX/gamma flip sono stime dipendenti da assunzioni, non inventory ufficiale. Dealer hedging è scenario condizionale e può avvenire su strumenti diversi.
- Aste e NOII sono feed specifici di venue, non automaticamente disponibili via MT5/CFD. OTC FX/metalli sono frammentati e possono includere internalizzazione non visibile.
- Aggiornati docs/17 §40, docs/19, docs/24 §15, docs/26 §14, README e handoff.
- Nessuna capability options/NOII/dealer inventory verificata; nessun provider scelto, nessun edge/strategia dichiarato. Nessun runtime/adapter, test, CI/Actions, ordine o deployment. Gate docs/17 pre-adapter resta aperto.

### Tranche documentale — Institutional positioning, capital flows e intermarket

- Creato docs/28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md: COT taxonomy e release lag, categorie CFTC, OI/spreading, point-in-time/backcasting caveats, metriche candidate, distinzione position/flow/funding/hedging, ETF/fund/official flows, leverage/repo/basis, intermarket XAUUSD/Nasdaq, regime-conditional relationships, Market Profile TPO vs volume-at-price, anti-double-counting e validazione.
- Fonti ufficiali: CFTC COT/Disaggregated/TFF explanatory notes; Federal Reserve 2026 su Treasury hedge-fund exposures e leverage; IMF GFSR October 2026; BIS CGFS Paper 71; Nasdaq Cross/NOII. Corpus Library: Defendi (COT), Ultimate Candlestick Bible (Market Profile), Wyckoff Methodology in Depth (VP/VWAP), documento Operating Intelligence/Intermarket del progetto.
- Correzione: “Commercial contrarian” e “Managed Money trend follower” sono euristiche didattiche, non classificazioni direzionali CFTC. Le categorie riflettono business purpose prevalente; la CFTC non conosce le motivazioni specifiche di ogni posizione. COT è snapshot del martedì pubblicato generalmente venerdì; point-in-time al release timestamp. Le classificazioni storiche Disaggregated sono soggette a backcasting.
- Distinti stock di posizioni, flussi transazionali, funding, hedging e liquidity. Non interpretare aumento AUM come inflow né short futures come direzionale senza analisi delle gambe cash/derivative/funding.
- Aggiornati docs/17 §41, docs/19, docs/26 §15, docs/27 §13, README e handoff.
- Nessun provider flows/prime brokerage/dealer inventory scelto; nessuna relazione intermarket dichiarata causale/stabile; nessun edge. Nessun runtime/adapter, test, CI/Actions, ordine o deployment. Gate docs/17 pre-adapter aperto.

### Tranche documentale — Auction Market Theory e Market Profile

- Creato docs/29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md: TPO vs volume-at-price, POC/VA namespace, session comparability, balance/imbalance, acceptance/rejection, Initial Balance/range extension, responsive/initiative, day types, composite profile, VWAP separation, Nasdaq NOII, mapping GC/XAUUSD e NQ/Nasdaq, data contract, Router, anti-double-counting e piano di validazione.
- Fonti ufficiali/accademiche: CME volume semantics; Nasdaq Opening/Closing Cross e rulebook/NOII; Biais-Glosten-Spatt; Madhavan; Budish-Cramton-Shim. Corpus Library: CBOT Market Profile guide, Dalton, Ultimate Candlestick Bible, Wyckoff Methodology in Depth.
- Distinzione fondamentale: TPO conta periodi/tempo a prezzo; Volume Profile aggrega contratti/volume per prezzo. POC/VAH/VAL devono dichiarare namespace. 70% è convenzione, algoritmo e tie-break devono essere versionati. Tick volume CFD non è exchange volume.
- Acceptance/rejection richiedono tempo, volume/TPO, penetration, retest e follow-through; non sono sinonimi di wick/close, sweep, spring o upthrust. Responsive/initiative restano interpretazioni, non osservazioni di identità istituzionale.
- Separati continuous auction, Market Profile e call auction formale. Nasdaq NOII è venue-specific, subscription data e non è feed NQ/CFD né order flow consolidato.
- Aggiornati docs/17 §42, docs/19, docs/20, docs/24 §16, docs/26 §16, docs/27 §14, README e handoff.
- Nessuna capability broker/feed verificata, nessun profilo/soglia approvata, nessun edge. Nessun runtime/adapter, test, CI/Actions, ordine o deployment. Gate docs/17 pre-adapter aperto.

### Tranche documentale — Financial plumbing, Fed, Treasury supply e options expiry

- Creato docs/30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md: Fed policy vs balance sheet vs implementation; reserves/TGA/ON RRP/SRF/repo; Treasury supply e auction lifecycle; dealer balance-sheet capacity; options contract/expiry taxonomy, AM/PM, exercise/assignment, Greeks, hedge demand, 0DTE evidence non univoca; event-calendar confluence; meccanismi non-classici; mapping XAUUSD/GC e Nasdaq/NQ; causal graph e falsificazione.
- Fonti Fed: Repo Markets and Fed Balance Sheet (26 Aug 2026), Beyond Reserves (June 2026), Treasury Issuance and Dealer Balance Sheets (30 Oct 2026), Central Bank Balance-Sheet Trilemma, NY Fed implementation, Decomposing Hedge Funds' Treasury Exposures. Fonti Treasury: Quarterly Refunding e buybacks. Opzioni: Cboe 0DTE papers, Adams et al. working paper SSRN, Elms working paper SSRN, CME AM/PM expiry.
- Risultato da contestualizzare: Fed Aug 2026 stima associazioni tra emissioni/dealer holdings e repo spreads nel proprio modello; non è un segnale diretto XAU/NQ. Fed Oct 2026 documenta aumento medio dei dealer balance sheet di circa 21 centesimi per dollaro emesso nel campione, con componente financing e inventory distinta.
- Evidenze 0DTE non univoche: Cboe stima net gamma hedge flows modesti rispetto a SPX liquidity nel proprio dataset; paper SSRN 2026 trova possibile volatility dampening in SPX; altro SSRN segnala assenza di pinning nel campione 2016–25. Nessuno è regola universale, e i working papers non sono peer-reviewed.
- Aggiornati docs/17 §43, docs/19, docs/24 §17, docs/27 §15, docs/28 §14, README e handoff.
- Nessun composite liquidity score, gamma feed o dealer inventory provider approvato; nessuna causalità/edge dichiarato. Nessun runtime/adapter, test, CI/Actions, ordine o deployment. Gate docs/17 pre-adapter aperto.


## 2026-11-23 — Knowledge Acquisition & Research Library (docs/31)

- Obiettivo: colmare il gap tra catalogo delle metodologie e conoscenza realmente acquisita, verificata, persistente e interrogabile dal sistema.
- Creato `docs/31_KNOWLEDGE_ACQUISITION_RESEARCH_LIBRARY_EVIDENCE_GROUNDED_INTELLIGENCE.md`.
- Architettura definita: corpus tecnico (86 PDF) e corpus istituzionale specialistico; Source Registry; pipeline discover/acquire/extract/coverage/review/publish; Knowledge Records; Evidence Ledger; Knowledge Graph; retrieval ibrido; ricerca source-backed; trasferibilità XAUUSD/Nasdaq; memoria empirica versionata.
- Distinzione epistemica obbligatoria: OBSERVED, SOURCE_CLAIM, DERIVED, ESTIMATED, INFERRED, HYPOTHESIS, NARRATIVE e UNKNOWN. Il bot deve poter restituire KNOWLEDGE_GAP, DATA_GAP e NOT_TRANSFERABLE.
- Precisazione: gli 86 PDF sono censiti ma non integralmente studiati; la review page-level è parziale. Le fonti seed docs/24–30 non equivalgono ancora a una Research Library istituzionale completa.
- Aggiornati README e docs/17 §44 con il nuovo requisito trasversale.
- Commit docs/31: `5f2645545d50cfe3017cbe776995ca3da077938f`; README: `bb59f50f7f9dd17de321c3a327dd840c79e0f0a5`; docs/17: `7b3707062bc9d772a0272cf363ccb859ae3abff7`.
- Non eseguiti: ingestion/OCR/indexing, studio integrale PDF, test, CI/Actions, runtime/adapter, backtest, ordini o deployment.
- Stato finale: architettura concettuale pubblicata; gate documentale e gate pre-adapter docs/17 restano aperti.
- Prossimo passo: progettare Source Registry unificato e piano di studio page-level del corpus 86 PDF, parallelamente al registro bibliografico istituzionale per docs/24–30; poi matrice integrata dei meccanismi causali e ipotesi falsificabili per XAUUSD/NQ.


## 2026-11-23 — Research Acquisition Roadmap e bibliografia seed (docs/32)

- Obiettivo: risolvere la dipendenza impropria dall'utente per individuazione e fornitura di libri/paper mancanti.
- Creato `docs/32_RESEARCH_ACQUISITION_ROADMAP_CURATED_SOURCE_BIBLIOGRAPHY.md`: piano autonomo di ricerca per nove domini (Price Action, Wyckoff, ICT/SMC/CRT, AMT/Profile/VWAP, microstruttura/execution, dealer/options/expiry, Fed/Treasury/repo, positioning/COT/flows, macro/intermarket).
- Definita gerarchia fonti, priorità P0–P3, Research Gap Register, policy copyright/accesso e criteri per acquisizione/review.
- Fonti seed individuate: Fed (Treasury issuance/dealer balance sheets; repo/balance sheet; dealer constraints; collateral reuse), BIS Working Paper 1138, NY Fed Staff Report 1070, CFTC COT methodology, CME Options Greeks/contract/expiry, survey accademica fixed-income microstructure.
- Le fonti sono identificate, non dichiarate tutte acquisite o lette integralmente. Bibliografia seed non è corpus assimilato.
- Commit docs/32: `1e658cb482ed10a4a78fb3cdcbbac4d5e5479f8a`.
- Prossimo passo: Source Registry unificato e Research Gap Register con stato e priorità per ogni domanda; proseguire con la matrice causale XAUUSD/NQ. Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## 2026-11-23 — Source Registry & Research Gap Register (docs/33)

- Creato `docs/33_SOURCE_REGISTRY_AND_RESEARCH_GAP_REGISTER.md`.
- Definiti Source ID stabili, metadati obbligatori e stati indipendenti per acquisizione, integrità/hash, estrazione, review e lifecycle.
- Inseriti seed istituzionali Fed, NY Fed, BIS, CME, CFTC, Cboe e survey fixed-income con stato prudenziale DISCOVERED; identificati anche gap bibliografici da riconciliare prima di promuovere i record.
- Creato Research Gap Register per tutti i domini A–I: 23 gap su definizioni PA, Wyckoff, ICT/SMC/CRT, AMT/Profile/VWAP, microstruttura/execution, opzioni/dealer/expiry, Fed/Treasury/funding, positioning/COT/flows e macro/intermarket.
- Assegnate priorità P0–P3, decisioni dipendenti, dati richiesti, fonti candidate e criteri di chiusura. Nessun gap è dichiarato chiuso; i riferimenti identificati non equivalgono a fonti acquisite o studiate.
- Commit docs/33: `684c9fc1d546a7f2828f38b9b9a364bc71bfd25a`.
- Non eseguiti: acquisizione locale, hashing, OCR, review page-level, test, CI/Actions, runtime/adapter, backtest, ordini o deployment.
- Stato: registro iniziale pubblicato; gate docs/17 pre-adapter aperto.
- Prossimo passo: riconciliare individualmente gli 86 PDF di docs/21 e verificare locator/versioni dei seed istituzionali; poi affrontare i gap P0 con dossier source-backed e controevidenze.


## 2026-11-23 — Riconciliazione metadata-only del corpus 86 PDF (docs/34)

- Riletto e parsato `docs/21_INVENTARIO_CORPUS_86_PDF.md`, limitando il conteggio alle righe canoniche `SRC-001`…`SRC-086` (escluse le tabelle di estrazioni successive con ID differenti).
- Verificati 86 record, 86 ID univoci e nessuna lacuna nella sequenza SRC-001…SRC-086.
- Creato `docs/34_RICONCILIAZIONE_CORPUS_86_PDF.md` con la matrice completa di filename, percorso inventariato, famiglia candidata, stato originario e Library ID esplicitamente riportati.
- Riconciliati come riferimenti Library espliciti 5 record già citati in docs/21 (SRC-005, SRC-022, SRC-024, SRC-025, SRC-084); non significa che gli altri file non siano accessibili, ma che il documento consultato non riporta un collegamento individuale per essi.
- Evidenziati gruppi candidati a duplicato/versione senza unire file: SRC-018/019, SRC-068/069/070, SRC-074/075 e altri possibili casi.
- Corretto il perimetro di parsing: le righe SRC-PA/SRC-MKT/SRC-EXEC delle sezioni successive non sono ulteriori PDF e non vanno conteggiate nei 86.
- Commit docs/34: `63fe3312a180babb35ab05ec935cb91e986219a8` (prima bozza `002d32c1505ac5dbe84ce21fc093f297c7a0533f` sostituita da versione corretta).
- Non eseguiti: accesso/download dei PDF, hash, page count, deduplicazione binaria, OCR, nuove review, test, CI/Actions, runtime/adapter, backtest, ordini o deployment.
- Stato: riconciliazione dell'inventario metadata-only completata; acquisizione e studio restano aperti. Gate docs/17 pre-adapter aperto.


## 2026-11-23 — Review source-backed SRC-024 (Galen Woods, docs/35)

- Recuperata la fonte originale in Library: `How To Trade Price Action.pdf`, Library ID `libfile_0fb99a745d808191926f5d5dbdc62af4`, versione 1, 6,708,431 bytes, 143 pagine; titolo/autore dichiarati nel documento: *How to Trade with Price Action*, Galen Woods, copyright 2014, First Edition October 2014.
- Letto il testo delle pagine PDF 2–50; precedente review parziale pp.114–134 già annotata in docs/21. Non dichiarata review completa; figure non sottoposte a visual audit sistematico.
- Creato `docs/35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md` con mappa claim→pagina, traduzione in primitive/eventi, limiti e gap.
- Evidenza utile: la fonte stessa mette in guardia dal fissarsi sui nomi dei pattern e insiste su contesto, test di livelli e fallimento delle aspettative. PA comprende chart/bar/candlestick patterns, swing, S/R, trendline/channel e combinazioni con volume/indicatori.
- Salvaguardia epistemica: wick non è misura diretta di aggressor side; “trapped traders” è narrativa attribuita, non osservazione; reversal/pin/three-bar patterns non sono automaticamente Spring, ICT sweep/MSS o CRT. Non contare pattern sovrapposti come evidenze indipendenti.
- Commit docs/35: `d3710db7d7651e95b2afce4101112041e14325b7`.
- Non eseguiti: download binario/hash, visual review delle figure, review completa del libro, test pattern, backtest, CI/Actions o runtime/adapter.
- Prossimo passo: continuare la lettura page-level di SRC-024 e confrontare le definizioni con Murphy/Defendi/Nison e con le fonti Wyckoff/ICT/CRT; aggiornare docs/20/22/23 solo quando le definizioni sono effettivamente confrontate.


## 2026-11-23 — Completamento review testuale SRC-024 Galen Woods

- Repository verificato su branch main; la tranche ha ripreso il dossier docs/35 esistente senza duplicarlo.
- Recuperata dalla Library la versione 1 di How To Trade Price Action.pdf (SRC-024; 143 pagine; 6,708,431 bytes; Library ID libfile_0fb99a745d808191926f5d5dbdc62af4).
- Letta la tranche PDF pp.51–80 e pp.81–110, quindi pp.111–143. Insieme alla tranche precedente pp.2–50, la copertura testuale documentata arriva ora a pp.2–143. Le pp.114–134 erano inoltre già segnalate in docs/21 come lette in una tranche precedente.
- Esteso docs/35 con tassonomia di bar patterns, candlestick e chart patterns; separazione pattern/strategia; market bias; S/R multi-origine; canali; trading records e distinzione ex-ante/ex-post.
- Risultato metodologico: un pattern è soltanto un componente del setup; la strategia deve specificare contesto, trigger, rischio/invalidazione ed exit. I livelli S/R devono conservare la loro origine (swing, congestion, round number, calcolato, Fibonacci, HTF, sessione) e non essere trattati come ordini osservati.
- Stato prudenziale: review testuale pp.2–143 completata; visual review delle figure non sistematica; nessuna validazione empirica o prova di edge. Le narrazioni trapped traders restano attribuite all'autore e non osservazioni dirette.
- Commit dossier: 6d47b1cb3ba57a6ee47e646d61129e5212afa59e. README, Registro e Handoff aggiornati nella tranche corrente.
- Vincoli invariati: nessun runtime/adapter, test, CI/Actions, backtest, ordine o deployment; gate pre-adapter docs/17 aperto.
- Prossimo passo: confrontare le definizioni source-specific con gli altri testi PA/S&R disponibili in Library e procedere in parallelo sui dossier Wyckoff e ICT/SMC/CRT.


## 2026-11-23 — Avvio review comparativa Defendi, Nison e Wyckoff (docs/36)

- Individuate nella Library tre fonti originali già disponibili: Gianluca Defendi, L'analisi tecnica e i mercati finanziari (477 pp.; Library ID libfile_604036d8ff1081919103de6398a79ed5); Steve Nison, Japanese Candlestick Charting Techniques (316 pp.; Library ID libfile_80534675c3f88191bc91b758f0a46a8d); Rubén Villahermosa Chaves, The Wyckoff Methodology in Depth (248 pp.; Library ID libfile_5f7404cdf660819180a208173e981f35).
- Lettura iniziale: Defendi PDF pp.2–18; Nison pp.1–18 (estrazione della p.15 non restituita); Villahermosa pp.2–18. Le letture sono parziali e non costituiscono review completa.
- Creato docs/36_DOSSIER_COMPARATIVO_FONTI_DEFENDI_NISON_WYCKOFF.md con metadati, mappa dei temi, prime evidenze, limiti epistemici e piano di lettura.
- Defendi offre un ponte documentale tra grafici/PA, analisi volumetrica, breadth, VIX, OI, COT, sentiment, valutazione trading system e intermarket/macro; l'indice non è stato scambiato per contenuto studiato.
- Villahermosa descrive onde, trend/range, accumulazione/distribuzione e fasi multi-timeframe; le affermazioni su operatori professionali e loro intenzioni sono classificate come SOURCE_CLAIM/HYPOTHESIS, non osservazioni dirette.
- Nison è stato identificato come fonte specialistica candlestick; le regole dei pattern non sono ancora state estratte in dettaglio.
- Nessun Source ID canonico è stato assegnato ai tre record: gli alias nel dossier sono provvisori fino alla riconciliazione con docs/33.
- Nessun test, CI/Actions, backtest, runtime/adapter, ordine o deployment; gate docs/17 aperto.
- Commit docs/36: fabb06862b49b516554a68759bd07859ddb399c6.


## 2026-11-23 — Seconda tranche comparativa Defendi/Nison/Wyckoff

- Esteso docs/36 con review page-level: Defendi PDF pp.19–45; Nison pp.19–40; Villahermosa/Wyckoff pp.19–45.
- Defendi: Dow, trend multi-grado, fasi cicliche, conferma indici/breadth, volume e introduzione Elliott/Fibonacci. Durate Dow vanno adattate; volume confirmation è claim da testare e richiede feed comparabile.
- Nison: candlestick OHLC, body/shadows, definizioni variabili, soggettività, limiti dei pattern e distinzione tra potenziale trend change e inversione effettiva. Segnale reversal non implica reverse.
- Villahermosa: trendline/canali, range classificabili anche come neutral/unclassified, schemi Wyckoff ideali ma variabili, eventi/fasi e varianti di Spring/UTAD. Spring non equivale a wick breach o sweep.
- Docs/36 specifica regole architetturali: pattern reversal -> POTENTIAL_TREND_CHANGE; range non classificato; eventi Wyckoff contestuali; definizioni versionate; provenance linee/canali; volume source-specific; Elliott separato.
- Review ancora parziale: Defendi pp.2–45/477; Nison pp.1–40/316; Villahermosa pp.2–45/248. Nessuna review visiva sistematica e nessuna validazione empirica.
- Nessun test, CI/Actions, backtest, runtime/adapter, ordine o deployment. Gate docs/17 aperto.
- Commit docs/36: 701eea70cb3edfa7f36883888b3d372568b0781a.


## 2026-11-23 — Terza tranche comparativa Defendi/Nison/Wyckoff

- Esteso docs/36 con lettura page-level: Defendi PDF pp.46–70, Nison pp.41–65, Villahermosa/Wyckoff pp.46–70.
- Defendi: Gann e rapporti prezzo/tempo; Fibonacci, AB=CD, Gartley e Three Drives; ciclo di mercato e analogie newtoniane. Gann richiede scala/normalizzazione esplicita; pattern armonici condividono swing e non sono evidenze indipendenti; analogie fisiche sono claim interpretativi, non leggi letterali.
- Nison: Hammer/Hanging Man e conferme; Engulfing, criteri e tolleranze. La geometria è misurabile, ma l'etichetta dipende da trend context e definizione versionata; la conferma successiva resta evento separato.
- Villahermosa: ordini passivi/aggressivi e ritiro liquidità; causa-effetto e Point & Figure; effort/result su candela, movimenti, onde e livelli. Distinte osservazioni microstrutturali da narrative su partecipazione professionale; book snapshot e volume aggregato non provano assorbimento/intento.
- Aggiunte regole di design su dipendenze condivise, feature geometriche continue, feed/venue/session provenance, mapping CFD/futures e validazione out-of-sample delle proiezioni.
- Stato review: Defendi pp.2–70/477, Nison pp.1–65/316, Villahermosa pp.2–70/248. Non completa; visual review non sistematica; nessuna validazione empirica o prova di edge.
- Commit docs/36: f5d78a719594367fa90634033eea6697e2a9391e.
- Nessun test, CI/Actions, backtest, runtime/adapter, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Quarta tranche comparativa Defendi/Nison/Wyckoff

- Esteso docs/36 con review page-level: Defendi PDF pp.71–90, Nison pp.66–85, Villahermosa/Wyckoff pp.71–90.
- Defendi: timeframe/session aggregation e OHLC; candlestick geometriche; Point & Figure, Kagi e introduzione Heikin Ashi. Parametri box/reversal sono versionati; trasformazioni derivate non sono evidenze indipendenti; Heikin Ashi non è prezzo eseguibile.
- Nison: Morning/Evening Star, Doji Stars, Abandoned Baby, Shooting Star e Inverted Hammer; gap, sessione, contesto e conferma sono parametri distinti. Le varianti non ideali non vanno generalizzate senza test.
- Villahermosa: accumulazione, reaccumulation, distribution, redistribution e avvio della tassonomia eventi. Spring/Upthrust non sono obbligatori; le attribuzioni a strong/weak hands e professional control restano source claims, non osservazioni dirette.
- Regole aggiunte: temporal data contract; dependency lineage tra OHLC/P&F/Kagi/Heikin Ashi; separazione warning/confirmation/invalidation; stati UNKNOWN/AMBIGUOUS per range non risolti.
- Stato review: Defendi pp.2–90/477, Nison pp.1–85/316, Villahermosa pp.2–90/248. Incompleta; visual review non sistematica; nessuna validazione empirica o edge.
- Commit docs/36: 6d175e2bd8755f9d988673639b13059d7ba7dffb.
- Nessun test, CI/Actions, backtest, runtime/adapter, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Quinta tranche comparativa Defendi/Nison/Wyckoff

- Docs/36 esteso con review page-level: Defendi PDF pp.91–110, Nison pp.86–105, Villahermosa/Wyckoff pp.91–110.
- Defendi: formula ricorsiva Heikin Ashi, trend e trendline, supporti/resistenze statici/dinamici e scenari volume-price. HA resta derivata e non eseguibile; trendline break non è inversione strutturale; volume aggregato non rivela nuove aperture/chiusure o aggressor identity.
- Nison: Inverted Hammer, Harami/Harami Cross, Tweezers Tops/Bottoms e introduzione Belt-Hold. Separati body geometry, shadows, gap, inside day, matching tolerance, context e confirmation.
- Villahermosa: Preliminary Stop/Support/Supply, Climax, Selling/Buying Climax e exhaustion. Eventi con lifecycle candidate/potential/confirmed; conferma tramite reazione/test successivi, non etichetta istantanea. Narrative su professional traders restano claim attribuiti.
- Stato cumulativo: Defendi pp.2–110/477, Nison pp.1–105/316, Villahermosa pp.2–110/248. Review incompleta, figure non verificate sistematicamente, nessuna validazione empirica/edge.
- Commit docs/36: 5a29565bba519d2d2e41c124006ad0551e7dd4c1.
- Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Sesta tranche comparativa Defendi/Nison/Wyckoff

- Docs/36 aggiornato con review page-level: Defendi PDF pp.111–130, Nison pp.106–125, Villahermosa/Wyckoff pp.111–130.
- Defendi: scenari volume-price su supporti/resistenze, canali, breakout, target geometrici, pullback e role reversal. Stop/short squeeze e nuove aperture non deducibili dal solo OHLCV.
- Nison: Belt-Hold, Upside-Gap Two Crows, Mat-Hold, Three Black Crows, Counterattack Lines, Three Mountains/Rivers e Buddha. Definizioni versionate; reversal non implica inversione direzionale.
- Wyckoff: Automatic Rally/Reaction, Secondary Test, Phase B, UA/UT e test su estremi. Separare action geometry da classificazione metodologica; mantenere ambiguity finché range non risolve.
- Stato cumulativo: Defendi pp.2–130/477, Nison pp.1–125/316, Villahermosa pp.2–130/248. Review incompleta, figure non verificate sistematicamente, nessuna validazione empirica/edge.
- Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Settima tranche comparativa Defendi/Nison/Wyckoff

- Docs/36 aggiornato: Defendi pp.131–150, Nison pp.126–145, Villahermosa/Wyckoff pp.131–150.
- Defendi: gap vs lap; breakaway/runaway/exhaustion gap; Head & Shoulders, Cup & Handle, doppi/tripli massimi/minimi. Gap dipende dal session calendar; pattern richiedono swing, neckline e soglie versionate.
- Nison: windows/gaps di continuazione e Gapping Side-by-side White Lines; non equivalgono automaticamente a FVG ICT o imbalance intraday.
- Wyckoff: No Demand/No Supply vs Secondary Test; Shakeout, Spring/Terminal Shakeout, Ordinary Shakeout e avvio UTAD. Spring/UTAD richiedono contesto strutturale ed esito successivo secondo definizione source-specific; wick/sweep da solo non basta.
- Stato cumulativo: Defendi pp.2–150/477, Nison pp.1–145/316, Villahermosa pp.2–150/248. Review incompleta, figure non verificate sistematicamente, nessuna validazione empirica/edge.
- Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Ottava tranche comparativa Defendi/Nison/Wyckoff

- Docs/36 aggiornato: Defendi pp.151–170, Nison pp.146–165, Villahermosa/Wyckoff pp.151–170.
- Defendi: completamento double/triple, Diamond, Three Peaks/Dome House, spike, Taylor/Three Drives, triangoli e wedge. Parametri geometrici/temporali da versionare; regola 2/3 apice e cicli non assunti universali.
- Nison: continuation windows e Doji dopo advance; un doji può precedere congestione, non necessariamente inversione. Windows non sono FVG/void per definizione.
- Wyckoff: UTAD tests, Terminal/Ordinary Upthrust, breakout, SOS/SOW major/minor e Confirmation. Breakout è potential fino al test; test e conferma hanno timestamp successivo, evitando look-ahead.
- Stato cumulativo: Defendi pp.2–170/477, Nison pp.1–165/316, Villahermosa pp.2–170/248. Review incompleta, figure non verificate sistematicamente, nessuna validazione empirica/edge.
- Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Nona tranche comparativa Defendi/Nison/Wyckoff

- Docs/36 aggiornato: Defendi pp.171–190, Nison pp.166–185 (estrazione parziale), Villahermosa/Wyckoff pp.171–190.
- Defendi: flag/pennant/rectangle; overbought/oversold, divergenze, Momentum/ROC e SMA/WMA/EMA. Oscillatori e MA sono derivazioni price-based, non voti indipendenti; divergenza è warning e non inversione.
- Nison: Doji, Long-legged Doji/Rickshaw Man e contesto dopo advance; estrazione parziale da completare.
- Wyckoff: LPS/LPSY subtype, fasi A–E, ambiguità nelle transizioni, breakout vs confirmation vs trend fuori range. Phase D non è Phase E.
- Stato cumulativo: Defendi pp.2–190/477; Nison pp.1–185/316 con estrazione incompleta pp.166–185; Villahermosa pp.2–190/248. Nessuna validazione empirica/edge.
- Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Decima tranche comparativa Defendi/Nison/Wyckoff

- Docs/36 esteso: Defendi PDF pp.191–210, Nison pp.166–185 (rilettura correttiva con estrazione testuale recuperata), Villahermosa/Wyckoff pp.191–210.
- Defendi: medie mobili multi-orizzonte, crossover/close cross, Momentum, RSI e introduzione MACD(12,26,9). RSI overbought/oversold non è inversione; divergenza è warning. RSI/MACD/ROC/MA condividono il price series e non sono voti indipendenti.
- Nison: Long-legged/Rickshaw/Gravestone Doji, High-wave, Doji support/resistance, Tri-star; l'autore dichiara soggettività delle interpretazioni e propone multiple-technique confluence. La MIE deve misurare dipendenza tra swing anchors e indicatori, non contare la confluence come probabilità moltiplicata.
- Wyckoff: context/structure/trading areas; entry Phase C/D/E; significant SOS/SOW bar con range, volume, close location e break reference. “Institutional presence/intent” resta inferenza source-specific, non fatto ricavabile automaticamente dal grafico.
- Stato cumulativo: Defendi pp.2–210/477; Nison pp.1–185/316; Villahermosa/Wyckoff pp.2–210/248. Review incompleta; visual review non sistematica; nessuna validazione empirica/edge.
- Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Undicesima tranche comparativa Defendi/Nison/Wyckoff

- Docs/36 esteso: Defendi PDF pp.211–220, Nison pp.186–195, Villahermosa/Wyckoff pp.211–220.
- Defendi: MACD crossover, divergenza, histogram e zero-line; eventi separati e istogramma derivato dalle stesse linee. Nessun conteggio come evidenza indipendente.
- Nison: “market is never wrong”, confluence candlestick e trendline; una barra può generare più label, quindi stessa origine/swing/area va tracciata per anti-double-counting. Trendline richiede anchor fitting, tolerance, test lifecycle e volume normalizzato.
- Wyckoff: reversal via rottura dell'ultima significant bar; position management, sizing, market/stop/limit, stop loss e trailing stop. La soglia 1% è raccomandazione dell'autore, non default universale. Invalidation, protective stop e trailing policy sono oggetti separati.
- Stato cumulativo: Defendi pp.2–220/477; Nison pp.1–195/316; Villahermosa/Wyckoff pp.2–220/248. Review incompleta; visual review non sistematica; nessuna validazione empirica/edge.
- Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Dodicesima tranche comparativa Defendi/Nison/Wyckoff

- Docs/36 esteso: Defendi PDF pp.221–230, Nison pp.196–205, Villahermosa/Wyckoff pp.221–230.
- Defendi: Stochastic Fast/Slow, %K/%D, soglie 80/20 e divergenze; segnali prematuri in trend forti; introduzione Bollinger Bands. Formula stampata per %D va mantenuta come source claim e riconciliata con implementazioni standard, non corretta silenziosamente.
- Nison: candlestick + trendline/S/R, protective stops, trendline non standard, Spring/Upthrust. Una stessa area può generare più label; false breakout richiede lifecycle di penetration/reclaim/retest e definizione source-specific.
- Wyckoff: take-profit via climax/Phase A/liquidity zones; VPOC, VWAP e Volume Profile. Swing levels non sono ordini osservati; VPOC è volume storico eseguito, VWAP benchmark, nessuno dei due prova resting orders o difesa istituzionale.
- Stato cumulativo: Defendi pp.2–230/477; Nison pp.1–205/316; Villahermosa/Wyckoff pp.2–230/248. Review incompleta; visual review non sistematica; nessuna validazione empirica/edge.
- Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Tredicesima tranche comparativa Defendi/Nison/Wyckoff

- Docs/36 esteso: Defendi PDF pp.231–240, Nison pp.206–215, Villahermosa/Wyckoff pp.231–240.
- Defendi: Bollinger Bands (SMA20 ± 2 DS), squeeze/expansion, %B/Bandwidth e DMI/ADX. Squeeze non dà direzione né prova short squeeze; ADX misura forza e DI direzione. Parametri Wilder e soglie 20/22 source-specific, con discrepanza preservata.
- Nison: Spring/Upthrust con candlestick, scouting parties/beachhead e Change of Polarity. Identità/intenzione degli attori non inferibile dal solo prezzo; conversione S/R richiede lifecycle break/acceptance/retest/response. Volume e OI separati.
- Wyckoff: case studies multi-asset e multi-timeframe; ambiguità Phase B/C esplicitata dall'autore, strutture minori nel contesto maggiore, Volume Profile/Weis Waves. Absorption/institutional interest restano interpretazioni, non fatti osservati.
- Stato cumulativo: Defendi pp.2–240/477; Nison pp.1–215/316; Villahermosa/Wyckoff pp.2–240/248. Review incompleta; visual review non sistematica; nessuna validazione empirica/edge.
- Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Quattordicesima tranche comparativa Defendi/Nison/Wyckoff

- Docs/36 esteso: Defendi PDF pp.241–250, Nison pp.216–225, Villahermosa/Wyckoff pp.241–248.
- Defendi: completamento DMI/ADX con setup alternativi sotto/sopra soglia; Parabolic SAR e uso trailing stop; avvio Market Breadth/Advance-Decline Line. Breadth richiede universo constituent point-in-time e non è applicabile direttamente a XAUUSD CFD.
- Nison: Change of Polarity, retracement 50/38/62 e avvio moving averages. Swing anchors causali, zone width e dependency lineage necessari; 50% è convenzione, non Fibonacci ratio.
- Wyckoff: review testuale pp.2–248/248 completata; ultimo case study AUD/USD M15, fractality/multi-timeframe, bibliografia e riferimento a Wyckoff 2.0. Visual review non sistematica e nessuna validazione empirica/edge.
- Stato cumulativo: Defendi pp.2–250/477; Nison pp.1–225/316; Villahermosa/Wyckoff pp.2–248/248.
- Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Quindicesima tranche comparativa Defendi/Nison

- Docs/36 esteso: Defendi PDF pp.251–260, Nison pp.226–235.
- Defendi: A/D Line, A/D Ratio, A/D Volume Line, New High–New Low; breadth divergence come warning di partecipazione, non prova di accumulazione/distribuzione. Universi NYSE, S&P500, Nasdaq exchange, Composite e Nasdaq-100 non intercambiabili.
- Nison: SMA/WMA/EMA, dual MA, MACD, differenziale e histogram. Tutte derivazioni della stessa price series; possibili ambiguità estrattive nella nomenclatura MACD da verificare con figure.
- Stato cumulativo: Defendi pp.2–260/477; Nison pp.1–235/316; Wyckoff pp.2–248/248 (review testuale).
- Visual review non sistematica; nessuna validazione empirica/edge. Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Sedicesima tranche comparativa Defendi/Nison

- Docs/36 aggiornato: Defendi PDF pp.261–270, Nison pp.236–245.
- Defendi: New High/Low normalizzato, McClellan Oscillator, Summation Index, Hindenburg Omen, TRICK (uptick/downtick breadth) distinto da TRIN/Arms Index.
- Nison: oscillatori, RSI, Stochastic Fast/Slow/%K/%D, Momentum introduttivo.
- Dipendenze: Summation Index è cumulazione del McClellan; breadth composite richiede constituent universe point-in-time; RSI/Stochastic/Momentum/candlestick sono price-derived. Soglie source-specific non trasferibili automaticamente.
- Stato cumulativo: Defendi pp.2–270/477; Nison pp.1–245/316; Wyckoff pp.2–248/248 (review testuale).
- Nessuna validazione empirica/edge; visual review sistematica non completata. Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Diciassettesima tranche comparativa Defendi/Nison

- Docs/36 aggiornato: Defendi PDF pp.271–280, Nison pp.246–255.
- Defendi: TRIN/Arms Index, Total/Equity/Index Put-Call, breadth sopra SMA20/50/200.
- Nison: Momentum, session-specific candles FX, volume, OBV, Tick Volume.
- Distinzioni: put/call volume non rivela lato/intent/hedging; TRIN non è order-flow delta; OBV non è CVD; trade count, quote update count, contract volume e broker tick volume sono misure differenti.
- Stato cumulativo: Defendi pp.2–280/477; Nison pp.1–255/316; Wyckoff pp.2–248/248 (review testuale).
- Nessuna validazione empirica/edge; visual review non sistematica. Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Diciottesima tranche comparativa Defendi/Nison

- Docs/36 aggiornato: Defendi PDF pp.281–290, Nison pp.256–265.
- Defendi: Bullish Percent Index P&F-derived, VIX/VXN, IV vs realized volatility, VIX futures term structure/contango/backwardation.
- Nison: Open Interest futures, Elliott Wave, avvio Market Profile/TPO.
- Distinzioni: BPI non è semplice advancers ratio; VIX spot/IV/futures/realized non intercambiabili; OI non direzionale e non identifica buyer/seller aggressor o dealer inventory; Elliott count è soggettivo e deve essere point-in-time/versionato; Market Profile TPO distinto da Volume Profile/asta formale.
- Stato cumulativo: Defendi pp.2–290/477; Nison pp.1–265/316; Wyckoff pp.2–248/248 (review testuale).
- Nessuna validazione empirica/edge; visual review non sistematica. Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 aperto.


## 2026-11-23 — Audit repository runtime ↔ documentazione ↔ test (tranche 1)

- Riferimento: `docs/37_AUDIT_REPOSITORY_RUNTIME_CROSSWALK.md`.
- Branch auditato: `main`; tree SHA iniziale `6bc23b63aef5134ad1efb7a9d63d6cbcecea97be`.
- Inventario statico: 17 moduli runtime Python e 13 file test; 61 funzioni `test_*` individuate per nome (conteggio statico, non esecuzione).
- Rilievi iniziali: uso di `Path` senza import visibile nel ramo `--sessions-config` di cli.py; `all_reference_levels` calcolato ma non consumato; FVG/IPDA non collegati alla CLI/Market State; Market State ancora limitato; storage SQLite non è Evidence Registry; Knowledge/PDF registry non realizza docs/31; assenti runtime macro/news/intermarket/scenario/forecast/risk/execution.
- Distinzione fondamentale: i moduli esistenti costituiscono Data Foundation/MIE iniziale, non il sistema end-to-end previsto dai documenti.
- Docs/17 §32.4: gate pre-adapter NON CHIUSO. Nessun adapter TrendSurfer/AMD/Contrarian autorizzato.
- File creati/modificati: `docs/37_AUDIT_REPOSITORY_RUNTIME_CROSSWALK.md`, README (link audit), questo Registro e Handoff.
- Commit audit: `6a58e5ba60aac6ec5f8cb425bdbdf4f50481a6ba`; commit README: `edf55089edb479d2b994c973635b071a440dab61`.
- Verifiche eseguite: lettura statica tree, moduli, test e sezioni documentali. Nessuna esecuzione di codice.
- Non eseguiti: import, test, lint, replay, backtest, Actions/CI, MT5, ordini.
- Nessuna modifica ai moduli runtime.
- Prossima attività: audit riga-per-riga Data Foundation (mt5_adapter, quality, storage, settings, CLI) e mappatura dei requisiti docs/00–02/11/17/25 contro implementazione e test. Poi audit pipeline MIE (features, structure, liquidity, sessions, regime, Market State, MTF).
- Stato: AUDIT IN CORSO; nessun componente dichiarato validato; gate pre-adapter aperto.


## 2026-11-23 — Audit Data Foundation (seconda tranche statica)

- Estesa docs/37 con rilievi A-009…A-020 dopo lettura completa di settings.py, storage.py, mt5_adapter.py, quality.py e cli.py.
- Rischi P0: ordinamento/deduplica MT5 prima del quality gate; cursore incrementale avanzabile anche con recupero potenzialmente troncato; valori numerici infiniti non rifiutati; chiave UNIQUE SQLite con server NULL; schema_migrations senza migrazioni reali; scrittura Parquet/sync/cursore non transazionale né interamente recoverable.
- Rischi P1: import Path mancante nel ramo session config; livelli sessionali concatenati ma non consumati nello snapshot; as_of corrente senza freshness state esplicito; failure record che registra zero barre anche dopo fetch parziale; gap detection senza calendario broker.
- Rischi P2: policy W1/MN1; minimizzazione account login nell'output; definizione side-effect/read-only di symbol_select e gestione account/terminal info assenti.
- Nessuna correzione runtime applicata; nessun test/import eseguito.
- Commit audit: `813f087dccb81245a0cda4f73e33f1f675d9f65c`.
- Prossimo: audit della pipeline MIE (features/structure/liquidity/sessions/regime/Market State/MTF) e dei relativi test; poi piano di remediation per singolo rischio, senza superare il gate docs/17.
- Stato: audit in corso; gate adapter NON CHIUSO.


## 2026-11-23 — Audit pipeline MIE (terza tranche statica)

- Estesa docs/37 §11–12 con rilievi A-021…A-029 dopo lettura completa di features.py, structure.py, liquidity.py, sessions.py, regime.py, market_state.py e multi_timeframe.py.
- P0: Market State può selezionare latest OHLC successivo ad as_of; MTF non implementa una freshness/staleness policy nonostante la dichiarazione di non inferenza dati stale.
- P1: sorting silenzioso delle serie; validazione finitezza/OHLC non uniforme; formula registry ATR/realized volatility incompleto; semantica pivot/structure limitata; clustering pool con centro mobile e identity non governata; edge case session config; regime euristico con parametri/formule non completamente esposti.
- Nessuna modifica runtime e nessun test/import eseguito.
- Commit docs/37: `dff9f6062087fb914dd5da4234f96127fd017f7a`.
- Prossimo: review test per verificare quali invarianti P0/P1 sono effettivamente coperti, poi audit di metodologia/knowledge/PDF registry e dei documenti di architettura. Le correzioni P0 point-in-time dovranno essere progettate come interventi singoli con fixture/test scritti, non eseguiti.
- Stato: audit in corso; gate docs/17 §32.4 NON CHIUSO.

## 2026-11-23 — Audit test coverage e Knowledge/Methodology (quarta tranche statica)

- Riletto docs/18 §12 e confrontati i Test ID esplicitamente mappati con i test reali in tests/.
- Copertura esplicita limitata a FVG-001…004/009…010/parte 012, SWP-001 parziale, REF-001…004 parziale e VSV-004…007. Gli altri gruppi del piano restano non implementati o bloccati; i 61 nomi test_* non equivalgono a 61 casi del piano.
- A-021 non è chiuso: il test Market State filtra eventi futuri ma non dimostra la selezione OHLC causalmente corretta rispetto ad as_of. A-029 resta aperto: manca prova di freshness/staleness MTF.
- Audit statico methodology.py: seed multi-dominio e contratti iniziali; mancano risoluzione delle evidenze, versioning/provenance completa e validazione runtime degli stati.
- Audit statico knowledge.py: record documentali/evidenze incompleti rispetto a docs/05/31; VERIFIED e verified non distinguono adeguatamente estrazione, review visuale e review semantica.
- Audit statico pdf_registry.py: utility hash + estrazione testuale pagina per pagina, non pipeline KME; rilevati doppio hashing, source_id non governato, path assoluto, assenza OCR/layout/review, temp file fisso senza protocollo crash-safe.
- Nuovi rilievi A-030…A-034 registrati in docs/37.
- Confronto effettuato con docs/05, docs/19, docs/31 e docs/33. Nessuna patch runtime.
- Non eseguiti: import, test, lint, replay, backtest, CI/Actions, MT5, ordini o deployment.
- File aggiornati in questa tranche: docs/37, Registro, Handoff.
- Prossimo: completare la matrice puntuale di tutti i 97 Test ID e verificare i contratti Source/Evidence Registry prima di qualsiasi implementazione; mantenere docs/17 §32.4 NON CHIUSO.
- Stato: audit statico esteso ma non completo.

## 2026-11-23 — Matrice completa docs/18 (97 casi)

- Letti staticamente tutti i 13 file di test Python e confrontati con ogni ID del piano docs/18.
- Pubblicata in docs/18 §12.1 la matrice individuale dei 97 casi: 7 COPERTO, 9 PARZIALE, 81 ASSENTE / GATE.
- I casi COPERTO sono FVG-001…004, FVG-010, VSV-006 e VSV-007. I parziali sono FVG-009, FVG-012, SWP-001, REF-001…004 e VSV-004…005.
- I test trasversali Data Foundation/MIE non sono conteggiati come parity/cross-source se non riproducono la fixture e l'aspettativa specifica.
- Nessun test/import/lint/replay/backtest/CI/Actions eseguito.
- File aggiornati: docs/18 §12.1 e docs/37 §11; aggiornamento Registro/Handoff.
- Prossimo: definire la remediation backlog per i requisiti P0 già dimostrati mancanti, senza iniziare adapter bloccati. Priorità immediata resta A-021 (OHLC PIT in Market State), poi A-029 (freshness MTF) e i P0 Data Foundation.


## 2026-11-23 — Remediation A-021 Market State point-in-time

- Applicata su main la correzione di `build_market_state()`: una barra OHLC è selezionabile solo quando il successivo bar open prova che la chiusura è disponibile entro `as_of`.
- `latest_ohlc` espone anche `available_at`; feature e regime sono allineati alla barra selezionata.
- In assenza di barre chiuse disponibili, lo snapshot espone `INSUFFICIENT_DATA`, OHLC null e regime UNKNOWN; nessun fallback alla barra più recente/futura.
- Ripristinata la sintassi del solo `market_state.py`, che conteneva sequenze letterali `\\n` in punti del codice.
- Aggiunti test deterministici per disponibilità causale, allineamento feature e assenza di barre chiuse. **Test non eseguiti.**
- Commit runtime: `3e1352d812e35ccaff02d940b8c1e0765b72a9d0`; commit test: `71aca7b671b9f7686c61b3556d5430dd96c1602a`.
- Anomalia analoga osservata in `cli.py`: resta aperta e non modificata. A-022 (sorting/duplicati) e A-029 (freshness MTF) restano aperti.
- Nessun import/lint/test/replay/backtest/Actions/CI/MT5/ordine/deployment eseguito. Docs/17 §32.4 resta NON CHIUSO.
- Prossimo: audit statico della corruzione letterale in `cli.py` e dei relativi confini; poi A-029 secondo priorità, senza mescolare rischi.


## 23 novembre 2026 — Remediation CLI: integrità sintattica

- Ripristinati 21 newline reali in `src/market_intelligence/cli.py` al posto di sequenze letterali `\\n` che compromettevano la struttura del sorgente.
- Aggiunto `tests/test_cli.py`: controllo statico con `ast.parse`, scritto ma non eseguito.
- Inventario test statico: 14 file, 64 funzioni `test_*` per nome.
- Commit runtime: `0990932a42a4cef05ca107309e6c1f395d5cafd1`.
- Commit test: `3fb53c15d172f80281437e52e7cea54632060800`.
- Nessun test/import/lint/CI/Actions eseguito.
- A-001 (`Path` mancante), A-002 (session levels non consumati), A-010/A-018 (cursor e failure accounting) e A-022/A-023 restano aperti e non sono stati modificati.


## 23 novembre 2026 — Remediation A-001 CLI Path

- Aggiunto `from pathlib import Path` in `src/market_intelligence/cli.py` per il ramo `--sessions-config`.
- Aggiunto controllo AST in `tests/test_cli.py`; non eseguito.
- Commit runtime: `8c1617ad7f3503e193c00572196d5f8fc5b3a444`.
- Commit test: `f1be9af309599b4df0758755a59870dd4fd1be43`.
- Nessun test/import/lint/CI/Actions eseguito. A-002 e gli altri rischi CLI restano aperti.


## 23 novembre 2026 — Remediation A-002: livelli sessionali nel Market State

- `build_market_state()` accetta ora `reference_levels` separato da `liquidity_levels`; il nuovo campo aggregato è filtrato point-in-time tramite `available_at <= as_of`.
- La CLI passa `all_reference_levels` (previous-period + session levels) allo snapshot.
- `liquidity_levels` e i Parquet separati restano preservati.
- Schema Market State aggiornato a `0.2.0`.
- Test deterministico aggiunto/aggiornato in `tests/test_market_state.py`; non eseguito.
- SQLite salva il payload JSON completo; nessuna modifica allo schema SQL.
- Nessun test/import/lint/CI/Actions eseguito.


- Inventario statico post A-002: 14 file test, 65 funzioni `test_*` per nome; nessuna suite eseguita.


## 23 novembre 2026 — Remediation A-010: cursor guard su fetch troncato

- `cmd_sync()` ora rispetta `cursor_lag_may_be_truncated`: salva le barre valide, registra `PARTIAL_CURSOR_HELD`, non avanza il cursore e restituisce codice 2.
- Aggiunta funzione decisionale fail-closed `_cursor_advance_allowed()` in `cli.py`.
- Due test deterministici aggiunti in `tests/test_cli.py`; non eseguiti.
- Commit runtime: `eb8c6af79dab39a2b2d8f686ef2c3c831e58bddc`.
- Commit test: `e247baa13fa4cb000510b24aacf8526a070ccae1`.
- A-018 (failure accounting), A-016 (atomicità/recovery Parquet-cursor) e rilevazione gap basata su calendario broker restano aperti.
- Inventario statico: 14 file test, 67 funzioni `test_*`; nessun test/import/lint/CI/Actions/MT5 eseguito.

## 23 novembre 2026 — Remediation A-018: failure accounting delle sincronizzazioni

- cmd_sync() conserva la fase raggiunta (STARTED/FETCHED/VALIDATED/PERSISTED/CURSOR_ADVANCED/CURSOR_HELD) e registra nei record FAILED barre, timestamp e percorsi Parquet già disponibili.
- La registrazione finale SUCCESS / PARTIAL_CURSOR_HELD avviene dopo l'operazione sul cursore, evitando il falso successo seguito da failure in caso di errore nell'avanzamento.
- Aggiunto helper _sync_failure_metadata() e due test deterministici in tests/test_cli.py per failure pre-fetch e post-persistenza. Test scritti ma NON eseguiti.
- Commit runtime: 734f9271d05ebb1790d42c37233a201d3be49e8a; correzione collocazione inizializzazione: 4e236cb161b1052abe60ad0a837325338a3918fe.
- Commit test: 0800c0030f01641edf450bd6abf5f7c90ee5f161.
- A-016 resta aperto: Parquet, cursore e registro non costituiscono ancora una transazione atomica/recoverable; scritture multi-partizione parziali richiedono un protocollo dedicato.
- Inventario statico: 14 file test, 69 funzioni test_*; nessun test/import/lint/CI/Actions/MT5/replay/backtest eseguito.


## 23 novembre 2026 — A-016: audit crash-recovery Parquet / SQLite

- Verificati staticamente i failure window tra pubblicazione multi-partizione Parquet, aggiornamento cursore e registrazione `data_sync_runs`.
- Evidenziato che il layout corrente è letto direttamente dai reader e che non esiste journal/run ID né recovery manager; il retry idempotente per timestamp non garantisce atomicità di visibilità.
- Definiti in docs/37 gli invarianti richiesti: run ID persistente pre-pubblicazione, staging per-run, commit/manifest rispettato dai reader, cursore + stato terminale nella stessa transazione SQLite, recovery prima di sync/analisi e blocco fail-closed in caso di stato ambiguo.
- A-015 (migrazioni SQLite reali) è prerequisito per introdurre lo schema journal. Strategia manifest vs journal/roll-forward ancora da decidere dopo mappatura di tutti i reader e delle garanzie filesystem Windows.
- **Stato: audit/progettazione, A-016 APERTO; nessuna modifica runtime.**
- Nessun test/import/lint/CI/Actions/MT5/replay/backtest eseguito.


## 23 novembre 2026 — A-015: audit migration runner SQLite

- Audit statico di `storage.py` e test storage: `initialize()` esegue lo schema corrente e inserisce sempre versioni 1 e 2, senza eseguire migrazioni numerate.
- `CREATE TABLE IF NOT EXISTS` non aggiorna tabelle legacy; non esistono dispatch, pre/postcondition, rollback gestito o blocco per versione futura.
- I test attuali coprono database temporanei nuovi, non database legacy, migrazione fallita, schema incompatibile o versione futura.
- Definito in docs/37 il contratto minimo per migration runner e la necessità di ricostruire il baseline storico prima di assegnare significato alle righe 1 e 2.
- **Stato: audit completato; remediation A-015 NON implementata.** Nessuna modifica runtime o schema.
- A-015 resta prerequisito per A-016. Nessun test/import/lint/CI/Actions/MT5/replay/backtest eseguito.


## 2026-11-24 — A-015: ricostruzione storica schema SQLite

- Esaminato il log Git completo disponibile per `src/market_intelligence/storage.py` e confrontate le cinque revisioni storiche.
- Ricostruite tre forme strutturali: S1 (tabelle `instruments` e `data_sync_runs`), S2 (aggiunta `sync_cursors`), S2+MS (aggiunta `market_state_snapshots`).
- Evidenza critica: `market_state_snapshots` e il relativo indice sono stati aggiunti nel commit `567196114652f2361aa0b0beefac39115981e9f7` senza incrementare `schema_migrations`; il marker massimo è rimasto 2. Non esiste evidenza storica per un marker 3.
- La correzione di formattazione nel commit `06ee02d9ba9726fe30fc87890627ad591b4ebe39` non ha modificato il DDL.
- Conseguenza: i marker 1/2 non sono sufficienti a identificare lo schema effettivo; l'adozione legacy dovrà basarsi su fingerprint strutturali completi e fallire in modo esplicito in caso di ambiguità.
- Matrice preliminare DB vuoto/S1/S2/S2+MS/ambiguo/futuro e decisioni registrate in docs/37, sezione A-015.
- A-015: ricostruzione Git completata per le revisioni disponibili; fingerprint esatto, migration registry e remediation runtime ancora da definire/implementare.
- A-016 resta bloccato da A-015. A-014 (UNIQUE con server NULL) resta separato.
- Nessun test/import/lint/replay/backtest/CI/Actions/MT5/ordine eseguito. Test futuri solo da scrivere, non eseguire. Docs/17 §32.4 resta NON CHIUSO.
- Commit documentazione docs/37: `141018abd497b3f42b17fb684a39bfa1b1c4ac59`.


## 2026-11-24 — A-015: fingerprint SQLite e consumer

- Completata la specifica statica del fingerprint strutturale S1/S2/S2+MS in docs/37.
- Il fingerprint confronta tabelle e colonne ordinate, tipo, not-null, default, PK, UNIQUE/autoindici, indici espliciti, foreign key, oggetti applicativi e marker.
- Definite le classi EMPTY, LEGACY_S1, LEGACY_S2, LEGACY_S2_MS_UNVERSIONED, AMBIGUOUS e FUTURE_OR_UNKNOWN.
- Consumer statici diretti: CLI tramite SQLiteStore; test diretti in test_market_state.py e test_quality.py. Nessun altro riferimento SQL/storage diretto emerso nella scansione dei test.
- Definita adozione legacy S2+MS tramite registrazione v3 soltanto dopo fingerprint completo, senza ricreare né riscrivere gli snapshot storici.
- Nessun runtime modificato; migration runner e test deterministici ancora da implementare/scrivere. Test non eseguiti.
- A-014 resta separato; A-016 resta bloccato da A-015.
- Commit docs/37: `99f5369c56d1603f2939afaf6df87da5d1b72e30`.


## 2026-11-24 — A-015: migration runner iniziale implementato

- `storage.py`: introdotto registry forward-only v1/v2/v3, bootstrap EMPTY tramite registry, fingerprint strutturale read-only, classificazione S1/S2/S2+MS/current, fail closed su ambiguità e versioni future.
- DDL, marker e postcondizioni sono racchiusi in `BEGIN IMMEDIATE`; eccezioni determinano rollback.
- S2+MS viene adottato senza ricreare la tabella snapshot; il marker 3 è registrato dal runner attuale solo dopo fingerprint completo.
- API pubbliche SQLiteStore mantenute.
- Nuovo `tests/test_storage_migrations.py`: bootstrap, upgrade/adoption, conservazione dati, idempotenza, mismatch, schema parziale, indice/collation inattesi, marker negativo, versione futura e rollback.
- **Nessun test/import/lint è stato eseguito.** Implementazione non ancora validata; A-015 NON CHIUSO.
- Prossima attività: review statica approfondita del fingerprint/runner, completare casi limite dei marker e verificare compatibilità SQLite target; poi chiedere autorizzazione per eseguire i test. A-016 resta bloccato.
- Commit docs/37: `cd6d488e1b25192fb1c111db788cf376899b6b9d`.


## 2026-11-24 — A-015: rafforzamento fingerprint

- Fingerprint esteso con `PRAGMA table_list` (rowid/STRICT) e `PRAGMA index_xinfo` (ordinamento e collation).
- Filtro degli oggetti SQLite interni corretto con prefisso GLOB letterale.
- Aggiunti casi test per marker negativo e collation inattesa. Test scritti, NON eseguiti.
- A-015 resta aperto fino a review autorizzata/test eseguiti e verifica dell'ambiente SQLite target.
- Commit docs/37: `f4b1b19b4187b54de7b0551ce0f9cbaf4d38b770`.


## 2026-11-24 — Review statica A-015: default SQL e vincoli CHECK

- Rilevato difetto in `_normalize_default()`: la rimozione indiscriminata degli spazi poteva alterare il contenuto dei literal SQL e collassare default semanticamente diversi.
- Corretto il normalizzatore per preservare whitespace tra apici/quote e rimuoverlo soltanto fuori dai literal; parentesi esterne rimosse solo se bilanciate e realmente avvolgenti.
- Aggiunto test deterministico per stringhe con spazi e confronto `'a b'` vs `'ab'`. Test NON eseguito.
- Commit runtime: `10953c03af57a2e2defd2248e17a9958fae1dfd9`.
- Commit test: `0a706ec891c3bb6327fd843496b577ad39244e76`.
- Nuovo limite statico: il fingerprint PRAGMA non rileva vincoli CHECK aggiuntivi nella definizione della tabella. Serve confronto DDL `sqlite_master` o equivalente e test negativo prima della chiusura A-015.
- Nessun test/import/lint/CI/Actions/replay/backtest/MT5/ordine eseguito. Nessun database locale aperto o modificato.
- Stato: A-015 ancora NON VALIDATO/NON CHIUSO; A-016 bloccato; docs/17 §32.4 NON CHIUSO.
- Prossima attività: implementare il controllo DDL per rilevare CHECK e constraint inattesi senza introdurre falsi mismatch tra gli schemi storici; aggiungere test deterministico, senza eseguirlo.


### A-015 — rilevamento vincoli CHECK

- Aggiunto controllo del DDL tabella in `sqlite_master` per rifiutare token CHECK effettivi, ignorando literal/identificatori quotati e commenti SQL.
- Aggiunto test con schema legacy che conserva colonne/indici ma introduce un CHECK aggiuntivo; deve fallire senza mutazioni.
- Commit runtime: `56ea12d51caea54f19e6ea016a809d0fe247363b`; commit test: `9baa68f0807774537d002d526c09c50212871b41`.
- Test NON eseguito. Il controllo è mirato a CHECK e non sostituisce ancora il confronto canonico integrale del DDL.
- A-015 resta NON VALIDATO/NON CHIUSO; A-016 bloccato. Nessun test/import/lint/CI/Actions/MT5/replay/backtest/ordine eseguito.


### A-015 — scanner CHECK: correzione commenti

- Corretto il riconoscimento del newline nei commenti SQL `--`: ora lo scanner salta il commento fino alla nuova riga reale.
- Aggiunti test per evitare falsi positivi su CHECK presente in commenti/literal e per rilevare CHECK reale.
- Commit runtime: `066247c4fa437f38b180fa78c7d84ed1d7934068`.
- Commit test: `77031182d34b911608b8035785a597c8c1ae9cc6`.
- Test NON eseguiti. A-015 ancora non validato e non chiuso.


## 2026-11-24 — A-015: confronto canonico del DDL

- Esteso il fingerprint: tokenizzazione e confronto del DDL in `sqlite_master` contro definizioni attese per tabelle e indici espliciti.
- Il confronto ignora whitespace/commenti, normalizza identificatori non quotati e preserva il contenuto/case dei token quotati.
- Aggiunta copertura scritta per collation inattesa su colonna non indicizzata e per distinzione del case nei literal/token quotati. Test NON eseguiti.
- Le PRAGMA restano controlli indipendenti su colonne, PK, indici, collation, foreign key e proprietà tabella.
- Commit runtime: `3303a73e`, `468c79ed`, `4707c353`.
- Commit test: `fbf54348`, `066764c9`, `94f8779e`.
- Limite: canonicalizzazione conservativa, possibili rifiuti fail-closed su quoting semanticamente equivalente; nessuna accettazione permissiva.
- Stato A-015: implementazione in review statica, NON validata/non chiusa. Test non eseguiti. A-016 bloccato; docs/17 §32.4 NON CHIUSO.


## 2026-11-24 — A-015: correzione test e rollback v3

- Corretto il test collation che richiamava un helper inesistente; ora interroga direttamente il fingerprint.
- Aggiunti test failure-injection per rollback v3 in entrambi i percorsi S2 (creazione) e S2+MS (adozione), con verifica di schema, marker e conservazione snapshot.
- Rimosso lo scanner CHECK separato: il confronto canonico del DDL completo copre CHECK e altri drift DDL senza duplicare tokenizer.
- Test scritti, NON eseguiti.
- Commit runtime: `b1b16c4f`; commit test: `6974c344`, `dbb050ce`.
- A-015 non validato e non chiuso; A-016 resta bloccato.


## 2026-11-24 — avvio linea bot: Risk Engine position sizing

- Creato `docs/38_RISK_ENGINE_POSITION_SIZING_CONTRACT.md` per il primo nucleo deterministico di calcolo della size candidata.
- Specificati input espliciti, rischio monetario per lotto, cost buffer, valuta, freshness, volume grid e arrotondamento per difetto.
- Distinzione obbligatoria: `SIZED_CANDIDATE` non significa `APPROVED`; il Risk Gate completo resta responsabile di margine, esposizione, limiti giornalieri, drawdown e correlazioni.
- Rilevata dipendenza: verificare la semantica del tick value avverso MT5/broker; il campo storage `tick_value` non è ancora provato equivalente.
- Solo documentazione; nessun runtime o test modificato/eseguito. Nessun ordine.


### Verifica statica capability MT5 per Risk Engine

- `instrument_info()` recupera `symbol_info`, ma il persistence layer conserva soltanto `trade_tick_value` generico, non il campo loss-side esplicito.
- `account_context()` non acquisisce equity, balance e free margin.
- Manca un account/open-position snapshot versionato con freshness e provenienza.
- Il position sizing resta bloccato fino alla definizione e acquisizione read-only di questi input; dettagli in docs/38 §8.


## 2026-11-24 — Risk Input Snapshots

- Creato `docs/39_RISK_INPUT_SNAPSHOTS_CONTRACT.md`: contratti AccountSnapshot, InstrumentRiskSnapshot e OpenPositionExposureSnapshot.
- Definiti envelope comune, freshness, provenance, identity scope, distinzione raw/normalized, error states e coerenza temporale.
- Formalizzato che `positions_get() is None` non equivale a nessuna posizione e che una posizione senza stop non ha rischio zero.
- Mappature MT5 documentate come candidate da verificare, non come acquisizione già implementata.
- Solo documentazione; nessun runtime/test eseguito e nessuna chiamata MT5.


## 2026-11-24 — A-036: mapping contract size MT5

- Corretto `SQLiteStore.record_instrument()`: ora legge `trade_contract_size` da MT5 e lo persiste nella colonna `contract_size`.
- Aggiunto `tests/test_storage_instruments.py` per il valore salvato.
- Test NON eseguito. Nessuna migrazione schema richiesta.
- Restano da acquisire/persistire tick value loss/profit e metadati verificati valuta/unità. Dettaglio in docs/39 §11.


## 2026-11-24 — Risk snapshots: normalizer e adapter read-only

- Creato `src/market_intelligence/risk_snapshots.py` con snapshot immutabili e normalizzatori puri.
- Aggiunto `MT5Adapter.read_risk_snapshots()` per account, posizioni e specifiche strumento di tutti i simboli aperti, senza operazioni di trading.
- Tick value raw/loss/profit distinti; valuta e unità devono provenire da metadati verificati per simbolo. Freshness resta UNKNOWN per fail-closed.
- Test aggiunti in `tests/test_risk_snapshots.py` e `tests/test_mt5_risk_snapshots.py`; NON ESEGUITI.
- Persistenza append-only non implementata; A-015 resta non validato. Nessuna chiamata MT5.


## 2026-11-24 — Risk Snapshot Persistence Contract

- Creato `docs/40_RISK_SNAPSHOT_PERSISTENCE_CONTRACT.md` per progettare la conservazione storica append-only dei tre snapshot Risk e il loro raggruppamento in capture.
- Definiti identità/hash canonici, idempotenza, collisioni ID/contenuto, atomicità transazionale, membership e cardinalità, protezione da UPDATE/DELETE, query point-in-time, privacy e retention.
- Le capture PARTIAL/FAILED sono conservabili per audit ma non diventano input idonei al Risk Gate. Gli observed_at dei singoli endpoint restano distinti.
- Nessuna implementazione storage/schema v4: A-015 non è validato e resta un blocco. Nessun test/import/lint/CI eseguito; nessuna chiamata MT5.
- Prossimo passo: review del contratto e, separatamente, chiusura controllata di A-015 dopo autorizzazione esplicita ai test.


## 2026-11-24 — Primo runtime Risk Engine: candidate position sizing

- Creato `src/market_intelligence/risk_engine.py`: funzione pura `calculate_candidate_position_size()` e dataclass immutabili per policy, proposta e risultato.
- Implementati controlli fail-closed su snapshot VALID/FRESH, identità, valuta/unità tick loss-side, input monetari e volume grid.
- Calcolo Decimal; budget equity × risk fraction; perdita per lotto + cost buffer; volume arrotondato per difetto e limitato al massimo valido.
- Output solo SIZED_CANDIDATE/REJECTED/INSUFFICIENT_DATA: non è approvazione né Risk Gate completo.
- Creato `tests/test_risk_engine.py` con casi LONG/SHORT, arrotondamento, cap, rischio minimo, stop errato, freshness, identità, unità e riproducibilità. Test NON ESEGUITI.
- Nessun import/lint/CI, nessuna chiamata MT5 e nessuna operatività. La persistenza snapshot resta specificata ma non implementata; A-015 non validato.


## 2026-11-24 — Risk Gate portfolio admission contract

- Creato `docs/41_RISK_GATE_PORTFOLIO_ADMISSION_CONTRACT.md`.
- Definita la separazione sizing → portfolio Risk Gate → Execution Engine e gli esiti non autorizzativi: ELIGIBLE_FOR_EXECUTION_REVIEW, BLOCKED, INSUFFICIENT_DATA, HUMAN_REVIEW_REQUIRED.
- Specificati rischio residuo delle posizioni, pending orders, margine post-trade, daily loss, drawdown, limiti per trade/simbolo/portafoglio, freshness/skew e lineage.
- Gap runtime espliciti: PendingOrderExposureSnapshot, margin estimator, daily risk ledger, costi residui posizioni e policy approvata non sono ancora disponibili. Il Gate oggi non può emettere ELIGIBLE_FOR_EXECUTION_REVIEW.
- Nessun codice runtime aggiunto: docs/17 §32.4 resta NON CHIUSO e vieta nuove modifiche runtime/adapter prima dell'approvazione documentale complessiva. Nessun test/import/lint/CI/MT5.


## 2026-11-24 — Pending Order Exposure Snapshot Contract

- Creato `docs/42_PENDING_ORDER_EXPOSURE_SNAPSHOT_CONTRACT.md`.
- Specificati query SUCCESS/ERROR/UNKNOWN, coverage COMPLETE/PARTIAL, volume residuo, partial fill, riconciliazione con posizioni, tipi ordine, OCO/bracket verificati, stop/trigger, rischio potenziale e freshness/skew.
- Le relazioni OCO non sono dedotte da magic/comment e non compensano esposizioni senza semantica broker verificata. Gli ordini non valutabili non vengono ignorati.
- Solo contratto documentale: nessun codice, query MT5, test, persistenza o ordine. Docs/17 §32.4 resta NON CHIUSO.


## 2026-11-24 — Margin Estimation Contract

- Creato `docs/43_MARGIN_ESTIMATION_CONTRACT.md` come specifica del margine incrementale e post-trade broker-specifico.
- Distinti initial/order, maintenance, used, free, margin level, incremental, hedged e pending-order margin.
- Formalizzati input con provenance, modalità di calcolo broker, valute e conversioni FX point-in-time, netting/hedging, tier, scenari di fill, freshness/skew e output non autorizzativi.
- Vietate formule generiche leverage/contract-size come fallback e assunzioni di compensazione tra posizioni/ordini. Dati incompleti/stale/ambigui producono INSUFFICIENT_DATA o STALE.
- Nessun runtime, test, import, lint, CI o chiamata MT5/order_calc_margin. Docs/17 §32.4 resta NON CHIUSO; Risk Gate non implementato.


## 2026-11-24 — Daily Risk Ledger & Equity HWM Contract

- Creato `docs/44_DAILY_RISK_LEDGER_CONTRACT.md` come specifica del registro deterministico di P&L, costi, cash flow, daily loss, equity high-water mark e drawdown.
- Formalizzati eventi append-only con event_time/available_at distinti, idempotenza, correzioni tramite reversal, valute/FX point-in-time, snapshot al cutoff e riconciliazione con statement/account broker.
- Definita la necessità di una TradingCalendarPolicy versionata: timezone IANA, reset broker, overnight, festività e DST. La data locale del dispositivo non determina il trading day.
- Separati realized/unrealized P&L, commissioni/swap/fee e depositi/prelievi; cash flow non deve creare falsi HWM o drawdown. Formula daily loss e metodo HWM richiedono approvazione specifica account.
- Runtime assente; nessun test/import/lint/CI/MT5 eseguito. Docs/40 è ancora solo contratto, A-015 non validato e docs/17 §32.4 NON CHIUSO.



## 2026-11-24 — FVG primitive collegata al Market State

- Integrata `detect_fair_value_gaps` nel comando `analyze-features`: la pipeline produce e persiste `fvg_events.parquet`.
- Market State espone `fair_value_gaps` e applica il cutoff point-in-time `available_at <= as_of`; schema incrementato da 0.2.0 a 0.3.0.
- Aggiunti test per esclusione degli eventi FVG futuri e presenza del detector nel wiring CLI. Test NON ESEGUITI.
- Il detector resta una primitive geometrica comune: non equivale a AMD, BPR, mitigazione, opportunità o segnale.
- Modificato docs/17 §32.4 per distinguere il blocco sugli adapter metodologici dalla costruzione consentita di primitive source-agnostic e pipeline generale. Il gate adapter resta NON CHIUSO.
- Nessun MT5 invocato, nessun ordine, nessuna CI/Actions.


## 2026-11-24 — FVG interaction lifecycle nel Market State

- Aggiunta `track_fvg_interactions`: registra la prima interazione zona, il primo raggiungimento midpoint, il primo raggiungimento del far edge e la prima chiusura oltre il far edge per ogni FVG.
- Solo barre chiuse; ogni interazione diventa disponibile all'open della barra successiva. L'ultima barra senza successiva non viene trattata come confermata.
- CLI produce `fvg_interactions.parquet`; Market State include `fvg_interactions` e passa allo schema `0.4.0`.
- Le interazioni restano osservazioni geometriche: nessuna inferenza automatica di mitigazione/invalidation, nessuna qualificazione AMD/BPR, nessun segnale operativo.
- Test aggiunti per lifecycle, causalità, ultima barra non chiusa e filtro Market State; NON ESEGUITI.
- Nessuna chiamata MT5, nessuna CI/Actions, nessun ordine.


## Aggiornamento 24 novembre 2026 — Evidence Graph Engine prima tranche

**Implementazione runtime completata nel repository (non ancora validata eseguendo test):**
- Aggiunto `src/market_intelligence/evidence_graph.py` con `build_evidence_graph()`.
- Nodi deterministici per `swing_points`, `structure_events`, `fair_value_gaps`, `fvg_interactions` e `liquidity_pools`.
- Ogni nodo espone node ID stabile, tipo, collection/identity sorgente, strumento, timeframe, event_time, available_at, epistemic_class, source, detector_version e payload originale normalizzato.
- Arco FVG interaction → FVG basato su `fvg_id`; arco structure event → swing basato su `level_pivot_time`. Riferimenti non univoci/non disponibili non producono archi.
- Nessun support/contrary link, punteggio di confluenza o probabilità inferiti; vietati collegamenti per prossimità.
- `cli.py analyze-features` crea il grafo con lo stesso `analysis_as_of` usato da Market State. Il grafo viene incorporato in `market_state.json`; riepilogo CLI include node/edge count.
- `market_state.py` schema `0.5.0`.
- Test aggiunti: `tests/test_evidence_graph.py`, aggiornati `tests/test_market_state.py` e `tests/test_cli.py`. Tutti NON ESEGUITI.
- Nessun import/lint/CI/Actions, MT5, replay, backtest, ordine o deployment eseguito.

**Review statica residua:** verificare la stabilità delle identità composte su timestamp reali dei diversi DataFrame; ampliare il grafo solo con riferimenti sorgente espliciti e con semantica verificabile. Non introdurre ancora relazioni support/contrary automatiche.

**Prossima attività di prodotto:** collegare anche i livelli di riferimento/sessione e gli eventi di liquidità al grafo con chiavi canoniche esplicite; quindi progettare un primo evidence bundle che alimenti scenari descrittivi, senza score o trade decision.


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


### Estensione Scenario Engine — chiarimenti di review statica

- Le condizioni trigger e invalidation dichiarano esplicitamente collection, field path, operator e valore; nessuna esecuzione dinamica di codice.
- Le collection usate dalle condizioni diventano automaticamente sorgenti obbligatorie. Se non sono state fornite al grafo, lo scenario è INSUFFICIENT_DATA, non WAITING o ACTIVE.
- Il timeframe della definizione deve corrispondere a quello del grafo valutato; l'integrazione multi-timeframe resta un passaggio successivo.
- horizon_minutes è solo metadato descrittivo nella prima tranche: non viene applicata una scadenza artificiale in assenza di una regola esplicita per l'istante di attivazione.
- Nessuna regola metodologica reale è ancora configurata in config/scenarios.example.json, intenzionalmente vuoto.


### Multi-Timeframe Evidence Integration — unificazione dei dossier (24 novembre 2026)

- Aggiunta `merge_evidence_graphs()` in `evidence_graph.py`: unisce i grafi per timeframe mantenendo `timeframe` originale su ogni nodo, cutoffs sorgente e provenance.
- I nodi successivi al cutoff MTF vengono esclusi; gli archi sono mantenuti soltanto se entrambi gli estremi sono presenti. ID duplicati e mismatch di strumento/timeframe sono rifiutati.
- Il comando `analyze-mtf` è ora registrato nel CLI (prima esisteva la funzione ma non il subcommand nel parser). Legge i Market State dei timeframe richiesti, aggrega Evidence Graph e costruisce dossier BULLISH/BEARISH multi-timeframe.
- Nessun voto tra timeframe: l'allineamento resta descrittivo e i conflitti sono conservati. Le sorgenti prive di snapshot graph sono elencate separatamente; la copertura incompleta non viene trasformata in conferma.
- Test aggiunti per merge, cutoff, collisioni ID e wiring CLI, NON ESEGUITI.


## 2026-11-24 — Scenario Engine multi-timeframe collegato alla pipeline

**Obiettivo:** valutare scenari dichiarativi sul grafo Evidence unificato, senza voto tra timeframe e senza introdurre predicate metodologici.

### Modifiche runtime
- evidence_graph.py: schema 0.2.0; merge_evidence_graphs espone source_coverage_by_timeframe e rifiuta nodi con instrument/timeframe incoerente.
- scenario_engine.py: output 0.2.0; supporta timeframe=MULTI, timeframes espliciti, condizioni con timeframe obbligatorio e required_sources tipizzati per timeframe. Missing timeframe/source => INSUFFICIENT_DATA; le condizioni restano separate per timeframe.
- cli.py: helper condiviso per caricare la configurazione; analyze-mtf accetta --scenarios-config, valuta il grafo merged e salva gli scenari nel multi_timeframe_context.json. Compatibilità loader con scenario-config/0.1.0 e 0.2.0.
- market_state.py: fallback Evidence Graph aggiornato allo schema 0.2.0.

### Test
Aggiunti/aggiornati test in test_evidence_graph.py, test_scenario_engine.py, test_cli.py, test_market_state.py e test_evidence_bundle.py. Coprono coverage per timeframe, identity mismatch, scenari MTF attivi/non confermati, assenza timeframe/sorgente, configurazione esplicita, immutabilità della configurazione e loader 0.2.0.

**Test NON ESEGUITI.** Nessun import, lint, replay, backtest, CI/Actions, MT5 o ordine eseguito. Nessuna modifica al database SQLite o al Risk Engine. Nessun adapter metodologico.

### Decisioni e limiti
- Nessuna maggioranza tra timeframe: ogni condizione punta al timeframe dichiarato e tutte le condizioni trigger sono congiuntive.
- Sorgente presente ma senza eventi non equivale a dato mancante né a prova contraria.
- Nessuna probabilità, score, confluence o autorizzazione operativa.
- Il gate docs/17 §32.4 resta NON CHIUSO.
- A-015 runner presente ma NON VALIDATO; A-016 resta bloccato.

**Commit runtime/test principali:** 19c98aba, 9353ffaa, d344ab47, 86f81c0, 5f12f17, 3572a5bb, 3ff2826d, 21ce305c, 46442469, aee5f4e6, c1c2d29a, 32693e58, 7761fc05, 37d151b2, 3b07883b, 3b44fdc3.
**Prossimo passo:** proseguire con la linea Macro/Intermarket partendo da data contract, source registry, disponibilità/licenze/costi e provenienza; nessun provider va implementato prima della verifica della fonte e della semantica dei dati.


### Chiusura tranche MTF — versione del contesto e review statica

- multi_timeframe.py e test_multi_timeframe.py aggiornati al context schema 0.2.0 per includere la valutazione scenari.
- Review statica finale: rimossa una definizione helper duplicata; validata la coerenza tra chiavi di source_coverage_by_timeframe e timeframe del grafo; normalizzati i selettori timeframe senza mutare la configurazione; corretta un'asserzione statica CLI non allineata al punto d'integrazione.
- Test aggiuntivi per coverage map incoerente e whitespace nei selettori. Tutti i test restano NON ESEGUITI.
- Commit di rifinitura: 924f7eb6, 9b7eff95, 5434df39, 3d1b3d44, 14f944f0, 238df14b, 19920fd5, d97efd91.


## 2026-11-24 — Prima tranche Macro Data Acquisition

**Obiettivo:** iniziare l'acquisizione macro/intermarket con una fonte ufficiale zero-cost-first, senza confondere observation date e publication/availability time.

### Codice aggiunto
- src/market_intelligence/macro_data.py: contratto MacroObservation 0.1.0; Decimal, unità/frequenza/geografia, source ID/URL, observation_date, retrieved_at, available_at, published_at, vintage/revision fields, epistemic class, validazione timezone e metodo known_by(cutoff).
- src/market_intelligence/treasury_rates.py: adapter read-only U.S. Treasury XML per curve nominali e reali; parsing Atom/OData; missing values per serie; SHA-256 del payload; raw XML e snapshot JSON persistiti con replace atomico.
- src/market_intelligence/cli.py: comando sync-treasury-rates con anno, curva nominal/real e timeout configurabile.
- Archivio previsto: data/macro/treasury_rates/{curve}/year=YYYY; nessun dato scaricato in questa sessione.

### Integrità temporale
La fonte documenta la data di osservazione ma non fornisce all'adapter un publication timestamp storico verificato né una storia vintage/revision completa. published_at resta null. available_at è il primo momento in cui il sistema osserva il dato (retrieved_at). I record non sono utilizzabili in replay con cutoff precedente alla prima acquisizione. Nessun release time viene inventato.

### Test e stato
Aggiunti tests/test_macro_data.py e tests/test_treasury_rates.py; esteso tests/test_cli.py. Test NON ESEGUITI. Endpoint live, nomi campi, licenza e qualità del feed restano da verificare; Source Registry SRC-TREASURY-DAILY-RATES-XML-2026-A resta DISCOVERED. Nessun dato acquisito, nessun import/test/lint/CI/backtest/MT5/ordine eseguito.

### Limiti
Non sono ancora presenti consensus/actual/revisions, calendar, FRED/BLS/BEA ingestion, intermarket features, macro Evidence Graph integration o Forecast Ledger. Nessun valore Treasury produce direzione o segnale.


### Estensione della tranche Treasury — feature e comando analyze-macro (24 novembre 2026)

- Aggiunto macro_features.py: 2s10s nominal slope e 10Y nominal-minus-real breakeven proxy in basis points.
- Le feature richiedono esattamente la stessa observation_date e record disponibili al cutoff. Nessun forward-fill/interpolation.
- Aggiunto load_treasury_snapshots(): verifica schema snapshot, raw XML presente/hash SHA-256, source ID/URL, first-seen timestamp e observation identity prima di consentire l'analisi.
- CLI analyze-macro carica l'archivio locale, calcola le feature e scrive data/macro/macro_context.json con as_of, dipendenze, missing inputs e limitazioni.
- Test aggiunti: tests/test_macro_features.py; estesi test_treasury_rates.py e test_cli.py. NON ESEGUITI.
- Limiti: breakeven è un proxy, non expected inflation pura; nessuna correlazione, causalità, regime o bias XAUUSD/Nasdaq. Nessun dato live scaricato.
- Audit IDs: A-037 MacroObservation/Treasury adapter; A-038 Treasury curve feature engine. A-036 rimane assegnato al mapping MT5 contract size.


### Gate fail-closed della fonte Treasury

La Source Registry resta DISCOVERED. Il comando sync-treasury-rates ora blocca la rete per default e richiede --source-verified, conferma esplicita che endpoint, nomi/semantica dei campi, termini/licenza e copertura siano stati revisionati. La flag non promuove automaticamente lo stato del Source Registry e non sostituisce la registrazione delle evidenze di review. Test statico/funzionale scritto ma NON ESEGUITO.


### Review fonte Treasury — field map e metadata updated

La pagina ufficiale Treasury documenta l'aggiunta di BC_1_5MONTH dal 18 febbraio 2025; il mapping nominale è stato esteso. L'esempio XML ufficiale mostra anche Atom updated a livello feed ed entry: l'adapter li conserva come raw metadata, senza interpretarli come publication timestamp. Test fixture aggiornato, NON ESEGUITO. La verifica del payload live resta bloccata dalla review manuale.


## 2026-11-24 — Macro Evidence Graph (A-039)

- Nuovo runtime: `src/market_intelligence/macro_evidence_graph.py`, grafo macro daily separato dal grafo price-action per strumento/timeframe.
- `macro_features.py` include `source_observations` point-in-time selezionate nel contesto macro; `analyze-macro` costruisce e persiste `evidence_graph` dentro `macro_context.json`.
- Nodi distinti `MACRO_OBSERVATION/OBSERVATION` e `MACRO_FEATURE/CALCULATION`; archi `DERIVED_FROM` basati su observation ID espliciti.
- Validazioni: cutoff, disponibilità feature non anteriore agli input, stessa observation date, dipendenze presenti, identità univoche e valori finiti. Nessuna inferenza direzionale/causale.
- Test aggiunti: `tests/test_macro_evidence_graph.py`, wiring statico in `tests/test_cli.py`, coverage in `tests/README.md`. Tutti NON ESEGUITI.
- A-039 in docs/37: corretto staticamente. Il grafo macro non è ancora fuso nel grafo intraday/MTF; non esiste una regola cross-asset/temporal alignment validata.
- Source Registry Treasury resta DISCOVERED; nessuna acquisizione live, nessuna promozione della fonte.
- Vincoli rispettati: nessun test/import/lint/CI/Actions/replay/backtest/MT5/ordine; nessuna PR/branch/merge.

Commit di tranche: `dd303a9` (macro graph), `fec834c` (source observations), `65a00b4` (CLI), `6326463` (graph tests), `a836d54` (CLI test), `cb136ee` (tests README), `3e3dcfa` (macro docs), `dc957c3` (audit A-039).

### Prossimo passo
Review statica approfondita del nuovo grafo e del contratto macro; poi definire il collegamento macro→Scenario Engine senza unire timeframe incompatibili o introdurre bias direzionali. Prima di creare scenari operativi servono eventi macro, release timestamps e consenso/actual point-in-time verificabili. Continuare la revisione integrale dei Markdown ancora non letti riga per riga.

### A-039 — review statica e hardening lineage

La review statica del nuovo grafo ha aggiunto controlli su availability_basis e temporal_integrity_status, publication timestamp quando dichiarato, observation identity ricalcolata dai campi sorgente, dipendenze composte da ID stringa e source_ids coerenti con gli input effettivi. Test aggiunti per identity tampering, source mismatch, availability basis e dependency type; NON ESEGUITI. Nessuna esecuzione di codice.

## 2026-11-24 — BLS CPI/Employment Data Adapter (A-040)

- Nuovo modulo src/market_intelligence/bls_data.py: adapter read-only BLS Public Data API v1 per CPI-U all items SA (CUSR0000SA0) e total nonfarm employment SA (CES0000000001). Allowlist chiusa; niente serie arbitrarie.
- Parser mensile: Decimal, footnotes, M13 annual average escluso esplicitamente, rifiuto di serie mancanti/non richieste, periodi duplicati/fuori range e risposta API non riuscita.
- Snapshot raw JSON + normalizzato con SHA-256; loader point-in-time verifica schema, hash, source identity, serie/unità, first-seen timestamps, source record ID e observation identity. Copie identiche tra snapshot deduplicate; valori revisionati restano nuove osservazioni first-seen.
- CLI sync-bls-series --start-year --end-year --source-verified con gate manuale fail-closed; analyze-macro include snapshot BLS locali nel Macro Evidence Graph.
- Source Registry aggiunto SRC-BLS-PUBLIC-DATA-API-V1-2026-A, status DISCOVERED. API v1: 25 query/giorno, 25 serie/query, 10 anni/query; BLS documenta un giorno di lag e assenza di metadata/vintage/release timestamp nella risposta. Nessun consenso o surprise prodotto.
- Test aggiunti tests/test_bls_data.py, CLI wiring in tests/test_cli.py, README e docs/02, docs/17, docs/33, docs/37 aggiornati. NON ESEGUITI.
- Nessuna acquisizione live, import, lint, CI/Actions, replay, backtest, MT5 o ordine.

Commit A-040: 816dee4 (adapter), 78e0d61 (snapshot/dedup), 5767eb7 (CLI), 17afab3 (test adapter), 8b641d1 (CLI test), 90fcedb (snapshot validation), 0b3f92f (series validation), c2e9af8 (CLI output), 22a6110 (Source Registry), a918748 (macro docs), ff60ae8 (integration contract), f974da6 (audit), 14adffa (test docs), c4b180f (README), d6f9eeb (src README).

### Prossimo passo
Review statica dell'adapter BLS e dei loader, quindi costruire feature macro mensili solo dopo aver formalizzato la gestione point-in-time delle revisioni: CPI m/m e y/y, payroll change e unemployment rate devono restare calcoli distinti, non sinonimi di surprise ufficiale. Il prossimo blocco mancante è un calendario release ufficiale e, separatamente, un provider di consenso con snapshot timestamped; nessun consensus sintetico.

## 2026-11-24 — BLS Macro Feature Engine e observation versions (A-041)

- Nuovo modulo src/market_intelligence/bls_features.py: CPI-U all items SA m/m %, CPI-U all items SA y/y % e variazione m/m del livello total nonfarm in migliaia.
- Calcolo solo su mese precedente o 12 mesi prima esatti; missing input se il mese richiesto manca, nessuna interpolazione/forward fill.
- Selezione point-in-time della revisione più recente nota al cutoff; conflitti tra valori con stesso available_at bloccano il calcolo. available_at della feature = massimo available_at delle dipendenze.
- Feature epistemic class CALCULATION, formula/unità/dependency group espliciti e dipendenze su observation_version_id.
- Introdotto observation_version_id distinto da observation_id: conserva revisioni e reversioni anche quando un valore torna uguale a una versione storica. Macro Evidence Graph verifica l'hash versione e crea nodi separati.
- CLI analyze-macro integra feature BLS nel grafo e conserva bls_feature_status/latest/missing inputs separati.
- Test aggiunti tests/test_bls_features.py e ampliati tests/test_bls_data.py, test_cli.py, tests README. NON ESEGUITI.
- Audit A-041 in docs/37; docs/02, docs/17, docs/33, README e src README aggiornati.
- Nessun download live, import, lint, CI/Actions, replay, backtest, MT5 o ordine.

Commit A-041: 08eddad (feature module), ce51e48 (series mapping), 5c0aee5 (CLI integration), ebae158 (feature tests), be706f3 (CLI tests), 8c8de1a (version IDs), c19135b (graph version nodes), 86043af (feature version dependencies), 488cac7 (identity diagnostics), d05ed92 (BLS loader tests), a01b4bc (feature tests update), 59642b3 (graph version validation), 21c3947 (version tampering test), 09b6e7a (version collision guard), ae6f025 (collision test), fddf92c (macro docs), f4f5339 (integration contract), aebb73b (audit), d722882 (test docs), 30d8760 (README), 52cb792 (src README), 9d64430 (Source Registry).

### Prossimo passo
Review statica completa dei moduli BLS e macro graph; quindi progettare il calendario release ufficiale separato dai valori API e valutare un provider di consensus con historical snapshots e licenza/costo. Non confondere release timestamp, first-seen API retrieval e consensus forecast. Solo dopo queste basi estendere gli eventi a CPI/PCE/NFP/FOMC e Scenario Engine.

## 2026-11-24 — Point-in-time archive metadata hardening (A-042)

- Review statica ha rilevato che il loader Treasury filtrava i dati al cutoff solo nel feature builder, ma esponeva conteggi di tutti gli snapshot archiviati anche successivi ad as_of.
- load_treasury_snapshots(root, as_of=...) filtra ora records e archive metadata (snapshot_count/observation_record_count) per retrieval time; analyze-macro passa lo stesso cutoff a Treasury e BLS.
- Gli snapshot successivi vengono comunque verificati per integrità, ma non compaiono nell'output storico o nei conteggi esposti.
- Test aggiunti in tests/test_treasury_rates.py e test statico CLI in tests/test_cli.py; NON ESEGUITI. Audit A-042 aggiunto in docs/37; docs/02, docs/17 e tests README aggiornati.
- Nessun import/test/lint/CI/Actions/replay/backtest/MT5/ordine eseguito.

## 2026-11-24 — Raw-to-normalized reconciliation Treasury/BLS (A-043)

- Review statica: il raw hash e l'observation identity non dimostravano da soli che i record normalizzati derivassero davvero dal payload raw; un valore locale alterato con ID ricalcolato poteva superare quei controlli.
- load_treasury_snapshots rianalizza ora XML raw con i parametri snapshot e confronta metadata e record normalizzati completi.
- load_bls_snapshots rianalizza JSON raw con range/serie/retrieved_at registrati e confronta metadata e record completi, inclusi observation_id/version_id.
- Test aggiunti per alterazione di value/raw_value con ID ricalcolati e payload raw invariato; loader deve fallire. NON ESEGUITI.
- A-043 aggiunto a docs/37; docs/02, docs/17 e tests README aggiornati. La verifica prova coerenza raw→normalized, non autenticità crittografica della fonte.

### Ricerca fonti calendario release — BLS/BEA

- Registrati come DISCOVERED i candidati BLS CPI/Employment Situation/Online Calendar ICS e BEA Release Schedule in docs/33.
- BLS pubblica reference month, release date e release time; il calendario nazionale copre la maggior parte dei comunicati ed è aggiornato quando necessario, spesso almeno una settimana prima. Timezone/offset e formato ICS non ancora verificati direttamente.
- BEA pubblica date/orari per GDP e Personal Income and Outlays/PCE; i singoli comunicati espongono timestamp embargo EDT/EST. Manca ancora un parser snapshot e una policy di revisione schedule.
- Nessun event adapter implementato o acquisito live; nessun provider consensus selezionato.

## 2026-11-24 — BLS Release Calendar Engine (A-044)

- Nuovo modulo src/market_intelligence/economic_calendar.py: parser delle pagine ufficiali BLS CPI ed Employment Situation, allowlist chiusa.
- Estrae reference month, release date e release time; valida 08:30 per i due PFEI e converte America/New_York in UTC tramite ZoneInfo, con offset DST corretto.
- Eventi distinguono event_id stabile, event_version_id first-seen, scheduled_local/scheduled_at, retrieved_at/available_at e actual publication. actual_published_at resta null e actual_release_verified false.
- Snapshot raw HTML + normalizzato SHA-256; loader ricalcola il parsing dal raw, filtra as_of e conserva modifiche/reversioni. Snapshot invariati non duplicano la versione evento.
- Nuovo CLI sync-bls-release-calendar --release-type CPI|EMPLOYMENT_SITUATION --source-verified, fail-closed senza flag.
- analyze-macro carica il calendario locale e include eventi futuri conosciuti al cutoff in release_calendar; non genera bias o score di rischio evento.
- Test aggiunti tests/test_economic_calendar.py e wiring tests/test_cli.py. NON ESEGUITI.
- Fonti ufficiali verificate: BLS CPI schedule, Employment Situation schedule, dissemination policy (PFEI 08:30 Eastern Time). BLS ICS non usato perché content type text/calendar non verificabile nell'ambiente; BEA adapter non implementato.
- Source Registry resta DISCOVERED; nessun fetch live eseguito. A-044 aggiunto a docs/37; docs/02, docs/17, docs/33, README, src README e tests README aggiornati.
- Nessun import/test/lint/CI/Actions/replay/backtest/MT5/ordine/deployment eseguito.

### Hardening A-044 — stato schedule corrente e URL canonico

- Il loader espone separatamente storico versioni e current_schedule_events, derivato dall'ultima snapshot conosciuta per ciascuna pagina. analyze-macro calcola le prossime release dal set corrente; eventi non più presenti non restano erroneamente imminenti. L'assenza non viene chiamata cancellazione.
- Corretto l'endpoint BLS Employment Situation con la capitalizzazione canonica `empSit.htm`, verificata sulla pagina ufficiale. Nessun download live eseguito.

## 2026-11-24 — Portabilità parser calendario su Windows (A-045)

- Review statica ha rilevato che strptime con nomi mese inglesi dipende dalla locale del processo; una workstation italiana può non interpretare correttamente November/Nov.
- Sostituito con mapping esplicito dei mesi inglesi e parsing numerico data/ora, indipendente dalla locale.
- Aggiunta dipendenza tzdata>=2024.1 per garantire ZoneInfo America/New_York su Windows senza database IANA di sistema.
- Test aggiunto per September/Sept.; NON ESEGUITO. Nessuna installazione dipendenze o import.
- Audit A-045 in docs/37; docs/02, docs/17 e tests README aggiornati.
- Ulteriore hardening: loader verifica che nomi file snapshot/raw corrispondano a retrieval timestamp e SHA-256; rifiuta due snapshot della stessa pagina con timestamp identico per non rendere ambiguo l'ordine. Nessun test eseguito.



## 2026-11-24 — Visione Market Intelligence 360° e prima slice Forecast Ledger

- Consolidata nel Blueprint docs/11 la visione vincolante: market context multi-day/multi-timeframe con storico precedente all'avvio, macro/Fed/Cina/geopolitica, intermarket, corporate drivers Nasdaq, options/dealer positioning quando verificabili, prospettive retail/istituzionale/experienced trader, scenari pre-evento, no-trade intelligence e learning loop senza look-ahead.
- Precisato che win rate non è obiettivo isolato: valutare expectancy netta, profit factor, payoff, drawdown, costi, slippage, rischio di coda e stabilità fuori campione; nessuna promessa di profitti continui.
- Consolidato il ruolo delle tre famiglie Pine senza autorizzare adapter: Contrarian Level Strength PRO v20 FIX, AMD, TrendSurfer 8.6/8.67 (discrepanza ancora aperta). Riuso di primitive condivise, provenance, lifecycle, invalidazioni e anti-double-counting. Gate docs/17 §32.4 resta NON CHIUSO.
- Registrata la valutazione selettiva della repository Jakeschincariol/day-trader-skill: pattern scanner/news/alerts/risk/workflow come riferimenti; non importare il sistema Claude/Alpaca/Yahoo in blocco; limiti del random time-machine esplicitati.
- Aggiunto src/market_intelligence/forecast_ledger.py: persistenza file-based di forecast e NO_TRADE immutabili, cutoff informativo, evidence refs, hash SHA-256 e outcome separati dopo il termine dell'orizzonte.
- Aggiunto tests/test_forecast_ledger.py con casi per immutabilità/idempotenza, no-trade, cutoff, timestamp timezone-aware, conflitti ID, outcome post-horizon e rilevamento tampering.
- Aggiornati Blueprint, specifica Macro Surveillance, contratto MIE, README sorgenti, Audit Crosswalk e Handoff.
- Limiti: ledger non ancora collegato a CLI/Scenario Engine; non è calibrazione né causal replay; macro Treasury/BLS resta parziale e Source Registry DISCOVERED; options/news/corporate feeds non implementati; adapter Pine bloccati dal gate.
- Nessun test, import, lint, replay, backtest, GitHub Actions/CI, download live, connessione MT5, ordine o deployment eseguito.



## 2026-11-24 — Market History Context collegato al multi-timeframe

- Staticamente verificato il flusso esistente: analyze-features legge tutto lo storico Parquet per default (--bars 0); analyze-mtf seleziona il contesto point-in-time dai feature archive. Prima di questa tranche il MTF esponeva soprattutto lo stato più recente, senza un riepilogo storico daily/weekly/monthly.
- Aggiunto src/market_intelligence/market_history.py: aggregazione causale di barre chiuse in periodi di calendario giornalieri, settimanali e mensili, per ogni timeframe richiesto.
- Integrato il modulo in cmd_analyze_mtf; aggiunti --history-days (default 90) e --history-timezone (default UTC); output in multi_timeframe_context.json sotto historical_context.
- Aggiunto tests/test_market_history.py per cutoff/next-bar availability, esclusione del futuro, aggregazioni daily/weekly/monthly, timezone e input invalidi; aggiunta verifica statica del wiring CLI in tests/test_cli.py.
- Precisazione: aggregazioni di calendario, non sessioni broker. Il modulo non sostituisce calendario sessioni, analoghi storici, interpretazione Wyckoff/AMD o vintage point-in-time di macro/news/options.
- Test NON ESEGUITI; nessun import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment.


## 2026-11-24 — Forecast Ledger collegato allo Scenario Engine MTF

- Aggiunto src/market_intelligence/forecast_integration.py: bridge che congela ogni scenario configurato come FORECAST condizionale se ACTIVE, oppure come record NO_TRADE per il relativo stato non attivo (WATCH, WAITING, INVALIDATED, INSUFFICIENT_DATA, NOT_CONFIGURED).
- scenario_engine.py ora conserva nel risultato le definizioni esatte di trigger, invalidation, required_sources e l'eventuale evaluation rule pre-dichiarata.
- analyze-mtf espone --record-forecast-ledger come opt-in esplicito. Richiede --scenarios-config, cutoff corrente predefinito (rifiuta --as-of esplicito/replay storico) e un oggetto evaluation non vuoto per ogni scenario.
- Ogni record conserva cutoff informativo, timestamp di emissione, orizzonte calcolato da horizon_minutes, regole e risultati trigger/invalidation, tutti gli evidence node ID e available_at, hash del grafo e hash del Market History Context.
- I record vengono costruiti e validati tutti prima della prima scrittura; la persistenza è per-record e idempotente. Un errore filesystem durante una sequenza di scritture può comunque lasciare un sottoinsieme di record già persistiti; non esiste ancora una transazione batch multi-file.
- Aggiunti tests/test_forecast_integration.py e coverage statica CLI in tests/test_cli.py. Test NON ESEGUITI.
- Nessun outcome automatico, replay, calibrazione, score, segnale d'ordine o autorizzazione execution: il ledger registra l'assessment e il criterio ex ante, non calcola il risultato futuro.
- Nessun test/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.


## 2026-11-24 — Outcome Evaluator point-in-time e CLI locale

- Definito schema eseguibile forecast-evaluation/0.1.0: metric closed_bar_threshold, timeframe, field close, operator gt/gte/lt/lte/eq, threshold numerico finito e policy last_closed_bar_available_by_horizon_end.
- forecast_ledger.py ora valida lo schema evaluation; gli outcome possono riportare CONDITION_MET e CONDITION_NOT_MET oltre a INDETERMINATE e agli stati già previsti.
- Aggiunto src/market_intelligence/outcome_evaluator.py: seleziona l'ultima barra il cui close è dimostrabilmente disponibile entro horizon_end (availability = apertura barra successiva), confronta il close con la regola congelata e registra un outcome separato.
- Se non esiste una barra chiusa eleggibile, l'outcome è INDETERMINATE, non un fallimento della condizione.
- Aggiunto comando locale evaluate-forecast --forecast-id [--evaluated-at], che legge esclusivamente il Parquet locale del timeframe dichiarato e persiste il risultato nel Forecast Ledger.
- Il risultato dichiara sempre profitability_assessment=NOT_EVALUATED: il confronto soglia non è P&L, trade simulation o edge.
- Aggiunti tests/test_outcome_evaluator.py e aggiornati test ledger/bridge/CLI. Test NON ESEGUITI; nessun comando CLI eseguito, nessun import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment.


## 2026-11-24 — Causal Scenario Replay su archivi locali

- Aggiunto src/market_intelligence/replay.py: replay di scenari configurati su una timeline di disponibilità delle barre chiuse del timeframe di riferimento.
- A ogni cutoff ricostruisce il contesto MTF, filtra i nodi del grafo tramite available_at <= as_of, ricalcola gli scenari e conserva stati/coverage/evidence node IDs e hash del grafo.
- La timeline usa l'apertura della barra successiva come prova di disponibilità della close; la barra più recente senza successiva apertura è esclusa.
- Il report include hash dei Parquet, snapshot dei grafi e configurazione scenari; replay_id deterministico; scrittura JSON immutabile e idempotente.
- Aggiunto CLI replay-scenarios con start/end timezone-aware, clock timeframe, step-bars e limite massimo snapshot. Usa solo archivi locali; non esegue fetch o connessioni MT5.
- Aggiunti tests/test_replay.py e coverage CLI in tests/test_cli.py. Test NON ESEGUITI.
- Limiti: replay di stati Scenario Engine, non backtest o P&L; eredita la semantica available_at degli archivi; non ricostruisce vintage macro/news/options non archiviate; non calcola probabilità, edge o majority vote.
- Nessun comando CLI, test/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.


## 2026-11-24 — Forecast Quality Report descrittivo

- Aggiunto src/market_intelligence/forecast_analytics.py: aggrega forecast/no-trade e i rispettivi outcome immutabili.
- I gruppi restano separati per record_type, scenario_id e fingerprint della evaluation rule; non si aggregano metriche diverse.
- Per ogni gruppo espone conteggi forecast, pending, outcome history, status più recente e observed_condition_match_fraction sui soli CONDITION_MET/CONDITION_NOT_MET.
- Gli outcome INDETERMINATE restano distinti ed esclusi dal denominatore della condizione.
- Aggiunto CLI forecast-report con output JSON a console e percorso opzionale --output.
- Il report è descrittivo: la frequenza osservata non è probabilità predittiva; una condizione verificata su NO_TRADE non significa automaticamente che la decisione di non operare fosse sbagliata.
- Nessun P&L, win rate, expectancy, profit factor, drawdown, costi o slippage calcolati.
- Aggiunti tests/test_forecast_analytics.py e coverage CLI in tests/test_cli.py. Test NON ESEGUITI.


## 2026-11-24 — Risk Engine candidate sizing: policy validity e scope

- Hardening di src/market_intelligence/risk_engine.py: RiskPolicy ora include account_scope, valid_from, valid_until e approval_reference; TradeProposal include proposed_at.
- La policy è valutata nella finestra semiaperta [valid_from, valid_until) e deve essere associata allo stesso account_scope dello snapshot.
- Policy fuori validità o scope mismatch → REJECTED; timestamp/policy window non verificabili o approval reference assente → INSUFFICIENT_DATA.
- PositionSizingResult conserva i riferimenti di validità e approvazione insieme agli snapshot IDs.
- Aggiunti test per policy scaduta/non ancora valida, scope errato, approval reference mancante e timestamp naive/finestra invalida. Test NON ESEGUITI.
- Il riferimento di approvazione è audit metadata, non firma digitale. Risk Gate completo non implementato; pending exposure, margin estimator, daily risk ledger, drawdown e portfolio aggregation restano gap.

## 2026-11-24 — Macro point-in-time integrato nel Causal Scenario Replay (A-053)

- Esteso `src/market_intelligence/replay.py`: a ogni cutoff del replay viene ricostruito anche il Macro Evidence Graph separato, usando esclusivamente osservazioni Treasury/BLS con `available_at <= cutoff`.
- Il replay ricalcola al cutoff le feature Treasury (2s10s e breakeven proxy) e BLS (CPI MoM/YoY e variazione mensile total nonfarm) a partire dagli archivi locali verificati. Non usa il solo `macro_context.json` corrente.
- Il riepilogo per snapshot conserva scope, conteggi, node IDs, hash del grafo, coverage e ultime feature con dipendenze esplicite. Il grafo macro non viene fuso nel grafo tecnico e non produce voto, bias direzionale o causalità.
- CLI `replay-scenarios` carica gli archivi locali Treasury/BLS, li include negli input hash e li passa al replay. Nessun fetch di rete e nessuna connessione MT5.
- Test aggiunti in `tests/test_replay.py` per archivio vuoto, assenza esplicita del dominio e disponibilità BLS che entra soltanto al primo cutoff successivo a `available_at`. Test statico CLI aggiornato in `tests/test_cli.py`.
- Test scritti ma **NON ESEGUITI**. Nessun import, lint, CLI, replay, backtest, CI/Actions, MT5, ordine o deployment eseguito.
- Limiti: solo fonti Treasury/BLS attualmente allowlisted; first-seen availability, non timestamp originale di pubblicazione; vintage storiche mancanti non ricostruite; calendario release, consensus, actual/surprise, news/geopolitica/options e altri domini non inclusi in questa tranche.
- Commit codice/test: `2f42f621839957cf8effd2d288652053575e0715`, `a4a7944c23339365c334bfe8b15c036e24f1468a`, `99e13ed79810f62bd9f4b14d63d85357a23b67e5`, `701ff52c24620ca8ae600477d71ec2a4b0f5712f`, `213c671cfd395584265584b87472756ec4155ff8`, `7122274c32ce3f31e6d3930f6cccb5d76267fe7e`, `656d07c280348f797d5c4442eea124830ffe9bbb`.

## 2026-11-24 — Prima Episodic Memory derivata dal replay (A-054)

- Il replay conserva ora `evidence_bundles` bullish/bearish a ogni cutoff, mantenendo separati supporting, contrary, neutral e unclassified. La classificazione resta basata solo sui campi direzionali espliciti delle sorgenti; nessun conteggio è un voto.
- Nuova funzione `build_replay_episodes` in `replay.py`: raggruppa gli stati contigui di ogni scenario in episodi immutabili derivati dal report, con ID deterministico legato al replay sorgente.
- Ogni episodio conserva: strumento/scenario/ipotesi/stato; intervallo dei cutoff del replay; contesto timeframe; ID delle evidenze tecniche e macro; metadati delle evidenze classificate; hash del grafo macro iniziale/finale e feature/dependency summary; analisi trigger/invalidation iniziale e finale; disaccordi per ipotesi.
- Decisione, esito e revisione sono marcati esplicitamente `NOT_RECORDED` / `NOT_EVALUATED`: il replay non inventa decisioni, trade, no-trade, P&L o review. Lo schema dichiara `PARTIAL_REPLAY_EPISODE`, non HIME completo.
- Separati `replay_cutoff_interval` e `valid_time`: l'intervallo del replay non viene spacciato per il tempo di validità di un evento di mercato. Gli event_time restano nei record di evidenza; i timestamp di acquisizione restano nelle fonti originali.
- Test aggiornati per transizioni WAITING → ACTIVE, disaccordi non classificati e campi decision/outcome esplicitamente assenti. Test NON ESEGUITI.
- Nessun import, lint, CLI, replay, backtest, CI/Actions, MT5, ordine o deployment eseguito.

## 2026-11-24 — Calendario release BLS point-in-time nel replay (A-055)

- `replay-scenarios` carica ora anche gli snapshot locali del calendario BLS CPI ed Employment Situation, verificati raw-to-normalized dal loader esistente.
- A ogni cutoff vengono selezionate soltanto le versioni schedule con `available_at <= cutoff`; per ogni release type viene usato lo snapshot completo più recente già noto; questo conserva anche le rimozioni di eventi dalla schedule.
- Ogni snapshot del replay conserva eventi noti, upcoming events, event/version IDs, scheduled_at (UTC), orario locale/timezone, first-seen availability e hash del calendario.
- `actual_published_at` resta null e `actual_release_verified=false` finché non esiste un detector/prova dedicata. Scheduled time non è trattato come publication time.
- Gli episodi includono le versioni degli eventi schedule viste durante l'intervallo e gli ID/hash del calendario all'inizio/fine.
- CLI include gli hash di raw HTML e snapshot JSON del calendario nel set di input. Nessun fetch di rete.
- Test scritti per revisione schedule visibile solo dal cutoff di first-seen availability; test NON ESEGUITI. Nessun import/CLI/replay/backtest/CI/MT5/ordine/deployment.
- Limiti: solo CPI ed Employment Situation BLS; nessun actual release detector, consensus provider, surprise, PCE/FOMC/BEA o news/geopolitica.

## 2026-11-24 — Retrieval esatto della Episodic Memory (A-056)

- Nuovo modulo `src/market_intelligence/episodic_memory.py`: ricerca locale dei `replay-episode/0.1.0` contenuti nei report immutabili di replay.
- Filtri esatti: strumento, scenario_id, stato, ipotesi e intervallo temporale dei cutoff. Ordinamento per episodio più recente e limite massimo risultati.
- Verifica che il replay_id corrisponda al digest dei parametri e che ogni episodio punti allo stesso replay sorgente.
- Nuovo comando CLI `search-replay-memory`; nessun accesso di rete, vector DB o similarity score.
- Il risultato espone `REPLAY_PARAMETER_ID_MATCHED_CONTENT_NOT_AUTHENTICATED`: l'identità dei parametri è controllata, ma il contenuto del report non è autenticato crittograficamente.
- Test aggiunti in `tests/test_episodic_memory.py` e coverage CLI in `tests/test_cli.py`. Test NON ESEGUITI.
- Limiti: ricerca solo su episodi parziali da replay; decisioni/outcome/review possono mancare; non è ancora Historical Case Library completa né memoria semantica/vector.

### Commit checkpoint — tranche replay/macro/HIME (24 novembre 2026)

Ultimo commit codice/test prima di questo aggiornamento documentale: `dba96f2903d37777661d4fcb2a07f28563f97089`.

Commit principali:
- Macro graph nel replay: `2f42f621839957cf8effd2d288652053575e0715`, `a4a7944c23339365c334bfe8b15c036e24f1468a`.
- Episodi e disaccordi: `a94c1a58f893d76e3776188c128f9a6e710bee7b`, `0ba40acc005a0cd70192ffc8baa787e0d4f85c0e`.
- BLS schedule snapshot history e replay: `11035d6e4db2b3b6212bb6fd984b806d8e3dd93f`, `043db9c81300ed3b696875cf9bbea0842089115e`, `5645a2fb3cdcf7e3a548c75e11f63e38fd5fd651`.
- Replay identity e compact evidence: `6fe3f12c13a56660bf5f822de7c521901009980a`, `7c7bf85b249e8eac1f6a1dc2305626891d954d3e`.
- Retrieval Episodic Memory: `431a324995e29d8e0fce216786156365748a52be`, `28f1517f86c4b4a01316e75783d64d66d38a0829`, `ad452c386e7c875a6101e5a4bd3423228a7d7acd`, `a4ac7a261fdce129f5be515d584b98c353596e9b`, `dba96f2903d37777661d4fcb2a07f28563f97089`.
- Test file additions/updates sono elencati nei commit dedicati del branch; tutti i test restano NON ESEGUITI.

Confronto GitHub dal checkpoint precedente `53af94536cab274fbaeaca26aa4170049ca8a10e`: 74 commit ahead al momento del confronto. Nessun PR, merge o workflow avviato.
### Checkpoint aggiornato — 24 novembre 2026, fine tranche

Ultimo commit codice/test verificato: `ca93b68485ae440d0cddadbd8599c3d647726289`. Confronto GitHub dal checkpoint `53af94536cab274fbaeaca26aa4170049ca8a10e`: 79 commit fino al codice/test HEAD; successivamente sono stati aggiunti commit documentali di checkpoint. Verificare il commit HEAD corrente prima di riprendere.

Ulteriori correzioni incluse dopo il checkpoint precedente:
- Replay identity ora include digest dei contenuti macro e degli snapshot completi BLS.
- Il calendario replay usa l'ultimo snapshot completo per release type, quindi gestisce anche eventi rimossi; il report per cutoff conserva riepiloghi compatti e l'episodio conserva le versioni complete viste nell'intervallo.
- Per ridurre duplicazioni, Evidence Bundle per cutoff è un riepilogo compatto; i metadati completi delle evidenze sono conservati una volta nell'episodio.
- Retrieval esatto locale è disponibile come modulo/CLI, con integrità dichiarata come non autenticata a livello contenuto.

Test scritti ma NON ESEGUITI. Nessun import, lint, CLI, replay, backtest, CI/Actions, MT5, ordine o deployment.

## 2026-11-24 — Decision Memory e No-Trade Sessions (A-057)

- Nuovo modulo `src/market_intelligence/decision_memory.py`: registrazione append-only di decisioni esplicite e sessioni dichiarate senza operazioni.
- Decision record `decision-record/0.1.0`: strumento, decision_at (valid time), recorded_at (transaction time), information_cutoff, actor HUMAN/SYSTEM/HYBRID, decision_type, rationale, scenari/forecast/analisi/evidenze collegate, divergenze, risk assessment, stato di autorizzazione e riferimenti di contesto.
- Tipi decisionali ammessi: TRADE_CANDIDATE, NO_TRADE, DEFER, ESCALATE, CANCEL_CANDIDATE. TRADE_CANDIDATE non è un ordine e non invia operazioni.
- I forecast referenziati devono esistere nel Forecast Ledger, appartenere allo stesso strumento ed essere già stati emessi e conosciuti al cutoff della decisione.
- `no-trade-session/0.1.0`: chiusura esplicita della sessione, motivazione, decisioni collegate e stato separato di verifica esecuzioni.
- `NOT_VERIFIED` è ammesso e non prova assenza di esecuzioni. `RECONCILED_ZERO` richiede evidenze; `USER_ATTESTED_ZERO` richiede identità del dichiarante. Nessuna assenza di dati viene interpretata come zero operazioni.
- Hash SHA-256 dei payload, scrittura esclusiva, retry identico idempotente e conflitto su ID riutilizzato con contenuto diverso.
- CLI: `record-decision --input FILE.json` e `close-no-trade-session --input FILE.json`.
- I dati sono salvati sotto `data/decisions` e `data/no_trade_sessions`; i riferimenti forecast puntano separatamente a `data/forecast_ledger`.
- Test aggiunti in `tests/test_decision_memory.py` e coverage CLI in `tests/test_cli.py`. Test NON ESEGUITI.
- Nessun import, lint, CLI, replay, backtest, CI/Actions, MT5, ordine o deployment eseguito.

### Esempi payload A-057

Aggiunti `examples/decision_memory/no_trade_decision.example.json` e `examples/decision_memory/no_trade_session.example.json`. Sono esempi documentali e non dati di mercato o decisioni realmente avvenute.

### Estensione A-057 — Retrieval relazionale Decision Memory

Aggiunti `search_decisions` e `search_no_trade_sessions`, con CLI `search-decision-memory` e `search-no-trade-sessions`. Filtri esatti per strumento, tipo decisione, scenario, intervallo temporale e stato di verifica. Nessuna similarità semantica. Test aggiunti ma NON ESEGUITI.

### Estensione A-057 — Collegamento Decision Memory agli episodi

La ricerca replay restituisce ora una vista `decision_memory_linkage` con collegamenti esatti per source_replay_id, scenario_id, strumento e intervallo decision_at. Le No-Trade Sessions sono collegate attraverso le decisioni già associate e la sovrapposizione temporale. I report di replay restano immutati; nessun match significa NOT_RECORDED, non assenza provata di decisioni.

### Estensione A-057 — Catena Episodio → Decisione → Forecast → Outcome

La vista di ricerca degli episodi include i forecast esplicitamente referenziati dalle decisioni collegate e i relativi outcome dal Forecast Ledger. La catena è transitiva ma basata solo su ID espliciti; gli outcome restano record separati e non vengono convertiti in P&L o metriche di redditività.
### Checkpoint codice/test — 24 novembre 2026

HEAD codice/test: `bc9ae7c341a2be1337256d32383cbd7ec1d7e38f`, 71 commit ahead dal precedente checkpoint `d92f52d9d503456ac3c45f0667dd13136340476e`.

A-057 ora comprende: Decision Memory, No-Trade Sessions, retrieval relazionale esatto, join query-time episodio → decisione → forecast → outcome → sessione, esempi JSON, limiti espliciti su autenticità e assenza di esecuzione. I test sono authored ma NON ESEGUITI.



## 2026-11-24 — Remediation statica A-017: minimizzazione account identifier

- Rimosso `login` da `MT5Adapter.account_context()`; `cmd_mt5_check` stampa quindi soltanto metadati tecnici non identificativi già previsti dal contratto.
- Aggiunto `test_account_context_omits_account_login` in `tests/test_mt5_risk_snapshots.py`, con un oggetto MT5 fittizio che contiene intenzionalmente un login.
- File modificati: `src/market_intelligence/mt5_adapter.py`, `tests/test_mt5_risk_snapshots.py`, `docs/37_AUDIT_REPOSITORY_RUNTIME_CROSSWALK.md`.
- Commit: `c953f5339d33daa6d4b62bcf61508c35037d8174`, `61ee95e263d834123a24154c441300b8d89b1d59`, `1243f489c323bf2f59de213b0e7cd2b0e25a55d8`.
- Verifica: modifica e test riletti staticamente; test NON ESEGUITO. Nessun import, CLI, connessione MT5, lint, CI/Actions o ordine.
- Stato: A-017 corretto nel percorso `account_context → cmd_mt5_check`; resta da verificare l'eventuale presenza di identificativi in log/report storici o altri output.


## 2026-11-24 — Macro Release Verification, Consensus & Surprise design baseline (A-058)

- Added `docs/45_MACRO_RELEASE_VERIFICATION_CONSENSUS_SURPRISE_CONTRACT.md`.
- Extended `docs/33_SOURCE_REGISTRY_AND_RESEARCH_GAP_REGISTER.md` with BEA official schedule/release pages, FOMC materials and Finance Calendar provider evaluation.
- Updated `docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md` with separate release-verification, consensus and surprise responsibilities.
- Core temporal rule: scheduled_at, publisher_declared_release_at, first_seen_at, available_at and actual_published_at remain distinct. The system does not backdate availability.
- BEA release pages provide publisher-declared embargo date/time; this is retained separately from first system observation.
- Finance Calendar remains DISCOVERED / EVALUATION_PENDING. No account, API key, subscription or live request.
- Runtime implementation NOT STARTED. No tests, imports, lint, CI/Actions, MT5, order or deployment.



## 2026-11-24 — Macro Release Verification: static review and remediation

- Stato iniziale verificato: il checkpoint indicato dall'utente era `1b89e74c698903756cd3bfb3d2aa2b1f109b9d06`; il branch `main` risultava 19 commit avanti e includeva già il primo verifier BLS/BEA, CLI e Macro Evidence Graph.
- Review statica di `release_verification.py`, `cli.py`, `macro_evidence_graph.py`, `tests/test_release_verification.py` e `tests/test_cli.py`.
- Rilievi corretti: regex raw-string con backslash doppi; redirect esterno potenzialmente seguito prima della verifica finale; `observed_at` catturato prima del fetch. Aggiunto publisher-scoped redirect handler e test authored per statement mancante, redirect esterno e ordine temporale del CLI.
- Commit codice/test: `2124c2372285a862a4edf3be7687756aa1c80da2`, `4df5573ec4129bc23b1409a0af6134afadebd3bd`, `db490143fd81346edaa73d0fb77003ceaeab2811`, `d6b6d7259052d27b1324aa3adb8bf85ac0c685bd`.
- Documentazione riallineata: README, docs/02, docs/14, docs/33, docs/37 e docs/45.
- Limiti residui: event_version_id e source-statement classification non ancora completi; actual_published_at resta null; nessuna acquisizione live; BEA schedule, consensus e surprise non implementati; Finance Calendar non selezionato.
- Verifiche eseguite: lettura statica dei file e confronto GitHub. Test NON ESEGUITI; nessun import, lint, CLI, fetch live, replay, backtest, CI/Actions, MT5, ordine o deployment.
- Ultimo commit al momento dell'aggiornamento: `a2c1ccf2dcde298c07b4b899ff6cfd17fd42cc68`.
- Prossimo passo: completare la lettura documentale rimanente e il crosswalk del verifier; chiudere i campi del release record e il collegamento event/version; quindi progettare e implementare consensus observation ledger e Decimal surprise engine senza selezionare un provider prima della review di semantica, copertura, licenze e disponibilità point-in-time.



## 2026-11-24 — Riallineamento finale dei documenti di continuità

- Aggiornato docs/17 §51 per collegare formalmente Macro Release Verification al contratto integrato MIE e chiarire il perimetro della prima slice.
- Aggiornato docs/12: primitive/infrastruttura source-agnostic possono avanzare secondo docs/17 §32.4; gli adapter metodologici restano bloccati. Priorità aggiornate a release event linkage, consensus ledger, Decimal surprise, news/geopolitical intelligence e prerequisiti Risk Gate.
- HEAD verificato: `2977188539ad7c20846f4b0d504aab8a95b856bb`.
- Nessun test, import, lint, CLI, rete, replay, backtest, CI/Actions, MT5, ordine o deployment eseguito.


## 2026-11-24 — A-060 Macro Release Verification envelope v0.2

- Aggiunti event_version_id, event_version_source_id, event_version_link_status e publisher_statement_kind al record di verifica.
- Per BLS, la CLI risolve la versione esatta nell'archivio calendario locale e valida event_id, event_code/release type, reference_period e source_id; scheduled_at viene derivato dalla versione selezionata e un input discordante è rifiutato.
- Per BEA il riferimento versione esterno è conservato ma resta EXTERNAL_REFERENCE_UNVERIFIED: il calendario BEA non è ancora implementato.
- Gli ID derivati senza calendario sono marcati UNLINKED; non vengono presentati come collegamenti verificati.
- Schema v0.2.0; lettura retrocompatibile dei record immutabili v0.1.0 come LEGACY_UNLINKED / LEGACY_UNCLASSIFIED.
- Macro Evidence Graph espone gli attributi; aggiunti test per classificazione e conservazione della versione.
- Commit runtime: d0a37c6 (verifier), 2d2f3eb (CLI), 3e892b7 (graph); test: a653c79 e 8df963f; hardening CLI error handling: 153ee57.
- Verifica effettuata: lettura statica dei file aggiornati. Test/import/lint/CLI/rete/replay/backtest/CI/Actions/MT5/ordini/deployment NON eseguiti.


## 2026-11-24 — A-060 follow-up: graph validation and CLI coverage

- Rafforzata la validazione del Macro Evidence Graph: schema release supportati esplicitamente solo v0.1/v0.2; un linkage dichiarato VERIFIED_LOCAL_SCHEDULE_VERSION richiede event_version_source_id; una release pubblicamente eleggibile non può avere publisher_statement_kind NONE.
- Aggiunti test authored-only per esposizione del linkage nel grafo, rifiuto di source ID mancante e gate CLI BLS sulla versione esatta.
- Commit: graph validation `4ca3c6e`; graph tests `bdcb0a0`; CLI contract test `a8f431a`.
- Nessuna esecuzione dei test.


## 2026-11-24 — A-061 Consensus Observation Ledger and graph integration

- Creato `src/market_intelligence/consensus_ledger.py`: record immutabili append-only, valore Decimal, identità rigorosa evento/versione/misura/unità/periodo/seasonal adjustment/rate basis/release stage, provider/source family/source edition, aggregation method e source hash.
- `first_seen_at` e `available_at` sono assegnati dal sistema e devono coincidere; `cutoff_verified` è derivato dal loader con cutoff esplicito. Il chiamante non può backdatare disponibilità o impostare cutoff eligibility.
- Storico senza prova di availability resta `HISTORICAL_AVAILABILITY_UNVERIFIED`; non è utilizzabile come consenso pre-release.
- Aggiunto comando locale `record-consensus-observation --input ... --source-verified`, senza fetch provider. BLS event version risolta contro calendario locale; altre fonti restano external/unverified.
- `analyze-macro` carica il ledger e Macro Evidence Graph v0.3 aggiunge schedule-version nodes, consensus nodes e edges exact-version.
- Test aggiunti: `tests/test_consensus_ledger.py`, test graph e CLI. NON ESEGUITI.
- Commit principali: ledger `f5ff4cb`; CLI wiring `9d54e0f` e normalized record `92c51cf`; graph integration `9f4397b`; graph hardening `4dffc0d` e `96617bb`; test ledger `1158a12`; test graph `a85be83` e fixture fix `a631e4e`; CLI tests `3878756`.
- Nessun provider/API attivato; nessun test/import/lint/CLI/replay/backtest/network/CI/Actions/MT5/ordine/deployment eseguito.


## 2026-11-24 — A-061 provenance boundary

- Aggiunto `source_reference` obbligatorio ai record consensus e al payload Macro Evidence Graph.
- Il CLI calcola `source_payload_sha256` sui campi normalizzati (`NORMALIZED_INPUT_FIELDS`); non afferma di aver catturato/hashato la risposta HTTP raw. `provider_updated_at` è dichiarato dalla fonte e non sostituisce first_seen locale.
- `source_family_count` resta opzionale e distinto dal provider count. Test aggiunti per source reference e preservazione nel grafo; NON ESEGUITI.
- Commit: module `c835c59`; CLI `43373ba`; graph `1e4949b`; test `1d9ef15`, `250bb67`, `55d2358`, `079cfab`, `8cd7da2`.


## 2026-11-24 — A-061 causal and Decimal safeguards

- Consensus value deve essere fornito come stringa decimale; float binari rifiutati (`b7da34f`, `75b6027`).
- Macro Evidence Graph ricalcola point-in-time status e rifiuta una schedule version che diventa disponibile dopo il first_seen del record collegato (`aaa2902`).
- Test authored-only per calendario retroattivo e float (`d235f96`, `e756893`). Nessun test eseguito.


## 2026-11-24 — A-062 Official Macro Actual Observation Ledger

- Creato `src/market_intelligence/macro_actual_ledger.py`, schema `macro-actual-observation/0.1.0`, con record immutabili, valori decimal-string, semantica metrica/unità/periodo/SA/rate basis e provenienza publisher.
- Nuovo CLI `record-macro-actual --input ... --source-verified`: accetta solo trascrizione manuale verificata da release `VERIFIED_PUBLISHED`, pubblica e v0.2 con event-version esplicita non UNLINKED. Publisher, URL e hash raw vengono derivati dal release record.
- Il ledger assegna first_seen/available al momento della trascrizione; non è consentito backdating.
- `INITIAL` e `REVISION_n` sono record distinti e immutabili. Revisioni legate al predecessore immediato e alla stessa metrica/unità/reference period; possono provenire da un successivo evento/versione publisher.
- `analyze-macro` carica gli actual al cutoff; Macro Evidence Graph v0.3 aggiunge actual nodes, edge `EXTRACTED_FROM_VERIFIED_RELEASE` e `REVISES`.
- Test aggiunti: `tests/test_macro_actual_ledger.py`, `tests/test_macro_evidence_graph.py`, `tests/test_cli.py`. NON ESEGUITI.
- Commit principali: ledger `304f84d`, timestamp ingestion `0d44277`; CLI `76ea887`, `ad13774`, `cb76454`, hardening `5303efd`, `91a78a5`; graph `e9b1fd0`, `06d2185`, `2c3095d`, `23aa8b0`; test `ee31c11`, `d4ef00e`, `ee6bb36`, `d59173f`, `223973b`, `2dd65ff`, `81d4eee`, `79aef74`, `487bff8`.
- Nessun test/import/lint/CLI/rete/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.


**Period semantics:** actual observations now distinguish `reference_period` (period measured) from `publisher_release_reference_period` (period/report of the publisher page). A later release can publish a revision for an earlier measured period; the two dates/period identifiers are not conflated. The graph checks the publisher period against the linked release record.


## 2026-11-24 — A-063 Exact publisher HTML table extraction

- Creato `macro_release_tables.py`: inventory tabelle HTML, fingerprint SHA-256, preview celle, espansione rowspan/colspan e selezione cella esatta tramite coordinate + label/header attesi.
- Nuovi comandi `inspect-macro-release-tables --verification-id` e `extract-macro-actual --input ... --source-verified`.
- L'estrazione rifiuta fingerprint cambiato, label non corrispondenti, nested table e testo non numerico; conserva raw cell text, coordinate, labels e affissi $/% senza conversioni.
- Actual ledger e Macro Evidence Graph verificano che valore normalizzato e affissi coincidano con la cella raw.
- Nessun fuzzy matching; mapping metriche source-specific CPI/PCE/Employment non ancora attivati. La pagina primaria verificata è l'unica sorgente corrente; le pagine separate BLS Employment Summary Table richiedono supplementary evidence linking.
- Test sintetici aggiunti (`tests/test_macro_release_tables.py` e aggiornamenti actual/graph/CLI), NON ESEGUITI. Nessun HTML reale processato.
- Commit principali: parser `b391af4`, rowspan fix `b2a473a`, ledger method `b29d618`, CLI `5aab687`, parser public numeric `ad80f67`, ledger consistency `6a7f823`, graph metadata `af53962`, import `cd92ba6`, CLI reserved `a5c62f2`, tests `5f08e33`, `6008c06`, `9b9e967`, `a5b57c6`, `28c139d`, `ac0b3e6`.


### A-063 follow-up — parser and provenance hardening

- Il parser numerico ora rifiuta raggruppamenti migliaia malformati e span HTML zero/invalidi.
- `table_id` deve corrispondere a ordinal + prefisso fingerprint; ledger e graph ricalcolano il valore dalla raw cell e verificano gli affissi.
- CLI inspection non espone la griglia interna completa, solo preview limitata.
- Test sintetici aggiunti per raggruppamenti invalidi, mismatch raw-cell/value e identità table-id/fingerprint; NON ESEGUITI.
- Ultimi commit codice/test: `f2ff428`, `7795c60`, `b33e8c1`, `cd92ba6`, `7a909dc`, `c19636d`, `26e0511`, `3c4ccfb`, `26c29e7`.
- HEAD verificato: `26c29e7a3a0c862f71ae73cc571eb0f6a4550743`.


### A-063 raw-cell confirmation

`extract-macro-actual` ora richiede `expected_cell_text`: il raw cell text estratto deve coincidere esattamente con il valore revisionato nell'input prima della persistenza. Il valore numerico finale continua a essere calcolato dal parser, non copiato dal campo di conferma.



## 2026-11-24 — A-064 Supplementary Official Release Evidence

- Creato `src/market_intelligence/macro_supplementary_evidence.py`, schema `macro-supplementary-release-evidence/0.1.0`, per archiviare pagine ufficiali supplementari già acquisite localmente e collegate a una release parent verificata.
- Il record conserva parent `verification_id`, `event_id`, `event_version_id`, publisher/source ID, ruolo della pagina, URL, marker visibili revisionati, hash SHA-256 del raw HTML, byte count e first_seen/available_at assegnati localmente.
- La pagina deve appartenere all'host/path allowlist dello stesso publisher, essere distinta dalla pagina primaria e contenere i marker esatti dichiarati. Il parent deve essere `VERIFIED_PUBLISHED`, public eligible e avere event-version esplicita non UNLINKED.
- Nuovo CLI `record-macro-supplementary-evidence --input ... --source-verified`: archivia un file HTML locale; non effettua fetch di rete. `inspect-macro-release-tables` accetta anche `--supplementary-evidence-id`.
- `analyze-macro` carica le evidenze supplementari al cutoff. Macro Evidence Graph aggiunge `MACRO_SUPPLEMENTARY_RELEASE_EVIDENCE` e `SUPPLEMENTARY_EVIDENCE_FOR_RELEASE` verso l'esatto parent release node.
- Il collegamento è una review manuale della relazione ufficiale, non una seconda release verification né una prova autonoma di publication time. Nessun valore actual viene estratto da questa pagina in A-064.
- Test deterministici aggiunti per round-trip/hash, parent unlinked, URL non allowlisted, marker mancanti, parent mismatch e tampering; test graph per edge esatto e parent errato. NON ESEGUITI.
- Nessun import, lint, CLI, rete, replay, backtest, CI/Actions, MT5, ordine o deployment eseguito.
- Prossima dipendenza: estendere l'exact-cell extraction e l'actual ledger per consumare supplementary evidence conservando il suo hash/URL effettivi, senza falsare il parent release verification. Poi selector pack CPI/BEA basati solo su snapshot HTML reali archiviati.
- Commit di implementazione A-064: `be79cdd7681a9c1ecad101d4e10c4a49c19bff51` (24 novembre 2026). HEAD di implementazione verificato su `main`; test e verifiche runtime non eseguiti.



## 2026-11-24 — A-065 Exact-cell extraction from supplementary release pages

- Esteso `extract-macro-actual` con il campo opzionale `supplementary_evidence_id`: quando presente, la pagina HTML viene caricata dall'archivio supplementare e validata contro la release parent e l'event version esatta.
- `source_reference` e `source_evidence_sha256` dell'actual ora identificano la pagina realmente usata (primary o supplementary); `release_verification_id` e `publisher_release_reference_period` continuano a identificare la release parent. Nessuna attribuzione dell'hash della pagina primaria a una tabella secondaria.
- `macro_actual_ledger.py` avanza a `macro-actual-observation/0.2.0`, mantenendo leggibili i record v0.1.0. L'identificativo supplementary è ammesso soltanto per exact-cell extraction e solo nello schema v0.2.0.
- Macro Evidence Graph avanza a `macro-evidence-graph/0.5.0`; actual da pagina secondaria collega sia al parent `EXTRACTED_FROM_VERIFIED_RELEASE` sia al nodo `EXTRACTED_FROM_SUPPLEMENTARY_RELEASE_EVIDENCE`, con verifica indipendente di URL/hash e cutoff.
- Aggiunti test per schema legacy/current, uso dell'identificativo supplementary, doppio lineage actual→parent/supplementary e mismatch dell'hash supplementare. NON ESEGUITI.
- Nessuna pagina CPI/PCE/Employment reale acquisita o ispezionata; nessun selector pack di produzione configurato. Nessun test/import/lint/CLI/rete/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.
- Prossimo: completare static review A-065; poi acquisire localmente snapshot ufficiali BLS CPI e BEA PIO già verificati, ispezionare le tabelle reali e versionare selector pack con fingerprint/coordinate effettivi. Employment Table B sarà la prima applicazione supplementare reale. Crosswalk actual↔consensus e surprise restano bloccati.
- Commit di implementazione A-065: `721557cee16caf62c2071054bc50252ac081c81d` (24 novembre 2026). Test e verifiche runtime non eseguiti.


## 2026-11-24 — A-066: direzione strutturale causale nel Market State

- **Capacità aggiunta:** il Market State non lascia più sempre `direction=UNKNOWN`: ricava la direzione strutturale dall'ultimo evento BOS/CHoCH che espone `resulting_trend` ed è disponibile al cutoff.
- **Regole di sicurezza:** usa solo eventi con timestamp valido e non successivo ad `as_of`; richiede almeno una barra OHLC completata; se più eventi all'ultimo timestamp indicano direzioni opposte, restituisce `UNKNOWN` con stato `CONFLICTING_EVIDENCE`.
- **Trasparenza:** espone `direction_status` e `direction_evidence`; non trasforma la direzione in segnale BUY/SELL, non assegna probabilità e non dichiara allineamento multi-timeframe.
- **Versioni:** Market State schema `0.8.0`; analysis `mie-0.2.0`.
- **File:** `src/market_intelligence/market_state.py`, `tests/test_market_state.py`.
- **Test aggiunti:** direzione da ultimo evento causale, conflitto allo stesso timestamp, assenza di barra completata. Test NON ESEGUITI.
- **Verifiche non eseguite:** nessun import, lint, CLI, replay, backtest, CI/Actions, MT5, ordine o deployment.
- **Commit codice:** `ccd1ea66cf3db7db8c526a8f577f7d21a6da1107`; **versione analisi:** `28bc09e655d0c4dc16c2013c51344ec178c33c6e`; **test:** `3c840ee98d1fa564eee20108ddfac15f44f9df64`.
- **Limite residuo:** direzione riferita alla struttura del timeframe passato al builder; non è ancora una lettura multi-timeframe integrata e non rappresenta una previsione.
- **Prossimo passo:** collegare in modo esplicito gli snapshot dei timeframe superiori/inferiori e costruire la sintesi multi-timeframe senza cancellare i conflitti.

## 2026-11-24 — A-067: allineamento multi-timeframe causale e conflitti espliciti

- **Capacità aggiunta:** il contesto multi-timeframe confronta le direzioni strutturali dei timeframe senza voto di maggioranza e distingue accordo, conflitto, evidenza parziale e assenza di dati.
- **Correzione causale:** gli eventi strutturali di ciascun timeframe sono utilizzabili solo fino al timestamp di disponibilità dell'ultima barra completata di quello stesso timeframe, non semplicemente fino all'ora globale della richiesta.
- **Gestione conflitti:** eventi simultanei opposti nello stesso timeframe producono direzione UNKNOWN/CONFLICTING_EVIDENCE; conflitti tra timeframe producono CONFLICTING_TIMEFRAME_EVIDENCE. Non viene selezionato un evento arbitrario.
- **Evidenza incompleta:** se un timeframe non ha direzione disponibile, l'aggregato diventa PARTIAL_DIRECTIONAL_EVIDENCE anche quando un altro timeframe ha una direzione.
- **Versione:** Multi-Timeframe Context schema 0.3.0.
- **File:** src/market_intelligence/multi_timeframe.py, tests/test_multi_timeframe.py.
- **Test aggiunti:** evento successivo alla disponibilità della barra escluso; conflitto interno al timeframe; allineamento parziale. Test NON ESEGUITI.
- **Verifiche non eseguite:** nessun import, lint, CLI, replay, backtest, CI/Actions, MT5, ordine o deployment.
- **Commit:** implementazione causale 8e237e2cbaedace0857a3b3deacac3e9fd7d53fa; test 1e6fd957f6fdf02c5d41210adefeec444ae86835; hardening conflitto 4c3b9273e404616d574aa00ff8283724cd7e95dd.
- **Limite residuo:** l'aggregatore espone il quadro strutturale per timeframe, ma non interpreta ancora struttura esterna/interna, metodologia applicabile o scenari operativi.
- **Prossimo passo:** collegare i Market State snapshot al router metodologico e costruire una prima valutazione strutturata delle evidenze, mantenendo le singole metodologie distinte.

## 2026-11-24 — A-068: runtime deterministico di applicabilità metodologica

- **Capacità aggiunta:** `evaluate_methodology_rules` valuta regole metodologiche esplicite e documentate contro evidenze di mercato point-in-time.
- **Contratto:** ogni regola runtime richiede un `MethodologyRule` con almeno un riferimento fonte; ogni predicato dichiara source_collection, campo, operatore, valore atteso, ruolo SUPPORTS/CONTRADICTS e timeframe.
- **Esiti:** APPLICABLE, PARTIALLY_APPLICABLE, NOT_APPLICABLE, INSUFFICIENT_DATA e UNVALIDATED. Evidenze a favore e contrarie restano separate; le varianti metodologiche sono valutate singolarmente, senza voto o fusione.
- **Integrità temporale:** rifiuta nodi senza ID stabile/provenienza, timestamp non validi e dati successivi ad as_of. Le regole SOURCE_ONLY non possono diventare APPLICABLE.
- **Limite importante:** non sono state create regole operative Wyckoff/ICT/CRT/IPDA senza estratti fonte revisionati. Il runtime è pronto a valutare regole dichiarative; il catalogo reale va ancora formalizzato a partire dagli 86 PDF.
- **File:** `src/market_intelligence/methodology_runtime.py`, `tests/test_methodology_runtime.py`.
- **Test aggiunti:** applicabilità con evidenza, dati mancanti, regola SOURCE_ONLY, strumento non supportato, evidenza futura, controevidenza, copertura multi-timeframe e ID stabile. NON ESEGUITI.
- **Commit:** runtime `a3b9505a4e46abed59286a3f3b06453cf84c277b`; test iniziali `43ac7ba6ec5c11e4f2b6adf5483e85afc82479dc`; cutoff/timeframe `c9a84a9bccc0592940bad40b18103e88dd25611b`; test MTF `951bd8cc40d48b288704d2fc46e7f4c24e746dbc`; scope MTF `0c1deb92349d04ba29f40637c79ec77cde3b35fe`.
- **Prossimo passo:** alimentare questo runtime con schede regola source-backed effettivamente estratte e revisionate, mantenendo distinte le definizioni degli autori.

## 2026-11-24 — A-069: pubblicazione integrata nel Market State

- **Capacità aggiunta:** Market State può ora incorporare il contesto multi-timeframe 0.3.0 e le valutazioni metodologiche, mantenendoli come sezioni separate e consultabili.
- **Coerenza temporale:** rifiuta contesti MTF e valutazioni metodologiche più recenti del cutoff del Market State; rifiuta valutazioni riferite a uno strumento diverso.
- **Trasparenza:** i conflitti e l'evidenza MTF parziale/insufficiente sono riportati nelle incertezze dello snapshot; nessun consenso viene forzato.
- **Versioni:** Market State schema `0.9.0`; analysis `mie-0.3.0`.
- **File:** `src/market_intelligence/market_state.py`, `tests/test_market_state.py`.
- **Test aggiunti:** incorporamento MTF/metodologie, assessment futuro rifiutato, strumento non corrispondente rifiutato. NON ESEGUITI.
- **Commit:** integrazione `594612acbb827f45bab7b1cfd69fc3b98a342ccc`; test `a37e38ce51c5646af3070d4f238b797225c53046`; validazione metadati temporali `009fc236c5c3ad7a01cbf586b53591c1097990d0`.
- **Verifiche non eseguite:** nessun import, lint, CLI, replay, backtest, CI/Actions, MT5, ordine o deployment.


## 2026-11-24 — A-070: collegamento del Methodology Runtime alla CLI

- **Capacità aggiunta:** `analyze-features` e `analyze-mtf` possono caricare regole metodologiche source-backed da JSON, valutarle contro il rispettivo Evidence Graph e pubblicare le assessment nel Market State o nel contesto MTF.
- **Interfaccia:** nuovo parametro `--methodologies-config`; formato `methodology-runtime-config/0.1.0`. Template iniziale `config/methodologies.example.json` intenzionalmente vuoto.
- **Provenienza:** ogni regola richiede evidence_ids documentali e predicati espliciti. I predicati possono puntare anche a campi annidati dei nodi, per esempio `payload.resulting_trend`. Non sono state inserite regole fittizie.
- **Output CLI:** numero di assessment e relativi stati di applicabilità; l'intero dettaglio resta nel file Market State/MTF JSON.
- **File:** `src/market_intelligence/cli.py`, `config/methodologies.example.json`, `tests/test_cli.py`.
- **Test aggiunti:** loader del config e verifica statica delle opzioni/integrazione CLI. NON ESEGUITI.
- **Commit:** integrazione `5062424b279e2f5f1f9b6714a493267d27b99873`; validazione scope config `31f243a51a0fd2000331cd83f1cbae2468499339`; template `c14e9610df50df6cfa3c51b5fdb1b359bf86791a`; test `f90436ddc9b6b38cbc26fde7e8590b26e752acc6`, correzione fixture `0fb64806d914dd98ec42ccbd6a5932fe1d8a37bc`.
- **Verifiche non eseguite:** nessun import, lint, CLI, replay, backtest, CI/Actions, MT5, ordine o deployment.
- **Prossimo passo:** creare le prime schede di regola a partire da fonti effettivamente estratte e revisionate, poi usarle in analisi su dati reali locali. Non popolare il file di esempio con regole arbitrarie.


## 2026-11-24 — A-071: VWAP session/anchored causale e feed-aware

- **Capacità aggiunta:** primitive deterministiche per VWAP di sessione e VWAP ancorata; il benchmark diventa una reference disponibile alla Market Intelligence e all'Evidence Graph.
- **Session VWAP:** richiede finestre sessione esplicite con timezone IANA/start/end; supporta sessioni overnight e DST. Calcola la serie cumulativa per sessione.
- **Anchored VWAP:** richiede anchor_id e timestamp che coincida esattamente con un bar open osservato; nessun anchor dedotto o retrodatato.
- **Temporalità:** una barra contribuisce soltanto quando il successivo bar open ne prova la chiusura e `available_at <= as_of`. `derived_at` e `available_at` restano distinti.
- **Volume:** volume_type obbligatorio (exchange trade, broker tick o broker reported) e volume_source esplicito. L'analisi MT5 usa `tick_volume` e lo etichetta `BROKER_TICK_VOLUME`; la semantica è dichiarata ma NON verificata indipendentemente. Non viene presentata come exchange VWAP.
- **Price basis:** close, typical, HL2, OHLC4. Valori OHLC/volume non finiti, mancanti o volume negativo sui bar completati sono rifiutati.
- **Integrazione:** Evidence Graph schema `0.3.0` registra `VWAP_REFERENCE`; Market State schema `0.10.0` / analysis `mie-0.4.0` espone `vwap_references`; `analyze-features` calcola Session VWAP quando è fornito `--sessions-config` e scrive `vwap_references.parquet`.
- **File:** `src/market_intelligence/vwap.py`, `src/market_intelligence/evidence_graph.py`, `src/market_intelligence/market_state.py`, `src/market_intelligence/cli.py`.
- **Test aggiunti:** 5 VWAP, 1 Evidence Graph, 2 Market State, 1 CLI. NON ESEGUITI.
- **Commit:** modulo `162506903bef7ed9c87db8ed24697bc62247e6f2`; hardening input `cd2d56d7de07564d0e1d81c6270e9c42b7881a35`; integrazione graph `e01e4b45d651e119b2ed943a182991abed5e1fc7`; Market State `0fadc5ed4af2711f8367aa12be308cd994316673`; CLI `34a09e7befed767f4b70f2051c03d68a340071e6`; provenance/hardening `a152ae5c06f7affc7cb41a3e4d7950f1c1803610`, `eeb14752157a597acc0a1c9beaa1aa6b3a662e49`, `a5db1c4276868065d76d2b721ada103dc62ab98c`.
- **Limiti:** nessun Volume Profile/TPO/POC/VAH/VAL/HVN/LVN, VWAP bands o weekly/monthly reset ancora implementati. Anchored VWAP è disponibile come funzione, ma non è ancora esposto da CLI/config. Nessun feed volume è stato verificato come volume exchange.
- **Verifiche non eseguite:** nessun import, lint, CLI, replay, backtest, CI/Actions, MT5, ordine o deployment.


## 2026-11-24 — A-072: prima proxy di distribuzione prezzo-attività per sessione

- **Obiettivo/capability:** introdurre una distribuzione per fasce di prezzo, session-aware e point-in-time, riutilizzabile dalla MIE.
- **Implementazione:** `src/market_intelligence/volume_profile.py`, funzione `build_session_bar_volume_profile()`, schema `bar-price-profile/0.1.0`; bins, activity/share, POC, value area, tie-break deterministico e provenance.
- **Integrazione:** CLI `analyze-features --profile-config ... --sessions-config ...`; output `bar_volume_profile.parquet`; Evidence Graph 0.4.0 (`BAR_PROFILE_BIN`); Market State 0.11.0 / MIE 0.5.0.
- **Limite:** ogni barra OHLC assegna il proprio volume a un solo prezzo rappresentativo. Namespace obbligatorio `BAR_VOLUME_PROXY_AT_PRICE`; non è trade-level Volume-at-Price, non è TPO/Market Profile e non misura order flow. MT5 tick volume resta broker-specific.
- **Test:** aggiunti `tests/test_volume_profile.py` e copertura Evidence Graph, Market State e CLI. NON ESEGUITI.
- **Non eseguito:** nessun import, test, lint, CLI, acquisizione dati, replay, backtest, GitHub Actions, MT5 o ordine.
- **Commit:** modulo `1dbe857ce1094cf138d3d5e6b44f9eaf3e6e0b26`; test `2ef69137aec75b7b927948b8a8266fdd285a7b5d`, fix `b0cceb9c384f041324f209d39b97b7661eea732b`; config `02dc5d36348595ff2217da41db68199a783ac263`; Evidence Graph `17ddac9c90924b889aa7f6d45901bbe47d3a9ba2`; Market State `f422e5ac552fea2b3a6d1c6f367c9051ab41f87a`, hardening `145468b3ff0fd8dbd6d89b684a0ebe063baaac54`; CLI `3543ea5544ecb254c98376a0fef910642c2addfe`; test graph `b053dd668383106d825b4ac78734957295141310`; test state `8f0e0b783a4ad5fbac71c4d8a2b0fab3549c34c7`; test CLI `6082cc4d2499589dfd29378c63d38b4f93bb1e7f`.
- **Stato finale:** capability proxy implementata e collegata; non validata a runtime. GAP-D01 resta aperto.
- **Prossima azione:** controllare staticamente il wiring, quindi sviluppare input trade-level con feed/provenance reali e un motore TPO separato, senza etichettare le proxy come dati exchange.

- Hardening A-072 successivo al primo riepilogo: sessioni a durata zero rifiutate; profile identity include timezone e confini UTC; nodi Evidence Graph conservano source e detector_version. Commit: `d41399abeccf576c218b35f3ab88fe2e0b65790c`, `539e03cae8e6144981f14993edd0a502f5b1baa5`, `bc17c7572e86fac50abd0524ca80edfeb6ba44bf`, `d6d8263bebbc6b48cda7d159744bc686ab46017e`, `fa1753692a14e4d2ad97cc5bd1c0052834e776ab`.

## 2026-11-24 — A-073: TPO / Market Profile temporale separato

- **Capability:** prima distribuzione temporale prezzo/bracket distinta dal volume.
- **Implementazione:** `src/market_intelligence/tpo_profile.py`, `build_session_bar_range_tpo()`, schema `bar-range-tpo/0.1.0`; bracket configurabili, conteggio una volta per bracket/bin, TPO POC/VAH/VAL, value area, tie-break e provenance.
- **Limite:** namespace obbligatorio `BAR_RANGE_TPO_PROXY`. Il range [low, high] della barra viene trattato come fascia visitata; OHLC non dimostra che ogni livello intermedio sia stato negoziato. Barre che attraversano un bracket sono rifiutate; ultima barra senza chiusura provata entro la sessione esclusa. Non è exchange-grade TPO.
- **Integrazione:** `analyze-features --tpo-config config/tpo_profile.example.json --sessions-config <sessioni.json>`; output `bar_range_tpo.parquet`; Evidence Graph 0.5.0 (`TPO_PROFILE_BIN`); Market State 0.12.0 / MIE 0.6.0.
- **Test:** `tests/test_tpo_profile.py` (6 test), copertura Evidence Graph, Market State e CLI. NON ESEGUITI.
- **Non implementati:** trade-level TPO, Initial Balance, single prints, poor highs/lows, excess, composite/developing profile, acceptance/rejection, value migration.
- **GAP:** GAP-D01 resta SOURCES_IDENTIFIED / aperto. La proxy non dimostra comparabilità tra feed/sessioni e non chiude il gap.
- **Non eseguito:** nessun import, test, lint, CLI, acquisizione dati, replay, backtest, GitHub Actions, MT5, ordine o deployment.

- **Commit A-073:** modulo `b1b5f3b31e96610ec12ab856ae8f11b1bec57d29`; test `e20f360da9ff313406149dea3bdfd6b78f61b0c0`; hardening validazione `3c9e66117a65a6f9d3b2f5cc70986e3164e751cb`, cutoff sessione `690f46b46832e1b4ed5c2e100a2e1297b5a18cac`, availability `14d2c6d1d2735e9fd8b82c158dbfe5ce5ce3099d`; Evidence Graph `1c964bcc2d780988ee705c46a20ef06457427134`; Market State `a45f5b7a142b27c78b5b790aa513b9ac773fbe91`, uncertainty `4a204b79b96ee5a5aa3ad472bdf8f5bddfe73853`; CLI `6e31b7e4c664434fa3f3490540c517b273cc3e1f`; config `f91da4dfe3b291a8765eaf5f7bd26d858254fa9a`; test Evidence Graph `30a0822ef9fea5a2acf07097b3dd2999243d7a20`, schema `5013bb139d5e49c28d72cb41e7c9fa2e82830b20`; test Market State `41d6d4a636edb1d52b94e12a438df6fe2f8cfab4`; test CLI `429088a34246992513018e55808fe0d287ff1a95`.

- Test aggiuntivo per non pubblicare la barra finale non chiusa: `95bbddeaea378b44de65b12975e124a88f4abbf3`. Verifica statica finale dei file A-073: modulo, 6 test TPO, config, Evidence Graph 0.5.0, Market State 0.12.0, CLI e integrazioni presenti. HEAD al momento dell'aggiornamento: `3456abeb687f0fea72e115863fb2fc72da073418`.

## 2026-11-24 — A-074: Initial Balance con controllo di copertura

- **Capability:** livelli sessionali IB High/Low/Mid/Range, range in tick e stato di copertura.
- **Implementazione:** `src/market_intelligence/initial_balance.py`, `build_session_initial_balance()`, schema `initial-balance-ohlc/0.1.0`; durata IB e intervallo barra espliciti, verifica di ogni apertura attesa e della chiusura tramite barra successiva, stati DEVELOPING/COMPLETE/INSUFFICIENT_DATA.
- **Integrazione:** CLI `analyze-features --initial-balance-config config/initial_balance.example.json --sessions-config <sessioni.json>`; output `initial_balance.parquet`; Evidence Graph 0.6.0 (`INITIAL_BALANCE`); Market State 0.13.0 / MIE 0.7.0.
- **Limite:** range OHLC descrittivo; nessuna inferenza di acceptance/rejection, direzione o breakout valido. Gap e barre mancanti non vengono interpolati. Tick size e timeframe devono corrispondere al feed.
- **Test:** `tests/test_initial_balance.py` (5 test), copertura Evidence Graph, Market State e CLI. NON ESEGUITI.
- **Non implementati:** range extension/IB breakout metrics, acceptance/rejection, composite IB, confronti OOS.
- **GAP:** GAP-D01 resta aperto e SOURCES_IDENTIFIED.
- **Non eseguito:** nessun import, test, lint, CLI, acquisizione dati, replay, backtest, GitHub Actions, MT5, ordine o deployment.

- **Commit A-074:** modulo `b0a9edebe67bc92318e0f2da3b52476ed57a6b8c`; test `fb819106568b71c85ce39c87e2031b332bf3cb55`; hardening `727ed2d31a624cec67671c931435393d7bd12742`; Evidence Graph `86de837e316330e180f4f9a23b0fa6933601a575`; Market State `e4c591eb08fe8deabd1ce61d3485f4b65c9aab34`; CLI `65d69a8847d0496366a632fffb8387970ac04da6`; config `53003fed8da1f11c18302b8453ba9257fdd31b88`; test graph `4de9cf1bd2fd421d37267f9f1d7729f761202bbb` e fix `795137122a47d7db073b386282442215de3db7fb`; test Market State `53bfe12d6290cee7ec0655bcbd062d04462e9f25`; test CLI `978d363a4aa6aeb00271baafdefaedb8ffbc4442`; fix fixture interval `8f5341391d2c5932af90e7eec774776bdad6e449`.

- Correzione statica post-review: formattazione dell'errore missing-columns in `initial_balance.py` corretta; commit `128025e36d53995d503e49d0fbaab939a76c5fac`. Non sono stati eseguiti import o test.


## 2026-11-25 — A-075 Initial Balance Extensions
- **Obiettivo:** misurare le estensioni oltre IB High/Low in multipli configurabili del range IB, con dati OHLC completati e cutoff point-in-time.
- **Stato iniziale:** A-073 TPO proxy e A-074 IB pubblicati; test preesistenti non eseguiti.
- **Implementazione:** aggiunto `src/market_intelligence/initial_balance_extensions.py`; output con livelli up/down, flag di raggiungimento, copertura barre post-IB, namespace e provenance.
- **Test:** aggiunto `tests/test_initial_balance_extensions.py` (4 casi); non eseguiti.
- **Documentazione:** `docs/46_INITIAL_BALANCE_EXTENSION_TRACKER.md`.
- **Commit modulo:** `8cb402307b6082a268169a6b5a046e144c1d3abf`; test `762a8eab12dcdb861165d9494297b703cb9d2620`; documento `cb43654f57e06ec2a25ec4ab6bfefe5740633e6b`.
- **Limiti:** solo IB COMPLETE; nessuna acceptance/rejection, segnale, risk o execution; integrazione CLI/Market State/Evidence Graph ancora non realizzata. Verifiche runtime/test non eseguite.
- **Prossima azione:** integrazione causale e controllata in Market State/Evidence Graph/CLI, poi developing value/POC migration.


## 2026-11-25 — A-076 Market State / Evidence Graph integration for IB extensions
- Market State ora accetta `initial_balance_extensions`, filtra causalmente per `available_at <= as_of`, espone il payload e aggiunge incertezza esplicita che vieta interpretazione come acceptance/rejection o signal.
- Evidence Graph registra `initial_balance_extensions` come source collection con identity `extension_id`, namespace e provenance nel payload.
- Test aggiunti: 2 Market State (filter future / required availability) e 1 Evidence Graph registry.
- **Test non eseguiti**; nessun runtime, CLI, replay, backtest o MT5.
- Commit: Market State `0f6390a0cb4a35a85cc6a49a54ce0302090fc229`; graph `3cdb2ba93e16147f926700074152a33b7f4efff7`; tests `61fc3c6230960396ec98f668ebccbe9c7aeb7032`, `24a1f8cf758e377a7a871003e8861a5397f3de6a`.
- **Limite:** questa tranche aggiunge call-contract e registrazione graph, ma non ancora orchestrazione CLI o auto-computazione extensions nel command analyze.


## 2026-11-25 — A-077: integrazione CLI IB extensions

- `analyze-features` calcola ora le estensioni Initial Balance quando IB è disponibile, collegandole all'Evidence Graph e Market State.
- Output Parquet dedicato `initial_balance_extensions.parquet` e conteggio nel report CLI.
- Multipli predefiniti 0.5/1.0/1.5/2.0; solo IB COMPLETE e barre completate, cutoff causale.
- Documentazione: `docs/47_A077_INITIAL_BALANCE_EXTENSION_PIPELINE.md`.
- Test e runtime NON eseguiti.


## 2026-11-25 — A-078: Value Migration descrittiva

- Nuovo modulo `src/market_intelligence/value_migration.py`: confronta profili consecutivi per strumento/sessione/namespace, misura delta POC, spostamenti VA e overlap della value area, mantenendo TPO e volume separati.
- Pipeline CLI: `analyze-features` genera `value_migration.parquet`, include conteggio e Evidence Graph collection.
- Test `tests/test_value_migration.py` (4 casi) scritti, NON ESEGUITI.
- Documento `docs/48_A078_VALUE_MIGRATION.md`.
- Nessun runtime/test/backtest/MT5 eseguito.


## 2026-11-25 — A-079: Auction Context assembly

- Added `auction_context.py`: causal, descriptive summary of available profile/value references and current price location relative to each value area. Keeps namespaces separate and filters observations by `available_at <= as_of`.
- `analyze-features` now assembles this context from existing profile bins and value-migration results and embeds it in Market State. Summary counts are included in CLI output.
- No directional voting, acceptance/rejection inference or trade signal; proxy limitations retained explicitly.
- Added `tests/test_auction_context.py` (2 tests). Tests/runtime NOT executed; integration not empirically verified.
- Commits: module `55943a0ebf4310465974f560585e3828e7ad7b68`; Market State `6fc4ed06562f127e847557858abae25d3f554d19`; CLI `15f4f7d6e3ed2c3ea31b431d53c9cf3163c5ddc6`; normalization `c460d6c2ae80a40e98c8edb80f4d8c53a023dd9e`; tests `4c17ec6e7f80c56ffbb0e58e1eb25cfb30f3b5ab`, import fix `0ed0e50d047b2aa3f1e717114a9e1d45329ea448`.
- Next: move toward integrated context interpretation/scenario workflow rather than proliferating disconnected indicators; identify and connect remaining core orchestration gaps against Master Architecture and handoff.


## 2026-11-25 — A-080: briefing di mercato integrato

- Nuovo assembler `market_briefing.py` organizza copertura timeframe, direzioni/confitti, regime, storico, grafo, scenari e metodologia in output leggibile, senza voto, inferenza o segnali.
- `analyze-mtf` scrive `market_briefing.json`, incorpora briefing nel context JSON e mostra status/percorso nel riepilogo CLI.
- Test `tests/test_market_briefing.py` aggiunti; NON ESEGUITI. Nessuna runtime/CLI/replay/backtest/MT5/ordine/deployment verificata.
- Documento: `docs/49_A080_MARKET_BRIEFING.md`.
- Commit modulo `74f13be247f2ee608998321f068ac035b9907920`; test `0ecd3eca49f29c39e98d1ef60cddf0b273fc8186`; integrazione CLI `0c737410619011f061d5d91744ac08ff1b1a14d5`; report CLI `f39872d01366458b625383552f596917f22aced9`.


## 2026-11-25 — A-081: completezza briefing e controlli review

- Il briefing espone `context_completeness` e cinque `review_gates` (timeframe, grafo, alignment, scenari, metodologie). `CONTEXT_REVIEWABLE` è soltanto una verifica informativa, non setup o autorizzazione.
- Test aggiunto/esteso, NON ESEGUITO.
- Documento `docs/50_A081_BRIEFING_COMPLETENESS_GATES.md`.
- Commit modulo `7c005ee2ff5f405f5947dda61b608d4b3332b9f7`; test `888d3876ff4ace34c6f50a8aeb8fd0cd2735f6e2`.


## 2026-11-25 — A-082: hardening scrittura briefing

- Output `market_briefing.json` ora usa file temporaneo, JSON strict (`allow_nan=False`) e sostituzione atomica.
- Review statica ha corretto il wiring multilinea del blocco A-080 che inizialmente conteneva escape letterali; runtime/test non sono stati eseguiti.
- Documento `docs/51_A082_BRIEFING_PERSISTENCE_HARDENING.md`. Commit CLI `50adaef830cb5234c11c08d8d72dd9c0808487c6`.

## 2026-11-25 — A-083: scenario portfolio review
- Aggiunto `scenario_review.py`: aggregazione non classificatoria degli scenari (stati, matched trigger/invalidation, copertura, timeframe/horizon). Rileva conflitti di più scenari ACTIVE e segnala review per conflitto/carenze/stati incerti.
- Integrato nel market briefing; test nuovi `tests/test_scenario_review.py` e test integrazione `tests/test_market_briefing.py`, NON ESEGUITI.
- Documento `docs/52_A083_SCENARIO_PORTFOLIO_REVIEW.md`; no runtime/backtest/MT5/live trading verificati.
- Commit modulo `f7cc5b433dbcaba85e4793d67b4317075ed6d18b`; test `ca65e507f8af3ac3f709fb5a4df4c4ae10747890`; integrazione briefing `4e91a25213c4955a767b91dfeb8dd273082daef6`; wiring fix `8a7195cd507d515dfcc4a732f4fa6617fbbfed77`; test integration `58d9843f4c7b7657cfb5d7053920c0d3d9ad6552`.

## 2026-11-25 — A-084: gate di review portfolio scenari
- `market_briefing.py` aggiunge `SCENARIO_PORTFOLIO`; conflitti/stati che richiedono review impediscono `CONTEXT_REVIEWABLE`.
- Test aggiunto, NON ESEGUITO. Documento `docs/53_A084_SCENARIO_REVIEW_GATE.md`.
- Commit briefing `92969c18e8e58dd6039dc3b84f8e9914a54b7096`; test `d81cbbcbbdaf8b83311b1637ec81d4082888e92a`.

## 2026-11-25 — A-085: divergenze direzionali timeframe
- Market Briefing espone conteggi BULLISH/BEARISH/NEUTRAL/UNKNOWN e flag di conflitto quando coesistono direzioni opposte; nessun voto o selezione direzionale.
- Test aggiunto, NON ESEGUITO. Documento `docs/54_A085_TIMEFRAME_CONFLICTS.md`.
- Commit briefing `e1645ea84d872bc032a1a3cef415e166a94eaa54`; test `0a59baaf61c33fba94801bd978ef9861a026c63f`.

## 2026-11-25 — A-086: gate divergenze timeframe
- Gate `TIMEFRAME_DIRECTION_CONFLICT` aggiunto: direzioni timeframe opposte impediscono classificazione `CONTEXT_REVIEWABLE`.
- Test aggiunto, NON ESEGUITO. Documento `docs/55_A086_DIRECTION_CONFLICT_GATE.md`.
- Commit briefing `2d6c84460572114fc3dac3e1a33a8cbc672e3bc8`; test `3236300ceab00a7c95ae8e1a4f1a340f9e38b296`.


## 2026-11-25 — A-087: review statico gate Market Briefing
- Review statica dei file correnti `market_briefing.py`, `scenario_review.py` e `tests/test_market_briefing.py`.
- Individuata incongruenza nel test che verificava l'insieme esatto dei gate: la fixture attesa non includeva `TIMEFRAME_DIRECTION_CONFLICT` e `SCENARIO_PORTFOLIO`. Corretto il test contract.
- Documento: `docs/56_A087_STATIC_REVIEW_BRIEFING.md`.
- Commit test `cad16986b31171f064f03ca3546ee168d2ca6165`; documentazione `1be17128e44d1cd7b38a8b58f6edde77b7b873ec`.
- Nessun test/runtime/import eseguito; correttezza runtime ancora non verificata.


## 2026-11-25 — A-088: contratto Decision Assembly preparatorio
- Definito bridge documentale tra Market Briefing/scenari e assessment ricostruibile: cutoff, coverage, conflitti, trigger/invalidation, lineage e stati di avanzamento.
- Esclude scoring/voting, probabilità, sizing, execution e adapter proprietari; Risk Engine resta separato e veto-capable.
- Documento `docs/57_A088_DECISION_ASSEMBLY_CONTRACT.md`; contratto richiamato in docs/17 §32.8.
- Commit contract `9720e8b58039a09edd20944432ac9c9f490b528f`.
- Verifiche: review statica documentale; test/runtime non applicabili a questa tranche. Gate metodologico non chiuso.


## 2026-11-25 — A-089 Decision Assessment bridge
- Implementato bridge source-agnostic `decision_assessment.py`: identità/cutoff, completezza briefing e gate, evidenze causali, singolo scenario ACTIVE, trigger/invalidation, copertura e horizon; output NO_ACTION, ASSESSMENT_BLOCKED, REQUIRES_OPERATOR_REVIEW o ASSESSMENT_READY_FOR_RISK_REVIEW.
- Hash input/briefing e assessment ID deterministici; nessuna probabilità, sizing, ordine, execution o autorizzazione. Risk Engine separato. Gate Pine §32.4 non chiuso.
- 6 test aggiunti in `tests/test_decision_assessment.py`, NON ESEGUITI. Nessuna CLI/runtime/import/MT5 verifica.
- Static review ha corretto il riconoscimento dei normali stati non-ACTIVE.
- Commit: modulo `921fdf3f`, test `ac6be644`, doc `325cfc3e`, fix `facddfd8`.
- Limite: bridge per envelope normalizzato; integrazione CLI e snapshot risk non ancora realizzati.


## 2026-11-25 — A-090 normalized assessment envelope
- Nuovo `assessment_envelope.py`: adapter sottile per estrarre instrument/cutoff/scenari/briefing ed Evidence Graph nodes in envelope A-089; respinge mismatch identità/cutoff e nodi senza ID/timestamp, senza inventare evidenze.
- 3 test authored, NON ESEGUITI. Nessun CLI/runtime test.
- Documento `docs/59_A090_ASSESSMENT_ENVELOPE.md`.
- Commit: modulo `3775f2ec`, test `162b63d6`, doc `eda54dc4`.
- Prossimo: review statico dei call-site/schema graph per compatibilità e CLI wiring controllato; non dichiarare integrazione runtime completata.


## 2026-11-25 — A-090 integrazione Decision Assessment CLI
- `analyze-mtf` assembla l'envelope assessment dal briefing, scenari valutati e nodi del merged Evidence Graph (`node_id`/`available_at`) e invoca A-089.
- Persistenza atomica strict JSON `decision_assessment.json`; riepilogo CLI espone classificazione/percorso. Test statico wiring aggiunto.
- Documento `docs/59_A090_DECISION_ASSESSMENT_CLI_INTEGRATION.md`. Commit CLI `c6dcea87`, test wiring `645f74a3`, doc `cd1afd69`.
- Test NON ESEGUITI; nessuna verifica runtime, CLI, replay, backtest o MT5. Gate pre-adapter ancora aperto.
- Caveat statico: dipende dalla forma effettiva dei nodi graph e dagli stati gate upstream; va verificato esecutivamente prima dell'uso operativo.


## 2026-11-25 — A-091 Portfolio Exposure pre-review gate
- Implementato `portfolio_exposure_gate.py`: gate conservativo su snapshot account e posizioni, verifica validità/freschezza, identità broker/server/account, copertura completa, campi posizione, stop protettivo verificato e floor margine opzionale.
- Risultato REVIEWABLE/BLOCKED con reason codes e ID snapshot. Veto-only: nessun calcolo rischio aggregato, esposizione ordini pendenti, correlazioni o sizing; non autorizza operazioni.
- Test `tests/test_portfolio_exposure_gate.py` aggiunti, NON ESEGUITI. Runtime non verificato.
- Commit codice `afb00b03fda868744cfc0e527a929a9654a973d2`; test `581e0fdd8737710f0e6ba5e4b049d04d061d5f4d`; documento `b7cfb0aed360d70033dd85270f70b1241b2d0fd2`.
- Prossimo: validare staticamente la costruzione degli snapshot e collegare gate solo al percorso di review, senza passaggio automatico verso ordini.


## 2026-11-25 — A-092: fail-closed scenario state validation
- Review statico ha rilevato che uno status non riconosciuto poteva essere trattato come assenza di scenario ACTIVE e dunque NO_ACTION.
- L'assessment ora usa allowlist degli stati (ACTIVE, WATCH, WAITING, INVALIDATED, INSUFFICIENT_DATA, NOT_CONFIGURED); stato sconosciuto/malformato richiede operator review.
- Regression test aggiunto, NON ESEGUITO. Documento `docs/61_A092_UNKNOWN_SCENARIO_STATUS_HARDENING.md`.
- Commit modulo `a57c51b33df1f7d51ebe35877da43d0fba58c33f`; test `305fe9ae8522200c5b4487ae12bdabd59874e877`.


## A-093 — No-active assessment precedence hardening (2026-11-25)
- Corretto edge case: in assenza di scenario ACTIVE, gate briefing/evidenze invalidi non possono più essere classificati NO_ACTION; ora ASSESSMENT_BLOCKED. NO_ACTION rimane solo per contesto valido senza scenario attivo. Multipli ACTIVE e stati malformed/unknown restano REQUIRES_OPERATOR_REVIEW.
- Due test regressione aggiunti (future evidence e gate unresolved), NON ESEGUITI. Static-only; nessuna verifica runtime/CLI.
- Documento `docs/62_A093_NO_ACTIVE_ASSESSMENT_PRECEDENCE.md`. Commit codice `4e04827672c03c856ec5b4f61c36df6375f9a613`, test `b349b1ceefd9aec740bf135a68ee222a080592e8`, doc `04b0905fa5773371da584557b4d297c9dff9a3bb`.


## A-094 — Exposure snapshot validation hardening (2026-11-25)
- Portfolio exposure gate ora verifica count consistency, ticket presenti/univoci, symbol/side, volume positivo e stop protettivo coerente col lato LONG/SHORT e prezzo apertura, oltre ai controlli già presenti.
- Test regressione aggiunti per count mismatch, stop lato errato e ticket duplicati. NON ESEGUITI; runtime/MT5 non verificati.
- Documento `docs/63_A094_EXPOSURE_SNAPSHOT_HARDENING.md`. Commit gate `9f7aa91bae6ef01084daf69a74f9026db724b35d`, test `70e3695368a530519f4e00b75b12e9c434eb7d13`, doc `9a60991ee38adeb2d016b03bc37b22f7197859ef`.


## A-095 — Stop validation against current price (2026-11-25)
- Gate portfolio aggiornato: validazione stop LONG/SHORT rispetto al prezzo corrente snapshot, non prezzo di apertura. Questo evita il blocco improprio degli stop breakeven/profit-lock e verifica la protezione attuale.
- Prezzo corrente mancante blocca la review; test regressione aggiunti (profit-lock, invalid stop, missing price), NON ESEGUITI.
- Documento docs/64_A095_CURRENT_PRICE_STOP_VALIDATION.md. Runtime/broker/MT5 non verificati.


## A-096 — Portfolio stop-risk aggregation (2026-11-25)
- Nuovo calcolo puro `portfolio_stop_risk.py` aggrega rischio stop delle posizioni aperte (distanza prezzo corrente-stop × tick loss value × volume) e rischio candidato fornito dall'upstream sizing.
- Confronto contro cap esplicito % equity; snapshot e tick value devono essere valid/fresh e coerenti; verifica pending orders assenti esplicitamente; fail-closed se incomplete.
- Test `tests/test_portfolio_stop_risk.py` authored, NON ESEGUITI. Non stima margine, FX, correlation, pending orders presenti o execution. Documento `docs/65_A096_PORTFOLIO_STOP_RISK.md`.


## A-097 — Portfolio risk hardening and sizing bridge (2026-11-25)
- A-096 static review: duplicate position ticket and instrument-symbol mismatch now fail closed; open-risk total is withheld unless all positions are calculated; Decimal precision set explicitly.
- Added sizing bridge accepting only SIZED_CANDIDATE with loss estimate and matching account snapshot identity.
- Regression tests added. NOT EXECUTED; static only. See docs/66_A097_PORTFOLIO_RISK_HARDENING.md.


## A-098 — Daily loss guard (2026-11-25)
- Implementato guard deterministico che confronta equity corrente con equity iniziale della sessione UTC e limite percentuale di perdita.
- Validazione timezone-aware, sessione UTC, scope e input; diagnostic JSON.
- Tests authored, NOT EXECUTED. Non è ancora persistente né collegato a enforcement/orchestrator. Dettagli docs/67_A098_DAILY_LOSS_GUARD.md.


## A-099 — Risk review envelope (2026-11-25)
- Composition primitive now combines assessment, sizing, portfolio risk and daily loss guard. Only all-pass produces RISK_REVIEW_READY; veto status BLOCKED. Execution remains NOT_AUTHORIZED.
- Tests authored, NOT EXECUTED. See docs/68_A099_RISK_REVIEW_ENVELOPE.md.


### A-098 extension — CLI (2026-11-25)
- CLI command `evaluate-daily-loss-guard` accepts JSON inputs, emits report to stdout and optional file, and returns exit status 0 only for WITHIN_LIMIT (otherwise 2). Inputs remain externally supplied, not verified MT5 snapshots. Parser regression test authored, NOT EXECUTED.


## A-098 — Daily loss and drawdown veto (2026-11-25)
- Added pure deterministic `account_loss_limits.py`: session loss and peak-equity drawdown caps, session-baseline identity and fail-closed input validation.
- Added regression tests and docs/67. Tests NOT EXECUTED; session baselines/reset clock are caller responsibilities; no execution authorization.


## A-099 — Guarded decision assembly (2026-11-25)
- Added a fail-closed assembly function requiring assessment readiness, SIZED_CANDIDATE, portfolio risk WITHIN_LIMIT and account loss limits WITHIN_LIMIT. Any gate failure blocks.
- Result is explicitly NO_ORDER; readiness is for operator/paper review only. Tests authored NOT EXECUTED. See docs/68.


## A-100 — Risk baseline persistence (2026-11-25)
- Added `risk_baseline_store.py`: transactional SQLite persistence keyed by account scope and UTC session date. Session baseline is idempotent; peak equity moves upward only; observation requires existing baseline; positive finite equity validated.
- Added `tests/test_risk_baseline_store.py` regression tests and `docs/69_A100_RISK_BASELINE_PERSISTENCE.md`.
- Test suite NOT EXECUTED. Runtime/recovery/broker semantics unverified. No live authorization.


## A-101 — Persisted baseline evaluation bridge (2026-11-25)
- `risk_baseline_evaluation.py` passes a matching persisted baseline to the existing account loss/drawdown evaluator; missing baseline or account/session mismatch fails closed.
- Tests authored `tests/test_risk_baseline_evaluation.py`, NOT EXECUTED. No broker/runtime validation.
- Document `docs/70_A101_BASELINE_EVALUATION_BRIDGE.md`.


## 2026-11-25 — A-102 Risk Baseline CLI bridge
- Aggiunto comando CLI `risk-baseline` con operazioni esplicite `initialize`, `observe`, `show`; database, account scope e data sessione sono forniti dall'operatore.
- initialize/observe richiedono equity e timestamp ISO-8601 con timezone. Nessun reset automatico, nessuna connessione broker e nessuna autorizzazione trading.
- Output include session-start equity, peak equity, versione e flag esplicito `trading_authorized=false`. Il baseline persistente resta bookkeeping, non risk clearance.
- Ripulita la dipendenza clock inutilizzata dal bridge A-101.
- Commit CLI: `5eb07175a58f6de78650c0d35f47d839235cf993`; input guard: `cbf1c12f3eb539fb9aea08327d07fca39f370dde`; bridge cleanup: `24354fe6eddbad2973cffb14f2ce3e2f73e62479`.
- Test NON eseguiti; runtime CLI, Windows, SQLite recovery e MT5 non verificati.
- Limite: la CLI non esegue ancora valutazione integrata loss/drawdown né assemblaggio decisionale; prossima tranche collega baseline evaluation al report guard senza order path.


## 2026-11-25 — A-103 CLI risk guard evaluation
- Esposto `evaluate-risk-baseline`: recupera il baseline persistente per account/date e delega al bridge A-101 daily-loss/drawdown evaluator.
- Input limiti e current equity espliciti; baseline assente o mismatched produce fail-closed. Output dichiara `trading_authorized=false`; il comando non genera ordini né candidate trade.
- Test authored `tests/test_persisted_baseline_cli.py` per baseline missing/fail-closed. Test NON ESEGUITI.
- Commit CLI: `f4cdd1d7436a4d2d2578d7f5b15e3f687735fa5b`; test: `5e3808cb12e2d50694655d2e62a8b0c85154a0ab`.
- Limiti: input non ancora collegato a snapshot broker verificato; parametri risk sono forniti manualmente; non certifica readiness del sistema.


## 2026-11-25 — A-104/A-105/A-106 batch
- A-104: `readiness_bundle.py` unifica assessment, sizing, portfolio risk e account limits; missing input blocca; output sempre NO_ORDER e operator/paper review only. Test authored.
- A-105: `candidate_lifecycle.py` persistenza SQLite del ciclo candidate, transizioni ammesse e storico/versione. Nessun order endpoint. Test authored.
- A-106: `paper_metrics.py` aggregazione deterministica risultati CLOSED in R: win/loss/breakeven, win-rate, expectancy, profit factor e drawdown in R; open records esclusi. Non è validazione statistica o prova di performance. Test authored.
- Documentazione: `docs/71_A104_A106_READINESS_CANDIDATE_PAPER_METRICS.md`.
- Commit moduli/tests: readiness `541b7bcc`, test `e125783a`; lifecycle `02050f60`, test `4d71bf7c`; metrics `a658e896`, test `10398daf`; document `4cb7f35836436aa8e7dae979b5f97e420e429ce5`.
- Test NON ESEGUITI; nessuna runtime/MT5/paper validation.


## A-107/A-108 — 25 novembre 2026
- Static review/hardening: readiness wrapper contract; Candidate lifecycle strict JSON, UTC timestamps and optimistic concurrency rowcount; Paper metrics closed outcome/chronology integrity.
- A-108 journal SQLite OPEN/CLOSED trade records, append-only events, candidate linkage and export chronologically ordered closed results.
- Modules/tests: `candidate_lifecycle.py`, `paper_metrics.py`, `readiness_bundle.py`, `paper_trade_store.py`; regression tests expanded/added.
- Test authored but NOT EXECUTED. No runtime, replay, broker or paper validation.
- Document: `docs/72_A107_A108_LIFECYCLE_HARDENING_PAPER_JOURNAL.md`.


## A-109 — Candidate provenance bridge
- Nuovo bridge deterministico `candidate_provenance.py`: collega assessment ID/hash, scenario, instrument, cutoff e riferimenti evidenza al candidato; valida identità e causalità point-in-time.
- Hash di provenance, esplicito paper-only e trading unauthorized. Test authored, NOT EXECUTED; non ancora wiring automatico.
- Documento `docs/73_A109_CANDIDATE_PROVENANCE_BRIDGE.md`.


## A-110/A-111 — Provenance candidate integration e supervised paper workflow (25 novembre 2026)
- Hardening A-109: cutoff assessment e timestamp evidence obbligatori timezone-aware; input identity fields required; recorded_at non antecedente al cutoff; evidence causalmente disponibile; envelope schema v0.2.
- A-110: candidate_provenance_integration.py crea candidate persistente tramite CandidateStore soltanto da provenance v0.2 con safety flags validi. Test authored.
- A-111: paper_candidate_activation.py richiede review esplicita e status READY_FOR_PAPER, provenance paper-only, e transizione controllata PAPER_ACTIVE. Non costituisce fill simulation o autorizzazione broker.
- Docs: docs/74 e docs/75.
- Tests authored, NON EXECUTED; runtime, integrazione, MT5, backtest e paper execution non verificati.
- Commit: A-109 hardening module 4cfe7b71058728343601da1a0d268ab8fa4216f0; test 4e29a76db5cb45a57ec5c7414c042e19457d6a0b. A-110 module ea0cf5a58459910351458dff4858458ada6ea222; test 16bbce016f55402ec950b4a2b05dfdadbe7919e9; doc bc0d1e08df1b6f92dde4d6aa2557b7d5b2193477. A-111 module 88f853cd5650421d45549fffd95fe060e3416b93; test 229ae3e6aecb8941c5aac943a412336f064e9b91; doc 3f95e8c6bcce96584a8d8e3596021cbd87c27ddc.
- Next: cross-review contracts; build deterministic causal replay from candle inputs and explicit rule definitions; outcome/cost attribution and integration validation.


## A-112/A-113 — Causal replay e Replay Lab (25 novembre 2026)
- A-112: primitive OHLC replay deterministica, cutoff, timestamp timezone-aware, OHLC validation, ordering, gap handling, esplicita policy stop-first in barre ambigue, output open-at-end; R lordo/net e costi R input.
- A-113: batch Replay Lab e aggregazione closed outcomes tramite paper metrics esistente; OPEN esclusi; output include validation_claim NOT_ESTABLISHED. Static review sort chronological results.
- Docs docs/76 e docs/77; tests authored, NON EXECUTED.
- Limiti: OHLC approximation, niente tick-level/fill engine, cost model solo parametro costs_r, niente broker/runtime/backtest validation.
- Commit: replay module 3b38f33b1e3c24bc72b90c6777f57e861f33914b; test 6f2877d369247ff91a47b1e7098d2f2552b483e3; doc 4b168244ceded6e08de5e2ffd0fa66f57eba2846. Replay lab module 286ae77fe369ba2f14ab0f59a908c06a2587de54; test c756928cea0a5fd79cb1a5c1a5a3dc522b8afe17; doc 612753590a3e042952fa2e180382a76aa4666a81; chronological fix 73b4c0779ffebefa635b0d86e4fd3076f458a803.
- Next: model costs with instrument metadata and explicit data provenance; validation splits and robustness analysis, avoiding lookahead and optimizing on test samples.


## A-114/A-115 — Cost Model e dataset splitting (25 novembre 2026)
- A-114: calculator round-trip costs cash/R da spread/slippage ticks, commissioni, tick size/value, stop distance e volume; input manuali espliciti e no conversione FX. Test authored.
- A-115: split chronologico train/validation/test dei CLOSED outcome, timezone e timestamp unici, nessun shuffle; partition default 60/20/20. Nessun tuning.
- Docs docs/78 e docs/79. Test NON EXECUTED; nessuna calibrazione broker, runtime o validazione statistica.
- Commits cost module 8068bb373fcbb129107d76fd30cb602f85feaf7c; test ae4ac8436603844c87c0d9f3e30f13edebfe096e; doc 9d35c19e0040244434a3391b4e2d5643c19dee61. Split module 60b87a53928cf037693f6df8fde06735d867b795; test 159ad433de3519576a6af473eeacb7d4d0db3117; doc 5614c4f368d69a8c7ba6c60e7da3f0d512776b31.
- Next: integrate cost estimates into replay pipeline using explicit metadata, causal robustness evaluation and feature coverage/reliability controls.


## A-116/A-117 — 25 novembre 2026
- A-116 Replay Lab v0.2 integrato con A-114 cost model: cost_spec per setup oppure costs_r diretto, mutuamente esclusivi; estimate assumptions tracciate nel risultato.
- A-117 valutazione separata train/validation/test, cronologica, metrics descrittive e avviso esplicito contro tuning sul test.
- Tests authored, NON ESEGUITI; niente runtime/backtest/MT5/broker calibration/ordini/live verificati.
- Documentazione `docs/75_A116_A117_REPLAY_COST_EVALUATION.md`.
- Commit: replay `2498731e7839b85dda99db76d570f5cbecbd3a67`; evaluation `fd5442f12f1f66290a6330b64dfa71ee0b45dcda`; tests `dc48c0a6c53b7a3f88a86fd7ff9b3f28774b7eae`, `75bfdc1fbb039ac23329ed8e92bdb92f697be30a`; doc `91c14edc34bfd9999b7816857c9751fe47d29573`.


## A-118 — 25 novembre 2026
- Hardening replay/cost: `cost_spec.stop_distance` deve coincidere esattamente con la distanza entry-stop del setup, evitando denominatori R incoerenti tra modello costi e replay.
- Regression tests authored, NON ESEGUITI; static-only, no broker/runtime validation.
- Documento `docs/76_A118_REPLAY_COST_RISK_CONSISTENCY.md`. Commit codice `d07b5666a511ae1973646427c42830f4dd1bf712`; test `59e8c1a9ec8e53e23c93a1d4cc6779ff38bf3a95`; doc `eb6d1e0b4f8712132d889e0d18092671fa32eecd`.


## A-119 — Review aritmetica test costi replay
- Review statica della fixture A-116 ha rilevato expected net R errato: gross +2R meno cost estimate 0.4R = +1.6R. Test corretto; test NON ESEGUITO.
- Doc `docs/77_A119_REPLAY_COST_TEST_ARITHMETIC.md`; commit test `fdde63b7e26dff888485e4bed69e3b133585a68f`, doc `878517dd6a96491b528706650a17b5860e258fde`.


## A-120 — 25 novembre 2026 — Replay Lab ordering integrity
- Replay Lab rifiuta setup_id duplicati all'interno del batch; risultati CLOSED ordinati tramite timestamp parse e normalizzazione UTC prima delle metriche aggregate, non più ordinamento lessicale.
- Schema aggiornato replay-lab/0.3.
- Test regression aggiunto per ID duplicati; test authored, NON ESEGUITI. Runtime locale, backtest, broker e MT5 NOT VERIFIED.
- Documento: docs/78_A120_REPLAY_LAB_ORDERING_INTEGRITY.md.
- Commit: runtime a8ef987a947842e55699278f11aa5f222a644e5f; test 62b4fbb526fe0e5448ce9c91e92fa9e38ff8f524; documentazione f6697117022c187bb24ad3b270675044b72b0a69.


## A-121 — 25 novembre 2026 — Replay dataset fingerprint
- Replay Lab accetta metadata provenance opzionali e calcola fingerprint SHA-256 del payload setups+candle_map con JSON canonico; schema 0.4. Se metadata omessi, status UNSPECIFIED esplicito.
- Test deterministico fingerprint/metadata authored, NOT EXECUTED; fingerprint non attesta autenticità o qualità dataset.
- Documento docs/79_A121_REPLAY_DATASET_FINGERPRINT.md.
- Commit runtime 7949a58a7ce131cf24d15bfec469276667e22832; test 8d0b09129c8eedafb9472c8a7f3bec7bfb992e74; doc b8944e0207a5cf76aa58aeebe3ec13ff1f4cb50d.


## A-122/A-123/A-124 — Review e riparazione provenance replay
- La review statica del blocco A-121 ha rilevato source text malformato e test con newline escaped, potenzialmente invalidi Python. Non era stato eseguito runtime: rilevazione tramite fetch/review statico.
- A-123: ripristinata implementazione schema Replay Lab 0.4, fingerprint SHA-256, metadata type guard e serialization error handling.
- A-124: riscritto test file con newline reali e test fingerprint reproducibility, metadata, invalid metadata/nonfinite, duplicati e metrics.
- Test AUTHORED, NOT EXECUTED. Runtime NOT VERIFIED. Doc docs/80_A122_A124_REPLAY_PROVENANCE_REPAIR.md.
- Commit A-123 a8f4d76bbc75b8cce28dc2b9b81ee0382ce9c1bb; A-124 496f0535fd5c98e6ea8ea4ec828ecfc10fa10d39; doc 4e7855d2e2be9d58382ff96b44c6253f803d9190.


## A-125 — 25 novembre 2026 — Correzione fixture expectancy
- Review statica fixture Replay Lab: 2R gross reward meno 0.1R costi = 1.9R; expected 0.9R era errato. Assertion corretta.
- Tests authored, NOT EXECUTED. Doc docs/81_A125_REPLAY_EXPECTANCY_FIXTURE.md.
- Commit test 9f578f44ffbd9b9a80edc7d0a62dc152c12d98e3; doc 8f3a84c6207a1a7bc63acd24026d529d42deef77.


## A-126/A-127 — UTC sort regression coverage
- Aggiunto test per timezone offset normalization e rifiuto timestamp naive; insertion iniziale malformed rilevata staticamente e test file riscritto con source Python valido.
- Tests authored, NOT EXECUTED. Doc docs/82_A126_A127_UTC_SORT_REGRESSION.md.
- Commit test A-127 77662b80b5f6773c3ef30a2afab9e83b5c45439; doc e95ce6a0fdd64a8555461ef10a2e649290359852.


## A-128 — 25 novembre 2026 — Replay gap/cutoff regressions
- Aggiunti regression tests per stop-gap LONG e target-gap SHORT: assert exit price al prezzo open e R conseguente (gap beyond level), non fill idealizzato al livello stop/target.
- Test sul candle pre-cutoff: non influenza l'outcome; chronology dell'intera lista input resta validata.
- Test authored, NOT EXECUTED; OHLC approximation, no runtime/broker/MT5 verification.
- Doc docs/83_A128_REPLAY_GAP_CUTOFF_TESTS.md. Commit tests 84755942c6233bd2f17a6b16b63fa86df1cb0f73; doc 44c341ebb052119a2eb28f524c89116ad2dfb938.


## A-129 — OHLC quality hardening
- Quality validator fail-closed su input tabulare, numeric NaN/nonfinite, OHLC integrity, provenance e volume. Zero-range bars individuali ora warning.
- Test regressioni authored (non eseguiti). Runtime/feed/broker/MT5 NOT VERIFIED.
- Documento docs/84_A129_OHLC_QUALITY_HARDENING.md. Code 9d855bdaef031de6bac218c1be40c6ad81524cef; tests e6aa42060d16b4285b52bef95d74955e6ce1dae1; doc fba39f3867c01a127c7689e1562ac3ed8ae64572.


## A-130/A-131 — Dataset quality and replay preflight (25 novembre 2026)
- A-130 aggiunto dataset coverage/gap/freshness diagnostic; timeframe M1–D1 supportati, gap senza classificazione calendar/session. Test authored, NOT EXECUTED. Commit code f3dd3da1704a1de7114fcd288a191a67f90c870b; test a6078b5eb3947263ecd3559978e0e875c50f57a8; doc efba0844dbb7205c84a0a6e65aa538e725e61572.
- A-131 preflight READY/BLOCKED combina quality e coverage e blocca invalid/stale data; primitive non ancora wired all Replay Lab entrypoints. Test authored, NOT EXECUTED. Code a59152a855edff053310095aa814a615da5c4680; tests 7f0c0c5648437310f248f5a950dba13bfd3b5931; doc 029ee0618c48930391222cc90737214c91cc5490.
- Nessuna esecuzione locale/runtime. Next: integrate preflight at replay boundary, add timezone/session-aware gap classification and run locally.


## A-132/A-133 — Integration and assembly
- A-132 Replay Lab optional preflight gate: caller supplies normalized frames keyed by setup ID; invalid or configured stale data blocks batch before outcomes. Opt-in for backward compatibility. Test authored, NOT EXECUTED. Code commits f120843e and cdf7c0a3 (repair/completion); tests 228d3c8c; doc 7466d712.
- A-133 dataset assembly: validate chunks, enforce symbol/timeframe, chronological merge, reject overlap, fingerprint + manifest. Tests authored, NOT EXECUTED. Code db159d9a; tests df07d999; doc ce832758.
- Runtime/test execution NOT VERIFIED. Next: harden provenance consistency, session-aware gap classification, audit interface and local verification.


## 2026-11-25 — A-134–A-138 Dataset Pipeline / Replay Gate tranche

- A-134 `provenance.py`: deterministic lineage manifest (source IDs/content hashes, optional provider/instrument, retrieval timestamps, transformation/version/parameters), canonical lineage SHA-256. Commit `c52546c0be0df5cfe60142f864855569a0630097`; tests `5ef159fad2c0106c48a8a86a41bea1e2c3d70501`; doc `39da75f62bc255294dc73530598b68d5baf41ba1`.
- A-135 `session_gap_classifier.py`: explicit-calendar classification only; UNKNOWN, EXPECTED_CLOSED_OVERLAP, UNEXPECTED_CANDIDATE. No inferred broker calendars. Commit `0290fd7cf5559c9c87a3820b7c1cd01db110a29b`; tests `f3a943ac22f28b6a9a644dbd4004e3941a561237`; doc `cba4da04484c7376df5425bb2be99f9ae4ceb13f`.
- A-136 `dataset_pipeline.py`: integrated assembly, integrity, optional freshness rejection and lineage. Commit `845687b4ce4adaa0a3589e9c3d78dbd22a6cb0a8`; tests `d26b0d93788047bb5e409868a36c555ae0d87b2b`; doc `d455c048633f53af125c0c158fd8b5c6ba0a4d4f`.
- A-137 `replay_gate.py`: standardized replay path requires dataset frame per setup and preflight; legacy API remains. Commit `581574fafeb7bfbbc4368c8e8ae61e50bc6815a0`; tests `25e8dc8ad8808fd0698a40078c3da1fe8d523824`; doc `4d726498789bf0fe386c584ec043745e8d1d9f75`.
- A-138 integrated dataset regression: `c39897c6ef6e310a3f1dac147bc20bf431c20130`; doc `258da789d8c8b1bce7318df1bc69937a4c5e5143`.
- Replay Lab source reviewed; preflight is currently opt-in on legacy API. No runtime or tests executed; modules are not wired to MT5 CLI/storage end-to-end. No live trading authorization.
- Next: locally execute tests, repair failures; persist lineage manifests and wire integrated pipeline to MT5 sync/archive; then close replay caller coverage.


## 2026-11-25 — A-139–A-140 lineage integrity / export

- A-139 `lineage_verification.py`: recomputes lineage hash for stored manifest and flags mismatch. Code `71137c8f75ecc9935e4a0bb67d509eeb52846bc9`; tests `58c879a4815e42b6deb5891ed05ac9740c4c5656`; doc `11ebf4bda627bab64438beb4255c30aba22d1e45`.
- A-140 `manifest_export.py`: JSON sidecar exporter using same-directory temporary file and atomic replace. Code `f1407c0a08f6fbc112e49ec97d0bf381cfc765e9`; tests `66c2abba3e9d9fa0b5cbfa1cd6afe4b7f0549f2d`; doc `f2ecbdd7d4ec42b594cca0b8ad2b5575c57a72fb`.
- Tests authored, NOT EXECUTED; no ingestion CLI wiring/runtime verification. Atomic replacement availability/semantics depend on filesystem.


## A-141 — MT5 sync pipeline integration

- `cmd_sync` now passes fetched bars through `build_dataset` (assembly + integrity) and saves an adjacent `.manifest.json` sidecar containing assembly, integrity and lineage before advancing sync cursor.
- Code commit `a9cd3f7d663b235198987028da9c5baaa1d1c6c4`; doc `docs/96_A141_MT5_SYNC_DATASET_PIPELINE.md`, commit `6f964ceaa6e5b1dfbae2dc86fced49e2c444eae5`.
- Note: lineage source hash is the canonical normalized dataset fingerprint (not raw wire hash); runtime and tests not executed. Parquet files may already be written if manifest export fails, while cursor advancement remains later in flow.


## A-142–A-144 — Manifest checks / sync verification

- A-142 checked JSON sidecar loader with mandatory lineage hash verification by default: code `cde6dbc27bb01332ccf5697cab0f00564908bb10`; tests `513488089a4fd1d6b895304cae94a097bba3c750`; doc `86d6712ddb70425d8ba30543e54a95e42bfd88a0`.
- A-143 internal consistency checks for assembly fingerprint, row counts, integrity acceptance and lineage binding: code `5c84fc9b4aa37d49a69ba898e3424953fe91bb72`; tests `9e4dd183ce0e7acece8c82ea693c18c8a6875e73`; doc `0685c2a1b41acc914f9be0c158fc00f35b5746c1`.
- A-144 `cmd_sync` reads back the sidecar and verifies lineage and consistency before proceeding to cursor advance: code `a07e99a0b3da754ba802401c1a6aafb7e54c48b0`; doc `99d2c5cdd1d37df56149bcbe3f198b077fac2a80`.
- Tests NOT EXECUTED, no MT5 runtime. Next focus: local execution/repair and failure/recovery tests; don't claim durability or operational readiness.


## A-145 — Static sync recovery audit (25 novembre 2026)

Review statica di `cmd_sync` e Replay Lab. Evidenziata una finestra di inconsistenza: cursor advance precede `record_sync`; se il log SUCCESS fallisce, il cursore potrebbe essere avanzato senza audit SUCCESS coerente. Parquet può essere persistito prima del sidecar, ma cursor held favorisce retry (idempotenza da verificare). Errori nella registrazione failure sono silenziati best-effort. Audit `docs/100_A145_SYNC_RECOVERY_STATIC_AUDIT.md`. Nessun runtime/test eseguito: clone locale non disponibile per DNS.

Next: sync attempt idempotency, transactional cursor/audit state machine, failure journal visibility, crash-point tests e validazione runtime Windows/MT5.


## A-146 — Atomic sync audit/cursor transaction

`SQLiteStore.record_sync_and_advance_cursor()` writes the sync-run record and optionally advances the cursor in one SQLite transaction. `cmd_sync` uses this operation for SUCCESS and PARTIAL_CURSOR_HELD states. Failure during cursor update rolls back the audit insertion. Tests added in `tests/test_sync_atomicity.py` (not executed). Filesystem Parquet/manifest persistence remains outside the DB transaction; recovery/idempotency is the next task. Documentation: `docs/101_A146_ATOMIC_SYNC_AUDIT_CURSOR.md`.


## A-147 — Parquet persistence postconditions

`cmd_sync` now requires a nonempty output-path list and verifies each reported file exists before manifest creation or cursor progression. Documented in `docs/102_A147_SYNC_PERSISTENCE_POSTCONDITION.md`. Readability, durability, idempotency and crash recovery remain unverified.


## A-148 — Verified replay archive loader (25 novembre 2026)
- Nuovo `replay_archive_loader.py`: legge Parquet locale e sidecar, ricostruisce fingerprint dal dataset reale, confronta righe/instrument/timeframe con assembly manifest, verifica lineage (default required), consistenza manifest e preflight.
- Return envelope esplicita `replay_authorized=False`. Test valid archive/tampering/sidecar missing authored, NON ESEGUITI. Doc `docs/103_A148_VERIFIED_REPLAY_ARCHIVE_LOADER.md`.
- Caveat: dipendenze Parquet e test runtime non verificati.

## A-149 — Cost model regression
- Regression tests su zero cost, metadati invalidi, input non finite/negative e costi superiori a 1R. Convention esplicita: spread/slippage tick ROUND-TRIP e commissione round-trip; evitare doppio conteggio nei caller.
- Test authored, NON ESEGUITI; assumptions non broker-calibrated. Doc `docs/104_A149_COST_MODEL_REGRESSION.md`.


## A-150–A-151 — Replay freshness and cost-spec integration (25 novembre 2026)
- A-150 preflight now blocks max-age policy without explicit timezone-aware `now`, and rejects negative/nonfinite limits. Regression tests authored, NOT EXECUTED. Doc `docs/105_A150_REPLAY_FRESHNESS_GATE.md`.
- A-151 Replay Lab cost_spec regression tests: cost assumptions are recorded, stop distance must match entry-stop geometry, incomplete spec and dual cost inputs rejected. Tests authored, NOT EXECUTED. Doc `docs/106_A151_REPLAY_COST_SPEC_INTEGRATION.md`.
- Static repository checks only; no local test/runtime verification. Next: recovery/idempotency tests, durable archive integration, wider regression and Windows/MT5 validation.


## A-152 — Replay gate identity hardening (26 novembre 2026)
- Replay Gate ora controlla la coerenza del timeframe frame/gate e, se dichiarati nel setup, symbol/timeframe del dataset associato; mismatch o metadata symbol assenti in presenza di symbol dichiarato bloccano fail-closed.
- Test regressione aggiunti: mismatch symbol setup/dataset, timeframe dataset/gate, timeframe setup/gate. Tests authored, NON EXECUTED.
- Implementazione e test modificati via GitHub API. Runtime, Windows, MT5 e backtest NON VERIFIED.
- Doc: docs/103_A152_REPLAY_GATE_IDENTITY_HARDENING.md. Commit code 801c17fc70625f71fb0fb06c3332c137be36d60f; tests 43256435ca64c8791e52814a42db59da4a0961e; doc dd7df59570a6bfcbef9e3714a89760fe34bb5e6f.
- Next: continue replay metrics/statistical validation work and integrate market intelligence scenario/decision assessment; keep execution disabled.


## A-153 — Expanded replay/paper outcome metrics (26 novembre 2026)
- Metrics closed-paper ampliati: gross profit/loss R, average win/loss, largest win/loss e streak massime consecutive di win/loss; Replay Lab espone i nuovi campi.
- OPEN esclusi; valori non definiti restano null; streak azzerate sul breakeven. Test authored, NOT EXECUTED.
- Doc docs/104_A153_EXPANDED_REPLAY_METRICS.md. Commit metrics 1596946e3e45bb8c95960a96ae634f31c94ecf70; ReplayLab serialization 0b4a9a4d3f84f760c45d3aaf911947125c14c30; tests 9513884b18d452c90c4d5f6ac438a1b25d9f98f4; doc a9e5f46870c4394a950354f62732514f890598ff.
- Status IMPLEMENTED / TESTS AUTHORED / NOT EXECUTED; no runtime, Windows, MT5 or backtest validation.


## A-154 — Paper metric test discovery correction
- Review statico successivo ad A-153 ha rilevato che due test erano collocati dopo il main guard e non venivano scoperti come metodi della classe. File test riscritto con metodi dentro PaperMetricTests, prima del guard.
- Correzione implementata; test NOT EXECUTED. Commit test 7004fde491a44300745ddc51e40b74225ee69a82; doc 5ce7a587d0a2be2107ecef79eb92986b93125641.


## 2026-11-26 — A-155 Forecast aggregation isolation
- Review statica ha identificato pooling cross-market/timeframe nel report qualità forecast.
- `forecast_analytics.py`: gruppi ora separati per record type, instrument, timeframe, scenario ID e hash regola di valutazione; strumento e timeframe esplicitati nel report.
- Test regressione aggiunto in `tests/test_forecast_analytics.py` per tre combinazioni market/timeframe.
- Doc: `docs/106_A155_FORECAST_ANALYTICS_GROUP_ISOLATION.md`.
- Commit codice: `adaaf98b0880facd0ceebafaee5da79ecc5204e0`; test: `b1aa247f8c344b058e070665c4a7cf9afa55c8a3`; doc: `c1927d0bf7493714837fde2aad832ee3b3e058ca`.
- Test NON ESEGUITI. Runtime/CI non disponibile. Nessuna calibrazione o autorizzazione trading.


## 2026-11-26 — A-156 Replay split fraction hardening
- Validazione `validation_splits.py` rifiuta NaN, Infinity, booleani e valori non numerici nelle frazioni train/validation.
- Test aggiunti in `tests/test_replay_evaluation.py`, NON ESEGUITI.
- Doc `docs/107_A156_SPLIT_FRACTION_VALIDATION.md`.
- Commit code `4fdb56eedb3803b184b57b85df04988c457d806e`; test `8deadac8b52b537393923fb2b275fe813509de92`; doc `9625b5ff15583d872cbb87943bbd5e98f4e3c1ca`.


## 2026-11-26 — A-157/A-158 Replay analytics e cronologia
- Report replay train/validation/test esteso con gross profit/loss R, average/largest win/loss R e max win/loss streak.
- Timestamp paper results normalizzati UTC prima del controllo chronological order.
- Test regressione schema analytics e offset timezone added, NOT EXECUTED.
- Doc `docs/108_A157_EXPANDED_REPLAY_PARTITION_METRICS.md` e `docs/109_A158_UTC_CHRONOLOGY_AND_METRICS.md`.
- Commit: `63d2c8ac861bb4ed8602f673fb77ee47ee533cd9`, `d39a0a5f73accd9f891601e8263c63552397bd25`, tests `ba4d046fa086642dc278996cd4eed0f4a77e6926`, `f4f20fcad8979c4db8003edb4c95404d6c72ab12`.


## 2026-11-26 — A-159/A-160 System completion program
- Aggiunto `src/market_intelligence/build_program.py`: registry 13 work packages, dependencies, acceptance criteria, domain and fail-safe planning status; validates duplicate IDs and unknown dependencies.
- Added tests in `tests/test_build_program.py` (NOT EXECUTED).
- Added docs 110 (program registry) and 111 (multidisciplinary end-to-end acceptance/research sprint framework).
- Module commit `f4ba37b8ae235c8283be41fbadf5b627b2f0b246`; test `797750a45fb22db73699b506fce14f5a147a3e5d`; doc110 `7d7279dc565b07924f4891e0fd1c1f7a54220fcf`; doc111 `c41b53dd7b5dea2d48dea5f64424f89d752e9752`.
- Registro/Handoff must not imply packages are implemented: registry is PLANNED_NOT_VERIFIED, execution unauthorized.


## 2026-11-26 — A-161: Build-program DAG integrity
- Il build-program ora calcola un ordine topologico deterministico, profondità delle dipendenze e longest dependency path (critical path) dai package effettivi, invece di mantenere un percorso manuale potenzialmente incoerente.
- Rileva cicli nel grafo e blocca il report; conserva fail-closed e execution_authorized=false.
- Test aggiunti per topological order, cycle detection e report vuoto.
- Test non eseguiti: richiede runtime locale.
- Commit codice: 388f5d2e53aa4ad5347d40f4ddf115eff454869d; test: eb0406ddf4bfdd9f8c8c8ccc8f3475290d00ffd3.



## 2026-11-26 — A-162/A-163: Readiness ed Evidence Integrity
- Implementato `readiness.py`: readiness dichiarata a livello work-package, evidenze esplicite per ogni acceptance criterion, dipendenze bloccanti, rifiuto di package/criterion sconosciuti. Il report non autorizza esecuzione.
- Aggiunti test `tests/test_readiness.py`: evidenza assente, non verificata, verificata, dependency blocker, input errati e iterable generator.
- `knowledge.py` esteso con `validate_evidence_bundle`: integrità referenziale document/evidence, ID duplicati, page range, e vincolo di verifica per evidenza da documento VERIFIED.
- Test `tests/test_knowledge_bundle.py` aggiunti.
- Test non eseguiti sul PC/runtime locale. Readback GitHub confermato.


## 2026-11-26 — A-164: composizione end-to-end Market Review
- Implementato `market_review.py`: composizione deterministica delle primitive scenario evaluation, dossier bullish/bearish, market briefing e decision assessment in un unico payload riproducibile/fingerprinted.
- Input snapshot strumento/cutoff coerenti, rejection future evidence via upstream, report limita esplicitamente risk/execution non performed.
- Test `tests/test_market_review.py` authored: composizione, status ACTIVE, output dossier/briefing e rejection future evidence. NON ESEGUITI localmente.
- Doc `docs/115_A164_END_TO_END_MARKET_REVIEW_COMPOSITION.md`.
- Non si duplica il calcolo dei moduli esistenti: il nuovo livello orchestra/compone. Il prossimo obiettivo è wiring runtime/CLI e prova locale MT5/replay.


## 2026-11-26 — System capability blueprint (convergenza)
- Documento 116 definisce il prodotto target: on-demand, daily, event surveillance, long horizon, replay, paper e guarded live futuro; workflow end-to-end; requisiti macro/news/intermarket/positioning/methodology; forecast discipline e gates G1-G10.
- La roadmap è capability-based, non una lista di moduli da duplicare. Gates non si auto-approvano: file/test authored non equivalgono a runtime evidence.


## A-165/A-166 — Market-review readiness regression audit
- Audit statico A-164: il decision assessment richiede criteri di invalidazione espliciti per un ACTIVE scenario per la readiness verso risk-review.
- Test A-165: fixture senza invalidazioni resta `ASSESSMENT_BLOCKED`, con reason esplicita.
- Test A-166: percorso positivo con invalidazione configurata e non matchata si attende `ASSESSMENT_READY_FOR_RISK_REVIEW`; `risk_review=NOT_PERFORMED`, execution `NOT_REQUESTED`.
- Tests authored, NOT EXECUTED. Doc `docs/117_A165_A166_MARKET_REVIEW_ASSESSMENT_REGRESSION.md`. Commit test A-165 `fd7f3457b59b7ad1d224ecf2cc0635968f5dfda6`, A-166 `872bee2339a960a5b231c454b02c856adc0802af`, doc `8b66ad124655f16978bba76ff08bb11de3a1bdf8.


## A-167 — Scenario timeframe normalization
- Hardened condition matching against evidence-node timeframe case/whitespace variance; configured selectors and node labels are normalized for comparison.
- Added regression test in `tests/test_scenario_engine.py`.
- Test authored, NOT EXECUTED locally. Doc `docs/118_A167_SCENARIO_NODE_TIMEFRAME_NORMALIZATION.md`.
- Code commit `1eed257cc0c331c4aa169e919454eed164df2dce`; test commit `b23fe0e3957d7c957eabd5f09dc6178f0e92b680`; doc commit `cb80150d0229f5fa1bfdcad542b41db0203e9f31`.


## A-168 — Market Review CLI persistente
- Aggiunto comando `market-review-snapshot` per comporre e salvare review read-only da evidence graph/context/scenario JSON congelati; output atomico e fingerprint, scenario status, assessment, rischio/esecuzione non eseguiti.
- Test statici/regressione CLI aggiunti, NOT EXECUTED localmente. Doc `docs/119_A168_PERSISTED_MARKET_REVIEW_CLI.md`.
- Code commit `35dd08f217afb0b15e7be3199bec2bd2c23d1d96`; test commit `b624417da9f2673a10ffda5856ab6c5dad4ae499`; doc commit `cc8d8cc1116bc5396134602edc1aa45775b7677d`.
\n\n## 2026-11-26 — A-169 Market Review da archivio locale\n- Aggiunto comando `market-review-local`: recupera automaticamente il merged evidence graph dal `multi_timeframe_context.json` persistito, verifica simbolo e cutoff condiviso, carica scenari e compone/persist Market Review.\n- Eliminato per questo percorso il requisito di fornire manualmente graph/context JSON.\n- Fail-closed su archivio mancante, graph assente, mismatch strumento/cutoff; nessuna acquisizione dati né ordine.\n- Test di contratto CLI aggiunto (non eseguito in questa sessione).\n- Output sotto `data/market_reviews/<symbol>/<review_id>.json`.\n- Verifica runtime/MT5 non eseguita nel PC dell'utente.\n

## 2026-11-26 — A-170 Coverage & integrity visibility in Market Review
- Review ora espone conteggi per source collection/timeframe, missing timeframe, nodi non validi, duplicati e post-cutoff.
- Flag integrità severi (graph vuoto, nodi invalidi/duplicati, post-cutoff) portano BLOCKED; missing coverage porta REQUIRES_REVIEW. Nessun score o inferenza.
- Test aggiunti (non eseguiti); runtime non verificato.

- Correzione integrativa A-170: gate `EVIDENCE_INTEGRITY` è inserito nella briefing review-gates prima dell'assessment; coverage non `COVERAGE_REPORTED` blocca la readiness dell'assessment. Test aggiuntivo authored (non eseguito).


## 2026-11-26 — A-171 Market Review History CLI
- Aggiunto comando read-only `market-review-history` per elenco cronologico dei report persistiti per strumento.
- Output sintetico: review ID, cutoff, decision classification, coverage status, scenario statuses, fingerprint e filename.
- Ignora file JSON malformati e mismatch strumento; limite configurabile. Test CLI aggiunto (non eseguito).


## 2026-11-26 — A-172 History limit edge-case hardening
- Corretto il comportamento di `market-review-history --limit 0`: restituisce zero record invece di disattivare il limite e mostrare l'intero archivio.
- Test regressione aggiunto (non eseguito).


## 2026-11-26 — A-173 History CLI argument hardening
- `market-review-history` ora rifiuta esplicitamente limiti negativi (exit 2), preservando zero come lista vuota e valori positivi come cap.
- Test per limite negativo aggiunto (non eseguito).


## 2026-11-26 — A-174 Coverage metadata validation
- Hardening Market Review: missing-timeframe metadata non-list non viene più trattato come stringa/valore implicitamente valido; genera `INVALID_COVERAGE_METADATA` e coverage BLOCKED.
- Test regressione aggiunto (non eseguito).


## 2026-11-26 — Baseline recovery batch (static correction)
- Market Review coverage metadata validation repaired: malformed missing-timeframe metadata now sets INVALID_COVERAGE_METADATA and is fail-closed.
- Rewrote tests/test_causal_replay.py so all regression tests are collected within ReplayTests.
- Rewrote tests/test_paper_metrics.py so timezone and aggregate metric tests are collected within PaperMetricTests.
- Repaired four malformed literal-newline code blocks in cli.py and a parser block for market-review-local.
- Changes published directly to main: market_review.py commit 848d481b341b9a14d63db6c11255306db7ab6198; causal replay tests d016ae09be1702bfed238a1e9deb4301014910b0; paper metric tests 2529eaad78b89bf44d85b9ef15524f42f651798c; CLI repairs (partial batch) 4e310dc3c74c5d031141acfa37ac834fea42c05b.
- Status: code edits published; tests not executed; full compileall/pytest collection/lint/CLI import not verified. Further CLI anomalies may remain.
- Immediate next: inspect all malformed source locations and restore compile/test baseline; avoid new feature work until baseline gates pass.


## A-175/A-176 — Market Review coverage hardening (2026-11-26)
- Riparata la funzione `_review_coverage`: rimosso il residuo sintattico della newline letterale e la variabile non definita `malformed_coverage_metadata`; normalizzazione e conteggio coverage conservati.
- Metadata missing-timeframes e missing-graph-timeframes devono essere liste di stringhe; schema malformato genera `INVALID_COVERAGE_METADATA` e status `BLOCKED` (fail-closed).
- Evidenze con `available_at` non valido o post-cutoff, node ID mancanti/duplicati e graph vuoto restano flagged/blocking secondo il report.
- Test aggiornati per comportamento fail-closed post-cutoff e metadata graph malformati. TEST AUTHORED, NOT EXECUTED (clone locale/runtime indisponibile).
- Commit runtime: d88ebe0bece6b728d41435921a6aa433401a1b83; commit test: efae8778a70f68208df8931f8445bd5e9b6c828e.
- Nessun Risk approval, execution o live autorizzato. Next: verificare CLI/collection/syntax nel runtime locale, quindi espandere il flusso snapshot/review con integrazione e causal testing.


## A-177 — CLI source multiline repair scan (2026-11-26)
- Second static scan found five additional malformed source lines where escaped newline text had merged adjacent dictionary entries across output/status blocks.
- Repaired output fields for macro briefing, sync manifest/fetch metadata, auction profile output mapping, metrics, and forecast/decision assessment output.
- Commit: 9ec8bad47a9aa84c78fca95f9a54be70a5814462. Static readback done; syntax/import/test execution NOT available in this environment.
- Continue full CLI/repository syntax validation on local Windows Python environment; these repairs are not a substitute for compileall or pytest.


## A-178/A-179 — Forecast analytics outcome coverage (2026-11-26)
- Implementazione concreta su forecast quality report: conteggi per record type (FORECAST/NO_TRADE), conteggi latest outcome per record type, outcome coverage fraction (records with outcome / all records; null su ledger vuoto). Le aggregazioni non mescolano i tipi e restano descriptive.
- Test di regressione aggiunto per report coverage 50%, FORECAST CONDITION_MET e NO_TRADE pending; test authored, NOT EXECUTED.
- Commit codice: ccc5dbd8d2320632381436b65f525853d10a71ca; test: 2e20cbad1970fec98e36717ca0f49dc588ccccc9.
- Si continua in parallelo, senza rendere audit statico l'attività dominante: il prossimo batch mira a integrazione analytics/reporting e a capability nuove mantenendo i gates.


## 2026-11-26 — A-180 Forecast analytics: rollup per strumento/timeframe
- Implementato rollup descrittivo aggregato per coppia instrument/timeframe, preservando l'isolamento tra mercati e timeframe.
- Nuovi campi: group_count, record_count, outcome coverage, condition sample/met/not-met, indeterminate e conteggi latest status.
- Fractions restano null quando il denominatore è zero; no interpretazione probabilistica o P&L.
- Test aggiunto per separazione NAS100/XAUUSD/timeframe e gestione coverage/indeterminate.
- Commit runtime: 731abb810fa06c347f9092a34f383b36a3cb9299.
- Commit test: 0fffe11642fd9633af54e3bb18e87984d3c23044.
- Verifica: readback statico; test non eseguiti in questo ambiente.
- Limiti: rollup descrittivi e campioni osservati; non costituiscono performance di trading, calibrazione o causal validation.


## 2026-11-26 — A-181 Stabilità deterministica dell'output
- Normalizzato l'ordinamento dei conteggi globali di outcome status, riducendo differenze di output dovute all'ordine dei record.
- Test regression aggiunto.
- Commit runtime: 443f41778e9f9505906992497eb01855762f4cac.
- Commit test: 12ec4ad1a28d5704a1425538d3e2768c5418c60d.
- Readback statico; test non eseguiti.


## 2026-11-26 — A-182 Forecast Lifecycle runtime
- Nuovo modulo `src/market_intelligence/forecast_lifecycle.py`: inventario cutoff-aware del ciclo forecast.
- Classifica record: NOT_YET_ISSUED, HORIZON_OPEN, AWAITING_EVALUATION, EVALUATED; mantiene outcome latest/version count senza mutare il ledger.
- CLI `forecast-lifecycle` con `--as-of` e `--output` opzionali, output JSON atomicamente scritto.
- Nuovi test `tests/test_forecast_lifecycle.py` per cutoff e stati.
- Commit runtime modulo: 551004f63cc3f950af0dd85346dbc119866a7a56; CLI: dd168256da1eaa403c299db623df395e22987903; test: 4547360a3482be345ea4ca78552c66f778ca4a9b.
- Readback statico, test non eseguiti.
- Questa implementazione inventaria lifecycle, non simula esecuzione, P&L o autorizzazione.


## 2026-11-26 — A-183 Scenario Lifecycle Projection
- Nuovo modulo `scenario_lifecycle.py`: proiezione lifecycle time-aware, conserva distinzione invalidated, data insufficient, horizon expired unresolved e not-yet-observed.
- Non attribuisce successo/fallimento agli scenari unresolved e non ricalcola trigger.
- CLI `scenario-lifecycle` input JSON evaluations, cutoff `--as-of` e output `--output`.
- Test dedicati states e cutoff naive.
- Runtime: c16ce5ab016f38e0a058d1c31dc606bb3d74faf0; test: 5ee20c727c1137fa08712dd1d0e25b05f4fb78da; CLI repair/integration: bbb7c0d98d8433ca94450cd479eb69cd3c313286.
- Readback statico, test non eseguiti.


## A-184 — Scenario Lifecycle validation and rollups
- Evoluzione scenario lifecycle schema 0.2: validazione stato/timestamp/id, rejection duplicate scenario ID, rollup per instrument/timeframe e counts per stato.
- Regression test per aggregazione e duplicate IDs.
- Commits runtime: 2e1ea8f50c7afbe2c08de5cd6cbde5f5aa2d9dd9, syntax fix 03ae5ec84580edcb5488cfe220077ff4fc329563; tests eb2bbe00979b9a71d6553d897619af0889ce2f99.
- Readback limitato, test non eseguiti.


## A-185 — Market Review → Forecast bridge (26 novembre 2026)
- Nuovo `scenario_forecast_pipeline.py`: congela forecast immutabile dal Market Review soltanto se assessment READY, coverage `COVERAGE_REPORTED`, esattamente uno scenario ACTIVE e template esplicito scenario-matched.
- Template richiesto: statement, trigger, invalidation, model version, timeframe, horizon e evaluation predefinita; ID deterministico, ledger append-only.
- CLI `freeze-review-forecast --review --template`.
- Test authored per successo e gate fail-closed (assessment, coverage, multiple ACTIVE). NOT EXECUTED.
- Commits: runtime `19d09c180c661d9903393d1b4c827a0c897a8c79`; tests `36717ff0fa2c16834d1884bf4cd149ca3c18fdf4`; CLI `4e0a9e046b52c0dbe37acf8c502255ccbd46ef7c`; doc `a0843938749a51d852c681aee20983cce494946f`.
- Risk review NOT PERFORMED, execution NOT REQUESTED. Static-only; tests not executed.


## A-186 — Outcome batch workflow (26 novembre 2026)
- `outcome_batch.py`: batch di job espliciti (forecast_id, bars_csv, evaluated_at), isolamento errori per job e persist outcome immutabile.
- CLI `evaluate-outcome-batch --jobs jobs.json`; report registrati/falliti, niente acquisizione automatica né execution.
- Test authored per isolamento errori/duplicati; NOT EXECUTED.
- Commits runtime `a6cbf9134985cef126b917d45474dc5ab436d69f`; tests `c92b9594ceb91d0f867c1cc1dc9005c1a1414ca3`; CLI `7a530c9eb06c4eb10ca938526c4d0a38192de3b6`; docs `f6e8a397143e30c707f5b7efd863da3f14f50316`.


## A-187 — Forecast pipeline orchestrator (26 novembre 2026)
- `forecast_pipeline_orchestrator.py` coordina freeze review/template, outcome CSV, lifecycle e analytics con report fingerprinted e report ID deterministico per payload/cutoff.
- CLI `run-forecast-pipeline --config --as-of --output`; path input relativi al config. Error isolation sui freeze job e batch outcome.
- Tests authored, NOT EXECUTED; readback statico necessario. Nessuna acquisition, risk approval o execution.
- Commit modulo `d816d7ae7d896892e9443e97fbb9184d4452de43`; test `8acb30e2d4b0fc708129160ece0f784b03eadbb9`; doc `b2dadd2454255cb7b892fc13046cbc3a26f392d6`; CLI integrato.


## A-188 — Registry template e maturità outcome (26 novembre 2026)
- Creato `forecast_template_registry.py`: schema/version validation, IDs unici e resolve con applicabilità instrument/timeframe.
- Orchestrator A-187 ora può risolvere template tramite `template_registry` e `template_id`, con scenario_id esplicito; rimane compatibile con template JSON file.
- Outcome job premature rispetto a `horizon_end_at` viene skipped `SKIPPED_NOT_MATURE`; valutazione rimane delegata al validator ledger.
- Tests authored, NOT EXECUTED. Readback statico da completare. No risk approval/live execution.
- Commits registry `34d5c67c53f9e7e37f83de93800ec2d9a357c71a`; tests `09730e201601bb2cd5ebca5886fbd31d3b5c19d2`; doc `17de3d97c1f0a48fc007ce727f8d9eb6459ec91a`; orchestration integration `3a6eb094526c8ac09dae1f685e8b63f99b053f55`.


## A-189 — Persistent forecast pipeline run-state journal (26 novembre 2026)
- Aggiunto `pipeline_run_store.py`: stato run persistente, fingerprint configurazione SHA-256, checkpoints, hash integrity seal, scrittura atomica e resume esplicito con identity/config matching; run terminali non resumable.
- Test `tests/test_pipeline_run_store.py` authored per create/resume, mismatch, tampering e terminal state. NON EXECUTED.
- Doc `docs/124_A189_PIPELINE_RUN_STATE.md`.
- Limite esplicito: questa tranche introduce la primitive; checkpoint wiring nell'orchestrator e CLI resume non sono ancora integrati, lock/concurrent writer non supportati, seal non autenticato.
- Commit module `6840f2022920a54bfb1c3b42e9c1f549e03e5e97`; tests `70f6e35f15a77d11e52d9544e98e95adb38ce189`; doc `aeee951d767d38e6cea34a14914cc198672d71a4`.

## A-190 — Forecast pipeline checkpoint/resume wiring (26 novembre 2026)
- Orchestrator integra A-189 run-state: checkpoint per freeze/outcome, riutilizzo risultati completati, retry degli esiti FAILED, resume identità/config verificati.
- CLI `run-forecast-pipeline` aggiunge `--resume`, `--run-id`, `--state-path`.
- Tests `test_forecast_pipeline_resume.py` authored (fingerprint mismatch e terminal run), NON EXECUTED. Doc 125.
- Limiti: stato locale, writer concorrenti non supportati; checkpoint non è transazione distribuita; recompute lifecycle/analytics al resume. Runtime Windows/pytest non validati.
- Commits orchestrator `2d6aa9d263b52842aa4a1b51aebbb88961565afd`, retry failed `8d947dbf782756a2588c8f6c0211097c7db430c3`, CLI `6c501c3c19e07fda44572b1564a76c93cdbf777a`, test `c69e2abff7376c95883516d31f6d77c5c865449f`, doc `51559797e90dd46f524f4c6a7e2ec516930c51f6`.

## A-191 — Provenance manifest pipeline (26 novembre 2026)
- Nuovo `pipeline_provenance.py`: SHA-256 input files, config, dimensioni, ruolo e manifest hash.
- Integrato in report orchestrator; automatizza raccolta registry, review, template, bars CSV, più input addizionali espliciti config.
- Test authored, NON EXECUTED. Manifest hashes files presenti; missing paths sono riportati come missing senza hash.
- Commit helper `49821ca2f1f5c090ccc37f54b1e4dd1401cd0519`; test `c9b7949d618fb808b09bf46f75b2933d2a6f92b`; doc `cb2945fc993c077e80fcf88de16e3e2338900fc4`; orchestrator integration `595633d140a5c50443f834d162e877058bb8a32e`; auto inputs `0e386452d35f52dc1e44339ba875692afa8b6924`; A-190 syntax repair `fc9b676c854dc1bf77df9e35a0e9513ccaa2ab74`.

## A-192 — Verifica manifest provenance
- `verify_manifest` ora controlla integrità canonical hash e re-hash config/input opzionale, rilevando modifiche e file mancanti.
- Test mutazione file e manifest creati; non eseguiti.
- Commit module `6dfc3d5e1a4e94a49702fd7af9e7fa2787f1f473`; tests `89fe866164c836b2855fe695cc0c42ea02c973fc`; doc `d2d95fd31dd0a509ac5d7fcb079f883a8523fee4`.

## A-193 — Run-state persistence hardening
- Temp file unique basato sul contenuto; flush/fsync file prima del replace; directory fsync best-effort dopo sostituzione.
- Non è lock: writer concorrenti sulla stessa state file ancora non supportati.
- Test authored, NOT EXECUTED. Commit module `73b78e2731578ba9990bf1918996fad884ede757`; test `adeb4172ca7cc17593a9f08f935d8dbb9301f72c`; doc `c4d1ad1f50e9f6d2219f769afb96591edd1df85c`.

## A-194 — CLI provenance verification (26 novembre 2026)
- CLI `verify-pipeline-provenance --manifest` controlla canonical manifest hash e re-hash dei file config/input; `--skip-files` limita la verifica all'integrità interna.
- Exit code 0 verificato, 2 mismatch file, 1 errori input/manifest. Non è autenticazione della provenienza.
- Tests authored, NOT EXECUTED. Commit CLI `e1906774146c95ef2ed55eca9a3698407c2cb23f`; tests `a6d6a34a66ad532d425a56f403766b010435b0f2`; doc `58fe974b1ddf169ddf6d6e77342324bffecae204`.


## A-195 — Run-state locking (26 novembre 2026)
- Lock file esclusivo locale con `O_CREAT|O_EXCL`, serializza l'intera pipeline per state file. Collisione fail-fast, senza attesa default.
- Payload diagnostico PID/timestamp; lock stale non reclamato automaticamente (rimozione manuale dopo verifica), per evitare lock stealing da processi attivi.
- Limiti filesystem/network filesystem non validati; crash può lasciare lock.
- Test authored, NOT EXECUTED. Modulo `b3bd26a429cba984befc6f0478413ea215cf0260`; orchestrator `43e70269d0e710fc18e38bd211482ff87b0fb8c3`; test `ce3cf421cd3ba87b2a3947d98f448683e0809171`; doc `0fc9245f6864ca579b6e9712d6b03a9630c0f789`.


## A-195 — Advisory run-state locking (26 novembre 2026)
- Lock file cross-platform attorno alle operazioni create/resume e checkpoint (Windows `msvcrt`, POSIX `fcntl`), retry bounded e timeout.
- Serializza le mutazioni snapshot ma NON l'intero run: due processi possono comunque svolgere job contemporaneamente tra checkpoint. Necessari run lease/ownership e idempotenza job.
- Test timeout lock authored, NOT EXECUTED; runtime Windows/Linux non verificato.
- Commits runtime `c0e1a0d896e479340de7f11d34b2a3fa4a2ffea3`; test `46738a3917e430cd0a22d49bb679b739f20531a9`; doc `4a0b43d765c58f852c6df30346d7366f458b8580`.


## A-196 — Fault injection snapshot (26 novembre 2026)
- Regression test injects fsync failure before atomic replacement and verifies prior snapshot hash/checkpoints remain intact.
- Scope limited to pre-replace failure; no process-kill/power-loss or OS runtime validation. Test NOT EXECUTED.
- Commits test `b742ab71ba81234e578c9d8e885fdc48735da6e0`; doc `2c6fbb91cd4258393085e2e43d0ccc4bcc4ccf74`.


## 2026-11-26 — A-197: Outcome maturity recovery
- Corretto il caching nel forecast pipeline: job `SKIPPED_NOT_MATURE` non viene congelato come completed; al resume può essere rivalutato quando il forecast diventa maturo. Failed resta retryable.
- Test regression authored, NOT EXECUTED. Doc `130_A197_OUTCOME_MATURITY_RESUME.md`.
- Commit: runtime `f546044ed1ac6fd8be4ec35058f16d8c0e439ed2`; tests `ed3d5a8303fddac70c697d998d58390d21c16f30`; doc `babe1d1a04cc2a1e7c67b2a696155bdd3f25f927`.
- Limite: static readback; test/runtime execution non verificati.


## 2026-11-26 — A-198: lifecycle cutoff causalità PIT
- Il lifecycle report filtrava outcome valutati dopo il cutoff `as_of`, introducendo leakage nella vista storica. Corretto: selezione outcome visibili solo con `evaluated_at <= as_of` UTC.
- Test regression aggiunto, NOT EXECUTED. Doc 131.
- Commit runtime `378fcdbe7938f198b7e5e686c3091866cf18a2f7`; test `d25674eca4d06e6f15afca10c2d12e84c5007f54`; doc `59e7c465522debcdf0007838ab4b931118a388d3`.


## 2026-11-26 — A-199: analytics point-in-time cutoff
- `forecast_analytics` accetta `as_of` timezone-aware, filtra outcome per `evaluated_at <= cutoff` prima delle coverage/group/rollup metrics. Pipeline passa cutoff dichiarato.
- Regression test added, NOT EXECUTED; doc 132.
- Commit runtime analytics `45d7f52061ccd77de851c031632786a77d67815a`; orchestrator `5b18a355d0ab808b5935dfc8fc50c5a3024341bb`; test `b30f222604f63b9214eb81b7fe65fd6f6303cab2`; doc `5b9ac29de14acbad7291a4622c8e59e5090da68a`.


## A-200 — Full-run ownership (26 novembre 2026)
- Rimpiazzato il marker O_EXCL/PID della run lock con lock OS cross-platform su file persistente: flock POSIX e locking msvcrt Windows; lock mantenuto per la durata completa dell'orchestrator.
- Il file lock non viene unlinkato, per prevenire ownership split; la release è affidata all'OS/process termination.
- Test aggiornati per contention, release/reacquire, bounded wait e timeout negativo. TEST NOT EXECUTED; runtime Windows/POSIX NOT VERIFIED.
- Codice: `src/market_intelligence/pipeline_run_lock.py`; test: `tests/test_pipeline_run_lock.py`; doc: `docs/133_A200_FULL_RUN_OS_LOCK.md`.
- Commit: runtime `aad009582f5efee95cda0a1d11c407cdac227b17`; test `f355e3254f9ae8c8d4183624150f0e10e8dae1a4`; doc `9db7dd46f45db8e3dbe51c2cb42939cf4183c2b4`.


## Functional tranche — Feature engine + scenario engine (26 Nov 2026)
- Feature engine expanded with causal availability timestamps, versioning, finite/positive OHLC checks, wick/body/range/close-location descriptors, returns, gap descriptors, normalized range, directional efficiency and optional volume ratio.
- New scenario validator/set builder with cutoff-aware evidence, explicit trigger/invalidation/expiry, hashes, duplicate/instrument checks, competing alternatives, execution_authorized=false.
- Tests authored; execution NOT performed.
- Files: features.py, tests/test_features.py, scenario_engine.py, tests/test_scenario_engine.py; doc docs/134_FUNCTIONAL_CAUSAL_FEATURES_SCENARIO_ENGINE.md.
- Feature code commit: b47b667e6360822c55f036d40cc7ce3b94343cdb; tests commit 910b62facf308b4eb65d223d65aab73a81396499; corrected test commit 8c3a62f0c5e58cdaaaebf24fbf07d70a756dbc7.
- Scenario code commit: 85c5b994dba69ef09eb6440705bae9e10391ac3f; tests commit ae27a5ccb81011ea5e6a35b6239aa9f4125cb739; doc commit ae7c9cd3fce6a99f729e03820cdc85ed181729d6.


## Functional tranche — deterministic risk and no-trade gate (26 Nov 2026)
- Added deterministic position sizing calculator with stop distance, unit value, risk fraction, cost adjustment, lot-step rounding and caps; no execution integration.
- Added fail-closed no-trade gate with explicit blocker list, unknown inputs blocked, eligible-for-review only (not approval/execution).
- Test code authored; not executed.
- Files: src/market_intelligence/deterministic_risk.py; tests/test_deterministic_risk.py; src/market_intelligence/no_trade_gate.py; tests/test_no_trade_gate.py; docs/135_DETERMINISTIC_RISK_NO_TRADE_FOUNDATION.md.
- Code commits d2bca54ff49a5ba3b8e2a544adb205aebe50bd9f and d3de228818538eed2fdd2b3627bc1d3e14dc33ad; tests 52aa3c450afaad67e9aa2dfe156ad7134fcef94e and f0ae821f9b68a16e8a5aa4dfecf09242a320012c; doc 80c5cd1fd69fbef534b659c5736f55def5a947bb.


## A-202 subset — Forecast/outcome ledger reconciliation (26 Nov 2026)
- Implemented read-only reconciler for immutable forecast/outcome files: integrity/schema checks through ledger readers, orphan outcome directories, forecasts without outcomes, structured issue report and manual-review hints.
- No auto-repair or mutation; pipeline-state/checkpoint/cache/manifest reconciliation remains open.
- Tests authored, not executed.
- Files src/market_intelligence/ledger_reconciliation.py, tests/test_ledger_reconciliation.py, docs/136_LEDGER_RECONCILIATION_READ_ONLY.md.
- Commits: code 274ffd58e5333eff951bfab15a042f8eec4ba6fd; tests 1900d191167fc1d3754d29e126d92fd332cc58ed; doc 4879185d5adc389aa894e59437c8814eba451395.


## A-201 — Forecast analytics e lifecycle runtime repairs (26 novembre 2026)
- Riparato forecast quality report: API cutoff `as_of` implementata, timezone validation, cutoff UTC, selezione outcome visibili al cutoff e aggregation per instrument/timeframe; output schema 0.2.0.
- Riparato forecast lifecycle: eliminata sequenza newline corrotta, cutoff visibility esplicita e distinzione tra outcome versioni visibili e archiviate; schema 0.2.0.
- Readback statico effettuato sulle due sorgenti e calibration/test; scansione mirata non rileva sequenze newline letterali nelle quattro sorgenti esaminate.
- Commit analytics: 0ccdf8875fff337e114d1ac14a6e7c2207102496; lifecycle: b94cf755b92dbfd6092da5fb620762a3a7712a9a.
- Test e runtime execution NON eseguiti; compilazione completa, pytest, CLI runtime e pipeline Windows rimangono gate da eseguire localmente.
- Scope: nessuna autorizzazione di trading o execution.

- A-201 follow-up: analytics outcome history separates cutoff-visible count from stored total count; the forecast-quality test expects future outcome excluded at cutoff. Counter adjustment commits: 1650d79b928f332ed15376e891ded8a1e0acb1df and de3faab0622432e9949dfa7b7eddfa920e90725e. Static literal-newline scan subsequently returned zero findings for the five targeted source/test files.


## A-203 — Point-in-time forecast analytics and UTC lifecycle ordering (26 novembre 2026)
- Forecast quality analytics now excludes forecast/NO_TRADE records whose issued_at is later than the report cutoff, preventing future-issued records from contaminating historical as-of summaries.
- Added regression test for future-issued records; source and test are authored but not executed in this environment.
- Lifecycle latest-outcome and inventory ordering now compare parsed UTC-aware timestamps rather than relying on ISO lexical ordering.
- Commits: analytics source b7241255cae0a958c9037a211906386ac7dbf1b2; regression test 6af637daaddf78fbcd7e634907157830056002c0; lifecycle UTC ordering afac8a33992ccab03783f15fe59a14b90ab5eb65.
- Execution, risk approval and trading authorization remain absent.


## A-204 — Pipeline lock separation (26 novembre 2026)
- Identified lock-path collision: orchestration held the run-wide lock at the same path used by state mutation's nested lock acquisition, risking self-contention/deadlock.
- Run-wide orchestration lock now uses a distinct `.run.lock` suffix; state store retains its own lock path for atomic checkpoint mutations.
- This is a source-level correction; cross-platform runtime contention/crash tests still required on Windows and POSIX.
- Commit: abe6e244bd731ee753d34e9d75615bac136a5164.


## A-205 — Resume cache correctness (26 novembre 2026)
- Orchestrator cache lookup now treats the latest checkpoint for each phase as authoritative: newer RUNNING, FAILED, SKIPPED or malformed entries invalidate older successes; only latest COMPLETED successful result is cached.
- Added tests for stale success invalidation after RUNNING and latest-success selection.
- Tests authored, not executed in this environment.
- Commits: source f4344722a4d3b1b0914097fc197189a5353ff48e; tests 7c46a717484a5f55b199d45e4fe08e84e65b403f.


## A-205 — Run-state recovery and structural validation (26 novembre 2026)
- Explicit resume of FAILED pipeline states is now permitted only with matching run identity/config fingerprint and resume=true; state transitions back to RUNNING and appends a sealed recovery event.
- COMPLETED runs remain non-resumable.
- read_run_state now validates required identity, status, SHA-256 fingerprint, checkpoint list and checkpoint structure after verifying the state hash.
- Added tests for recovery event, identity mismatch and malformed checkpoint rejection (authored; not executed).
- Commits: source 86b187ff2694b46905826cb4a5306f7c6f73a911 and a760a50bd3bbb67f8237e31b078969c70f49ca98; tests a22241270c69afcfbe1bc6a4527d10ba172af3e9 and 81ef92afc61618d5a550d5b8a5102b5eec09c9ba.
- Remaining: recovery of interrupted phase-specific work, external idempotency and runtime concurrency verification.


## A-206 — Pipeline non-terminal quando gli outcome non sono maturi (26 novembre 2026)
- Corretto il final checkpoint: outcome job SKIPPED_NOT_MATURE mantengono run in RUNNING, report espone AWAITING_OUTCOME_MATURITY; run non terminale, quindi può essere ripreso esplicitamente e rivalutato alla maturità.
- Pipeline fully completed continua a diventare terminale; test predicate aggiunto (scritto, non eseguito).
- Commits: 7fd478e80795dae2997a30c72383f72b29b05a9e; refactor predicate b49b74a035bb44b8e6e88d27fd81c7f58fd6070c; test 3831d4cd7227956508750be3a5349136a346cd6c.


## A-207 — Pipeline failure semantics and retryable partial runs (26 novembre 2026)
- Corretto un problema di lifecycle: job freeze/outcome falliti non possono più produrre un report `COMPLETED` né terminalizzare il run-state. Report `PARTIAL_FAILURE`; checkpoint finale RUNNING, consentendo resume/retry.
- `AWAITING_OUTCOME_MATURITY` mantiene precedenza sullo stato partial failure, rendendo esplicito il gate di maturità.
- Aggiunti test per partial failure, priorità maturità e stato completamente riuscito. Test scritti ma non eseguiti.
- Commit codice `71b31f69054cc7e69e8cbc6ccd81b264d8b3994b`; test `f44bdd4063edf0fbbc052ce5806b15abc88b825b`.
- Verifica runtime e pytest non eseguiti in questa sessione.


## A-208 — Pipeline concurrency limitation correction
- Corretto il testo delle limitazioni nel report orchestrator: lock OS sono presenti per run/state su filesystem locale; non si afferma più erroneamente che writer concorrenti siano unsupported in generale. Le garanzie su filesystem distribuiti/network rimangono non verificate.
- Commit: `7d8700da5895a2b35450b5396db04fa3e14ba6b9`.


## A-209 — Pipeline preflight config validation (26 novembre 2026)
- Validation anticipata e strutturale della config: freeze_jobs/outcome_jobs/provenance_inputs devono essere liste; job freeze richiede review path e template path oppure template_id; outcome richiede forecast_id/evaluated_at; provenance entries richiedono path/role valido.
- Evita mutazioni/creazione dello run state per config malformed, con errori espliciti e test di regressione.
- Codice `accff5c2a617f1d2579b5f25e35336492450cee`; test `bdb74dd37e50cc0e7a4c3065575c47b80b360b5a`.
- Test runtime non eseguiti.


## A-210 — Point-in-time evidence enforcement on Decision Review bridge (26 novembre 2026)
- Bridge verifica ora gli evidence refs inferiti e espliciti: evidence_id non vuoto, unicità, timestamp available_at timezone-aware e non successivo al cutoff review.
- Previene riferimenti duplicati/mancanti e leakage temporale nel record persistito.
- Codice `f8a39eab452aca8cde010f1421b17a3e8c711115`; test `d8be169c9561e523f9c7fdf41a6beff515ab6c1c`.
- Runtime/pytest non eseguiti.


## A-211 — Ambiguità nella selezione scenario Decision Review (26 novembre 2026)
- Il review engine non può più considerare scenario-valid la sola presenza di scenari ACTIVE quando ne esistono più di uno: selezione esplicita richiesta; un singolo scenario ACTIVE resta selezionato automaticamente.
- Selezione ID esplicita verificata contro scenario ACTIVE; selezione invalida/non ACTIVE produce blocker. Output espone lo scenario selezionato.
- Test regressione aggiunti per ambiguity, selection e ID non valido. Test non eseguiti.
- Runtime commit `14335742c224d52830c4b6f35a008d8dcd6b6981`; test commit `bbd8d457b43716917944a3c96dbfd8715e72de66`; documento `docs/138_A211_DECISION_REVIEW_SCENARIO_SELECTION.md`, commit `7d593b1830fe9db7064dc346241173d9ffd645ca`.
- Gate resta fail-closed; nessuna execution authorization.


## A-212 — Conflitto direzionale simultaneo nel Decision Review (26 novembre 2026)
- Review ora identifica la coesistenza di scenari ACTIVE BULLISH e BEARISH, espone `directional_conflict` e blocca la review: selezionare arbitrariamente uno dei due non elimina il conflitto evidenziale.
- Test di regressione aggiunto per conflitto con scenario selezionato esplicitamente; test non eseguito.
- Runtime commit `a3bd75eaf57b3660eb5e0a4e8f65981d4d3e3f09`; test commit `5410057e59c3e0d453107ef9e674ae5cb656a496`.
- Non costituisce ranking direzionale né autorizzazione execution.


## 2026-11-26 — A-213 Decision Review -> Decision Memory adapter
- Implementato `src/market_intelligence/decision_review_memory_adapter.py`: mapping Review in record immutabile Decision Memory, ID deterministico, riferimenti scenari, evidenze PIT, conflitto direzionale e risk metadata.
- ELIGIBLE_FOR_REVIEW viene registrato come DEFER (mai come autorizzazione); NO_TRADE resta NO_TRADE; autorizzazione NOT_REQUESTED e nessuna execution assertion.
- Test aggiunti in `tests/test_decision_review_memory_adapter.py` (scritti, non eseguiti).
- Specifica `docs/140_A213_DECISION_REVIEW_MEMORY_ADAPTER.md`.
- Commit: runtime `654ba58e`, tests `5dc42471`, documento `f9847bc9`.
- Verifica: commit creation confermata; test/runtime non eseguiti.


## 2026-11-26 — A-214 Evidence attribution hardening
- Decision Review Memory adapter migliorato: le evidenze vengono attribuite allo scenario selezionato quando presente, evitando di contaminare il record con evidenze di scenari concorrenti non selezionati.
- ID deterministico ora considera anche scenario refs e conflitto direzionale; evidenze deduplicate; validazione timestamp più robusta.
- Test scenario-scope aggiunto. Non eseguito.
- Commit: runtime `8812fff4`, test `1d822d11`, doc `83f3c6fb`.


## 2026-11-26 — A-215 Decision Memory ↔ Forecast link integration
- Esteso `decision_review_memory_adapter.py` con supporto opzionale per collegamenti espliciti a forecast persistiti.
- Aggiunto `decision_review_memory_bundle.py`: valida link univoci e registra la review nella Decision Memory usando i controlli esistenti su strumento, cut-off informativo e temporalità forecast.
- Il bundle non è una transazione cross-ledger: forecast già persistito resta immutabile se la scrittura memoria fallisce; retry possibile, senza rollback implicito.
- Test aggiunto per la costruzione dei link. Test non eseguiti.
- File: `src/market_intelligence/decision_review_memory_adapter.py`, `src/market_intelligence/decision_review_memory_bundle.py`, `tests/test_decision_review_memory_adapter.py`, `docs/142_A215_DECISION_MEMORY_FORECAST_LINKS.md`.
- Commit: runtime `8f1763eecd3fdc120a8201b61f721e9cddd05fd8`, bundle `27957fd622f0106d9047f4809e8bdcb96ee6173b`; test, documento e registro aggiornamenti in corso.

- Commit test: `9c22150672b714f98da31db7d4b61345f4c8cbb8`; documento: `6e0ed36f79623d5cd89224c94ffb29a22a366a7a`; registro A-215: `f90d87e27ffc416128563350976fafc77a54fb3b`.


## 2026-11-26 — A-217/A-218 Forecast Lifecycle Controller
- Creato `forecast_lifecycle_controller.py`: input job espliciti, duplicate guard, maturità forecast, evaluation cutoff, batch outcome immutabile, checkpoint locale resumable, lifecycle report e reconciliation.
- Resume solo esplicito con fingerprint identico; hardening aggiuntivo della validazione state schema/job shape.
- Test timestamp timezone guard aggiunto. Test non eseguiti.
- Files: runtime `src/market_intelligence/forecast_lifecycle_controller.py`, test `tests/test_forecast_lifecycle_controller.py`, docs `144_A217_FORECAST_LIFECYCLE_CONTROLLER.md`, `145_A218_CONTROLLER_RESUME_STATE_VALIDATION.md`.
- Commit controller `aa6f04b9306bc942b35650cfefeeab6e356fc95f`; cutoff guard `2f3aecaa872d38aa05d1950b7d9318d1a1e76285`; test `dad22a8d301aba06da66924382ed3228beae6fce`; doc A-217 `0c8eb3f8769df07d7a4b65571b0ba587559c25b4`; state hardening `0d8de1148db8f3058eb5c94f2a63fb1500add4b8`; doc A-218 `4a92c44ff79e3f5fd4bc234059ebe5d2641bec5a`.


## 2026-11-26 — A-219 CLI lifecycle controller
- Integrato il controller nel CLI con comando `run-forecast-lifecycle-controller`, input jobs JSON, cutoff, state path e resume esplicito.
- Test parser dedicato e doc CLI aggiunti; test non eseguiti.
- Files `src/market_intelligence/cli.py`, `tests/test_forecast_lifecycle_controller_cli.py`, `docs/146_A219_LIFECYCLE_CONTROLLER_CLI.md`.
- Commit CLI `e1e864fa96ee54f5ce1172a8588c7b07860cb8e4`; test e doc in corso.


## 2026-11-26 — A-220 Controller Analytics Integration
- Il controller lifecycle include anche `build_forecast_quality_report(root, as_of=cutoff)`, con visibilità cutoff-aware, separazione forecast/no-trade e report descrittivo.
- Test cutoff aggiornato; non eseguiti. Documentazione A-220.
- Commit runtime `2c9172d76505e5b33253d8ba90fda86c368a0951`; test `d7061fe2002ec9457816c565274c60c15c4cffe2`; doc `12897dccbed2fb631e8bd234997a2b57a189664b`.


## 2026-11-26 — A-221 Forecast Lifecycle: lock inter-process e state seal
- Controller lifecycle ora acquisisce il lock inter-process già presente nel run store per serializzare processi concorrenti sul medesimo state file.
- Checkpoint controller scritti con SHA-256 sul payload canonico; il resume valida il seal prima di accettare stato/checkpoint.
- Persistenza resta atomic replace e resume fingerprint-bound; l'esecuzione outcome/ledger non è una transazione distribuita.
- Commit runtime: e50f73a9890128dee322141d04f6c1e69b62d9e0.
- Test/runtime non eseguiti; il lock condiviso e l'integrità sono modifiche staticamente implementate, non ancora convalidate in ambiente.
- Prossimo lavoro: verificare e integrare il percorso decision/risk → pipeline → ledger → review, eliminando bridge manuali dove i contratti lo consentono.

- Test aggiunto per rilevare alterazione del payload sealed: commit `8b7354a73f93cb303c296e6e6cf2118deb78483e`. Specifica A-221: `docs/148_A221_LIFECYCLE_CONTROLLER_SERIALIZATION_INTEGRITY.md` (commit `9697a36ebbb3117be5eae0aea3594a74af81b1b5`).


## 2026-11-26 — A-222 Pipeline report cross-ledger reconciliation
- Integrato `build_decision_forecast_reconciliation` nel report dell'orchestratore forecast: il report ora espone pipeline jobs, lifecycle, analytics e cross-ledger reconciliation.
- Test report pipeline vuoto esteso per verificare presenza e zero decisioni della reconciliation.
- Runtime commit: `6cc69d7efa377c98c245c271d9fa18e098a1941b`; test: `a5464412909e734fbe913afae5b71fb204fb9c43`; documento: `b265ad99c6c95706837e113435608326cbcc0f7b`.
- Test non eseguiti. Nessuna convalida runtime dichiarata.
- A-221 e A-222 sono implementazioni parziali di hardening/integration, non chiusura quantitativa o readiness live.


## A-223/A-224 — Pipeline integration correction and resume-seal enforcement (2026-11-26)
- A-223: corrected forecast pipeline's reconciliation import (escaped newline defect) and explicitly builds the reconciliation report before report assembly. Commit `5cf3fde175f8b6025fdcd3b7b6b15ff76e86fd41`.
- A-224: lifecycle controller now verifies the persisted state hash before accepting resume; malformed or tampered state is fail-closed. Commit `b9c81c2ab8888009e58520047b8c8320d1afee77`.
- Static readback only. Test suites/runtime remain unexecuted; these commits are not a test-pass or live-trading-readiness claim.


## 2026-11-26 — A-225 Forecast lifecycle resume-state validation
- Il resume ora rifiuta job persistiti malformati, status non ammessi, forecast ID duplicati e indici non validi (boolean inclusi), in modalità fail-closed.
- Test di regressione aggiunti per duplicati, status sconosciuto e index boolean.
- Commit codice: `3832b8645709ddbb974b2f45a847c4d8a6eb095d`; commit test: `74c06a00017bad3bb6e0f18e931c83591ff15dc6`.
- Test non eseguiti in questa sessione; implementazione e test scritti sul repository.


## 2026-11-26 — A-226 Pipeline checkpoint payload validation
- `checkpoint()` ora valida `details` prima di mutare/persistire lo stato; solo `None` viene normalizzato a `{}`. Payload falsy ma non-dict (es. lista vuota) non sono più silenziosamente convertiti.
- Regression test verifica rejection e immutabilità dello snapshot in errore. Test non eseguito.
- Commit runtime: `261500f62526b99617d0ebb78602a737b5e96751`; commit test: `02f38342eb5e6eb4c0ba09b45e937bc4dc3603d7`.


## A-227 — Pipeline checkpoint record integrity validation (26 novembre 2026)
- `read_run_state` ora valida struttura dei checkpoint oltre al seal: fase non vuota, timestamp ISO timezone-aware, details obbligatori come object e status ammesso. Fail-closed su payload structuralmente incoerenti anche se il seal è valido.
- Due regressioni aggiunte per fase vuota e timestamp senza timezone.
- Runtime commit `a2a912d294633098ab223752d43a2dbf228117e6`; test commit `1c4d8973caa96015eb40dc05be04f03c9b416c37`.
- Test non eseguiti. Avanzamento runtime concreto, senza affermare validazione di esecuzione.


## A-228 — Outcome batch resilience (26 novembre 2026)
- Batch outcome ora isola anche eccezioni inattese provenienti dal parser/evaluator per singolo job, invece di interrompere l'intera elaborazione; i job successivi continuano e l'errore viene classificato FAILED.
- Regression test con evaluator che genera RuntimeError, verificando isolamento e completamento della lista.
- Runtime `475f7e7ebd996c8b511bbfa63df150987a0413a2`; test `b23309a0507bdb4852820563fbb809c1a176fd57`. Test non eseguiti.


## A-229/A-230 — Portfolio exposure gate e pipeline risk review (26 novembre 2026)
- A-229: nuovo guard deterministico e fail-closed che verifica completezza/freschezza snapshot posizioni, limiti di numero posizioni aperte, posizioni per simbolo e volume aggregato per simbolo rispetto alla size candidata. Nessuna autorizzazione esecuzione.
- A-230: composizione sizing Risk Engine + portfolio gate in un review envelope unico; BLOCKED se sizing non candidato o portfolio gate non supera; execution_authorized sempre false.
- Test authored per limiti, snapshot incomplete e pipeline composita. Non eseguiti.
- Runtime A-229 `9b50cdafef95b366c624e10e5e5e1dd7507281e8`; test `2521796d7795dc3f4fba638c11856e5f913ab37d`. A-230 runtime `7f5e8434ec43d00ddd7d4c1081f7727222115fc7`; test `6f562811ad0c244f6a2ff6c5371785a8f658bf74`.
- Limiti non coperti: correlazione, portfolio risk monetario cross-instrument, margine, daily loss, drawdown, costi live e execution.


## A-231 — Existing position integrity checks nel portfolio gate
- Portfolio guard ora verifica anche stop-loss SET sulle posizioni esistenti (policy default obbligatoria), record incompleti e volume Decimal positivo. Fail-closed con reason codes.
- Test regressione per stop assente e dati/volume invalidi; fixture pass aggiornata. Test NON eseguiti.
- Runtime `5a080e6e9cb2c8f4d241a29d04f11bbea4ef44a9`; test `40d6e23a80e1cad1c526bb36ed20341ebb07f433`; fixture `bfd0832874b2fdd31679e286fffeb700c86b97ff`.


## A-232 — Portfolio snapshot consistency hardening (26 novembre 2026)
- Portfolio guard ora verifica consistenza declared position count con record ricevuti, duplicate tickets e simboli position non validi.
- Aggregazione same-symbol normalizza symbol casing e whitespace.
- Test di regressione authored per count mismatch, ticket duplicati e symbol normalization; NON ESEGUITI.
- Runtime commit: 6bbd63d1dbbdd607924b826b0038793faf8c9ae1; tests commit: 3c4ec5ee67fbb842c2f9808a80f797949ba50490.
- Nessuna autorizzazione di execution; guard resta review-only.


## A-233 — Portfolio gate malformed-input resilience
- Fail-closed validation per candidate volume non Decimal/nonfinite, policy volume cap nonfinite, volume positions nonfinite e ticket non hashable.
- Regressioni aggiunte; test authored, non eseguiti.
- Runtime commit a5bcd8f36795b389af1e8abd36bd85822dd46ecc; test commit 5265bd18f2f2bd212025f8a2bdd7de8e8909d947.


## A-234/A-235 — Risk review audit ledger e integrazione (26 novembre 2026)
- Creato risk_review_audit.py: ledger JSON append-only hash-linked, chain verification, tamper detection, timestamp UTC, idempotenza review_id e fail-closed per envelope execution-authorized.
- Candidate risk pipeline ora supporta audit_path opzionale e recorded_at per archiviare il review envelope prodotto.
- Tests authored per chain, idempotenza, tampering, timestamp e integrazione pipeline. Non eseguiti.
- A-234 ledger commit 52a645305f085b57cdf3799257f7b5603a9e1449; test 0cb3e06fc726bba0d09038dcfa8513f1499f929e.
- A-235 pipeline integration commit 05bd922e18794bdacfb0b359b9ba2b055da3b502; test integration 9b1514e1868070977f5e09856206b1fb614845df.


## A-236 — Ledger record validation hardening
- Ledger reader verifica tipi e sequence non-bool, review_id, timestamp timezone-aware, envelope schema/classification/execution boundary e envelope_hash oltre alla record chain.
- Test regressione authored per sequence bool e timestamp malformed rehashed; non eseguiti.
- Runtime commit 720b922bc24a6c188558471b17f45f8232ae42a0; tests 928a1a280a846f566e96900d7c3d7999dbaaffc5.


## A-237 — Candidate risk audit persistence defect fixed (26 novembre 2026)
- Readback statico ha individuato il blocco di persistenza audit posizionato dopo un return non raggiungibile in `candidate_risk_pipeline.py`.
- Il risultato ora viene assegnato a `result`, append dell'audit opzionale viene eseguito, quindi il return finale restituisce il payload arricchito.
- Il test esistente `test_pipeline_can_persist_review_audit` esercita la persistenza; test authored, NOT EXECUTED.
- Nessuna autorizzazione o esecuzione ordine introdotta.


## A-238 — Runtime status guide (26 novembre 2026)
- Creato `docs/50_STATO_OPERATIVO_RUNTIME.md`: distinzione operativa fra componenti presenti, capacità input/config-dependent, flussi autonomi non ancora integrati e runtime non verificato; contiene smoke-test sequence prudente.
- README collegato al documento. Nessuna dichiarazione di test eseguiti, backtest o trading autorizzato.


## A-239 — Market Review archive aggregation (26 novembre 2026)
- Nuovo modulo `market_review_aggregate.py` aggrega review archiviate per classificazione, copertura e stati scenari, segnala record invalidi, ordina cronologicamente e applica limit.
- CLI `market-review-aggregate --symbol SYMBOL [--limit N] [--output FILE]`.
- Test `tests/test_market_review_aggregate.py` coprono ordinamento/count, record malformati/limit e input non validi. Test authored, NOT EXECUTED.
- Aggregazione puramente descrittiva: non calcola edge, profitability, direzione o qualità trade.


## A-240 — Portfolio guard aggregate volume cap (26 novembre 2026)
- `PortfolioExposurePolicy` ora supporta opzionalmente `max_total_open_volume`, mantenendo compatibilità con policy precedenti se omesso.
- Calcola volume aggregato esistente e volume complessivo candidato, blocca oltre il limite e fail-closed su policy cap malformata.
- `PortfolioExposureResult` espone `total_existing_volume` e `total_candidate_volume`.
- Regression tests aggiunti per cap, pass entro cap e valore policy non finito. Test authored, NOT EXECUTED.
- Limite volume lots/contracts, non sostituisce exposure monetary, correlation, margin o risk percentuale.


## A-241 — Portfolio exposure aggregation safety (26 novembre 2026)
- Portfolio guard ora valida i volumi di tutte le posizioni (Decimal finito e > 0) prima di aggregare; evita aggregazioni parziali/malformate e blocca con reason code dedicato.
- Se volumi invalidi, totali e subtotali exposure vengono restituiti come null, mai come valori parziali potenzialmente fuorvianti.
- Regression test aggiunti per volume negativo e NaN; test authored, NOT EXECUTED.
- Runtime commit: 14632c3e063f95b9211cec5cac25b71ea95add9c; test: eec27244da6b89b5dc30f94129a5930823b1b022.
- Non è risk monetario, correlation, margin, slippage, execution o autorizzazione.


## A-242 — Account-state margin risk guard (26 novembre 2026)
- Nuovo modulo `account_state_risk_guard.py`: guard deterministico current-state per quality/freshness account snapshot, margin usage/equity cap, free margin floor e margin-level floor opzionale; fail-closed per dati/policy invalidi o stale.
- Pipeline candidato integra opzionalmente account-state gate via policy esplicita, produce report `account_state_review` e blocca la classification quando il gate configurato fallisce.
- Guard non stima il margine del candidate trade, non è daily-loss/drawdown/correlation control e non abilita ordini.
- Test authored: pass, cap usage, free-margin/margin-level breach, stale/malformed values. NOT EXECUTED.
- Commits: modulo 1a28af2aa2c4bf61a88f3939633f1931cdc88561; pipeline 899226eadf9022616e1018db8e4ead18a04eb398; test 44d48e3d17fb9bea79c8ec552c43b2f0a4cd4a7f.


## A-243 — Daily equity loss guard (26 novembre 2026)
- Implementato `daily_loss_risk_guard.py`: confronto equity corrente con snapshot baseline di sessione/giornata, percentuale e opzionale soglia monetaria; blocco fail-closed per snapshot invalidi/stale, scope broker/server/account mismatch, data UTC mismatch e policy invalide.
- Integrato optional nel candidate-risk pipeline: configurato senza baseline produce blocco; report espone `daily_loss_review`. `execution_authorized` resta false.
- Test regression aggiunti per soglia percentuale, breach, data baseline mismatch e limite monetario. NON ESEGUITI.
- Limite: baseline deve essere acquisita e mantenuta dal runtime/account workflow; non è automatizzata né convalidata sul terminale broker. La guardia è review-only, non sostituisce circuit breaker né session timezone broker.
- Commit runtime: `76d671e1da6ae603ad9f7798e988ac38c294b1a3`; pipeline `31977db6ebbed89e71ab8f709b6632804d9f68d8` e fix `92aab92b5ef0ea3c7fad28483565d3a4a53498fc`; test `b0ff5427b354b4af2a9ce96801af85edff216d76`.
- Prossimo: integrare baseline capture/session rollover con persistence auditabile, poi drawdown e projected exposure (solo input verificati).


## A-244 — Equity drawdown guard (26 novembre 2026)
- Nuovo modulo `drawdown_risk_guard.py`: calcolo deterministico drawdown monetario/percentuale da snapshot high-water mark esplicito; validazione snapshot, freshness, account/broker/server scope, temporal ordering e policy fail-closed.
- Test aggiunti per pass, breach e high-water timestamp successivo. NON ESEGUITI.
- Standalone review capability: non ancora integrata nel candidate-risk pipeline né automatizzato il high-water mark persistence/rollover. Nessuna autorizzazione di esecuzione.
- Commit runtime `388509182edf0f9cd7ad45bb67c3f2667ad8f23c`; test `34b60dbe9ad3a55872ab206ac63530cca0d8b4e5`.
- Prossimo: integrazione pipeline e persistenza high-water mark auditabile, poi controls di spread/slippage e aggregazione rischio monetario verificato.


## A-245 — Risk pipeline consolidation (26 novembre 2026)
- Riparato `candidate_risk_pipeline.py`, ricostruito in formato sorgente pulito dopo l'individuazione di escape newline letterali introdotti in precedenti edit. La pipeline include ora opzionalmente account-state, daily-loss e drawdown guard.
- Configurazione daily-loss/high-water senza snapshot richiesto produce blocco fail-closed. Output review serializzato, classification aggregata e `execution_authorized=false`.
- Aggiunti regressions pipeline per baseline mancante daily loss e high-water mancante drawdown. Test NOT EXECUTED.
- Commit pipeline repair/integration `82f74ae74c73c2d110510c87d1a29fd3e9d1dc7b`; test `7858cc22ea4fc2f584c2f5b85da4c54b29d69641`.
- Il Drawdown guard è ora integrato nel flusso review, ma la generazione/persistenza automatica dell'high-water snapshot resta esterna. Daily baseline capture/session rollover e runtime validation restano da fare.


## A-246/A-247 — Persistenza risk references (26 novembre 2026)
- Creato `risk_reference_store.py`: ledger JSONL append-only con SHA-256 chain, validazione integrità in lettura, snapshot account serializzati/ricostruiti, UTC day key, capture daily baseline una sola volta per account/day, high-water mark monotono con guard cronologico e fsync.
- Test authored: roundtrip baseline, duplicate capture, HWM monotonicità, temporal rejection e tampering. NON ESEGUITI.
- Pipeline candidata: parametro opzionale `risk_reference_store_path`; recupera baseline per account/data e HWM persistente, aggiorna HWM con snapshot corrente. Capture baseline automatico disattivato di default; opt-in `capture_daily_baseline_if_missing`. Ledger error blocca la review. Non attiva execution.
- Commit store: 290e66816f2258bc3ff0b0a44fe92559176d38b; test: 4880b37a1e6fe209984a0936222562bfbc4a6bac; pipeline: 353abd7deefc2ca0ea89b19d16e5f75cdebf3b05.
- Limiti: day key UTC, non broker session; snapshot capture richiede feed account VALID/FRESH; concurrency/multi-process file locking e runtime Windows non verificati. Tests NOT EXECUTED.



## A-248 — Risk pipeline source repair e fail-closed ledger errors (26 novembre 2026)
- Riparato il source del candidate-risk pipeline: rimossi escape newline letterali che rendevano il file sorgente malformed e normalizzato la struttura.
- Correzione di sicurezza: errori di lettura/integrità del Risk Reference Store ora forzano BLOCKED; prima il report registrava l'errore ma poteva lasciarlo non determinante nella classificazione.
- Schema review aggiornato a 0.2.1, limitations esplicitano UTC date non broker-session.
- Aggiunta regressione pipeline per ledger corrotto. Tests authored, NOT EXECUTED; static GitHub write/readback non equivale a runtime validation.
- Commit source: 1cf6b681c3db8b6d8df3e4919c762f7eabf4ec44; test: 07e2db03368c760eb28d9a4758e635aa8531bf3f.
- Execution authorization resta false. Prossimi: spread/slippage risk, aggregate monetary exposure e correlation/projection, più locking concurrency nel persistent store.


## A-249 — Transaction cost review guard (26 novembre 2026)
- Nuovo `transaction_cost_risk_guard.py`: policy per spread massimo esplicito, quote quality/freshness fail-closed, spread non negativo e slippage allowance esplicita (non presentata come forecast).
- Integrato opzionalmente in `candidate_risk_pipeline.py`; quote snapshot/policy mancanti o invalidi bloccano quando guard configurato. Nessuna execution authorization.
- Test authored per breach spread, stale/partial quote e policy disabilitata; NOT EXECUTED.
- Commit guard `50b58494c056924eb2f6722695eec117d46ee735`; pipeline final repair/integration `f0299c8c0504ff8b3e979694f5a5308ae0974227`; test `fe4ca869896cfdf0667dacfbc323745a5e9faf10`.
- Limite: slippage allowance non viene calcolata da dati storici né applicata a fill; manca quote adapter runtime e test execution.


## 2026-11-26 — A-250 Correlation concentration review framework
- Added deterministic Pearson correlation review for explicit symbol stop-risk amounts and equal-length return series; threshold is applied to absolute correlation and flagged pairs expose combined stop-risk amounts for contextual review.
- Fail-closed classifications for invalid inputs, missing series, unequal lengths, inadequate sample and undefined correlation. Review-only; does not estimate causal exposure, portfolio VaR, hedge benefit, or authorize execution.
- Test cases authored (positive/negative correlation, missing/length-mismatched/constant series and non-flagged pair); NOT EXECUTED in this session.
- Integration limitation: framework is standalone pending a validated returns-data adapter and risk-pipeline contract; it must not be treated as a pipeline veto until wired with point-in-time data.


## A-251 — Point-in-time correlation contract & pipeline integration (26 novembre 2026)
- Added typed return observations/snapshot/policy contract. Validates timezone-aware timestamps, observations no later than decision time, strictly ordered observation series, timestamp alignment, snapshot quality/freshness, age policy and source provenance.
- Pipeline correlation review is optional but policy-configured: absent/invalid snapshot, review-required correlated pair, or data-quality failure blocks the risk review; report retains diagnostic correlation results. Does not derive risk amounts from candidate sizing; supplied risk amounts must represent the intended portfolio/candidate context.
- Tests authored for aligned valid data, future data, misaligned series and partial/stale envelope. NOT EXECUTED.
- Risk limitation: no adapter producing trusted observations, risk aggregation semantics, correlation clustering or pipeline runtime test. Correlation gate remains a review-level fail-closed check when explicitly configured.


## A-252 — Circuit breaker review state machine
- Added explicit deterministic OPEN/CLOSED review state model; critical reason codes trigger OPEN, OPEN persists absent an explicit manual reset, reset is refused while critical events persist, invalid prior state fails safe to OPEN. No execution authorization.
- Tests authored for trigger, persistence, reset, persistent event and invalid state. NOT EXECUTED. Standalone framework not integrated with broker/execution or persistent state.


## A-253 — Correlation window freshness correction
- Tightened point-in-time contract to validate recency of the latest aligned return observation against decision timestamp, not solely snapshot envelope timestamp. Regression test authored in contract suite (NOT EXECUTED).


## A-254 — Circuit breaker integration in risk review pipeline
- Optional explicit event inputs, previous state and manual-reset flag now feed the deterministic circuit-breaker review. OPEN state contributes to pipeline BLOCKED classification and is surfaced in output. No event detection is inferred; event source/state persistence/operator controls remain external. Tests not executed; integration tests pending.


## A-255 — Aggregate stop-defined monetary risk (26 novembre 2026)
- Added standalone aggregation of existing-position stop risk using explicit entry, stop, volume, tick size and loss tick value, requiring fresh/valid instrument metadata and tick-value units/currency equal to account currency. Candidate risk uses sizing result estimate. Optional aggregate limit blocks on breach.
- Missing stop, incomplete exposure, invalid side, missing metadata or unverified conversion fail closed. No FX conversion, broker margin estimation, or execution.
- Test cases authored; NOT EXECUTED. Optional pipeline hookup takes explicit instrument metadata map and risk limit. Source contract currently static validation only.


## A-256 — Projected margin review framework (26 novembre 2026)
- Added review-only projected margin calculation from explicit candidate margin requirement, account current margin/free margin/equity, and explicit broker calculation-basis label. Calculates projected margin used, free margin and projected margin-level estimate; optional policy thresholds can BLOCK.
- Fail-closed on invalid/stale account state or missing/invalid candidate requirement. Does not calculate candidate margin from MT5/broker rules; requirement must be explicitly supplied and grounded. Test cases authored NOT EXECUTED; optional pipeline hookup.


## A-257 — Circuit-breaker persistence ledger (26 novembre 2026)
- Added append-only JSONL ledger with sequence, checksum, UTC recorded timestamp, reason codes and operator reset reference. Missing/corrupt ledger reads fail-safe OPEN. CLOSED append requires operator reference; checksum validation on latest record.
- Tests authored NOT EXECUTED. Single-process append only; cross-process lock, fsync durability, rotation, authenticated operator, recovery from corruption and pipeline integration remain unverified.


## A-258 — Pipeline source syntax repair after sequential integration
- Read-back review detected escaped newline literals remaining in Python pipeline source after A-251/A-254/A-255/A-256 integration. Replaced literal escaped newline tokens with real line breaks and re-read source. Static read-back only; syntax/runtime not locally executed.


## A-259 — Open-position risk reference correction
- Aggregate existing-position stop risk now measures from current mark (`price_current`) to stop, rather than original entry price, so output represents remaining stop distance more closely. Regression fixture updated accordingly. Tests NOT EXECUTED.


## A-260 — Circuit breaker persisted-state read integration
- Pipeline accepts an explicit circuit-breaker ledger path, reads last validated state and applies it to review. Missing/corrupt ledger reports fail-safe OPEN and reason codes; state is surfaced in result. Pipeline does not automatically write or reset ledger state, requiring external operator workflow. Tests NOT EXECUTED.


## A-261 — Circuit breaker pipeline integration defect repair and regression coverage
- Read-back inspection identified a missing local initialization/read of `circuit_breaker_store_state` in pipeline despite result serialization referring to it, causing a runtime NameError, and previous persisted-state integration was not actually present in the fetched source. Added explicit optional ledger read, previous-state override, fail-safe reasons injection and local initialization. Added targeted regression tests (NOT EXECUTED).


## A-262 — Full ledger integrity verification
- Circuit breaker ledger reader now validates every entry, checksum, schema version, sequence continuity, timestamp and reason-code shape, rather than trusting only the last record. Any earlier tampering or sequence break forces fail-safe OPEN. Regression tests authored NOT EXECUTED.


## A-263 — Read-back verified breaker integration repair
- A second read-back found the A-261 patch had not applied to the actual pipeline source despite the write result. A block-level replacement has now inserted the persisted ledger read and state initialization. Read-back verification pending and runtime tests NOT EXECUTED.


## A-264 — Unified risk-review summary contract
- Candidate pipeline output now includes a unified summary with component statuses, blocked-component names, configured optional controls and non-authorizing schema version. Summary is diagnostic; classification remains the pipeline decision. Static contract tests authored NOT EXECUTED.


## A-265 — Unified risk reason-code registry (26 novembre 2026)
- Added registry metadata for selected critical/high risk reason codes, with deterministic severity ordering, deduplication, and warning classification for unknown codes.
- Candidate-risk summary now recursively collects emitted reason-code arrays and publishes normalized diagnostics as schema 0.2.0. Raw component reviews remain intact; execution authorization is always false.
- Test file added: tests/test_risk_reason_code_registry.py. Tests authored, NOT EXECUTED. Coverage is initially partial: the registry is not yet exhaustive and does not replace component-local codes.


## A-266/A-268/A-269 — Risk policy, FX conversion contract, broker metadata (26 novembre 2026)
- Added explicit Risk Configuration Profile validation for profile ID/version, account scope, approval-reference match, required/optional control declarations, control overlap, unknown controls and missing-control tolerance. It is standalone, not pipeline-wired yet.
- Added currency exposure conversion contract: native signed exposures, direct/inverse FX conversion, timestamp/freshness/quality gating, provenance IDs and fail-closed behavior when any conversion is unavailable. No FX source/provider adapter and no portfolio exposure derivation yet.
- Added broker metadata contract validation for broker/server/symbol identity, tick size, contract size, volume grid, margin model, trading mode, metadata ID and time freshness. No broker adapter or MT5 runtime validation yet.
- Tests authored for all three contracts; NOT EXECUTED. Runtime validation not claimed. Execution remains disabled.


### A-270 — Contract edge-case regression expansion
- Added additional test coverage source for inverse FX conversion/provenance, future FX timestamps, nonpositive FX rates, malformed volume grid and incomplete broker identity.
- Test code authored only. NOT EXECUTED; no runtime conclusions.


## A-271 — Candidate Risk Pipeline integration: profile, FX, broker metadata (26 novembre 2026)
- Wired optional Risk Configuration Profile validation into pipeline; explicitly supplied profile, approval reference, and account scope required to evaluate it; failing profile review blocks the review envelope.
- Optional native currency exposure plus FX snapshot inputs are now reviewed through the conversion contract, including freshness/provenance and fail-closed incomplete conversion. Optional broker metadata input now validated and integrated into classification/component summary.
- Output exposes all three review objects, component statuses, reason codes and blocked classification; execution_authorized remains false.
- Added pipeline regressions for missing required profile control, valid FX conversion provenance, and broker metadata integration. Tests authored but NOT EXECUTED; no runtime verification.
- Static read-back verified pipeline source after write. Continue expanding integrated controls and test/validation capability; live broker and execution remain disabled.


## A-272 — Risk envelope contract e registry consolidato (26 novembre 2026)
- Added canonical review-envelope validator: enforces review-only authorization flag, supported classification, summary consistency and minimum component-status presence; invalid envelope is fail-closed and flagged before audit persistence.
- Pipeline now invokes validator and reflects structural validation failures as BLOCKED in summary. Audit remains review-only.
- Risk reason-code registry extended for profile, FX and broker metadata failure codes.
- Regression tests cover valid structure, invalid execution flag, and missing required components. NOT EXECUTED.
- Static source read-back verified; Windows runtime, pytest and MT5 provider validation remain unverified.


### 2026-11-26 — A-273 Fail-closed pairing e exception guard su FX/Broker
- Pipeline: se FX native exposure o snapshots sono forniti isolatamente, la review viene BLOCKED; i validator FX/Broker sono protetti da exception guard fail-closed.
- Reason code registry esteso: FX_EXPOSURE_AND_SNAPSHOT_PAIR_REQUIRED, FX_CONVERSION_REVIEW_EXCEPTION, BROKER_METADATA_REVIEW_EXCEPTION.
- Test di integrazione aggiunto per input FX incompleto. Test NON eseguiti; runtime non verificato.
- File: candidate_risk_pipeline.py, risk_reason_code_registry.py, tests/test_candidate_risk_pipeline.py.
- Commit: f6bb0a6944007098a917b078b4f4028d8d244aa1; 552a5c34511b846651e4653b2bb843d03e55644a; 3cca66c426c6eae94953a4186dca340d7de25393.
- Prossimo: integrare e verificare il decision handoff in modo che risk review BLOCKED non possa essere interpretata come candidate decision approvata.

### A-274 — Decision Memory Risk Review Bridge (26 novembre 2026)
- Aggiunta funzione build_decision_from_risk_review() in decision_memory.py: costruisce payload Decision Memory validato a partire da review e summary, calcola hash SHA-256 del payload per riferimento, include stato/envelope summary nel risk assessment.
- Mapping fail-safe: review BLOCKED, blocked components non vuoti o flag execution diverso da false -> DEFER e risk BLOCKED. Review strutturalmente PASS -> TRADE_CANDIDATE e ASSESSED, senza autorizzazione.
- Authorization sempre NOT_REQUESTED; execution status è quello imposto dal validator Decision Memory.
- Due test aggiunti: mapping blocked e pass review; test NON eseguiti.
- Limite: bridge costruisce payload, non scrive automaticamente Decision Memory append-only; caller conserva payload risk originale e lo registra separatamente.
- Commit: 0d78c3b45a988adb10baed41d8cec50b8a0bba6d; bd0e889e8a78b69e41f19592fab9d635003ce1b6.

### A-275 — Persisted Risk Review Decision Bridge (26-11-2026)
- Implementata record_risk_review_decision(): build + validazione + record_decision + load_decision/read-back.
- Ritorna status RECORDED_AND_READ_BACK, identificativo, classificazione, status risk/authorization/execution e record persistito.
- Non persiste l'intero payload risk review, solo summary/reference fingerprint del builder: source review va mantenuta separatamente.
- Test integrazione persistence/read-back aggiunto, non eseguito.
- Commit: 4f0ed78ff95a094c99f82c54c6d9dc837d41ac36; edf827e0b2d0abb66d94c6dcf1bd0032c29c8ca7.

### A-276 — Persistenza payload Risk Review originale (26 novembre 2026)
- Decision Memory bridge ora conserva il payload Risk Review completo nel record immutabile, non soltanto summary/fingerprint; reference hash e contenuto source permettono audit del contesto originale.
- Test read-back aggiunto per verificare l'uguaglianza del payload source dopo la persistenza. Test non eseguiti; verifica runtime non effettuata.
- Execution resta disabilitata e authorization NOT_REQUESTED.


### A-277 — Risk Review bridge fail-closed enforcement
- Builder Risk Review → Decision Memory ora accetta una review come TRADE_CANDIDATE/ASSESSED solo se classification top-level e summary sono PASS_FOR_RISK_REVIEW, blocked_components vuoto, entrambi execution flags false, e envelope_validation status VALID_REVIEW_ENVELOPE con execution flag false; altrimenti produce DEFER/BLOCKED.
- Fixture PASS aggiornata e regression test per envelope invalid aggiunto. Test NON eseguiti.


### A-278 — Collegamento causale Forecast → Scenario → Decision Memory
- Decision Memory valida ora che il scenario_id presente nel Forecast Ledger sia incluso nei scenario_refs della decisione, quando il forecast contiene uno scenario identificato.
- Il collegamento è exact-match; un forecast non collegato esplicitamente viene respinto, evitando riferimenti causali incompleti.
- Regression test aggiunto per forecast scenario non dichiarato nelle scenario_refs. Test NON eseguito.


### A-279 — Decision/Forecast reconciliation integrity checks
- Report read-only now flags repeated forecast IDs within a decision and scenario ID mismatches between linked forecast and scenario_refs.
- Duplicate refs are surfaced as a dedicated issue and duplicate row link instead of silently counted twice; scenario mismatches remain explicit issue entries.
- Regression test authored for duplicate reference handling with a persisted forecast fixture. NOT EXECUTED.


### A-280 — Maturity-aware Forecast lifecycle reconciliation
- Read-only reconciliation ora accetta cutoff opzionale as_of timezone-aware e calcola per ogni forecast il lifecycle: AWAITING_MATURITY, MATURED_UNEVALUATED, MATURED_WITH_OUTCOME o OUTCOME_RECORDED.
- Report include inventory lifecycle e matured_unevaluated_count; cutoff non timezone-aware respinto.
- Regression tests per maturity e cutoff non timezone-aware. NOT EXECUTED.


### A-281 — Lifecycle aggregates e caching outcome reads
- Reconciliation calcola lifecycle_counts per i quattro stati, utile per dashboard/monitoraggio, oltre al singolo elenco.
- Outcome records caricati una volta per forecast e riutilizzati nella reportistica dei decision links (riduzione letture ripetute); read-only.
- Regression assertion aggiunta sull'aggregato. Test NON eseguito.


### A-282 — Reconciliation as-of visibility correctness
- Reconciliation now filters decision records and forecast inventory by timezone-aware as_of; future-issued forecasts receive NOT_YET_ISSUED and are excluded from visible forecast count/orphan list.
- Outcome visibility is cutoff-filtered by evaluated_at, not raw stored outcome history; lifecycle status and linked outcome summaries use visible versions only.
- Regression test added for forecast issued after cutoff. Tests NOT EXECUTED.


### A-283 — Issue taxonomy e instrument rollups
- Reconciliation report agrega issue_counts per tipo e instrument_summary (decisioni, link presenti, link mancanti) per strumento.
- Output pensato per dashboard e triage; read-only, nessuna deduzione operativa.
- Regression assertion aggiunte; test NON eseguiti.


### A-284 — Decision Lifecycle Manager (26 novembre 2026)
- Added SQLite-backed append-only decision lifecycle event store: INITIALIZE, DEFER, REVISE, CANCEL, CLOSE and REOPEN event types (REOPEN currently constrained by terminal-state policy).
- Projection tracks state/version/history, strict timezone-aware timestamps, optimistic version checks, JSON payload strictness and chained SHA-256 event integrity validation.
- Decision records remain unchanged; lifecycle updates are separate events. Execution authorization remains false.
- Tests authored for transitions, optimistic conflicts, terminal state, timestamps and strict JSON; NOT EXECUTED. No local runtime validation.


### A-285/A-286 — Scenario Evolution Tracker & Forecast Evaluation Engine
- Added append-only scenario event tracker with explicit state transitions, event-versioning, timezone-aware event/cutoff checks, hash-chain verification, strict JSON and optimistic concurrency.
- Added cutoff-aware descriptive Forecast Evaluation Engine using Forecast Ledger immutable records and outcomes, filtering both forecast issuance and outcome evaluation visibility at as_of.
- Report includes status classifications, unresolved/no-outcome counts, resolution coverage, success/failure rates and cohort grouping by instrument/timeframe/model/hypothesis/methodology/context.
- Tests authored; NOT EXECUTED. Runtime integration and local pytest remain pending.


## 2026-11-26 — A-287/A-291 Decision/Risk gates, orchestration, integrity e readiness
- A-287: creato `decision_risk_control.py`, gate deterministico fail-closed per coerenza decision/scenario/forecast/risk, cutoff temporali, link e integrity; mai autorizza execution. Test dedicati.
- A-288: `operational_integrity_audit.py`, controlli read-only di presenza file, SQLite integrity/FK e hash SHA256 espliciti; nessuna riparazione automatica. Test dedicati.
- A-289: `decision_orchestration.py`, orchestrazione degli artefatti forniti e audit operazionale/reconciliation, con blocking semantics. Test dedicato.
- A-290: `scenario_forecast_consistency.py`, controlli causali/link scenario-forecast-decision con cutoff as-of. Test dedicati.
- A-291: `operational_readiness.py`, checklist required/optional, UNKNOWN fail-closed e readiness limitata a review; live readiness resta false. Test dedicati.
- File creati: 5 moduli runtime + 5 test.
- Verifica: commit GitHub confermati; test scritti ma NON eseguiti in runtime locale. Audit statico da approfondire.
- Limite: input forniti, nessun refresh automatico dati, broker reconciliation, backtest, paper o live; gate non è certificazione risk/execution.


## 2026-11-26 — Unified Review Pipeline & Recovery Audit (follow-up)
- Implementato `unified_intelligence_review_pipeline.py`: compone scenario/forecast consistency, decision-risk gates per decision linkate, read-only operational audit e readiness review-only; genera report content-hash.
- Added immutable content-addressed report persistence and JSON bundle entrypoint (`run_review_bundle_file`). Repeated writes to same hash path are idempotent; tampering with report hash rejected.
- Implementato `recovery_checkpoint_audit.py`: read-only audit delle checkpoint state files usando il reader integrity già esistente; non esegue resume/recovery né mutazioni.
- Test creati per fail-closed risk missing, report hash, persistence idempotency/tampering e checkpoint missing. Non eseguiti in ambiente runtime.
- File aggiuntivi: 2 moduli + 2 test, con successive modifiche test/pipeline.
- Limite: la pipeline opera su bundle JSON fornito; ancora nessun data refresh/adapter/broker integration.


### Unified Review Pipeline — hardening update
- Pipeline rivista per processare ogni forecast reference di una decisione (non solo il primo) e legare lo scenario dal forecast quando corrisponde ai riferimenti dichiarati.
- Persistenza hash-addressed corretta: flag `created` ora è calcolato prima della write e l'idempotenza è distinguibile.
- Test persistence aggiornato per verificare primo create e secondo run idempotente.
- Read-back GitHub dei file runtime/test effettuato; nessun pytest locale disponibile/effettuato.


### Runtime CLI, CI e hardening (follow-up)
- CLI aggiunti `miat unified-review --bundle ... --report-root ...` e `miat audit-recovery-checkpoints --paths ... --output ...`.
- CI GitHub Actions aggiunta: install editable/dev, pytest e Ruff. CI non ancora osservata in esecuzione; stato non dichiarato verde.
- Hardening: audit consistency ora tollera timestamp forecast malformati nel conteggio; Unified Review fail-closed su timestamp decision invalidi e forecast scenario non dichiarato.
- Test aggiunti: checkpoint valid state e edge case pipeline (timestamp invalido, link scenario mismatch). Test ancora NON eseguiti localmente.
- Documentazione CLI/CI in docs/38.


## 2026-11-26 — Review pipeline hardening (continuazione)
- Obiettivo: ridurre fallback permissivi nel collegamento decisione/scenario/forecast.
- Attività: review del pipeline unificato; collegamento scenario ora obbligatoriamente esplicito nel forecast (campo diretto, nested scenario o assumptions), dichiarato nei riferimenti della decisione e presente nel bundle scenari. Eliminato il fallback automatico allo scenario_refs[0]. Decision ID duplicati bloccano; input operativi non-object bloccano.
- File: `src/market_intelligence/unified_intelligence_review_pipeline.py`; test aggiunti per link scenario mancante, ID decisione duplicato e scenario non dichiarato.
- Verifiche: fetch/read-back dei file GitHub; test non eseguiti in runtime.
- Commit pipeline: b982b2749856c142f4d9dbfe789fb10a40efe351; test: 56cafbe2310e98446281c0fdcd5aa8ddbbea947b.
- Stato: review pipeline ancora review-only; nessuna autorizzazione o submit ordini; validazione runtime pendente.
- Prossima azione: run pytest locale completo, correggere incompatibilità d'interfaccia, poi verificare integrazione dati/ledger e provenance.


### Ulteriore hardening — 26 novembre
- Empty operational integrity audit non è più trattato come PASS: senza path/database/hash check il report segnala UNKNOWN e blocca il review.
- Test aggiornati per verificare l'assenza di evidenze operazionali.
- Commit pipeline: c716df582ddcce7f935eba909d7022166c403c3f; test: 8d48d57eed8a4a526e60187ac661d58067b7819b.
- Runtime validation ancora da eseguire.


## 2026-11-26 — Continuazione: runtime, integrazione, recovery, shadow e readiness
- Vincolo operativo: non eseguire test via GitHub Actions; workflow CI eliminato. Test locali restano da eseguire sul PC Windows dell'utente.
- Problema statico individuato nel review pipeline: sequenza newline letterale nel blocco audit operativo rendeva il file sintatticamente invalido. Riparato con commit f96e83a0571edddba5577197062d62446443bc08. Questo è un fix statico, non runtime-verified.
- Creato runner locale-only: `src/market_intelligence/local_validation.py`, esegue compileall, import smoke, CLI help, pytest e Ruff localmente e genera report; non effettua network, broker, ordini o upload. Commit d90e5a0d01d40ed9259b4cc5828f4690aeb71faa.
- Rimosso workflow GitHub Actions CI: commit c69b41e84afe7e8feed3eda8ebddb0a257f9f9ca.
- Creato shadow validation gate evidence-driven: `shadow_validation_gate.py`; requisiti espliciti, metrics, out-of-sample, point-in-time, integrity, cost model e operator review; PASS consente solo shadow/paper review e non live. Commit e50d1c3b8473afc02f4b2276a6931bb58ae5787e; test scritto 25fb4cb23b614430d1441fda0308afca847b603c.
- Recovery checkpoint audit: input vuoto produce UNKNOWN (non PASS vacuo); test scritto. Commit 07c38215da1432c92325fe3329be4cc5dc48902c; test 040c3c5419380107091fde58a7de1e60dd165e4c.
- Nessun test eseguito (né GitHub né runtime remoto). Read-back GitHub statico soltanto.
- Non ancora verificato: end-to-end con MT5/local data, causality in replay, runtime package, crash recovery reale, shadow session live-data. Paper/live execution rimangono non autorizzate.


## Continuazione 26-11-2026 — CLI locale e gate shadow rinforzato
- CLI `miat local-validate` registrato e runner local-validation reso invocabile senza parse conflict. Commit CLI 53bfba8611889193e045cdb634be43669b084f3c; runner cf3f1d8ecc898991a0beeb5df20aeacfea17ffa8; parse fix 5a12ba27157ba58ecd99bb63ae61d55069b023aa; test registration 4291f51a6105fed39d21c805e4524e5a58db5d69.
- Shadow gate ora valida metric bounds, coverage [0,1], drawdown non negativo, thresholds espliciti e boolean numeric misuse. Commit bd82470e25adc09d105ae1d1bf9c32f0bf46499a; tests boundary 6ec6e93d82b62f5746b96a65d73394df683cf6f4.
- Read-back GitHub dei file modificati. Nessuna esecuzione test o workflow.


## 2026-11-26 — Static hardening / tranche successiva
- Audit statico dei runner, gate shadow, review pipeline, recovery audit e readiness.
- Integrity audit: stato UNKNOWN se non sono state eseguite verifiche (commit e819a9d7e920bb2c57728e36cc49378e5a6c87ca).
- Shadow gate: conteggi evidenza devono essere integer reali, no bool/string coercion (commit 5d9b6d7889615badb11236ebb1721ecd6c96fd04).
- Documento static audit: docs/40_STATIC_RUNTIME_AUDIT_AND_HARDENING.md.
- Nessun test eseguito, né su GitHub né localmente; nessun Actions. Tutto da verificare sul PC.
- Live trading/order execution rimane disabilitato.


## 2026-11-26 — A-292/A-293 Integrated Context and Scenario Candidate Layer
- A-292: `src/market_intelligence/integrated_market_context_pipeline.py`: connects caller-provided bars to validation, continuity, feature calculation, regime labels, point-in-time MTF aggregation and hashed context bundle; immutable snapshot persistence.
- A-293: `src/market_intelligence/conditional_scenario_candidates.py`: conditional structural hypotheses derived from confirmed swing context; no probability/entry/target/order.
- Test contract authored `tests/test_integrated_market_context_pipeline.py` (not executed).
- Documentation `docs/41_INTEGRATED_CONTEXT_AND_CONDITIONAL_SCENARIOS.md`.
- No tests executed anywhere; no GitHub Actions; no broker calls; live execution disabled.


## 2026-11-26 — A-294/A-296 acquisition-to-review workflow
- Added explicit local MT5 closed-bar acquisition workflow: `src/market_intelligence/local_readonly_review_workflow.py`; Parquet persistence and context/scenario snapshot generation, no order methods.
- Added review bridge: `src/market_intelligence/context_review_bridge.py`, connected to existing unified review function, no decisions/forecasts submitted, incomplete integrity evidence remains fail-closed.
- Connected local workflow to review status and blocker report.
- Added tests `tests/test_context_review_bridge.py` (not run).
- Documentation `docs/42_LOCAL_ACQUISITION_TO_REVIEW_WORKFLOW.md`.
- Static inspection caught and corrected hash verification escaped newline in context persistence and bridge API mapping.
- NO tests executed on GitHub or locally. Live execution disabled.


## 2026-11-26 — A-297 Offline Parquet Review
- Added `src/market_intelligence/offline_parquet_review_workflow.py`, offline-only review from existing local OHLC Parquet partitions, no MT5/network.
- Produces context/scenario snapshots and unified review status.
- Documentation `docs/43_OFFLINE_PARQUET_REVIEW.md`.
- Not runtime-tested. No tests on GitHub or local execution. Live remains disabled.


## 2026-11-26 — A-298 Integration Contract Audit and Repair
- Static audit identified and repaired the review bridge callable/signature mismatch, malformed MT5 workflow source integration and missing review call, UTC cutoff comparison in offline workflow, and unsafe-symbol path convention mismatch.
- Snapshot collision checks strengthened to compare serialized bytes.
- Audit detail: `docs/44_INTEGRATION_CONTRACT_AUDIT_A298.md`.
- Source readback only; no tests locally/GitHub, CI/Actions, MT5 runtime or backtest. Live order execution remains disabled.


## 2026-11-26 — A-299 Artifact Lineage Manifest
- Added `src/market_intelligence/artifact_lineage.py` for canonical manifest creation and file/hash verification across linked artifact IDs.
- Added `tests/test_artifact_lineage.py` (authored, not executed).
- Added `docs/45_ARTIFACT_LINEAGE_MANIFEST_A299.md`.
- Manifest module not yet wired automatically into the MT5/offline workflow outputs; next integration step. No local/GitHub test execution, CI/Actions or runtime. Live remains disabled.


## 2026-11-26 — A-300 First Market Thesis Synthesis Layer
- Added `src/market_intelligence/market_thesis_synthesis.py`, aggregating causal timeframe states into directional bias, evidence, conflicts, gaps, coverage class and scenario references.
- Added `tests/test_market_thesis_synthesis.py` and `docs/46_MARKET_THESIS_SYNTHESIS_A300.md`.
- Explicitly not a calibrated forecast or full market cognition: macro/news/intermarket/positioning/methodology inputs remain absent; tests not run.


## 2026-11-26 — A-301 Hypothesis Reasoning (sviluppo, non teoria)
- Implementato `src/market_intelligence/hypothesis_reasoning.py`: confronto esplicito tra ipotesi concorrenti sul graph, predicate support/contradict, riferimenti agli evidence node, evidenza sconosciuta, cutoff causale e hash output.
- Non applica majority vote, scoring arbitrario o probabilità; l'assenza di dato non viene trasformata in contro-evidenza.
- Test scritto `tests/test_hypothesis_reasoning.py` (non eseguito).
- Documento `docs/47_A301_HYPOTHESIS_REASONING.md`.
- Commit: `d4b40647c77cbef38e8c686bb9ccddadc2fc27ec`, `330c16e440564b42bc33a4a81561e1daee5a3674`, `963ca5987db9607949b9e2a0f83c4202993f4418`.
- Nessun test/runtime/backtest eseguito; nessuna CI/Actions; live/execution resta disabilitato.
- Prossimo batch: wiring concreto hypothesis comparison nella review output, poi forecast per orizzonti e misurazione outcome, non altra documentazione architetturale.


## 2026-11-26 — A-302 Review reasoning integration
- `build_market_review(..., hypothesis_definitions=None)` ora integra opzionalmente il confronto delle ipotesi nella review, preservando output e fingerprint; test di integrazione aggiunto ma NON eseguito.
- Commit: 3b720c0231ade515739cbf9eccb9ac812445bc5f; test commit 1532b63150755a4b16aa74062abbc93972a46507.

## 2026-11-26 — A-303 Forecast Record Builder
- Creato `forecast_record_builder.py`: trasforma scenario esplicito in record forecast immutable-ledger, con cutoff, horizon, evaluation rule closed-bar congelata e refs causali; persistenza usando ledger esistente.
- Nessuna probabilità, entry, stop, target o autorizzazione; test aggiunto ma NON eseguito.
- Documento `docs/48_A303_FORECAST_RECORD_BUILDER.md`; commit `dc2a88f5da7ef236d4daa8603cfecaed914fffb3`, test `d06bff8faba696469b3d22f18c7f6d20e12f6cfc`, fix cutoff `4ebcd7a74ff840f6aeaa1e45de07272a67f03491`, doc `b2d217b1c1fdb53d81405e6729b06dfdd08dcb6a`.
- Static review only; no tests, runtime, backtest, broker or CI.


## 2026-11-26 — A-304 Offline review thesis integration
- Offline Parquet workflow ora sintetizza il market thesis con cutoff/scenario snapshot e persiste artefatto content-addressed, restituendo bias e quality class.
- Corretto staticamente un problema di escaped newline nel thesis synthesis; NON convalidato tramite runtime.
- Documento docs/49_A304_OFFLINE_THESIS_INTEGRATION.md; test/runtime non eseguiti.


## 2026-11-26 — A-302 Market Outlook Engine
- Creato `src/market_intelligence/market_outlook_engine.py`: outlook separato per horizon, associa timeframe, regime, evidenze, qualità, condizioni da monitorare e invalidazione.
- Horizon senza evidenza: UNKNOWN; nessuna probabilità, target, entry o sizing inventato.
- Test `tests/test_market_outlook_engine.py` e doc `docs/48_A302_MARKET_OUTLOOK_ENGINE.md` aggiunti, non eseguiti.
- Commit: `a1001ab7fb9ef326e27968b6cfece1500d54adb7`, `0173a898e6314e94aaeba70398ea2a265808eed8`, `6b0deee79a30c4ecd81f6ee8318661f25d83a847`.
- Solo static write/readback, nessun test/runtime/backtest. Live trading disabled.


## 2026-11-26 — A-303 Unified Cognition Workflow
- Creato `src/market_intelligence/cognition_workflow.py`: compone review (con ipotesi se configurate), thesis e outlook opzionale in un unico artifact workflow.
- Richiede input congelati e instrument/cutoff allineati; non acquisisce dati e non esegue trade. Execution/live disabilitati.
- Collegamento scenari alla thesis lasciato esplicitamente non attivo: contratto schema non ancora verificato e non viene passato un bundle incompatibile.
- Test `tests/test_cognition_workflow.py` e doc `docs/49_A303_COGNITION_WORKFLOW.md` aggiunti, non eseguiti.
- Commit: `f731a9ff395ed28d069a0d6b04919571fbb877fd`, `b8c1f06e941414ab416d41a0d77003ab2ff86871`, `8fcdc1c8c2691a795c16a60228930e20b01a7189`, fix `a8ba97453ba0cfcd575dc128bbbd85c89b2a140c`.


## 2026-11-26 — A-302 Offline Intelligence Cycle
- Creato `src/market_intelligence/offline_intelligence_cycle.py`: entry point unico che compone workflow Parquet offline già esistente, snapshots context/scenario/thesis, market outlook per M15/H1/H4/D1 e lineage verificato.
- Persistenza content-addressed outlook e lineage, verifica file/hash e collegamenti parent artifacts. Nomi directory sanitizzati.
- Test `tests/test_offline_intelligence_cycle.py` aggiunto, non eseguito.
- Doc `docs/48_A302_OFFLINE_INTELLIGENCE_CYCLE.md`.
- Source readback e riparazione statica newlines/path lineage. Nessun test/runtime locale o GitHub eseguito.
- Ciclo ancora limitato ai dati Parquet disponibili: non si afferma forecast probabilistico, macro/news/intermarket/positioning completo, backtest o live.


## 2026-11-26 — A-303 Riparazione offline cycle e reasoning composition
- Corretto il sorgente del ciclo offline che conteneva newline malformate; reso il compositore consistente e leggibile.
- Inserito Hypothesis Reasoning condizionale nel packet e inclusi context/scenari/outlook/lineage.
- Documentazione: `docs/49_A303_OFFLINE_CYCLE_REPAIR_AND_REASONING_COMPOSITION.md`.
- Static review soltanto: test e runtime non eseguiti. Restano da verificare naming collection e graph schema reale.
- Commit: `2aa316466137e381341451a76cbb50f3e1f5e3eb`, `f7be1f6554d1c1bd3d2ca4fd9c1b7fb45d415ae4`.


## 2026-11-26 — A-304 Forecast Outcome Evaluator
- Creato evaluator read-only del Forecast Ledger: seleziona barre chiuse locali entro il cutoff e horizon, applica la regola frozen threshold e produce candidati outcome senza persisterli automaticamente.
- File: `src/market_intelligence/forecast_outcome_evaluator.py`; test contrattuali aggiunti ma non eseguiti; documentazione `docs/50_A304_FORECAST_OUTCOME_EVALUATOR.md`.
- Limiti: threshold evaluation, non PnL/calibrazione; conservatività availability via timestamp next bar; test/runtime non eseguiti.
- Commit: `8f5d2bebb84fbce6b9c216b1a55577847ba83728`.


## 2026-11-26 — A-305 Persisted Forecast Outcome Review
- Creato `src/market_intelligence/forecast_outcome_review.py`: aggregazione descrittiva degli outcome già persistiti (non candidate), conteggi condizione, rate con denominatore esplicito, unresolved e grouping configurabile.
- Test contrattuali aggiunti (`tests/test_forecast_outcome_review.py`), non eseguiti.
- Documento `docs/51_A305_PERSISTED_FORECAST_OUTCOME_REVIEW.md`.
- Commit source `99d38dbbbab1fe10c258174c1963383208aa61ee`; test `576b9e3a15afb8d2cd31dc30a366878d72d54102`; doc `7f6668e7ec72a4f4fa034c20bf98d9abc462bda6`.
- Aggregazione non equivale a PnL, calibration, significatività o performance. Nessun test/runtime/backtest eseguito.


## 2026-11-27 — Lineage Integrity Fail-Closed tranche
- Offline Intelligence Cycle ora distingue un ciclo composto da un ciclo con lineage verificata: fallimenti/non-prova dei tre flag (valid, manifest_hash_valid, files_valid) producono BLOCKED_LINEAGE_INTEGRITY; schema 0.1.3.
- Predicate dedicata e regressioni per verificare i flag lineage.
- Artifact Lineage verifier hardening: schema entries, ID duplicati/malformati, role/path, parents list, self-parent, SHA256 format, metadata exists, hash e size checks.
- Regression tests aggiunti per parents malformati e ID duplicati.
- Commit source: aebf55f0524dfda002f25b27029dceb20665e51e; 63921e5e3d7d8c0ef5c885ea6732e2f5918f80f; 903039ab7da255f6157a7e9352f34f26b4378c7a.
- Test commits: a93fd1bd95fa9f72a352bb5551cabae2fb035fc1; 89ea761c539a3a4cff9a4b7955ada282df05c971.
- Test/runtime: NON ESEGUITI. GitHub read-back non sostituisce pytest sul PC.
- Execution/live trading restano disabilitati.


## 2026-11-27 — Forecast outcome causality hardening
- Outcome evaluator ora esclude forecast non visibili al cutoff di valutazione: confronto issued_at (fallback information_cutoff) con as_of; classificazione FORECAST_NOT_VISIBLE_AT_CUTOFF.
- Test regression mock per forecast futuro aggiunto.
- Commit: source 7c26e3ac6e7c95f7e3b27aac535044c117e0fe3c; test faa7d239073ddd9bdf98b35cb9a0fb8d284c5944.
- Test non eseguiti; read-back statico.
- Execution/live trading disabled.


## 2026-11-27 — Forecast outcome persistence bridge
- Aggiunto collegamento esplicito e opt-in fra candidate outcome evaluator e ledger append-only: `persist_evaluated_outcomes(candidates=...)`.
- I candidati selezionati vengono normalizzati e validati dal ledger esistente e persistiti con scrittura immutabile; evaluation resta read-only e non persiste automaticamente.
- Test aggiunti per bridge e rifiuto candidate incompleto, NON eseguiti.
- Commit: source 1842f9f5edda50be53940a76993257b3bba4913d; test 24936b4061bebf3832abdcb2566fb628f1b54fc3; doc fcfe4e8e5f6ffb03a8d6adc6764d3134ddf7dae0.
- Nessuna esecuzione runtime/test. Live/execution disabilitati.

## 2026-11-27 — Forecast horizon excursion evidence
- Evaluator now reports OHLC envelope across eligible closed bars bounded by horizon and cutoff: count, max_high, min_low, range_points, explicitly unavailable if high/low absent.
- Direction-neutral range evidence, not profitability/MFE-MAE claim.
- Regression test authored; execution pending.
- Commit: source 5c1fbd066142c6d2f0b9b41abbd84e3c07c2ac08; test a634cc5f959fe1da58312acb8e121010f6fd21ca; doc 63f136ecc18aed586d844606adf3e9bcf37a52b9.

## 2026-11-27 — Outcome review denominator and lifecycle rollups
- Forecast outcome review reports unique forecast count (when contextual records are provided), top-level unique forecasts with outcomes, and outcome-status breakdown. Rates remain descriptive, not PnL or skill metrics.
- Scenario lifecycle projection schema 0.3.0 adds explicit operational state counts: active/watch, unresolved expired, invalidated, data-insufficient, and not-yet-observed.
- Regression tests authored for aggregation and lifecycle rollups; not run in this environment.
- Commits: review d5505d2fbc2f505ca82e2d378a01473c2f34f225; test 581274b9e5e101ea2d281cb988ad014cb607165b; lifecycle 6e2d88643c79aed8a6cc85acff0ea7afef381727; lifecycle test 77595598494edcec01e15f226910af33d8316a5e.

- Difesa aggiuntiva forecast-review: status outcome assente normalizzato in `UNSPECIFIED` per evitare rollup fragili su record legacy; regressione aggiunta (test non eseguito). Commit source 1ec1f37a1b6b084b6e86a22afca02669090a7899; test b411ea5e029d69543cd1d1c1e627dad60a4526f3; doc c07c37a3ad82f938c3f56901723b43690e2ff1e.

- Scenario Engine: validazione schema timeframes del graph e rifiuto delle dichiarazioni timeframe duplicate, con regressione. Test non eseguito. Commit source 765be54cb49ccb361b26eb0add1831c570c6f54c; test 35849d2291d7c9b875ff62b00bebc756e64b57e.

## 2026-11-27 — A306: Feedback diagnostics e runtime gap worklist
- Creato `forecast_feedback_diagnostics.py`: diagnostica coverage/sample/unclassified/unresolved e duplicati outcome per forecast; niente scoring o tuning.
- Creato `runtime_gap_diagnostics.py`: worklist action-oriented basata sugli audit pre-risk/finali, senza mutare packet/gate.
- Test di regressione scritti; non eseguiti localmente.
- Doc: `docs/52_A306_FEEDBACK_AND_RUNTIME_GAP_DIAGNOSTICS.md`.
- Commit source/test: feedback dcfcd9a6acbd89ae1088f2233671b2d41840f54e / 8dee68e9370e955addeaaaf1f5d8954b198dbde8; runtime gap 6b8928804a20da59c71bf8ecfb46915466eaae41 / 2fab05f9430d3d295d10ce4280b744e57b9c0279; documentazione e04719f563fccdf83bfd929334a799e27b612097.
- Flags execution sempre disabilitati.

- A307: Hypothesis Reasoning hardened: duplicate hypothesis IDs rejected, min_matches strict positive-integer validation, collection/field trimmed validation. Regression tests added; not run. Source 7eff760edf23d628b62f15f500cbfce586bf3867; tests 49121696967ba29dec66ad5a1cb01ca29106941e; doc c6f8d4e454625bfd4c5f46cc2566c09eadd4f0a8.

- A308: creato `scenario_monitoring_summary.py`, composition layer su lifecycle frozen: stato aggregato, rollup per strumento, alert operativi e hash deterministico. Test scritto, non eseguito. Commits module 39bbd1a335acac99d0edc1c5da0ad66a1536da6b; hash e8ec5285b8e93f0a2355354739125b7b46763861; test 099929eb8eb55303450eb3e2e7c663110dba9c0a; doc 30bf25abb2cc2b736a06b9d90287b7d89b3670bf.

- A309 batch: audit read-only Forecast Ledger coverage, Decision Memory review (decision/no-trade counts, forecast refs), Scenario Engine duplicate-ID guard. Tests added; non eseguiti. Module commits forecast audit 931a9cbfba9a27e9e66d9740e37a112d83381d47 (fix uniqueness scope 02a488b332cc249645ee650f1aab6e26a8429d32); test c3b93f0a4adf9da51b54a9849201f42bc8675b81. Decision review 782952af07de0b837c5a49fccc25613eb5b390c4; test 1c82db237c891cd7bb83551bb00d4f2a71420226. Scenario guard 2e8c160726045f9348e19b4ebbc06ed2e24dcfe1; test 9bc76dc5a2df56c67d7949dad84f9322e040a2bf. Doc aeaf96485fe9ddb60aea880c84dbf2ccbbad4532.

- A310: composizione `intelligence_audit_suite.py` integra forecast ledger audit, feedback diagnostico, Decision Memory review e scenario monitoring opzionale; scenario non fornito esplicitamente NOT_SUPPLIED. Test non eseguito. Commits 5c10d96c3f2b646af484893c64c7302d9d3c6728, test 3c5b2c3c89f02e370268dc0ef7bcc65d95979f39, doc 9a9cd244307d5c1c95a2dcca6b73f8eceb88e0f3.


## 2026-11-27 — A311 Integrated Intelligence Audit CLI
- Integrato nel CLI il composito A310: `miat intelligence-audit-suite --symbol <SYMBOL>`, legge archive forecast e Decision Memory, scenario evaluations opzionali, output content-addressed per hash.
- Output persistente con collision fail-closed; report-only e flags execution/live/order false.
- Test di registration CLI e validazione sample size aggiunti.
- Doc: `docs/56_A311_INTEGRATED_INTELLIGENCE_AUDIT_CLI.md`.
- Commits: CLI d9db2a55c58ddb1b650a4b6a1c3bfbc284a4bab1; test a1551d1a1b434d007e6bdbcf69db7e7a0b63ce67; doc 30a11a1227d55eaca95607969b10d23bacbcb4d9.
- Test/runtime non eseguiti. Live trading e ordini restano disabilitati.

## 2026-11-27 — A312 Global Market Context Bridge
- Creato aggregator point-in-time `global_market_context.py` per 11 domini (equities, rates, central banks, macro, options, positioning, intermarket, news/geopolitics, sentiment, commodities, crypto).
- Envelope locale normalizzato, cutoff su `available_at`, provenance, issue reporting, missing-domain coverage, hash.
- Collegato al ciclo `offline_intelligence_cycle`: contesto globale incluso e persistito nel packet.
- Test aggiunti: cutoff post-as-of e archivio vuoto (non eseguiti).
- Doc: docs/57_A312_GLOBAL_MARKET_CONTEXT_BRIDGE.md.
- Commit: source b0ec3861; integration 42045366; tests c506bdec; docs 466a8963.
- Non è feed acquisition né modello AI; restano provider, parsers specifici e reasoner. Ordini/live trading disabilitati.

## 2026-11-27 — A313 Market Intelligence Brain Foundation
- Creati `horizon_coverage.py` (monthly/weekly/daily, strategic, tactical, operational coverage), `cross_domain_relationships.py` (explicit source relationships, freshness, non-causal), `local_reasoner_contract.py` (request envelope e validator grounding/claim/scenario).
- Integrati nel ciclo offline: report cross-domain persistito, coverage temporale, request per reasoner locale/provider-neutral.
- Test aggiunti in `tests/test_market_intelligence_brain_foundation.py`, non eseguiti.
- Doc: `docs/58_A313_MARKET_INTELLIGENCE_BRAIN_FOUNDATION.md`.
- Commits: modules 973eea10/af0329a7/1acaa4cb; integration 1441ab17 poi newline repair 1e4b13a6; tests 81c70083; doc 89079983.
- Runtime non validato. Reasoner non invocato; feed/options/GEX/Fed/news acquisition restano gaps. Ordini e live disabilitati.

A313 follow-up static repair: newline separator artifacts in offline-cycle integration were corrected in commit 9950345ae6fe0a71008b7d29cb5a417b5c2a7a36; runtime/tests remain unverified.


## 2026-11-27 — A314/A315 Retrospective methodology learning journal
- Aggiunti `forecast_skill_review.py`: aggregazione descrittiva di outcome forecast valutati per metodologia/timeframe e cutoff, con esclusione di records futuri/malformed e denominatore esplicito.
- Aggiunto `counterfactual_methodology_review.py`: validatore temporalmente rigoroso per review retrospettive di sessioni NO-TRADE e metodologie alternative; evaluation end non può superare as-of, cutoff non dopo evaluation end.
- Test contrattuali aggiunti; non eseguiti. Doc `docs/314_315_RETROSPECTIVE_SKILL_REVIEW.md`.
- Commits: 9b86e86 (skill review), 17b54ac (counterfactual), c865b1c (tests), 7b304ae (doc).
- Limite: primitives non ancora collegate all'episodic memory, forecast archive o CLI. Descrittive, non causal learning/optimization. Ordini/live restano disabilitati.


## 2026-11-27 — A316 Local Ollama Reasoner Adapter
- Implementato `ollama_reasoner_adapter.py`: invocation HTTP Ollama loopback-only, JSON response, temperature 0, parse e validation claims/scenario evidence IDs; provider unavailable/invalid JSON/rejected validation esplicitamente fail-closed.
- Test adapter aggiunti (non eseguiti), doc `docs/316_LOCAL_REASONER_OLLAMA_ADAPTER.md`.
- Commits: adapter 6fda218; test 6570f93; doc dc7d2db.
- Non verificato su Ollama locale reale; il ciclo offline non invoca ancora questo adapter e evidence-ID extraction/wiring restano da completare. Nessuna autorizzazione di esecuzione/live.


## 2026-11-27 — A317/A318 Learning Context & Alternative Methodology Matrix
- A317: nuovo `learning_context_compiler.py`, legge ledger immutabile e outcome, cutoff su forecast/outcome future, summary descrittivo methodology/timeframe e NO_TRADE records; integrato nel packet offline intelligence.
- Riparazione completa del `offline_intelligence_cycle.py`: riscritto il file per eliminare stringhe escaped newline che rompevano sintassi; aggiunta opt-in `invoke_local_model` / `local_model`, reasoner evidence registry. Local invocation resta OFF di default.
- A318: `alternative_methodology_matrix.py`, review multi-metodologia su sessione chiusa, rule-card refs, observations/evidence e stato NOT_TESTABLE esplicito, temporal cutoff fail-closed.
- Test authored: compiler cutoff, NO_TRADE inclusion, matrix multi-method e future-window rejection. NON ESEGUITI.
- Docs 317 e 318. Commits: compiler 183d5fac; cycle repair 697019d2; tests/doc compiler 887c13af/9b7f1f23; matrix 1481d93c; tests/doc matrix a070ec71/2978aab.
- Limiti: source integrations, knowledge PDF retrieval, complete evidence-ID mapping, invocation locale verificata, runtime/test suite ancora mancanti. Nessuna esecuzione/live autorizzata.


## 2026-11-27 — A319 Methodology Rule Card Library
- Implementata `methodology_rule_card_library.py`: immutable cards con source-document hash/location, definition, conditions, invalidation, limits, data requirements, tags e review status esplicito; hash integrity, fail-closed collision e retrieval deterministico per metodologia/tags.
- Test authored (non eseguiti), doc `docs/319_METHODODOLOGY_RULE_CARD_LIBRARY.md` (filename spelling as repository path).
- Commits: library a38311a9, hash repair 214e4237, tests fb3a5a9c, doc d395c859.
- Non è ancora ingestione OCR/PDF né semantic retrieval; 86-document ingestion pipeline e review workflow restano next work.


## A320 — PDF corpus extraction, page chunking e retrieval nel reasoner packet (27 novembre 2026)
- Nuovo `pdf_corpus_ingestion.py`: scansione ricorsiva offline, SHA-256 documento, estrazione pypdf pagina per pagina, chunk stabili con hash, stato UNREVIEWED, manifest e OCR queue esplicita.
- Output `manifest.json`, `chunks.jsonl`, `ocr_queue.jsonl`; retrieval trasparente a termini esatti (non semantico).
- Integrato retrieval opzionale nel `offline_intelligence_cycle` via `knowledge_index_dir` e `knowledge_query_terms`, incluso nel packet locale del reasoner.
- Tests authored e doc 320; NON ESEGUITI. Nessun corpus PDF reale ingested, OCR non eseguito, runtime non validato. Execution/live trading off.
- Commit source 7dc5c96e; tests 26682586; doc 889ae6d4; wiring 19670180; fix newline f6b6ae1b.


## 2026-11-27 — A321/A324 Knowledge, Forecast e Scenario cycle
- A321 `knowledge_retrieval_engine.py`: retrieval lexical-ranked, richiede documento SHA e page locator, cita source filename/pages, matching terms, hash del retrieval; chiaramente non semantico e text unreviewed. Tests authored.
- A322 `frozen_forecast_archive.py`: snapshots content-addressed immutable, timestamp timezone-aware, cutoff<=issue, NO-TRADE reason obbligatoria, flags execution disabilitati, idempotenza/fail-closed. Tests authored.
- A323 `no_trade_episode_ledger.py`: episodi hashed append-only e duplicate suppression.
- A324 `scenario_trigger_monitor.py`: trigger/invalidation espliciti, cutoff observation available_at, invalidation precedence, UNCONFIRMED default; fix syntax published.
- Tests authored, NOT RUN. Source refs: retrieval 854fe3dd; forecast bfcd5aba; ledger 30842d2e; monitor 07fd5c9b fix 05837258. Docs 321/322/323/324.
- Live trading/order submission rimane disabilitato; nessuna runtime verification.


## A325 — Macro Event Registry
- Registry append-only `macro_event_registry.py`: event ID, scheduled/available time, source, category, consensus/previous/actual fields, hash, strict visibility cutoff.
- Duplicate event ID rejected; correction requires explicit supersession rather than overwrite. Tests authored, not run.
- Commit source 6aeb6d5b, test 4849a868, doc da272ce2. No external calendar provider yet; observations must be sourced manually/adapter.


## 2026-11-27 — A326–A327: Observation Contract & Macro Event Study
- A326: `normalized_market_observation.py` — normalizzazione provider-neutral con provenienza, timestamps timezone-aware, validazione OHLC, identity hash, dedup e filtro point-in-time.
- A327: `macro_event_reaction_study.py` — statistiche descrittive su finestre configurabili intorno a eventi, cutoff su available_at e riferimenti alle osservazioni; nessuna causalità dichiarata.
- Test aggiunti: `tests/test_normalized_market_observation.py`, `tests/test_macro_event_reaction_study.py`; **NON ESEGUITI**.
- Documentazione: `docs/326_NORMALIZED_OBSERVATION_CONTRACT.md`, `docs/327_MACRO_EVENT_REACTION_STUDY.md`.
- Limite: nessun feed macro o dati reali collegati; questo batch aggiunge primitive e contratti, non una pipeline live. Resta obbligatorio l'audit integrato e test runtime sul PC prima di dichiarare readiness.


## 2026-11-27 — Static syntax audit corrections
- Static inspection found and corrected a malformed dictionary expression in `scenario_trigger_monitor.py` and a broken newline literal in `_persist` within `offline_intelligence_cycle.py`.
- Corrections published to main. They have NOT been runtime-tested; this is a targeted source-level correction, not a full validation.


## 2026-11-27 — A328–A330: Source registry, readiness and decision packet
- A328 source capability registry (provider-neutral config/validation), A329 fail-closed domain readiness gate, A330 deterministic hash-stamped decision audit packet.
- Modules, test files and docs published; tests NOT RUN.
- Targeted temporal audit also corrected macro event study to require observation timestamps not later than cutoff, in addition to availability timestamps. Published; runtime remains unverified.


## 2026-11-27 — A328–A332: Quality Gates, Decision Packet and Evidence Integrity
- A328 `data_freshness_gate.py`: missing/stale/future data gate with configured source age limits.
- A329 `decision_packet_validator.py`: structure, decision enum, NO-TRADE rationale and data/risk gates; rejects execution flags.
- A330 `portfolio_risk_gate.py`: candidate and aggregate risk budget plus per-asset exposure ceiling primitive; not integrated with broker/execution.
- A331 `source_quality_scorecard.py`: transparent checklist score (not calibrated reliability).
- A332 `evidence_conflict_resolver.py`: explicit contradictory claims; no majority voting.
- Tests authored for these modules, **NOT RUN**. No claim of integration/runtime validation.
- Docs 328–332 published.


## 2026-11-27 — A333 Gate hardening
- Audit statico dei gate A328/A330 ha rilevato che freshness threshold mancante defaultava a zero, rendendo il comportamento dipendente da configurazione implicita; il portfolio gate accettava numeri non finiti e validava parzialmente exposure/limiti.
- Aggiornati `data_freshness_gate.py` e `portfolio_risk_gate.py` (schema 0.1.1): threshold required/finite/non-negative, NaN/Infinity/bool rejection, range risk fraction, mapping/exposure/limit validation, fail-closed; flags order/execution false.
- Test aggiunti per threshold assente/invalido, future data, NaN/Infinity/boolean, exposures e range. Test authored — NOT RUN.
- Documento `docs/333_GATE_HARDENING_FRESHNESS_PORTFOLIO_RISK.md`.
- Commit source/test/doc: 9dcd9f0d, fead6f4f, 39c41d8f, 2fae2d0f, 41ac073e.
- Limite: componenti ancora non collegati/verificati end-to-end; test non eseguiti, MT5/runtime non verificato, live trading non autorizzato.


## 2026-11-27 — A334 Decision Packet validation hardening
- Validator A329 incrementato a schema 0.1.1: timezone-aware as_of, probability finita e [0,1] (boolean/NaN/Infinity esclusi), scenario list di oggetti, fail-closed flags execution/live.
- Test regressione ampliati; test NOT RUN. Doc A334.
- Validator strutturale non ancora wired end-to-end nel decision lifecycle.


## 2026-11-27 — A335: audit onesto dello stato e gap
- Readback statico README, master architecture, specifica, register, audit 37, cycle, CLI, Parquet workflow, MT5 adapter, storage, scenario monitor, frozen forecast, Decision Memory e gates.
- Conclusione: repo non è a zero; fondamenta e componenti esistono, ma il sistema non è end-to-end operational. Il collo di bottiglia è wiring, test eseguiti, risk semantics, lifecycle e runtime PC.
- Creato `docs/335_REAL_COMPLETION_STATUS_AND_GAP_AUDIT.md`, con stime per area, blockers e workstreams orientati a software. Indicativo 25–35% verso paper/shadow-ready; live-ready 0% (non abilitato). Stima qualitativa, non metrica verificata.
- Priorità: P0 runtime baseline/tests + end-to-end read-only wiring; stop alle micro-tranche standalone salvo blocchi concreti.


## 2026-11-27 — A336: wiring gate diagnostici nella Offline Intelligence Cycle
- Implementato `evaluate_offline_cycle_gates` in `offline_intelligence_cycle.py`: freshness da Parquet inventory, quality scorecard per timeframe, scenario presence, lineage e decision packet candidate validation.
- Output cycle ora include `cycle_gates`, blockers espliciti, flags false. Risk NOT_ASSESSED blocca: nessun dato broker/account inventato.
- Test integration helper creati in `tests/test_offline_cycle_gate_wiring.py` (3 test), non eseguiti.
- Documento: `docs/336_OFFLINE_CYCLE_GATE_WIRING.md`.
- Limite: non runtime-verified; threshold freshness conservative defaults.


## 2026-11-27 — A337: hardening gate coverage
- Freshness gate nel ciclo offline ora richiede M15/H1/H4/D1; missing TF explicit blocker.
- Source Quality gate richiede provenance, timestamp, schema e coverage.
- Scenario payload malformed fail-closed; 4 nuovi test relativi alla coverage, missing timeframe e payload malformed.
- Documentazione: docs/337_OFFLINE_GATE_COVERAGE_HARDENING.md. Test non eseguiti.


## 2026-11-27 — A338: runtime input and portfolio risk guard hardening
- Runtime shadow-cycle validates cutoff ISO timezone awareness, symbol and timeframe collection/duplicates before data access; canonicalizes cutoff UTC.
- Portfolio risk guard hardened to reject bool equity/limits, non-mapping limits, invalid limits and malformed position inputs without unsafe numeric coercion; invalid policy inputs fail closed. schema 0.1.1.
- Tests added for malformed runtime cutoff/duplicate TF/empty symbol and risk guard invalid limits/equity/mapping. Tests not executed.
- Files: runtime_shadow_cycle.py, portfolio_risk_guard.py, tests/test_runtime_shadow_cycle.py, tests/test_portfolio_risk_guard.py.


## A339 — Aggregate runtime shadow-cycle gates

Implemented deterministic gate aggregation in runtime shadow cycle. Packet status now derives from quality, freshness, event risk, decision, independent candidate risk (when applicable), portfolio risk, stress, and evidence-ledger status. Added regression tests. Statuses distinguish BLOCKED, REVIEW_ONLY_INCOMPLETE and REVIEW_ONLY_READY; the latter remains review-only and never enables execution. Tests authored but not executed locally.


## A341 — Missing-input integrity and methodology gate

Missing economic event-calendar input is now NOT_RUN (not PASS), and gate aggregation marks it incomplete. Methodology coverage is aggregated using the actual summary contract: conflicting coverage blocks; full coverage passes; insufficient coverage remains incomplete. Regression tests added; not executed.


## A342 — Shadow gate semantics and stress coverage

- Unknown decision classification fails closed; evidence ledger statuses map correctly (SYNTHESIZED accepted, MIXED blocked).
- Methodology catalog gaps remain visible but advisory for a single cycle; contradictory evidence blocks.
- Portfolio stress simulation now emits explicit BLOCKED/PASS/INCOMPLETE based on input validity and coverage.
- Regression tests authored, not run. Document: docs/342_SHADOW_GATE_SEMANTICS_AND_STRESS_COVERAGE.md.
- Continue: close end-to-end runtime integration and run tests on Windows/local checkout; review-only execution remains disabled.


## A343 — Pass-with-warnings semantics
- Runtime aggregate gate now accepts PASS_WITH_WARNINGS for data-quality/freshness as a reviewable pass, rather than incorrectly marking a cycle incomplete. Blocking statuses remain blockers; warnings stay in source reports.
- Regression test added. Tests remain unexecuted remotely.


## A344–A345 — Decision/event/risk semantics
- DEFER classification is now explicitly supported in cycle gate.
- Invalid/malformed economic calendar records result in INCOMPLETE event risk.
- Portfolio risk guard requires all four configured exposure/risk limits; missing limits return INCOMPLETE rather than false PASS (schema 0.1.2).
- Regression tests updated/added; not executed remotely. Documentation: docs/344_345_DECISION_EVENT_AND_PORTFOLIO_POLICY_HARDENING.md.


## A346 — Forecast outcome timing guard
- Outcome evaluator rejects forecasts with reference/issuance timestamps beyond evaluation cutoff or reference before issuance. Added regression test.
- Tests not executed. Document docs/346_FORECAST_OUTCOME_CAUSAL_TIMING.md.


## A347 — Causal evidence hardening
- Short momentum now uses causal-filtered features only; swing evidence timestamp validation and ordering hardened.
- Regression tests added for future-row contamination and malformed swings, not executed. Doc docs/347_CAUSAL_MARKET_EVIDENCE_HARDENING.md.


## A348 — MT5 acquisition integrity
- W1/MN1 incremental durations added; MT5 duplicate/out-of-order rates rejected instead of silently sorted/deduplicated. Regression test added, not executed. Doc docs/348_MT5_ACQUISITION_INTEGRITY.md.


## A349 — Conflict-aware evidence gate
- Mixed directional evidence now yields REVIEW_ONLY_INCOMPLETE instead of a hard block; conflicts are normal market context, not data integrity failure. Regression expectations updated; tests not executed. Doc docs/349_CONFLICT_AWARE_EVIDENCE_GATE.md.


## A350 — Portfolio stress simulation fail-closed hardening
- Stress simulation schema 0.2.0: strict input collection validation, nonfinite/boolean exposure rejection, validated shock mappings, duplicate scenario ID rejection, empty-input blocker.
- Complete coverage yields PASS; partial factor coverage INCOMPLETE; invalid inputs BLOCKED. Explicit no-execution flags.
- Regression tests authored, NOT RUN; doc docs/350_PORTFOLIO_STRESS_VALIDATION.md. No live/order capability.


## A351 — Forecast outcome su sole candele completamente chiuse
- Outcome tracker esclude ora le barre forward che non hanno completato il timeframe entro il cutoff; timeframe mapping M1/M5/M15/M30/H1/H4/D1/W1.
- Test regressione authored, NOT RUN; doc docs/351_CLOSED_BAR_OUTCOME_ELIGIBILITY.md. Nessun execution/live.


## A352 — Continuità strategica: indicatori, repository di riferimento, 86 PDF e AI locale (27 novembre 2026)
- Creato documento canonico `docs/352_CONTINUITY_ROADMAP_INDICATORS_REPOSITORIES_PDF_LOCAL_AI.md` per impedire che le chat successive perdano i pilastri strategici.
- Formalizzati i quattro pilastri permanenti: wiring end-to-end; Trend Surfer Pro 8.6, AMD, Contrarian Level Strength PRO v20 FIX come evidence sources; repository di benchmark; ingestion del corpus 86 PDF e local AI grounded.
- Definita pipeline d'integrazione, workstream P0–P7, acceptance criteria e regola handoff; evita di sospendere il filone tecnico corrente per tornare alla teoria.
- Il documento è un roadmap/contratto di continuità: NON dichiara indicator adapter, repository code review, corpus PDF ingestion o local model integration già completati. Questi restano workstream da eseguire.
- Commit roadmap: `bb3c371b5c62a81446bf6eff936c01ff4b7fff04`.
- Prossimo batch: implementare/wire concrete indicator evidence contract e reference registry, verificando call-site e test preesistenti, poi avviare inventory/extraction pipeline per PDF; in parallelo non perdere il P0 end-to-end runtime/wiring.


## A353–A355 — indicator evidence, research registry e corpus PDF audit (27 novembre 2026)

### A353 — Provider-neutral indicator evidence contract
- Aggiunto `indicator_evidence_contract.py`: IDs canonici dei 3 indicatori, timestamp timezone-aware/cutoff, source reference/hash, bar closed, output preservato, flags decision/risk/execution false; batch coverage INCOMPLETE e record invalidi BLOCKED.
- Tests `test_indicator_evidence_contract.py` e doc 353. Source commit caf2d8b3; tests bddf421f; doc f5a6537d.
- Contract scaffold: non interpreta output proprietari, non implementa parity né wiring Evidence Graph/Decision Packet. Gate pre-adapter invariato.

### A354 — External research reference registry
- Added `research_reference_registry.py` con entry hash, status review, workstream target, limitation e license-status; ADOPTED richiede licensing review compatibile.
- Tests `test_research_reference_registry.py`; doc 354. Source cade480bd; tests 65868cbd; doc 6653c8bc.
- Entry reference ancora non populate/reviewate e non importano codice automaticamente.

### A355 — PDF corpus coverage audit
- Added `pdf_corpus_coverage_audit.py`: verifica manifest contro expected 86, pages/extracted/OCR, unreadable/hash/duplicate e report coverage non certificativo.
- Test authored, test fixture correction published (unique hash fixture); tests NOT RUN. Source 11e37d78; tests 90cc9691 e repair 496ee904; doc a25816d0.
- Corpus path non disponibile in remoto; non è stata dichiarata ingestione reale dei PDF.


## A356 — Seed registry delle repository benchmark
- Creato `config/research_reference_registry.example.json` con riferimenti per pattern/workstream (Astra, Kronos, TradingAgents, Vibe-Trading, TradingAgents-CN, Superalgos, Zipline, AI-Trader, day-trader-skill), tutti UNREVIEWED e license UNVERIFIED; URL incerti marcati TO_BE_VERIFIED, non inventati.
- Documento `docs/356_SEEDED_RESEARCH_REFERENCE_REGISTRY.md`. Commit config 17aa753d, URL status correction 1fb59bb2, doc 5e8680be15ba4c350115d7228f82ef6dd5dcfad1.
- Next: review mirata repository-specific prima di adoption; registry non attiva dipendenze/copia codice.


## A357 — Wiring lifecycle, forecasts e memoria nel gate runtime shadow
- Ripreso il filone P0/P1 del runtime shadow (non indicatori/repository): gate aggregate ora ricevono scenario candidate + lifecycle evaluation, forecast payload e decision memory read-back.
- Lifecycle: candidate con trigger non coperti da scenario lifecycle evaluation producono INCOMPLETE; forecast vuoti/malformed e memoria non read-back non possono lasciare il ciclo REVIEW_ONLY_READY.
- Test regressione aggiunti in test_runtime_cycle_gate_aggregation.py; authored, NOT RUN (runtime/test environment remoto non disponibile).
- Source commit 8bea2ec9205bc5cc36d82f0b18bef658c0558613; test commit 87ac1096c2ac98135ef2abb0d0361760260be6cb.
- Nessuna modifica indicator adapter, nessun bypass gate, no execution/live.


## A358 — Forecast feature selection point-in-time
- Il forecast engine seleziona ora la feature row più recente eleggibile al cutoff, indipendentemente dall'ordine input; esclude righe con timestamp disponibili oltre cutoff e righe timestamp malformed.
- Timestamp eligibility usa available_at/feature_available_at e fallback time.
- Regression test aggiunti: rows unsorted e future row non deve mascherare la row eleggibile.
- Test authored, NOT RUN. Source commit 1983de387aa9876a155214dd18a45916120dc8a1; test commit 192c041f866b98c95c559fb745fd39886afb0bf8.
- Non modifica risk policy né execution. Shadow-only.


## A358 — Fail-closed risk-review archive verification
- Individuato un punto di sicurezza/consistenza nel workflow packet-risk-completion: dopo PASS risk review, errore persistence o artifact verification INVALID poteva lasciare lo status principale della review PASS mentre workflow era fallito.
- Ora persistence exception restituisce BLOCKED e reason code REVIEW_ARTIFACT_PERSISTENCE_FAILURE; verification non VALID restituisce BLOCKED e REVIEW_ARTIFACT_VERIFICATION_FAILURE. Nessun archivio verificato viene dichiarato.
- Due regression test aggiunti per simulare verification INVALID e write exception. Test authored, NOT RUN.
- Source commit d70d5d15370f4a71e510af1c26a7f74bb5909d1f; test commit 01c8e3d2dcb652afb801464e9668b3ebefe59056.
- Review-only, execution flags disabled.


## A359 — Outcome tracker timeframe fail-closed
- Trovato crash path nell'outcome tracker: timeframe forecast non mappato poteva generare KeyError nella selezione delle barre future.
- Ora restituisce esplicitamente UNSUPPORTED_TIMEFRAME e prosegue senza crash.
- Test regression aggiunto; authored, NOT RUN. Source commit ae88b616a9bb8148dfef47a5003075ef36b22849; test commit 235e96f1099e620ba755254fd378e19f121e6dcf.


## A358 — Esposto runtime shadow integrato dalla CLI
- Aggiunto comando `miat runtime-shadow-cycle --symbol SYMBOL [--timeframes M15,H1,H4,D1] [--as-of ...] [--market-data-root ...] [--output ...]` per invocare direttamente il ciclo multi-timeframe locale già esistente.
- Output JSON stampato e opzionalmente scritto su file; exit code 0 solo per REVIEW_ONLY_READY, 2 per incomplete/blocked, 1 per errore invocation.
- Execution/order/live flags rimangono false nel ciclo.
- Test statico CLI registration authored; NOT RUN.
- Source commit 74bc4d9084654cbe46a541375968688d2eada6e5; test commit dc4d2c9ab06610a5abac66c9597c0e4134fa8a4a.


## A360 — Repair tranche (27 novembre 2026)
- Ripristinati cinque sorgenti che presentavano errori sintattici evidenti nell'audit: forecast outcome tracker, local model CLI, macro event reaction study, Ollama reasoner adapter e research reference registry.
- Corretto anche il contratto di validazione del registry: `limitations` è trattato come lista di stringhe anziché campo stringa.
- Commit: `693c9f79dc71f1aa361d8316b79e03d9cb5e9d09`.
- Stato test/compile: NON ESEGUITI in questa sessione; la patch è stata pubblicata via GitHub API e necessita verifica runtime locale.
- Prossima tranche: riparare i restanti errori di sintassi/collection e integrare test.

## A361 — P0 sintassi e CLI (27 novembre 2026)
- Riparato il newline malformato nella registrazione dei gate offline.
- Riparata la chiusura della funzione `closed_results` in paper_trade_store.
- Riparato il blocco di registrazione CLI `local-validate` / `runtime-shadow-cycle` con newline effettivi invece di escape letterali.
- Commit: `18a4cedd57cf4e7e4b65e84c4b9ce38db06eeb67`.
- Verifica runtime/compile/test ancora NOT RUN.


## 2026-11-27 — A362 multi-symbol shadow batch

- Implementato `multi_symbol_shadow_batch.py`: orchestrazione review-only indipendente per simboli/timeframe, isolamento delle eccezioni per simbolo, riepilogo aggregato e hash batch deterministico.
- Aggiunta persistenza immutabile content-addressed con verifica hash.
- Fixture test per failure isolation, validazione input, persistenza idempotente e tamper detection.
- Test non eseguiti (repository remoto, runtime locale non disponibile in questa sessione). Nessun ordine/live autorizzato.
- Doc: `docs/362_A362_MULTI_SYMBOL_SHADOW_BATCH.md`.


## A362 — CLI wiring multi-symbol batch
- Collegato `runtime-shadow-batch` alla CLI: parsing lista simboli/timeframe, cutoff, chiamata ciclo shadow, report persistito per hash e status di errore per batch con failure.
- Test parser wiring aggiunto ma non eseguito. La modalità batch resta review-only e non invia ordini.


### A362 fix — output CLI batch
- `--output` ora è interpretato coerentemente come directory di destinazione per il report content-addressed, senza scrittura secondaria non atomica di un file dal nome arbitrario.


### A363 — Batch data preflight
- Aggiunto `batch_data_preflight.py`, verifica filesystem-only delle partizioni Parquet per simbolo/timeframe, conteggi e report dei timeframe mancanti.
- Collegato `runtime-shadow-batch --preflight-only`: controllo rapido senza eseguire cicli di intelligence.
- Test fixture aggiunti; non eseguiti in questa sessione.

- Test CLI aggiornato per il flag preflight-only.


### A364 — Root custom multi-symbol corretto
- `--market-data-root` ora è root OHLC che contiene directory per simbolo; preflight e ciclo derivano la directory simbolo coerentemente.


### A365 — Preflight qualità filesystem batch
- Preflight versione 0.2: rifiuta duplicati e collisioni di simboli sanitizzati; rileva partizioni Parquet vuote o file non validi; distingue timeframe mancanti da timeframe invalidi; espone conteggio partizioni valide e flags execution disabilitati. Test aggiunti, non eseguiti.


### A365 — Batch validation hardening
- Canonicalizzazione timeframe (trim/uppercase), duplicati simbolo/timeframe normalizzati e blocco timeframe con path traversal; runner callable verificato.
- Applicato a preflight e orchestratore; test aggiunti, non eseguiti.


### A366 — Coverage temporale nel preflight
- Preflight arricchito con numero partizioni date, data più antica e più recente e rilevazione di naming data-partition malformato. Nessuna lettura o modifica dei dati OHLC; solo inventario filesystem. Test aggiunti, non eseguiti.


### A367 — Validazione date partition
- Le date di partizione vengono ora verificate con parser calendario ISO, non soltanto tramite lunghezza/naming. Date impossibili vengono segnalate come malformed. Test aggiunto (non eseguito).


### A368 — Stato sintetico batch preflight
- Preflight produce stato aggregate READY/INCOMPLETE/INVALID, contatori per stato e simboli con dati invalidi distinti. Schema report aggiornato 0.3.0; test aggiunti (non eseguiti).


### A366 — Runtime cycle coverage telemetry
- Gate summary ora espone coverage advisory per candidate scenarios, lifecycle states, conditional forecast count e decision-memory status; separata dai blocker e senza autorizzazioni. Test aggiunto (non eseguito).


### A366 — Scenario lifecycle robustness
- Corretto il lifecycle: trigger bar esclusa dai controlli post-trigger; deduplicazione timestamp; close invalidi/non finiti ignorati; expiry applicata alle barre successive al trigger. Test aggiunti, non eseguiti.


### A367 — Scenario lifecycle bundle orchestration
- Evaluazione bundle scenario per timeframe, isolamento errori, bundle hashato review-only. Test aggiunti, non eseguiti.


## A368 — Lifecycle bundle wiring nel ciclo shadow e telemetry
- Integrato l'evaluator scenario-lifecycle bundle nel runtime shadow cycle: candidate per timeframe, error isolation, bundle hash e flags non esecutivi vengono ora inclusi nel packet e nella perception.
- Lifecycle counters distinguono input bar eleggibili, deduplicati, duplicati e timestamp invalidi; timestamp malformati vengono ignorati nel singolo scenario invece di propagare l'errore.
- Regression test authored (NOT RUN). Modifiche source/test/documentazione pubblicate; compile/test e runtime locale non disponibili in questa sessione.
- Limite: questo wiring non trasforma lifecycle in fill simulation, probabilità, risk approval o execution; review-only.


## A370 — Forecast outcome timestamp resilience
- Outcome tracker is resilient to malformed timestamps in forward bars: invalid bars skipped and telemetry included in maturity/validation reports rather than aborting the entire bundle.
- Regression fixture authored; NOT RUN in remote session.


## A371 — Outcome anomaly telemetry
- Invalid forward-bar timestamp counter now included in evaluated forecast records too, not only maturity/validation outcomes. Regression assertion added (NOT RUN).


## A372 — Packet archive audit identity hardening
- Archive audit validates packet schema version, instrument identity and timezone-aware as_of in addition to hash and non-execution flags. Results are computed once per file. Regression tests added, NOT RUN.


## A373 — Decision packet validator/builder contract repair
- Validator aligned with decision-audit-packet builder fields (data_readiness, risk_checks, decision_status), and hash verification added when packet_hash present. Tests authored for builder compatibility and tampering (NOT RUN).


## A374 — Quantitative feature expansion
- Added EMA trend-distance (9/20/50), Wilder-style RSI-14, MACD (12/26/9), Bollinger bands/width/%B and close z-score to causal feature output. Feature version advanced to 0.3.0; regression tests authored (UNRUN).


## A375 — Volume-derived quantitative context
- Added volume z-score, OBV and rolling 20-bar volume-weighted price plus relative close distance where volume is present; handles zero-volume rolling windows without division artifacts. Tests authored, UNRUN.


## A376 — Quantitative evidence fusion e tick-volume wiring
- Integrato EMA relative position, RSI, MACD normalizzato ATR, VWAP rolling e OBV nella evidence synthesis, con contributi bounded e metadati volume/Z-score/Bollinger/Z-score price non direzionali.
- Il contesto pipeline mappa tick_volume a volume quando il provider non fornisce volume, rendendo utilizzabili le feature A375 nel caso MT5.
- Test di integrazione evidence authored; esecuzione rimandata al collaudo finale su PC come richiesto.

 
## A377 — Quantitative confluence nel scenario lifecycle candidates
- I conditional structural scenario candidates ora conservano il quantitative snapshot (EMA distance, RSI, MACD, Bollinger, Z-score, VWAP rolling e volume context).
- Scoring di confluence direzionale non probabilistico e label SUPPORTIVE/CONFLICTING/MIXED_OR_UNAVAILABLE; non modifica trigger, entry, target, probability o autorizzazione.
- Test authored; runtime/pytest su PC rinviati alla final readiness.


## A378–A379 — Evidence conflict resolver and synthesis wiring
- A378 added source-balanced cross-source resolver: causal cutoff, equal weighting per source, methodology-level voting, conflict ratio, source/methodology diversity and invalid/future/duplicate telemetry.
- A379 wired resolver into market evidence output as a parallel cross-timeframe disagreement view; the existing weighted score remains unchanged. Resolver snapshot is included in the evidence hash.
- Regression test authored for resolver integration; tests NOT RUN, deferred to final local validation.
- No probability calibration, risk approval, entry/target or execution permission.


## A380 — Scenario ranking engine
- Added deterministic conditional scenario ranking with transparent component scores (structural definition, invalidation completeness, evidence quality, quantitative confluence, optional causal timeframe alignment/conflict).
- Scores are bounded descriptive indices, not probability/returns; future timeframe evidence is cutoff-excluded. Tests authored, NOT RUN.

## A381 — Quantitative scenario confluence metadata repair/strengthening
- Scenario builder now appends an explicit quantitative confluence record for each candidate, counting directional supportive/opposing available features from EMA20/EMA50, MACD histogram and rolling VWAP.
- Emits SUPPORTIVE/CONFLICTING/MIXED_OR_UNAVAILABLE and an explicit non-probability flag; neutral scenarios avoid directional voting.
- Published; runtime tests deferred to final local validation.


## A382 — Scenario ranking wired into runtime shadow cycle
- Il runtime shadow cycle invoca il ranking deterministico dei conditional scenario usando il bundle causale e score MTF disponibili al cutoff.
- Il ranking descrittivo è esposto separatamente nel packet e nella perception per confronto e audit; non sostituisce scenario prioritization, decision o risk.
- Regression test di wiring aggiunto, test NOT RUN. PC verification rinviata alla readiness.
- Execution/order/live flags invariati false. Doc: `docs/382_SCENARIO_RANKING_RUNTIME_WIRING.md`.


## A383 — Lifecycle-aware scenario ranking
- Ranking engine accetta stati lifecycle per ID scenario: trigger confermato aggiunge un adjustment descrittivo; INVALIDATED/EXPIRED/ERROR applicano soppressione score; status e adjustment tracciati.
- Runtime calcola lifecycle prima del ranking e passa outcomes per integrazione diretta; packet/perception contengono ranking risultante.
- Test regressione lifecycle/cutoff authored, NOT RUN. Doc `docs/383_LIFECYCLE_AWARE_SCENARIO_RANKING.md`.
- Nessuna autorizzazione execution/live.


## A384 — Decision engine lifecycle exclusion
- Decision engine riceve lifecycle map e scarta scenari INVALIDATED, EXPIRED o ERROR dalla selezione direzionale; runtime sposta la valutazione decisionale dopo lifecycle.
- Esposizione lifecycle status dello scenario selezionato nel decision packet.
- Regression test authored NOT RUN; doc `docs/384_DECISION_LIFECYCLE_EXCLUSION.md`. Review-only, nessun ordine/live.


## 2026-11-27 — A385 Scenario–Forecast Linkage
- Implementato `src/market_intelligence/scenario_forecast_linkage.py`: associa scenari e forecast ATR per timeframe, cutoff causale, confronto direzionale limitato e indicazione lifecycle invalidato.
- Integrato il linkage nel packet runtime shadow e nel payload di percezione dell'agente.
- Aggiunti test: `tests/test_scenario_forecast_linkage.py` (non eseguiti).
- Documentazione: `docs/385_SCENARIO_FORECAST_LINKAGE.md`.
- Commit: `fd29adf52b2aa156c5acbfe81bedcba4e9cb478b`, `7d4dc9b8c91a1196f04fa8dcd5abc9f662136a16`, `f46dae3e8bd607a8fa936707f8a6d3759d3ae6b2`; runtime `1ab9d865919c8f9ad6afcdd7c36c8b23e2a3772b`.
- Limiti: associazione non equivale a validazione, probabilità o autorizzazione. Nessun test/runtime PC eseguito; esecuzione e trading live restano disabilitati.


## 2026-11-27 — A386 Shadow Abstention Guard
- Creato `src/market_intelligence/shadow_abstention_guard.py`: guard fail-closed che può sopprimere una classificazione TRADE_CANDIDATE a DEFER in presenza di veto qualità/freshness/event risk, ranking insufficiente, mismatch direzionale o lifecycle non valido.
- Integrato immediatamente dopo l'assessment nel runtime shadow, prima di risk review e persistenza.
- Test aggiunti (non eseguiti): `tests/test_shadow_abstention_guard.py`; documentazione `docs/386_SHADOW_ABSTENTION_GUARD.md`.
- Commit: `008a3845442bca5fe29fabe3fa3a3e04cca4e494`, `2648a2704ab5aa965c5b479ac471210ee9b8f629`, `22afb968bc5cbab36cf7738403f77ed31d139f33`; runtime `e8e9ef3ac08b6a8c11c16d4c5032f91bda31f239`.
- Guard diagnostico/decisionale shadow; nessuna autorizzazione operativa. Test non eseguiti e PC non verificato.


## 2026-11-27 — A387 Scenario Outcome Attribution
- Creato `src/market_intelligence/scenario_outcome_attribution.py`: valutazione retrospettiva causale delle ipotesi direzionali su barre chiuse, per orizzonti configurabili, cutoff temporale e stratificazione timeframe/orizzonte/direzione.
- Integrato nel runtime shadow cycle e nel payload di percezione.
- Test aggiunti (non eseguiti): `tests/test_scenario_outcome_attribution.py`; documento `docs/387_SCENARIO_OUTCOME_ATTRIBUTION.md`.
- Commit: `8c12753bb7e4285b72278fe048679ced97e8e23f`, `09f3f940ba0b1647bfa07fadbe30ba3dd3214944`, `1ce163b5f5aedad0d635a6abe87bd8c7a02cfc52`; runtime `e6d019981265850035a7e81356ae9c97959b3c25`.
- Limiti: non modella costi, fill o profitability; nessuna autorizzazione. PC/test non eseguiti.


## 2026-11-27 — A388 Scenario Attribution Cohorts
- Creato `scenario_attribution_cohorts.py`: aggregazione per timeframe/orizzonte/direzione, conteggio campioni, rate descrittivo e intervallo Wilson 95% mostrato solo quando campione >=20.
- Integrato nel runtime shadow packet e nella percezione locale, accanto all'attribuzione A387.
- Test (non eseguiti): `tests/test_scenario_attribution_cohorts.py`; docs `docs/388_SCENARIO_ATTRIBUTION_COHORTS.md`.
- Commit: `4733fd43487c957ef383b65d3ce78d603a79cbc7`, `bd7085c2979032abbd556659be7cf524723d2969`, `e14c8b8c70a650e6bedc6ec872e982a9a0773996`; runtime `560f3ad9827a36b8fac60224697ecf9ee5e2e5d8`.
- Wilson intervals e cohort restano descrittivi e non correggono dipendenza, selection bias, costi o non-stazionarietà. PC/test non eseguiti.


## A389 — Scenario Selection Bias Audit
- Added `scenario_selection_audit.py`: preserves all generated candidates, including non-selected hypotheses, with rank, descriptive score/components, lifecycle state, selection state, exclusion reason codes and candidate digest; cutoff-bound audit hash.
- Integrated into runtime shadow cycle packet and local-agent perception for later cohort/selection-bias evaluation. Does not alter decision/ranking or execution.
- Tests authored (`tests/test_scenario_selection_audit.py`), NOT RUN as PC/runtime verification remains deferred.
- Doc: `docs/389_SCENARIO_SELECTION_BIAS_AUDIT.md`.
- Execution/order/live remain disabled.


## A390 — Regime-stratified Scenario Outcomes
- Added `scenario_regime_cohorts.py`: scenario attribution grouped by timeframe, horizon, direction and regime label; counts, descriptive alignment rate and mean directional change. Missing regime explicitly surfaced.
- Wired into runtime shadow packet and local-agent perception using market-vision regime label; no decision/risk mutation.
- Tests authored, NOT RUN: `tests/test_scenario_regime_cohorts.py`. Doc `docs/390_SCENARIO_REGIME_COHORTS.md`.
- Research telemetry only; live/order/execution remain disabled.


## A391 — Shadow Decision Outcome Attribution
- Added `decision_outcome_attribution.py`: evaluates historical shadow decision directional classifications against subsequent closed observations for configurable horizons; preserves IMMATURE rows and cutoff filtering.
- Requires explicit reference price/timeframe; reports missing or future decisions as skipped. Not fill/profitability attribution. Persistence/read-back wiring is deliberately pending so no synthetic history is assumed.
- Tests authored NOT RUN: `tests/test_decision_outcome_attribution.py`; doc `docs/391_DECISION_OUTCOME_ATTRIBUTION.md`.
- Execution/order/live disabled.


## A392 — Decision Methodology Attribution
- Added `decision_methodology_attribution.py`: groups linked evidence by methodology and source family, preserves evidence digests/bias counts and filters evidence availability by cutoff.
- Attribution describes evidence presence only, not causal influence or methodology effectiveness. Historical persistence integration remains future work.
- Tests authored NOT RUN; doc `docs/392_DECISION_METHODOLOGY_ATTRIBUTION.md`.
- Execution/order/live remain disabled.


## A393 — Decision Error Taxonomy
- Added `decision_error_taxonomy.py`: deterministic rule-based retrospective categories for mismatch, insufficient follow-through, invalidation/reversal, context/data failure, supported abstention and unclassified.
- Labels are not forced where evidence is insufficient; no training or causal claims. Integration with persisted outcome records remains pending.
- Tests authored NOT RUN; doc `docs/393_DECISION_ERROR_TAXONOMY.md`.
- Execution/order/live remain disabled.


## A394–A398 — Research Feedback & Monitoring Batch
- A394: `decision_feedback_summary.py` groups mature/immature decision outcomes by classification, timeframe and regime; descriptive alignment summary. Tests NOT RUN; docs/394.
- A395: `decision_stability_monitor.py` detects directional flips and recent-window conflicts. Monitoring only; does not modify decisions. Tests NOT RUN; docs/395.
- A396: `abstention_review.py` extracts abstention classifications/reasons and outcome availability for retrospective review; no counterfactual estimates. Tests NOT RUN; docs/396.
- A397: `market_context_transition_tracker.py` tracks chronological regime label transitions. Tests NOT RUN; docs/397.
- A398: `evidence_source_reliability_ledger.py` preserves evidence-source provenance and quality flags cutoff-filtered; no adaptive weighting. Tests NOT RUN; docs/398.
- Five test files authored, not executed. These components are modular utilities pending persistence-backed integration. Execution, order submission and live trading remain disabled.


## A399–A403 — Candidate, Decision and Event Analysis Batch
- A399 `scenario_duplicate_detector.py`: fingerprints scenario candidates and reports duplicate groups; no automatic removal.
- A400 `shadow_veto_reason_rollup.py`: cutoff-filtered reason frequency rollup.
- A401 `decision_cross_timeframe_consistency.py`: directional bias consistency/conflict comparison.
- A402 `research_feedback_packet.py`: hashed read-only packet compiler for supplied decision/outcome/method/error artifacts.
- A403 `event_overlap_detector.py`: overlap reporting for timestamped event intervals.
- Five tests authored NOT RUN and five docs (399–403) added. These modules remain modular and not yet wired to persistent storage/runtime. Execution, order submission and live trading disabled.


## A404–A413 — Decision feedback, traceability, quality e research loop
- A404 `decision_feedback_bridge.py`: linking decision records with supplied outcome rows, linked/pending status and digest; read-only.
- A405 `decision_revision_history.py`: chronological revision diff, changed fields and reasons.
- A406 `scenario_alternative_comparison.py`: ordinal comparison of bounded supplied ranking scores; no automatic selection.
- A407 `evidence_degradation_incidents.py`: incident flags for freshness, source availability, quality and coverage.
- A408 `research_issue_prioritization.py`: deterministic severity/recurrence/gate blocker priority sorting.
- A409 `decision_traceability_index.py`: cutoff-filtered index linking decisions to evidence sources/methodologies.
- A410 `market_condition_watchlist.py`: repeated condition-flag monitoring, no action.
- A411 `recurring_pattern_registry.py`: cutoff-filtered pattern-tag counts; candidates only.
- A412 `outcome_data_quality_gate.py`: record completeness and value sanity gate before aggregation.
- A413 `adaptive_research_candidates.py`: minimum-sample research candidates from supplied metrics; no model parameter changes.
- Moduli, test files e documenti A404–A413 creati. Tests authored ma NON ESEGUITI; nessuna integrazione persistence/runtime affermata in questa tranche. PC/runtime validation deferred. Execution/order/live trading disabled.


## 2026-11-27 — Consolidamento runtime: Decision Memory context nel ciclo shadow
- Integrato nel `runtime_shadow_cycle` il recupero read-only dei decisioni storici persistiti per strumento, riepilogo per tipologia e ultimi 10 record con riferimenti agli scenari. Il dato viene esposto sia nel packet finale sia nella percezione dell'agente locale.
- Esplicitato un blocco di stato feedback storico: `OUTCOMES_NOT_LINKED`; non viene dedotta performance, non viene attivato learning e non vengono alterati record precedenti.
- Aggiunta regressione di wiring; test scritto, non eseguito. Nessuna verifica runtime sul PC.
- Commit: `9044a6d`, `753466b`, `915000b`.
- Limiti: collegamento automatico decisione→outcome maturo, attribution e feedback adattivo restano da integrare nel prossimo blocco. Execution, order submission e live trading restano disabilitati.


## 2026-11-27 — Consolidamento shadow feedback e forecast traceability
- Runtime shadow packet now links cutoff-filtered Decision Memory records to available scenario attribution rows as linked/pending descriptive feedback, exposed to local-agent perception; no adaptation is activated.
- Decision Memory bridge now records forecast IDs matching the selected scenario timeframe from the cycle forecast bundle, improving traceability from decision to forecast. This association is timeframe-based, not proof of scenario-specific forecast validity.
- Fixed remaining malformed literal newline sequences in runtime-shadow source discovered during integration.
- Regression coverage authored NOT RUN. PC/runtime validation deferred. Live execution/order submission remain disabled.


## 2026-11-27 — Consolidamento del gate Risk Engine → Decision Memory
- Il ciclo shadow ora completa la valutazione deterministica del rischio prima di persistere la decisione, evitando che la Decision Memory registri un candidato senza conoscere l'esito del risk review corrente.
- La Decision Memory conserva la classificazione originale del motore di mercato in `decision_source_classification`, ma applica una disposizione distinta: un `TRADE_CANDIDATE` con risk review mancante, bloccato o non validato viene registrato come `DEFER`; solo un risk review che supera tutti i controlli espliciti rimane `TRADE_CANDIDATE` in sola shadow review.
- Il record registra stato, motivazioni, componenti bloccati, hash di riferimento del risk review e riferimenti contestuali. Un conflitto con un record già immutabile viene segnalato senza sovrascrivere la memoria precedente.
- La disposizione risk-constrained è esposta anche nel runtime packet e nella percezione dell'agente locale. Il market decision originale resta separato; nessun esito di rischio autorizza ordini o trading live.
- Regression tests aggiunti per risk review BLOCKED/PASS e per l'ordine runtime rischio→persistenza. Test NON ESEGUITI; nessuna validazione PC/runtime in questa sessione.
- Commit source/runtime: `e5649f63f583bd06a3b6d4536e5ceb962a3b0fd3`, `61bf93efdd705676c1886e0561a5b2ae311d462b`. Test: `6b95aecf008dc0d549b0deab91d67d1298bf04f2`, `cc791474dc90114f2544153307595ef3c5e01843`.
- Execution authorization, order submission e live trading restano disabilitati.


### Addendum — Disposizione risk-constrained e integrità del replay
- Il gate aggregato include ora `DECISION_MEMORY_PERSISTENCE`: un record non persistito per conflitto immutabile blocca il ciclo invece di essere trattato come semplice advisory.
- Le classificazioni di mercato `WATCH` e `REVIEW` sono normalizzate a `DEFER` nella Decision Memory, conservando il valore originale in `decision_source_classification`.
- Versioni aggiornate: `runtime-cycle-gate-summary/0.3.0` e `runtime-shadow-cycle/0.3.0`. L'audit archivio continua a verificare hash, identità, timestamp e flags senza dipendere da un singolo numero di schema.
- Copertura aggiunta per conflitto immutabile, gate bloccante e classificazioni WATCH/REVIEW. Tutti i test restano NON ESEGUITI.


## 2026-11-27 — Decision Memory: outcome attribution causale e integrazione nel runtime
- La Decision Memory persiste, per decisioni con scenario selezionato, direzione, timeframe, prezzo osservato, timestamp di disponibilità del riferimento e regime, derivati dalle evidenze dello scenario e filtrati rispetto al cutoff della decisione.
- `decision_outcome_attribution.py` ora valuta i record immutabili storici della Decision Memory contro le barre OHLC successive, non soltanto gli scenari rigenerati nel ciclo corrente. Legge il timestamp OHLC come apertura candela e considera la chiusura disponibile solo all'apertura della candela successiva; esclude barre aperte prima della decisione e barre la cui chiusura non è ancora disponibile al cutoff.
- L'attribuzione produce osservazioni MATURE/IMMATURE per orizzonti di 1, 3 e 5 barre, conserva i record non maturi e indica separatamente quelli non valutabili (timestamp, timeframe o riferimento assenti/non validi).
- Il runtime integra il riepilogo per classificazione/timeframe/regime e la tassonomia descrittiva degli errori sulle sole osservazioni mature. Il risultato è esposto nel packet finale e nella percezione dell'agente locale insieme alla disposizione risk-constrained.
- La percezione locale è stata aggiornata allo schema `local-agent-perception/0.2.0` per non perdere più i dati di Risk Engine, Decision Memory e feedback storico passati dal runtime.
- Limiti: outcome directional-only sulle osservazioni di prezzo; non misura fill, PnL, spread, commissioni o slippage e non dimostra efficacia causale. Nessun aggiornamento automatico di pesi, parametri o modelli. I record storici privi dei nuovi campi di riferimento restano non valutabili; non vengono ricostruiti artificialmente.
- Regression tests aggiunti per cutoff, next-bar-open availability, barre immature, reference fields e propagazione verso la percezione locale. Test NON ESEGUITI; nessuna verifica runtime/PC effettuata.
- Commit principali: `63bc9fda66a304e94b1f276a9f02a91e96ae0066`, `22dd23adf7d87c2754f2627beb49c756f3541d2a`, `feb82b9f2d4243ab347d8f2c3921d7caa104c8d2`, `3815432539c5246e2604c9bb3ecae807047a6ea2`, `ceb0ff501146f1ab98d246050ecec453f9c0ba5d`, `9b9695905ee94142733680dd5acd79bb900c7beb`.
- Execution authorization, order submission e live trading restano disabilitati.


### Addendum — Provenienza metodologica persistita nella Decision Memory
- Il bridge runtime accetta le osservazioni metodologiche disponibili nel ciclo e conserva nella Decision Memory riferimenti con ID stabile, metodologia, tipo evidenza, fonte/famiglia, bias, forza, documenti/pagine e timestamp di disponibilità.
- La persistenza ammette solo ID compatibili, timestamp timezone-aware e osservazioni disponibili entro il cutoff della decisione; record futuri, timestamp malformati e duplicati sono esclusi. Le reference sono append-only e soggette alla validazione temporale già prevista da Decision Memory.
- Il runtime ricostruisce le evidenze dai record persistiti e integra `decision_methodology_attribution`; il report considera solo decisioni non successive al cutoff e prove disponibili entro l'`information_cutoff` originale della decisione. La classificazione originale di mercato e gli scenari selezionati vengono mantenuti come contesto.
- La percezione locale passa allo schema `local-agent-perception/0.3.0` e include anche l'attribuzione metodologica storica, senza trasformarla in efficacia causale o pesatura adattiva.
- Regression tests aggiunti per conservazione delle prove point-in-time, esclusione delle prove future e propagazione nella percezione. Test NON ESEGUITI; nessuna verifica locale o su PC in questa sessione.
- Commit principali: `93554284900d60e81fbafd37f5b857275a79907d`, `559672c9c78989aedb325ec54b49a5c481d50069`, `2121e0244de2a6c4c98313cec0496b7b7e206eeb`, `a3159cb6dbe52f851081a79052d6c08fbd85e351`.
- Nessun training o tuning automatico. Execution, order submission e live trading restano disabilitati.


### Addendum — Decision feedback consolidato per ID immutabile
- Sostituito il vecchio collegamento decisione→outcome basato sullo `scenario_id` rigenerato nel ciclo corrente. Il feedback storico ora associa le osservazioni al `decision_id` immutabile, con cutoff timezone-aware e senza dipendere dalla stabilità degli ID scenario tra cicli.
- Per ogni decisione il runtime espone classificazione di mercato, disposizione finale risk-constrained, stato Risk Engine, timeframe/regime, scenario refs e conteggi di osservazioni mature/immature; distingue `OUTCOMES_MATURE`, `OUTCOMES_PENDING`, `PARTIALLY_MATURE`, `NOT_EVALUABLE` e `NO_OUTCOME_RECORDS`.
- Il riepilogo delle coorti distingue ora `market_classification` da `decision_disposition` e stratifica anche per stato del risk assessment, evitando di confondere un candidato di mercato respinto dal rischio con una decisione direzionale originariamente `DEFER`.
- Il collegamento è descrittivo e directional-only: non produce PnL, fill, probabilità calibrate o aggiornamenti del modello. Test di regressione aggiunti ma NON ESEGUITI.
- Commit: `6a0a56b9b98083708c1e0215ce4f1fa721813b03`, `d7c39e1aeeacc0aa737fb057f0a09590e01f23b3`, `0d6e8df335940484005c707c72ff3a22f69aaca2`.
- Execution authorization, order submission e live trading restano disabilitati.


## 2026-11-27 — Gate di completezza del Risk Engine
- Il passaggio da `candidate-risk-review` a `PASS_FOR_SHADOW_REVIEW` non considera più sufficiente la sola classificazione positiva del motore di rischio quando la sintesi contiene controlli essenziali in stato `NOT_CONFIGURED`.
- Baseline minima obbligatoria nell'adapter: `sizing`, `portfolio_exposure`, `account_state`, `daily_loss`, `drawdown`, `transaction_cost`, `aggregate_stop_risk`, `projected_margin`, `risk_configuration_profile`, `circuit_breaker` e `risk_reference_store`. Ogni componente deve restituire il proprio stato di passaggio previsto; assenza o stato diverso blocca la shadow review.
- Il profilo di rischio deve essere presente e validato; l'envelope del risk review deve riportare `VALID_REVIEW_ENVELOPE`, la sintesi deve avere classificazione PASS, nessun componente bloccato e flag di esecuzione false.
- Correlazione, FX, broker metadata e altri controlli contestuali restano esposti come componenti separati: possono essere richiesti dal profilo approvato dove pertinenti. Non sono stati aggiunti limiti percentuali, sizing o soglie arbitrarie.
- La completeness review e i relativi blocchi vengono propagati alla Decision Memory; un candidato incompleto viene conservato come `DEFER`, mai come autorizzazione operativa.
- Regression tests aggiunti per baseline incompleta, baseline completa ed envelope mancante. Test NON ESEGUITI; nessuna verifica locale/PC in questa sessione.
- Commit: `ba269c85370f2ed58fd7f31c1e66a7a7528469ee`, `be0dd5fbe2e5c0a4432514a90c95cd96ea1fcb03`, `756f708c3b47dee3472ff0285333283a930a3bc3`, `097ab798f739b64fa83192f14bced4a68abc7adf`.
- Execution authorization, order submission e live trading restano disabilitati.


### Addendum — Controlli contestuali nel profilo di rischio
- Esteso il registry dei controlli ammessi dal `RiskConfigurationProfile` con `currency_exposure` e `broker_metadata`.
- La valutazione del profilo è stata spostata dopo i controlli FX e broker: i flag di configurazione sono ora basati sui rispettivi risultati reali, non su valori anticipati o assunti.
- La Decision Memory conserva anche la mappa `component_statuses`, i controlli opzionali configurati, le componenti mancanti/bloccate, i blocker dell'adapter e lo stato dell'envelope. Il riferimento hash del risk review copre questi dettagli.
- Test di integrazione del profilo con FX e broker metadata aggiunti; non eseguiti.
- Commit: `b9d57b382dd3f00bbc03561391d3a68536cbe998`, `1aef5cb208f40e45baac69bec1f1fece95224f01`, `a09d0998d465952a10566ed253de4eb088aaea73`, `7a92c6d3b410c94eac6767f9a54eaf25f88f2a61`.


### Addendum — Filtro point-in-time centralizzato per Decision Memory
- Il runtime ora applica un filtro timezone-aware ai record immutabili prima di calcolare `memory_history_summary`, ultime decisioni, coorti, metodologia, outcome e feedback. I record con `decision_at` successivo al cutoff sono esclusi da tutti questi output.
- Timestamp equivalenti con offset diversi vengono confrontati dopo normalizzazione UTC. Record con timestamp naive o malformati causano un errore fail-closed invece di entrare nei conteggi.
- `decision_analytics_engine` e `forecast_evaluation_engine` avevano già un proprio filtro `as_of`; il nuovo filtro rende coerente il resto del runtime.
- Test aggiunti per timestamp con offset differente, record futuri e timestamp naive. Test NON ESEGUITI.
- Commit: `d1d8517dcfbc0ca7d7bf1c475b6f26faaa82157e`, `fefc75619c0a8472b9c8b97257c212fdb6951dab`.


### Addendum — Precisione del riferimento storico e classificazione dei dati outcome
- La persistenza della decisione seleziona ora il riferimento prezzo con timestamp di disponibilità più recente tra tutte le evidenze valide entro il cutoff; l'ordine degli elementi nel bundle non altera più il riferimento salvato. Evidenze successive al cutoff o non timezone-aware restano escluse.
- L'attribuzione outcome distingue ora l'assenza del timeframe (TIMEFRAME_BARS_UNAVAILABLE), il timeframe presente ma vuoto (TIMEFRAME_BARS_EMPTY) e un dataset presente con barre future confermate insufficienti (IMMATURE). Questa distinzione impedisce di confondere una mancanza di dati con un orizzonte non ancora maturato.
- Copertura di regressione aggiunta per bundle di evidenze non ordinati, esclusione delle osservazioni future e distinzione unavailable/empty/immature. Test NON ESEGUITI.
- Commit: b77e0ad1030bdabe83978d2f6d7664282d6df1a2, 5aa932ca8bc7b7f5c41d205b4d6babc99483d32d, f81e09885673945a52205403c0d32e4550a0a12c, ca2089e0f3bbf94c5cdbbe34eeac76b19f011c11.
- Tutti i flag di esecuzione restano false.


## 2026-11-27 — Ricerca locale integrata nella Decision Memory
- La ricerca locale dei documenti è stata anticipata nel runtime: viene eseguita dopo la costruzione degli scenari e prima della persistenza della decisione, così le fonti effettivamente recuperate possono essere registrate insieme alla valutazione che le ha consultate.
- Il retriever accetta esclusivamente record con `available_at` esplicito, ISO timezone-aware e non successivo al cutoff, oltre a `document_id` e almeno un riferimento verificabile alla pagina, alla citazione o all'evidence ID. `processed_at`/timestamp di ingestione non viene più usato come sostituto dell'effettiva disponibilità informativa.
- Ogni record recuperato riceve un ID deterministico compatibile con Decision Memory (riutilizza gli ID espliciti validi; altrimenti calcola un ID hash stabile dalla provenienza e dal contenuto). Payload JSON non finiti/non serializzabili vengono scartati e contabilizzati.
- Il runtime combina le prove metodologiche fornite dal chiamante con i documenti locali recuperati; usa il set risultante per la copertura metodologica e lo passa al bridge Decision Memory. I riferimenti conservano metodologia/tipo, sorgente/famiglia, bias, forza, documento/pagine e timestamp, senza copiare o attribuire causalità non dimostrata al testo.
- La percezione locale riceve gli estratti recuperati e il digest include anche i contatori delle esclusioni per timestamp/provenienza. I documenti senza data di disponibilità affidabile restano esclusi dalla ricostruzione storica.
- Test aggiunti per recupero con timestamp valido, esclusione dei documenti futuri, timestamp ingest-only, provenienza mancante e ordine retrieval→coverage→Decision Memory. Test NON ESEGUITI.
- Commit: bf00032feb597cd4b7e1187969818ea94f283966, 4b87fc4f7ce5dc81758f706f4ac2ce79525fad68, b5d11dfb3907d707a8efbe91e7e3ca8192ab073e, 3d65bbee74c1acb8a6ddc499701fd4c9f6633f3f, 12ca50cda2bc0f8e8d3213f5b2b32b5c5572693c, a57a1dbb4c93d1b6c6b94f78b768e23adf598ab8, 40596b3803075d3c51dacf585a254a38edb655e5.
- Execution authorization, order submission e live trading restano disabilitati.


### Addendum — Coorti metodologiche collegate agli outcome decisionali
- `decision_methodology_attribution.py` passa allo schema `decision-methodology-attribution/0.3.0` e accetta le osservazioni retrospettive già attribuite alla Decision Memory. L'associazione avviene esclusivamente tramite `decision_id` immutabile.
- Per ciascuna coppia decisione/metodologia/famiglia di fonte vengono esposti conteggi maturi e immaturi, osservazioni direzionalmente classificabili, allineate/opposte e alignment rate limitato al campione maturo con direzione valida.
- Gli outcome maturi con timestamp di osservazione successivo al cutoff o non valido vengono esclusi e contabilizzati; gli outcome IMMATURE restano separati e non sono conteggiati come errori.
- Il runtime calcola prima l'attribuzione degli outcome e poi la usa nella reportistica metodologica; la percezione locale riceve quindi il report arricchito senza un nuovo modello predittivo o una regola di esecuzione.
- Interpretazione strettamente descrittiva: lo stesso outcome di una decisione può comparire in più gruppi metodologici/fonte. Non è attribuita causalità a una metodologia, né inferito un edge, expectancy, PnL o probabilità calibrata.
- Regression tests aggiunti per outcome maturi/immaturi, filtraggio degli outcome successivi al cutoff e wiring del runtime. Test NON ESEGUITI.
- Commit: e67cb94044d7c5fd7b4f07e4189f465ed9441460, f90e186d3b20f316e725d2493a4bfe9c59f5e9ab, a6a4791a6d7cb5c81d22e9cddf4613a452f99ed5, 66b300438652a2976060e85be070692cdd147d68, d82d9222ffdb3503c0b6d79b792a516cab25b01e.
- Execution authorization, order submission e live trading restano disabilitati.


## 2026-11-27 — Validazione point-in-time degli input del Risk Engine
- `risk_input_bundle_validator.py` non si limita più a verificare le classi Python: riceve il cutoff della decisione e verifica gli envelope di AccountSnapshot, InstrumentRiskSnapshot e OpenPositionExposureSnapshot.
- Per ciascuno snapshot richiede schema e versione attesi, ID non vuoto, source/source_api/account scope/normalizer, broker e server, qualità VALID, freshness FRESH, nessun campo mancante e timestamp osservato/ricevuto timezone-aware. La ricezione deve essere successiva o uguale all'osservazione e non successiva al cutoff; eventuale source_time non può essere posteriore alla ricezione.
- Verifica inoltre identità broker/server/account scope tra tutti gli snapshot, coerenza con lo scope della RiskPolicy, completezza della query posizioni, cardinalità dichiarata, corrispondenza tra proposta e snapshot strumento, eventuale symbol della decisione e timestamp proposta non successivo al cutoff.
- `runtime_candidate_risk_review.py` passa ora il cutoff e lo strumento della decisione al validatore. Ogni mismatch blocca il calcolo del rischio prima dell'esecuzione di `assess_candidate_risk`.
- La freshness numerica resta responsabilità della policy di acquisizione approvata: il validatore richiede il flag FRESH ma non inventa un limite temporale universale.
- Test aggiunti per bundle completo, snapshot ricevuti dopo il cutoff, identità conto incoerente, snapshot stale, proposta futura e mismatch strumento. Test NON ESEGUITI.
- Commit: 1077b36b999900bfa750095168fbf8157e46a170, 5f3b2de399f13e1a19d8c71c25da8cafe759ae75, 2b2da7c0d8cee5ca11883e0b95cdfb4e645f2a48.
- Nessuna autorizzazione di esecuzione, invio ordini o trading live.


## Consolidamento runtime — decision memory traceability
- Risolto un errore bloccante nel bridge di Decision Memory: validazione degli ID evidence usava `re` senza import.
- Il bridge evita ora associazioni forecast quando lo scenario selezionato non è risolto nel bundle; riferimenti forecast associati esplicitamente allo scenario/timeframe e stato scenario mancante visibile.
- Aggiunta regressione test per scenario non presente e associazione forecast falsamente implicita; test non eseguiti.
- Validazione locale e runtime PC ancora differite; execution, order submission e live trading restano disabilitati.


## 2026-11-27 — Decision/Risk causal cutoff hardening (consolidamento)

- Rafforzato `decision_risk_bridge.py` con validazione timestamp timezone-aware per cutoff, review e risk observation; osservazioni posteriori al cutoff bloccano il bridge.
- Il bridge mantiene output non autorizzante: execution/order/live restano false. `build_decision_risk_bridge` verifica anche il timestamp del risk review.
- Aggiunte regressioni statiche per missing timestamp, cutoff non valido e osservazione oltre cutoff.
- Commit: `c04cb3213f31d82d0c4e7c01c01953a13cd13a65`, `4cec094cdaa988dc66b98c552d5248d4e1a35b13`, correzione sintassi `6a05003a2b3be46dd02354c84cf0871b2d1f7183`.
- Test NON ESEGUITI. Nessuna runtime validation. Nessuna esecuzione MT5.
- Limite: il bridge continua a consumare snapshot caller-supplied; autenticazione indipendente, portfolio checks e wiring operativo completo restano fuori.


## 2026-11-27 — Evidence Bundle temporal integrity hardening
- Il dossier direzionale delle evidenze ora richiede timestamp timezone-aware per cutoff `as_of` e `available_at`; rifiuta timestamp naive invece di interpretarli implicitamente come UTC.
- Regressioni statiche aggiunte per entrambi i casi.
- Commit: `d67ca88a5f844c30694098509a2ea2952f0a6ca0`, `9d203ebbb4807752d908612dab74419ea7e320c8`.
- Test NON ESEGUITI; nessuna validazione runtime. L'output rimane dossier evidence-only, senza scoring, probabilità o permessi.


## 2026-11-27 — Unified decision cutoff normalization
- `unified_decision_pipeline.py` normalizza cutoff intelligence e `as_of` in UTC, confrontando gli istanti e non le stringhe; cutoff intelligence malformati/naive generano blocker.
- Regressioni statiche: offset equivalenti e cutoff intelligence naive.
- Commit: `6c95a28b307b20822060a96273cd08ddae396a49`, `4cfb05fdef18e32bb4dd43bbb7584063a4fb6886`.
- Test NON ESEGUITI; nessuna runtime validation.


## 2026-11-27 — Runtime Shadow Risk Gate fail-closed consolidation
- Rafforzato il gate aggregato del ciclo shadow: quando la decisione è `TRADE_CANDIDATE`, la gate `CANDIDATE_RISK` è ora **BLOCKED** per qualsiasi esito risk review diverso da `PASS_FOR_SHADOW_REVIEW`. Gli esiti assenti, non eseguiti o incompleti non vengono più presentati come semplice incompletezza operativa per un candidato.
- Il dettaglio conserva status originale e reason codes della risk review. La pass condition è esclusivamente shadow-review e non abilita ordini o trading.
- Aggiunte regressioni per esito risk review non PASS e per il caso PASS_FOR_SHADOW_REVIEW.
- Test scritti ma **non eseguiti**, per la direttiva PC-validation.
- File: `src/market_intelligence/runtime_shadow_cycle.py`, `tests/test_runtime_shadow_cycle.py`, registro.
- Verifica runtime/backtest/MT5: non eseguita.


## 2026-11-27 — Candidate portfolio admission gates
- Consolidato il gate shadow per i candidati: `TRADE_CANDIDATE` richiede sia `PORTFOLIO_RISK=PASS` sia `PORTFOLIO_STRESS=PASS`; `NOT_RUN`, `INCOMPLETE`, input assenti o status non-PASS producono blocco di gate.
- Per classificazioni non candidate, portfolio guard e stress restano diagnostici/non bloccanti nel riepilogo, senza alterare la decisione di mercato.
- Aggiunte regressioni per candidato senza snapshot/stress e per non-candidate che non devono essere bloccati da tali gate.
- Test non eseguiti. Nessun runtime, backtest, MT5 o trading live.


## 2026-11-27 — Scenario selection/lifecycle reconciliation in abstention gate
- Rafforzato `shadow_abstention_guard.py`: per `TRADE_CANDIDATE` controlla la presenza dell'ID selezionato, la corrispondenza scenario-ranking, score, direzione decisione/ranking/evidenza e disponibilità di una valutazione lifecycle.
- Il gate interpreta anche il wrapper `outcome.status` del lifecycle bundle; stati INVALIDATED/EXPIRED/ERROR producono abstention. Lifecycle assente o status assente non viene più ignorato per un candidato.
- L'abstention trasforma il candidato in DEFER, cancella selezione e review richiesta, mantenendo flags execution/order/live false. Le classificazioni non candidate restano non sovrascritte.
- Regression tests aggiunti per lifecycle mancante, mismatch di direzione e scenario invalidato, oltre alla copertura precedente. Test NON ESEGUITI (direttiva PC-validation).
- Commit codice: `e61acc1e3e0ae0ce7cad621756ddf2c3783bbe12`; test: `611e03fdba7925286d4c69511d42bbe3423bab27`.
- Nessun runtime test, backtest, MT5 o trading live eseguito.


## 2026-11-28 — Scenario/forecast causal linkage hardening
- Scenario–forecast linkage ora riconosce correttamente lifecycle bundle records con stato annidato in `outcome.status`.
- Forecast linkable solo se `forecast_id` univoco e timestamp espliciti `issued_at` e `available_at` timezone-aware e coerenti (available non prima dell'issue), entrambi non oltre cutoff. Duplicati/record malformed/missing availability/future excluded con contatori diagnostici.
- Esclusione e conteggi trasparenti nel payload; schema aggiornato `scenario-forecast-linkage/0.2.0`.
- Regression tests scritti, NON eseguiti (PC-validation).
- Commit codice `cc277ec5a5cd39b2db0c4ecb59bc82d5f26fd044`; test `24f7c327af5be8ea7669d37dbcde84734beb46b8`.


## 2026-11-28 — Consolidamento unico dei gate di ammissione runtime
- Consolidata la chiusura dei gate del ciclo shadow: per i `TRADE_CANDIDATE`, Data Quality, Context Freshness ed Event Risk richiedono ora stati esplicitamente ammessi; `NOT_RUN`, stati sconosciuti o incompleti vengono trattati fail-closed. La regola si aggiunge ai gate già consolidati per Candidate Risk, Portfolio Risk e Portfolio Stress.
- Il gate summary versione 0.4.0 espone `candidate_admission` (`BLOCKED`, `REVIEW_ONLY` o `NOT_APPLICABLE`) e rende i gate incompleti bloccanti per l'ammissione del candidato; la review resta esclusivamente shadow/review, non autorizzazione di esecuzione.
- Regression tests aggiunti per quality/freshness/event gate NOT_RUN e per candidato review-only con gate esplicitamente PASS. **Test non eseguiti** (direttiva PC-validation).
- Commit: runtime `b794a61e0e41de0d9f62a3933bacbbdf22f19bb9`; regressioni `1bbd1a252ab0d9a528061460e522a998496bb3f0`.
- Non è certificata la validazione runtime locale/PC. Execution authorization, order submission e live trading restano false.


## 2026-11-28 — Consolidamento end-to-end del runtime shadow canonico

- Unificato il percorso operativo: `miat runtime-shadow-cycle` e l'entrypoint installato `miat-runtime-shadow` delegano allo stesso runner locale, con envelope JSON espliciti per calendario eventi, portfolio, stress, risk inputs, metodologia e forecast templates. Gli snapshot portfolio/stress richiedono timestamp timezone-aware e policy `max_age_seconds`; dati futuri, stale o senza policy non possono superare l'ammissione candidata.
- Riepilogo gate runtime schema `runtime-cycle-gate-summary/0.6.0`: oltre a quality/freshness/event/risk/portfolio, controlla scenario lifecycle selezionato, linkage scenario-forecast, forecast output, Decision Memory e, se configurato, persistenza/read-back del Forecast Ledger. Warning, NOT_RUN e input malformati non vengono promossi a PASS per un candidato.
- La decisione di mercato originale viene conservata separatamente dall'esito di ammissione; un candidato respinto o non verificabile viene differito come `DEFER` prima della persistenza, mantenendo riferimenti originali per audit. Una mancata persistenza o un conflitto della Decision Memory bloccano anche la rappresentazione finale del candidato, senza riscrivere record immutabili preesistenti. Ripristinata l'esecuzione di `scenario_selection_audit` prima della costruzione del packet.
- Distinta disponibilità della barra sorgente (`source_available_at`) da emissione/disponibilità del forecast; la selezione delle feature usa l'ultima osservazione realmente disponibile al cutoff e non dipende dall'ordine delle righe. Gli ATR envelope restano range deterministici non probabilistici. Per ogni candidato è obbligatorio un template esplicito `forecast-template/0.1.0` che congela scenario/trigger/invalidation/orizzonte/regola misurabile e consente scrittura e read-back di un record immutabile nel Forecast Ledger; senza template la candidate admission è bloccata. solo record ledger reali diventano `forecast_refs` in Decision Memory. Gli envelope ATR restano `analysis_refs`.
- Rafforzata la provenienza del calendario eventi: una lista o un calendario vuoto non dimostrano assenza di eventi; per un PASS serve snapshot provider timezone-aware, dichiarato completo e con max-age specifico. L'evento mantiene la propria provenienza e la freschezza deve rientrare nella policy configurata.
- Rafforzato input OHLC: i timestamp naive sono rifiutati prima della coercizione UTC; timeframe normalizzati prima del controllo duplicati; qualità, continuità e reale disponibilità sono controllate in modo esplicito.
- Integrati nel runtime i contesti macro e global-market locali, le relazioni cross-domain già dichiarate, e la loro copertura/provenienza; freschezza mancante e feed mancanti restano visibili, senza inventare correlazioni o voti direzionali. Gli ID di osservazioni legacy mancanti vengono derivati deterministicamente e marcati come tali.
- Integrato il reasoner Ollama locale nel ciclo canonico come opzione esplicita. L'endpoint è vincolato a loopback HTTP, proxy e redirect disabilitati, JSON rigoroso e validazione degli evidence IDs. Il risultato è advisory-only: non scrive nella decisione né modifica Risk Engine/gate/autorizzazioni.
- Aggiunte/aggiornate regressioni per gate, lifecycle/linkage, persistenza immutabile, forecast availability, provenienza calendari, freshness portfolio, timestamp OHLC, contesto cross-domain, CLI e reasoner. **Test NON ESEGUITI** per direttiva PC-validation.
- PC Windows, modello Ollama installato, replay, paper trading sostenuto, MT5/broker semantics e feed esterni non sono stati eseguiti né certificati in questa sessione. Execution authorization, order submission e live trading restano false.


## 2026-11-28 — A411: Decision Research Runtime & Causal Source Integrity

- La repository live contieneva già A388–A409 e A410; A387 non era l'ultimo work registrato. Il vecchio Handoff si fermava ad A375 ed è stato aggiornato separatamente.
- Creato `decision_research_runtime.py`: gli artefatti A396–A409 sono ora composti nel ciclo shadow canonico dopo la chiusura dei gate e inclusi nel packet e nella percezione dell'analista locale. Sono descrittivi/read-only e non influenzano classificazione, ranking, Risk Engine, ammissione o execution.
- Decision Memory: aggiunto ledger append-only delle revisioni replay. Conflict sotto lo stesso decision ID conserva la decisione originale e archivia la proposta con hash precedente/proposto, campi cambiati e read-back; JSON con chiavi duplicate/NaN rifiutato.
- Decision reference: prezzo, `reference_bar_time` e `reference_available_at` sono validati come tupla causale. Il fallback per NO_TRADE/DEFER sceglie la barra più recente con `bar_time <= available_at <= cutoff`. I record legacy senza bar_time restano leggibili senza normalizzare/riscrivere il payload storico.
- Market evidence e candidate generator filtrano le feature con `bar_time <= available_at <= cutoff`; gli swing richiedono `pivot_time <= confirmed_at/available_at <= cutoff`. Le primitive structure rifiutano timestamp naive e pivot successivi alla conferma.
- `validate_ohlc` e `inspect_bar_continuity` rifiutano timestamp timezone-naive anche fuori dal runtime principale. Il market evidence output espone reference price, bar time e availability selezionati.
- Event overlap conserva le finestre future, normalizza gli offset timezone, segnala overlap attivi e non promuove automaticamente la severità. Scenario duplicate detector esclude fingerprint non canonici senza interrompere il packet.
- Follow-up A411: outcome attribution rifiuta information cutoff successivi alla decisione ed esclude timestamp OHLC duplicati; Forecast Outcome Tracker v0.2 usa `reference_bar_time <= source_available_at <= issued_at <= available_at <= cutoff`, avvia la finestra outcome solo da barre aperte a partire da `available_at` del forecast e considera una barra chiusa solo all'apertura della barra successiva, senza assumere durate nominali attraverso le sessioni. Rollup JSON rigoroso; primitive structure con output vuoto stabile.
- Test e regressioni scritti/aggiornati per revision ledger, immutabilità, causal references, no-trade attribution, swing pivot, OHLC timezone, research telemetry, event overlaps e duplicate detector. **TEST NON ESEGUITI**.
- Nessuna verifica runtime su PC Windows, modello Ollama, MT5, provider esterni, replay o paper cycle. Execution authorization, order submission e live trading restano false.


## 2026-11-30 — A412: consolidamento feedback Decision/Forecast/Outcome
- Aggiunto `src/market_intelligence/decision_feedback_cycle.py`: consolidamento read-only di decisioni, forecast e outcome tramite ID espliciti, visibility cutoff, causal issue/cutoff e linkage forecast-outcome.
- Filtra record futuri, outcome precedenti all'emissione, forecast non visibili o successivi al cutoff decisionale; report stratificato timeframe/orizzonte/label, senza inferire P&L.
- Hash canonico e flag autorizzativi disabilitati. Aggiunte regressioni in `tests/test_decision_feedback_cycle.py` (non eseguite).
- Nota tecnica: `docs/412_DECISION_FORECAST_OUTCOME_FEEDBACK_CONSOLIDATION.md`.
- Limite: tranche read-only, non ancora wiring automatico nel canonical shadow packet; integration follow-up rimane. Nessun test/runtime eseguito.
- Commit: 4b8b1f8 (modulo), 3744474 (regressioni), 234d9a0 (nota).
- Live/order/execution flags restano false.


## 2026-11-30 — A413: integrazione feedback ledger nel runtime shadow
- Bridge `decision_ledger_feedback_bridge.py` consuma i forecast/outcome dall'immutabile Forecast Ledger, filtrando instrument e cutoff e delegando causal linkage esplicito al compilatore A412.
- `runtime_shadow_cycle.py` ora assembla `decision_ledger_feedback` e lo espone nel packet runtime e nella perception locale. Il report è diagnostico/read-only: non alimenta tuning, ranking, risk o execution.
- Regressione statica aggiunta: `tests/test_decision_ledger_feedback_bridge.py` (non eseguita). Documentazione: `docs/413_DECISION_LEDGER_FEEDBACK_INTEGRATION.md`.
- Non sono stati eseguiti test/runtime. Flag execution/live restano false.
- Commit bridge: 91086f4; test: 48c682e; doc: 550f4e2; runtime wiring: 690194a.


## 2026-11-30 — A414: feedback coverage/maturity runtime metrics
- Aggiunto `decision_feedback_coverage.py`: aggrega copertura decision→forecast, riferimenti visibili, pending/blocked e outcome IDs, stratificando per decision type/instrument; hash canonico e flag non-operativi.
- Wiring nel packet e local-agent perception del runtime shadow. Metriche di completeness strutturale, non accuracy/calibration/P&L.
- Test statici: `tests/test_decision_feedback_coverage.py` (non eseguito); documento `docs/414_FEEDBACK_COVERAGE_AND_MATURITY_METRICS.md`.
- Commit: 3bfd5e2 (module), 3dd6b74 (tests), 42d52cf (doc), 1a6da47 (runtime wiring).
- Nessun test/runtime eseguito; live/execution flags false.


## 2026-11-30 — A415: outcome evaluation availability cutoff
- Hardening causale: outcome visibility richiede sia observed_at sia evaluated_at (se presente) entro cutoff. Un dato osservato in passato ma valutato/registrato dopo il cutoff non entra nella ricostruzione storica.
- Issue diagnostico `OUTCOME_EVALUATION_AFTER_CUTOFF`; regressione aggiunta, non eseguita.
- Commit: b0d9570 (compiler), 527fc59 (test).


## 2026-11-30 — A416: fail-closed feedback compilation
- Bridge A413 ora contiene eccezioni ValueError/TypeError/KeyError/OverflowError del compilatore, restituendo `COMPILATION_BLOCKED` senza propagare il guasto al ciclo orchestratore.
- Regresione statica aggiunta, non eseguita; doc `docs/416_FEEDBACK_BRIDGE_FAIL_CLOSED.md`.
- Commit: fc5ea0f (bridge), 51d0a02 (test), b2ceb95 (doc).


## 2026-11-30 — A417 Replay Research Diagnostics
- `replay_research_diagnostics.py` e wiring in `replay_lab.py`: aggregati descrittivi per tag espliciti (strumento/timeframe/metodologia/regime), count closed, net-R descrittivo, cost-source, provenance gaps e hash report.
- Missing tags restano UNSPECIFIED; non inferisce classificazioni. Selection/survivorship bias e assenza di validazione indipendente esplicitati. Learning/trading/execution false.
- Regressioni scritte, NOT RUN; niente replay/runtime/test eseguiti.


## 2026-11-30 — A418 Chronological Split Manifest
- Creato `chronological_research_split.py`: manifest esplicito di periodi cronologici, timezone-aware, non-overlap e embargo minimo; hash manifest.
- Manifest-only, non esegue replay né stabilisce validazione. Regression authored NOT RUN.


## 2026-11-30 — A419 Replay split wiring + source correction
- Corrected A417 replay-lab source serialization: literal escaped newline artifacts replaced with actual source line breaks.
- Optional chronological split manifest wired into replay batch: validates manifest status/period payload and assigns entry timestamp to exactly one period label/role, fail-closed when outside/ambiguous.
- Manifest included in input fingerprint and replay output packet. This remains metadata assignment scaffolding, not independently validated out-of-sample evaluation or candle partitioning.
- Regression contract/doc authored. NOT RUN; no runtime or replay execution.


## 2026-11-30 — A420 Paper Journal Integrity Diagnostics
- Nuovo auditor read-only `paper_journal_integrity.py` per audit strutturale del journal paper trade esistente: lifecycle event, stato OPEN/CLOSED, campi close, conteggio eventi e orphan.
- Hash report; fail/block su journal assente o schema/read error. Nessuna mutazione/exec authorization.
- Regression e documento authored NOT RUN.


## 2026-11-30 — A421 Runtime paper journal wiring
- A420 structural paper-journal integrity report wired into shadow-cycle packet, read-only at `settings.data_dir/paper_trades.sqlite`; absent journal represented `NOT_CONFIGURED`, no DB creation.
- Packet/hash integration and contract regression/document added. Tests/runtime NOT RUN; execution disabled.


## 2026-11-30 — A422 Paper state snapshot integration
- Nuovo snapshot read-only `paper_state_snapshot.py`: records e lifecycle events, open/closed counts, hash deterministico; SQL read failure BLOCKED.
- Snapshot cablato nel shadow runtime packet, assieme all'A420 journal integrity report. No repair, mutations, execution/live.
- Regression contract e doc authored. Tests/runtime NOT RUN.


## A423 — Paper State Reconciliation
A423 aggiunge `paper_state_reconciliation.py`, reconciler read-only deterministico di righe trade e lifecycle events: stato/versione/event count, sequenza, timestamp e payload OPENED/CLOSED, JSON evento e orphan events. Report per-trade, issue codes, hash e status CONSISTENT/INCONSISTENT/BLOCKED/NOT_CONFIGURED. Integrato nel runtime shadow packet. Nessuna repair/mutazione/autorizzazione. Test authored NOT RUN.


## A424 — Paper Portfolio Summary
A424 aggiunge `paper_portfolio_summary.py`: aggregazione descrittiva snapshot canonicale per instrument/side/status, trade counts, quantità aggregate journal e somme outcome-R descrittive per CLOSED, malformati e hash. Wiring runtime. Non è exposure broker, P&L, expectancy o performance validata. Test authored NOT RUN.


## A425 — Quantitative Regime & Feature Expansion
A425 realizza capacità quantitative operative: `quantitative_regime_classifier.py` classifica causal feature row in TRENDING/COMPRESSION/RANGE/TRANSITION/UNCLASSIFIED e descrive trend EMA, consensus momentum, RSI, directional efficiency, BB width, Z-score, ATR%. Integrato nei conditional scenario candidates. `features.py` aggiornato quant-features/0.4.0: ATR%, directional movement/DI/ADX, return 5/10/20 e Donchian 20/50 su finestre precedenti (shift 1). Test authored, NOT RUN; classificazioni/threshold heuristics non calibrate.


## A426 — Regime-aware Scenario Ranking
Scenario ranking engine riceve la classificazione quantitativa embedded nelle evidenze e applica adjustments trasparenti e limitati: support/conflict nel TRENDING, contestualizzazione breakout in COMPRESSION, cautela breakout in RANGE. Componenti e motivazioni esplicitate. Non probabilità o segnali; soglie non calibrate. Test authored NOT RUN.


## A427 — Quantitative Forecast Factor Fusion
- Forecast envelope outputs enriched with four-factor directional consensus, coverage and bounded score decomposition.
- Scenario ranking incorporates factor alignment bounded to +/-6 points, alongside existing transparent components.
- Regression contract `tests/test_a427_quantitative_factor_fusion_contract.py` added; not executed.
- No runtime, test, backtest or trading validation performed. Execution remains disabled.
- Commit sequence: forecast engine `5408049c7a74e8dce3c3410de78d6edfb7e605c`; ranking `b2bb491171280931f2b6f93059d8191c69263af8`; test `98daac490ac46aeb15ee4d3bfd78dd4806fe47d3`; technical doc `27d11f592709ca6bfed2edf18c082ff0fd7f76b9`.


## A428 — Integrated Opportunity Assessment Engine
- Implementato `opportunity_engine.py`: envelope causale, scoring bounded e decomposizione trasparente, conflitti, coverage/classification, selezione descrittiva per review Risk, fail-closed su blocker/lifecycle e cutoff.
- Inputs: conditional scenarios e optional evidence, forecast bundle, thesis, lifecycle, risk-context status. Future-dated bundle rejected.
- Output probability/expected_return null; no execution/live authorization. Heuristics uncalibrated.
- Contract tests and technical doc authored; NOT RUN. Nessun test/runtime/backtest effettuato.
- Commit: `27468c9de234c6651aa0530fa4f23d6d73d4e2d9`.


## A429 — Opportunity assessment shadow-cycle wiring
- `runtime_shadow_cycle.py` ora assembla A428 assessment dopo scenario ranking/lifecycle e prima della decision assessment, con bundle causali già composti: scenario, evidence, forecast, thesis e lifecycle.
- Opportunity assessment aggiunto al canonical runtime packet e local-agent perception. Advisory/diagnostic output: non modifica Decision Engine o Risk admission e non autorizza execution.
- Wiring commit: `66213d3b82070f1eaa4d1696e0f3cc59441ae582`. Test/runtime NOT RUN.


## A430 — Opportunity/Decision consistency bridge
- Read-only bridge confronta la shortlist Opportunity con lo scenario selezionato dal Decision Engine; identifica cutoff mismatch, scenario mismatch, blocker, conflicts e classificazioni non-reviewable.
- Exposed nel runtime packet e local-agent perception. Non altera Decision, Risk admission o autorizzazione.
- Contract tests authored NOT RUN. Nessun test/runtime/backtest effettuato.
- Implementazione reapplicata e consolidata sul tree corrente dopo aver rilevato che il commit A431 precedente era basato su tree stale e non preservava A430. Il branch è stato ripristinato con il tree corrente come base.


## A431 — Cross-instrument Opportunity Universe Comparison
- Added comparison utility accepting PIT-cutoff-aligned opportunity assessment bundles, descriptive rank, review-candidate cap, optional caller-supplied correlation matrix and deferral of later candidates when absolute correlation is at least 0.85.
- Missing correlations remain UNKNOWN; comparison is shortlist-only, not portfolio risk approval or sizing. Module is available for future multi-symbol orchestration; not yet wired to single-symbol shadow cycle.
- Contract tests authored NOT RUN. No runtime/test/backtest executed.
- Commit: `69251e0e6bc565157a1879d485472a8a72b3a8a0`.


## A430 — Guard-aware opportunity/decision reconciliation
- Spostata la reconciliation Opportunity ↔ Decision nel runtime shadow dopo `apply_shadow_abstention_guard`: il bridge confronta ora la decisione guardata/abstained, non solo il pre-guard candidate.
- Questo resta diagnostico read-only e non altera risk gate, disposition o execution.
- Commit: `84fbe325c11910e95b02501b3ae6d57b61e7a0a8`. Nessun test/runtime eseguito.


## A431 — Opportunity lifecycle foundation
- Added deterministic lifecycle state graph with controlled transitions, timezone-aware cutoff, optional linked previous-transition hash, hash integrity validation, chain continuity diagnostics, and future-transition rejection in historical reconstruction.
- Append-only-ready contract but no storage/runtime integration yet. Test suite authored NOT RUN.
- Commit: `2b73ef0822923a8f3e83057ec3dc98c26ec4227c`; integrity hardening commit `b0dec42c647c1fdac87499499be3f8a84e180870`.


## A432 — Persistent Opportunity History
Opportunity observations and stable IDs are now persisted append-only in a dedicated local history root and cutoff-projected into the shadow-cycle packet. Runtime writes immutable assessment observations plus state-transition events, idempotent by instrument/scenario/direction/cutoff, with failure telemetry and execution flags false. Tests authored, NOT RUN.


## 2026-12-02 — A394 Multi-Asset Intelligence
- Creato `multi_asset_intelligence.py`: composizione del correlation-risk engine e dell'opportunity-universe comparison su cutoff comune, serie di rendimenti esplicite e stop-risk amounts forniti dal chiamante.
- Produce matrice simmetrica, coppie concentrate e shortlist review-only. Correlazione sconosciuta/insufficiente o assessment fuori cutoff comportano deferimento della shortlist, non assunzione di correlazione zero.
- Test e contratto aggiunti; NOT RUN. Nessun feed multi-asset autonomo, sizing o allocazione.

## A395–A396 — Multi-Asset wiring e CLI
- Collegato il motore multi-asset al batch multi-instrument review; l'output aggregato espone correlazioni, shortlist e stato di completezza.
- Correlation evidence incompleta aumenta lo stato complessivo a LIMITED. La CLI batch accetta `multi_asset_inputs`.
- Test di integrazione aggiunti; NOT RUN.

## A397 — Append-only Order Intent Event Store
- Creato `order_intent_store.py`: journal SQLite append-only, snapshot completi per evento, versionamento ottimistico, hash chain, trigger anti UPDATE/DELETE, transizioni consentite dal lifecycle esistente.
- Proiezione e riconciliazione storica as-of tramite prefisso eventi; validazione hash e integrità di ogni snapshot.
- Test authored NOT RUN. Gli stati PAPER sono etichette amministrative, non fill broker verificati.

## A398–A400 — Integrazione e hardening Order Intent
- Integrato il journal SQLite nel ciclo operativo singolo e nel batch multi-strumento; supporto anche alla lettura del precedente registro JSON.
- Hardening di sequenza, hash, timestamp evento/snapshot e history malformata.
- Test di persistenza, version conflict, transizioni, cutoff storico e integrità authored NOT RUN.

## A401 — Normalizzazione cutoff multi-asset
- Le assessment con rappresentazioni timezone diverse ma stesso istante vengono normalizzate prima della comparazione cross-instrument.
- Test contract authored NOT RUN.

## A402–A403 — Decision-to-Order Coordination
- Creato `decision_order_intent_coordinator.py`: collega Decision Lifecycle, consistency bridge Opportunity/Decision e Order Intent Event Store.
- Ammette solo decision lifecycle OPEN/REVISED; decisioni deferred/cancelled/closed non generano nuove bozze. Verifica continuità strumento/scenario e cutoff.
- Creazione DRAFT persistita con retry idempotente per intent ID; timestamp normalizzati prima del bridge legacy.
- Test authored NOT RUN. Nessun sizing automatico o broker execution.

## A404–A405 — Order Management CLI e packaging
- Aggiunta `order_intent_cli.py` con comandi init, transition, show, verify, reconcile e book.
- Registrate in `pyproject.toml` le CLI `miat-operational-review`, `miat-multi-review` e `miat-order-intents`; documenti aggiornati con i comandi installabili.
- Test CLI authored NOT RUN. Nessun test, installazione, runtime o backtest eseguito in questa sessione.

### Stato e limiti della sessione
- HEAD finale: `b754edc3d7a459c2b4ddcb4a261bf7c17d40f545`.
- Tutti i commit elencati sono stati pubblicati e verificati su `main`.
- Codice e test sono stati scritti via repository remoto; non è stato disponibile il runtime Windows locale. Nessuna suite pytest è stata eseguita.
- Il multi-asset engine consuma rendimenti e stop-risk esplicitamente forniti: non acquisisce autonomamente feed, non calcola esposizione broker completa e non è un portfolio allocator.
- L'Order Intent Event Store persiste lifecycle amministrativi; PAPER states non provano fill, execution o broker state.
- Decision-to-Order coordinator crea solo DRAFT. No live trading, broker submission o MT5 order routing.

### Prossime priorità tecniche
1. Integrare i nuovi flussi multi-asset con output reali del runtime shadow, senza input duplicati/manuali e mantenendo PIT provenance per ogni serie.
2. Completare il portfolio engine con esposizioni effettive, currency/contract normalization, pending intent exposure e stress multi-asset.
3. Collegare decision lifecycle, forecast outcome e decision memory alla revisione/invalidazione delle opportunità.
4. Implementare simulazione paper end-to-end con fill model esplicito, costi, partial fills, rejection e recovery; nessun broker live.
5. Validare in locale installazione CLI, migrazioni SQLite, test e replay causali prima di dichiarare avanzamento percentuale verificato.


## A406 — Order Journal Identity Binding
- Rafforzato `order_intent_store.py`: la proiezione verifica che la chiave intent_id della riga SQLite coincida con l'identità nello snapshot e nell'event ID, oltre a sequence/version/status/hash.
- Aggiunta regressione per manipolazione della colonna intent_id; test authored NOT RUN.
- Commit: `38c615750e16d54de3b8b0135565c72b482cc977`.
- HEAD: `38c615750e16d54de3b8b0135565c72b482cc977`.


## A407 — Deterministic Paper Entry Execution Engine (2 dicembre 2026)
- Creato paper_execution_engine.py, collegato al journal OrderIntentEventStore: il simulatore consuma soltanto ordini visibili al cutoff di apertura barra e impedisce look-ahead da ordini accodati dentro la barra.
- Modelli entry MARKET/LIMIT/STOP/STOP-LIMIT, gestione dei gap, vincolo limite, rifiuto dei casi stop-limit con percorso intrabar non identificabile, spread, slippage bps e commissione per unità.
- Capacità eseguibile esplicita per barra: niente conversione di tick_volume in liquidità. Allocazione deterministica per created_at/intent_id, partial fill e completamento su barre successive.
- Nuovo journal SQLite append-only con hash chain, trigger anti UPDATE/DELETE, idempotenza per intent/bar/evento, fingerprint OHLC/liquidità e recovery journal-first per riallineare il lifecycle dopo un'interruzione.
- CLI registrata: miat-paper-execution process-bar e verify.
- Test authored: market costs/idempotency, multi-bar partial fill, limit/stop gap, stop-limit ambiguous path, as-of cutoff, expiry, malformed OHLC/liquidity, interrupted transition recovery e journal tampering. NOT RUN.
- Limiti: entry simulation only; non ancora gestione stop/target delle posizioni, uscite parziali, PnL, conversione valuta, margine, sizing o risk approval; nessun MT5/broker/live.
- Commit A407: registrato dopo pubblicazione. Runtime Windows e pytest non disponibili in questa sessione.


### A408 — Chiusura tecnica e copertura dati
- Resa obbligatoria la qualità/freschezza esplicita per specifiche contratto, mark, snapshot posizioni e snapshot pending broker; una mancata dichiarazione non viene convertita in VALID/FRESH.
- Verificato orders_count del broker pending snapshot contro la lunghezza effettiva della lista.
- Ogni record di esposizione include lineage del mark e della contract spec; i record paper includono gli hash degli eventi ENTRY_FILL.
- Ordini review-only DRAFT/REVIEWED non richiedono inutilmente un fill journal; il journal è richiesto quando esistono stati paper che possono avere acceptance/fill.
- Test negativi aggiuntivi per portafoglio vuoto senza copertura, snapshot parziali, conteggi broker incoerenti, qualità non esplicita e modelli non supportati.


## A408 — Contract- and Currency-Normalized Portfolio Exposure (2 dicembre 2026)
- Nuovo modulo portfolio_contract_exposure.py: aggregazione quantitativa read-only delle esposizioni aperte, dei fill paper e dei residui pending, con modelli espliciti FOREX (base/quote) e LINEAR_CFD (quote notional). Non viene dedotto il contract model dal nome del simbolo.
- Le esposizioni sono firmate e lorde per valuta; conversione in account currency soltanto con FX snapshots diretti/inversi freschi, validi e provenienti da source/snapshot ID espliciti. Coppie ambigue, valute invalide, tassi mancanti/stale e modelli non supportati bloccano.
- Open positions: richiede snapshot SUCCESS/COMPLETE, conteggio coerente, qualità/freschezza esplicite, timestamp, source e snapshot ID; in alternativa open_positions_verified_absent esplicito. La lista vuota non prova assenza.
- MIATS paper orders: OrderIntentEventStore reconcile al cutoff più PaperExecutionJournal hash-chain. I fill ENTRY_FILL validati sono contabilizzati come posizione aperta; solo il residuo non eseguito è pending. PAPER_PARTIAL non viene contato due volte. Stati PAPER_OPEN/PARTIAL/FILLED richiedono acceptance durevole e fill coerenti per lato, strumento, quantità residua e costi. PAPER_CLOSED blocca finché manca il ledger delle exit.
- Gli ordini in DRAFT/REVIEWED non richiedono un fill journal non ancora necessario. Gli stati paper lo richiedono. I pending broker sono un evidence source separato: snapshot completo/fresco con orders_count coerente e remaining_quantity/provenance oppure attestazione esplicita di assenza.
- Ogni record mantiene mark_snapshot_id e contract_spec_snapshot_id; i record paper mantengono gli hash dei singoli eventi ENTRY_FILL. Output include open/pending/combined net e gross e evidence_coverage per posizioni, ordini paper e pending broker.
- Integrato in multi_asset_intelligence.py e multi_instrument_operational_review.py tramite multi_asset_inputs.portfolio_contract_inputs. Correlation completeness e portfolio completeness restano separate; se una manca la shortlist cross-asset viene deferita e il batch passa a LIMITED.
- Test authored: 18 test unitari + 2 di integrazione. NOT RUN. Non è stato eseguito un runtime Windows in questa sessione.
- Limiti: non è stop-risk, margin, VaR, PnL o sizing. Supporta solo FOREX e LINEAR_CFD; no FX triangulation, inverse/quanto, options/futures Greeks, margin models, MT5 routing o live trading.


### A407 follow-up — Recovery end-to-end degli acceptance boundary
- Il recovery ora cerca ORDER_ACCEPTED nell'intero journal dell'intent, non solo nella barra corrente: un crash dopo l'append non produce una seconda accettazione anche se il retry parte dalla barra successiva.
- Il timestamp di PAPER_OPEN recuperato resta quello originario dell'evento ORDER_ACCEPTED, non viene spostato alla barra di recovery.
- Gestiti anche i confini ORDER_ACCEPTED→PAPER_OPEN e PAPER_OPEN→ENTRY_FILL; cambio di policy costi a metà intent o eventi lifecycle successivi al cutoff bloccano il replay.
- Suite paper execution: 15 test authored, NOT RUN.

## 2026-12-02 — Verifica integrità repository e regressioni A407/A408
- Obiettivo: riprendere dal prompt storico, verificare `main`, controllare le capacità A407/A408 ed eseguire verifiche Windows.
- Stato iniziale: clone pulito di `main`; HEAD `4c8117dbe28a74cb2b723e9c5d58befafa474c04` (A407 recovery hardening), con A408 e paper entry commits nella storia immediata.
- Attività: riparate sequenze `\\n` letterali e stringhe invalide che impedivano il parsing di 11 file Python; corretto il controllo della cost policy accettata sulle barre successive; distinto nel portfolio reconciliation acceptance assente/duplicata; corretto replay causale per validazione decimale e duplicate setup; allineati fixture/assertion ai contratti.
- Documentazione: aggiunta `docs/MIATS_CAPABILITY_STATUS_2026-12-02.md` con matrice, limiti e prossima tranche.
- Verifiche: parsing AST di `src/` e `tests/` senza errori; suite focalizzata paper/exposure/multi-asset/order intent/replay/forecast/macro/runtime audit: 110 PASS.
- Suite completa: `PYTHONPATH=src python -m pytest -q` su Windows/Python 3.11: 1555 PASS, 133 FAIL, 4 ERROR. I fallimenti sono distribuiti su CLI, rischio, data/features, forecast, persistence e lock/temp file Windows; gate di rilascio non superato.
- Ruff non disponibile (`No module named ruff`). Nessun MT5, feed, backtest storico o live utilizzato.
- Stato finale: A407/A408 già presenti e integrati in parte; il paper lifecycle non include ancora uscite/posizioni/PnL completi. Percentuale complessiva non assegnata: mancano pesi e acceptance gates e la suite completa fallisce.
- Prossima azione: integrare fill → position → exit → PnL → reconciliation; classificare e risolvere i regressions completi prima di dichiarare una percentuale verificabile.

### Follow-up — Stabilità SQLite/Windows e CLI provenance
- Corretto `CandidateStore` per chiudere ogni connessione SQLite anche dopo eccezioni; il context manager built-in della connessione effettua commit/rollback ma non garantisce il close.
- Corretto il lock Windows per inizializzare il byte lock senza leggere il byte mentre è già bloccato; implementato l'handler `cmd_verify_pipeline_provenance` già registrato dalla CLI.
- Serializzati i path del report sync in forma POSIX stabile; aggiornati due source-contract test macro non allineati alla chiamata as-of e ai nomi correnti.
- Test candidate/lock/provenance/CLI: 77 PASS. Full suite aggiornata: 1577 PASS, 111 FAIL, 4 ERROR. Restano gate globali non superati.

## Paper exit lifecycle — protective exits, partial close e exposure reconciliation (2 dicembre 2026)
- Esteso il journal paper hash-chained con `EXIT_FILL`; il simulatore processa posizioni solo da barre successive ai fill d'ingresso, applica spread/slippage/commissioni e capacità esplicita, supporta chiusure parziali e registra PnL netto nativo (prezzo × quantità, senza contract multiplier/FX).
- Stop-loss esplicito in `metadata.protective_stop_price`, distinto dal `stop_price` usato come trigger dell'ordine; `target_price` resta il target. Gap eseguito all'apertura; doppio touch intrabar stop/target differito come percorso non identificabile.
- Transizione a `PAPER_CLOSED` al completamento della chiusura e recupero journal-first dell'interruzione tra `EXIT_FILL` e aggiornamento Order Intent.
- `portfolio_contract_exposure` sottrae i fill d'uscita dai fill d'ingresso, valida quantità/provenienza e ammette `PAPER_CLOSED` solo se il journal prova chiusura integrale. L'esposizione aperta residua è calcolata sui fill ancora aperti.
- Test Windows mirati paper execution + portfolio exposure: 37 PASS. Full suite: 1582 passed, 111 failed, 4 errors; nessun test paper/exposure della tranche fallisce.
- Limiti: niente PnL con contract size/tick value o conversione account currency, nessuna uscita manuale/market, nessuna gestione trailing/modify, e nessun collegamento ancora dai realized outcomes ai report di performance. Nessun broker/live.
## 2026-12-02 — Report performance paper, lifecycle residui e stabilità SQLite

- Aggiunto report read-only as-of sui journal Order Intent ed Execution: posizioni aperte, chiusure, PnL netto nativo e metriche per strumento/lato, con lineage hash e cutoff verificato. Il report dichiara esplicitamente che l'unità prezzo×quantità non è PnL monetario, R o prova di edge.
- Gestita la cancellazione del residuo non eseguito quando una posizione derivante da fill parziale viene chiusa da stop/target; il recovery completa la transizione anche dopo interruzione tra EXIT_FILL e aggiornamento Order Intent. Riconciliazione exposure a zero verificata.
- Corretto il lifecycle SQLite per chiudere deterministamente connessioni di paper trade, Order Intent ed execution; l'audit journal chiude la connessione read-only. Corretto test timezone con valori realmente fuori ordine dopo normalizzazione UTC.
- Gate ponderati documentati in `docs/MIATS_ACCEPTANCE_GATES.md`: 43,95% provvisorio invariato; nessun credito aumentato senza nuova evidenza di acceptance.
- Corretti anche `cost_model` (conversione valori chiamava `_d` senza nome richiesto), fixture runtime che mutavano direttamente `Settings` frozen e il ledger risk review che scriveva `\\n` letterale anziché newline. Il ledger ora rifiuta anche `bool` come sequence e valida il timestamp ricostruito.
- Suite mirata Windows paper/order-intent/exposure/metrics: 61 PASS; regressioni cost-model/runtime/audit: 27 PASS. Full suite: 1613 PASS, 87 FAIL, 0 ERROR (baseline di questa sessione 1589/111/4). I regressions restanti sono distribuiti e in gran parte richiedono classificazione per contratto/fixture.
- Nessun feed live, broker, backtest storico o trading reale coinvolto. Prossimo lavoro: cluster di fallimenti full-suite con root cause e integrazione outcomes/rischio solo quando input contract è completo.

## Tranche — regressioni MIATS e suite completa verde (2 dicembre 2026)

- Corretti errori di contratto e cutoff in forecast/decision review, riferimenti di memoria decisionale, ranking lifecycle, trigger monitor, macro revision ledger e canonicalizzazione del risk audit.
- Corretto un bug reale nel replay idempotente della history opportunità: retry allo stesso cutoff usa il predecessor strettamente precedente, così observation e transizione immutabili sono ripetibili senza collisioni.
- Corretto il grafo macro BLS per consentire dipendenze su mesi precedenti, garantendo che nessuna dipendenza sia futura e che il mese della feature sia presente tra le dipendenze.
- Riallineati i test legacy ai contratti esistenti: OHLC bar completate al cutoff, replay evidence payload e semantica dei confini episode, schemi versionati e gate che richiede lo scenario selezionato. Nessuna guardia di sicurezza è stata allentata.
- Suite completa Windows/Python 3.11 (`PYTHONPATH=src python -m pytest -q`): **1700 PASS, 0 FAIL, 0 ERROR**; due FutureWarning pandas provengono da fixture test.
- Gate aggiornati in `docs/MIATS_ACCEPTANCE_GATES.md`: 51,75% (da 43,95%) perché i gate data/PIT, core Market Intelligence e scenario/forecast/decision soddisfano ora i criteri TESTED. Restano necessari replay storico rappresentativo, feed/MT5, PDF di metodologia localmente importati, risk portfolio end-to-end e PnL normalizzato.
- Nessun feed live, broker, replay storico o trading reale utilizzato. Nessun routing live.

## Tranche — valutazione paper in valuta conto (2 dicembre 2026)

- Esteso il report paper con `realized_legs` separati per ciascun EXIT_FILL, mantenendo timestamp e hash di provenienza per convertire PnL parziali al relativo momento.
- Aggiunta `value_paper_performance`: richiede spec strumento esplicite (spec_id, source, timestamp, currency, PnL multiplier e qualità) e snapshot FX con base/quote/rate/timestamp/source/id. Ogni leg passa attraverso il contratto FX già esistente con cutoff e max age.
- Il CLI `miat-paper-execution performance` accetta facoltativamente `--valuation-input-json`, `--max-fx-age-seconds` e `--max-spec-age-seconds`. Se una trade non è valutabile il pacchetto monetario è BLOCKED e non pubblica aggregati account-currency parziali; il report nativo resta disponibile.
- Limiti: input spec e FX sono forniti dall'operatore e non verificati automaticamente contro il broker; commissioni sono considerate nella stessa unità PnL nativa e il modulo dichiara che commissioni in valuta diversa richiedono un ledger costi separato; nessun denominatore R.
- Test report mirati: **8 PASS**. Suite completa: **1703 PASS, 0 FAIL, 0 ERROR**; due FutureWarning pandas nelle fixture preflight. Weighted progress resta 51,75% perché mancano R verificato, feedback outcomes riconciliato e validazione della fonte degli input.
- No live/broker.

### Follow-up — R paper per trade (2 dicembre 2026)
- Il report conserva i price-risk legs di ogni entry fill quando il journal Order Intent dichiara un `metadata.protective_stop_price` esplicito, poi calcola il denominatore rischio in valuta conto usando i tassi FX validi al timestamp di ingresso. Le metriche R sono aggregate separatamente per strumento/lato; nessun mixing cross-instrument.
- Stop mancante/geometria invalida o FX d'ingresso non valido blocca la sola metrica R, non la PnL monetaria; le metriche restano descrittive. Il denominatore è gross stop-distance risk, mentre il numeratore netto include costi in unità native convertiti tramite multiplier: non sostituisce un risk model completo né prova edge.
- Suite completa: **1704 PASS, 0 FAIL, 0 ERROR**; test paper performance 9 PASS. Weighted progress resta 51,75% in attesa di riconciliazione outcomes e validazione delle fonti di spec/FX.

## Tranche — candidate risk runtime JSON integration (2 dicembre 2026)

- Risolto un mismatch end-to-end: la CLI passava JSON mapping al `run_candidate_risk_review`, che richiede snapshot/policy typed; quindi un bundle CLI non poteva essere ammesso dal validator. Aggiunto schema wrapper `runtime-candidate-risk-input/0.1.0` con riferimenti relativi a snapshot package hash-verificato e risk controls espliciti.
- Il loader ricostruisce AccountSnapshot, InstrumentRiskSnapshot, OpenPositionExposureSnapshot, RiskPolicy, TradeProposal e PortfolioExposurePolicy; ripete le validazioni account scope, instrument e cutoff. JSON duplicato/non standard, snapshot invalidi/futuri e optional controls non supportati sono rifiutati.
- Errore di load ora rimane nel runtime packet come gate candidate-risk BLOCKED invece di interrompere l'intera review shadow.
- Test loader/ciclo: 45 PASS. Suite completa: **1708 PASS, 0 FAIL, 0 ERROR**; due FutureWarning fixture.
- Weighted score invariato a 51,75%: il gate risk resta PARTIAL perché mancano typed loader per controlli opzionali e input/policy operatore; il risk bridge richiede account-state, daily loss, drawdown, transaction cost, aggregate stop risk, projected margin, risk profile, circuit breaker e reference store. Requisiti esplicitati in `docs/RUNTIME_CANDIDATE_RISK_INPUT.md`; nessuna guardia allentata.
- L'utente ha scelto di proseguire senza i PDF del corpus per ora. Nessun feed live, broker routing o live trading.

## Tranche — risk, paper lineage e candidate margin evidence (2 dicembre 2026)

- Commit `0eeb0a76`: aggregate stop-risk include BUY/SELL LIMIT pendenti con entry, stop protettivo, quantità residua e tick-loss. Coerenza temporale numerica su snapshot; tipi non supportati bloccati.
- Commit `45e6f88d`: outcome paper mantiene decision_id/scenario_id; stop protettivo annidato nei metadati standard del bridge contribuisce al denominatore R, senza inferire stop da trigger d'ingresso.
- Commit `a9421665`: margin estimate versionata, provenance/cutoff/identità/quantità candidata vincolati; wrapper runtime 0.2.0. Fonte broker e formula restano da verificare indipendentemente.
- Test full-suite Windows/Python 3.11: **1730 PASS, 0 FAIL, 0 ERROR**; due FutureWarning pandas nelle fixture. Gate ponderato resta **51,75%** perché nessuna di queste tranche produce fonte/replay operativa rappresentativa.
- Nessun live, broker routing o PDF importato. Prossima dipendenza: integrare evidenze osservabili dei tre indicatori nel packet senza chiudere/bypassare il gate metodologico pre-adapter.

## Tranche — wiring provider-neutral delle evidenze indicatori (2 dicembre 2026)

- A353 è ora collegato al runner shadow con input locale `--indicator-evidence-json`; runtime packet conserva osservazioni raw e validation hash, con cutoff, symbol, timeframe e barra chiusa.
- La copertura è solo REVIEW_ONLY/INCOMPLETE/BLOCKED. Nessuna interpretazione proprietaria o influenza su scenario, decisione, risk o execution. `docs/17` §32.4 resta bloccante per adapter e parity.
- Test dedicati wrapper e CLI: **6 pass**; gruppo indicatore/CLI: **79 pass**; full Windows/Python 3.11 suite: **1736 PASS, 0 FAIL, 0 ERROR**. Due FutureWarning pandas nelle fixture preflight. Weighted progress resta 51,75%; nessuna evidenza reale TradingView/importata è stata usata.

## Tranche — replay cronologico isolato per split (2 dicembre 2026)

- Replay Lab 0.5 verifica hash del manifest e binding esatto a fingerprint dataset di setups/candele/metadata. Ruoli ammessi: TRAIN e TEST obbligatori, VALIDATION opzionale.
- La simulazione di ogni setup termina al confine del periodo assegnato; le candele successive sono escluse. Metriche per ruolo restano separate e `validation_claim` è NOT_ESTABLISHED.
- Regressioni leakage e tamper/mismatch manifest aggiunte. Focused: **15 PASS**; full Windows/Python 3.11: **1738 PASS, 0 FAIL, 0 ERROR**, due FutureWarning fixture. Progress ponderato invariato a 51,75%; nessun dataset storico rappresentativo/OOS è stato eseguito.

## Tranche — CLI riproducibile per Replay Lab (2 dicembre 2026)

- Aggiunto `miat-replay-lab`, con input strict JSON per setup, candele, metadata dataset e manifest split opzionale; report scritto atomicamente e hashato.
- Il workflow CLI è testato end-to-end su fixture train/test e rifiuta JSON con chiavi duplicate. Focused replay/CLI: **17 PASS**; full suite **1740 PASS, 0 FAIL, 0 ERROR**; due FutureWarning fixture.
- Gate replay passa da PARTIAL a INTEGRATED secondo le soglie documentate; progress ponderato **54,15%**. Nessun dataset storico rappresentativo o cost model broker-verified disponibile; live resta disabilitato.

## Tranche — feedback degli esiti paper collegato a Decision Memory (2 dicembre 2026)

- Nuovo bridge read-only nel runtime packet persistito e nella perception advisory: collega paper fill → `decision_id`/`scenario_id` immutabili, con cutoff, hash report, identità strumento e scenario esatti obbligatori. Valuation è un input opzionale con hash e source report hash corrispondenti.
- Separati PnL nativo, PnL conto e R; niente match nearest-time, apprendimento, mutazione delle decisioni o cambi policy. CLI shadow accetta `--paper-valuation-input-json` e packet/perception espongono il bridge.
- Scoring ricalcolato secondo le regole pubblicate: replay INTEGRATED 4.40; performance PARTIAL 1.25 (la precedente tabella usava erroneamente 2.50); totale corretto **52,90%**.
- Revisione finale ha rilevato e corretto il mancato inserimento del bridge nel packet persistito. Aggiunto riepilogo per strumento, senza pooling tra valute e senza media R se il gruppo è incompleto. Test mirati aggiornati: **62 PASS**; suite completa: **1749 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas. Nessuna prova rappresentativa di cicli paper o fonte broker.

## Tranche — audit integrità manifest corpus PDF (2 dicembre 2026)

- `pdf_corpus_coverage_audit` ora valida digest canonico SHA-256, JSON stretto senza chiavi duplicate/non-finite, status counts, hash/ID documenti e coerenza dei conteggi pagine con le righe page-level.
- Aggiunto comando `miat pdf-corpus-audit` con report JSON opzionale su file. Test mirati PDF/CLI: **77 PASS**; suite completa **1752 PASS, 0 FAIL, 0 ERROR**, due FutureWarning fixture.
- Nessun documento PDF è presente o è stato ingerito; il gate Knowledge rimane PARTIAL e il progresso ponderato resta **52,90%**.

## Tranche — comando locale batch-ingestion PDF (2 dicembre 2026)

- Aggiunto `miat-ingest-pdf-corpus` per collegare directory PDF al pipeline offline manifest/chunks/OCR queue; batch vuoti o con pagine OCR/unreadable vengono segnalati come incompleti con exit code distinto.
- Test CLI end-to-end con `PdfReader` simulato e verifica successiva del manifest: test PDF mirati **11 PASS**; full suite **1753 PASS, 0 FAIL, 0 ERROR**. Due FutureWarning pandas nelle fixture preflight.
- Il pacchetto opzionale `pypdf` non è installato e i PDF non sono disponibili; non è stata verificata l’estrazione reale. Gate Knowledge e score restano invariati a **52,90%**.

## Tranche — ricerca citata su chunks PDF ingestiti (2 dicembre 2026)

- Aggiunto `miat-search-pdf-corpus` che usa direttamente `chunks.jsonl` prodotto da `miat-ingest-pdf-corpus`; i risultati riportano SHA-256 e pagine e mantengono lo stato `UNREVIEWED`.
- Verificato end-to-end su reader sintetico: ingestione → chunk → ricerca → citation. Test mirati PDF/retrieval **9 PASS**; full suite **1754 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas.
- PDF reali, OCR e revisione delle fonti non sono ancora disponibili; knowledge resta PARTIAL.

## Audit scoring — integrazione outcome paper (2 dicembre 2026)

- La revisione del gate Performance ha verificato che esiti chiusi sono già persistiti nel journal paper append-only hash-chain, separato dalla Decision Memory immutabile.
- Il runtime ora verifica report/valuation, cutoff e lineage ID esatti e produce analytics per strumento senza aggregare valute o R incompleti. Il gate passa da PARTIAL a INTEGRATED (55%); score totale aggiornato a **54,40%**.
- La mancanza di paper runs source-backed rappresentativi impedisce il livello TESTED/OPERATIONAL. Nessun risultato finanziario o validazione strategica viene inferito dalla copertura dei test.

## 2026-12-02 — Riserva sequenziale del margine proiettato

- Integrato il projected margin nel risk review della shortlist runtime. Le policy di margine vengono conservate nei packet candidati; il ponte aggrega le stime solo quando identità snapshot, valuta, baseline di margine, source, calculation basis, arithmetic e soglie coincidono.
- Le stime sono riservate in ordine shortlist insieme allo stop-risk. Se il margine cumulativo viola il minimo free-margin o il minimum margin level, il candidato viene bloccato e non riserva stop-risk né margine. Evidenza incompleta/incoerente fallisce chiusa. Nessun ordine o autorizzazione live.
- Test mirati portfolio/runtime: 31 PASS. Full suite Windows/Python 3.11: 1777 PASS, 0 FAIL, 0 ERROR; due FutureWarning pandas nelle fixture.
- Punteggio ponderato invariato a 58,00%: l'evidenza è caller-supplied e non autenticata, daily-loss non riservata sull'intero paniere e assente un run source-backed rappresentativo. Rimangono altri gate parziali e l'accettazione operativa.

## 2026-12-02 — Riserva sequenziale daily-loss

- Conservata la policy daily-loss nei packet candidate risk e integrato il review nel runtime shortlist. Se configurato per almeno un candidato selezionato, ogni candidato selezionato deve presentare review pass e stessa sessione UTC, baseline/current snapshot, equity, valuta e policy.
- Ricostruita la perdita corrente da baseline e current equity; lo stop-risk collegato allo sizing viene prenotato in sequenza contro il limite minore tra fraction e importo assoluto. Una proposta bloccata non consuma il budget daily-loss, stop-risk o margine.
- Test mirati portfolio/runtime: 33 PASS. Full suite Windows/Python 3.11: 1779 PASS, 0 FAIL, 0 ERROR; due FutureWarning pandas nelle fixture.
- Score ponderato invariato a 58,00%: l'input rimane non autenticato e non esiste ancora un run source-backed rappresentativo. Nessuna autorizzazione o esecuzione live.

## 2026-12-02 — Hardening grounding retrospettivo NO-TRADE

- Allineati il journal counterfactual e la matrice multi-metodologia: outcome diversi da `NOT_TESTABLE` richiedono rule-card ID, evidence refs univoci e observations non vuote. L'assenza di prove non può essere etichettata `SUPPORTED`/`MIXED`/`INVALIDATED`.
- Test mirati NO-TRADE/methodology: 15 PASS. Full suite Windows/Python 3.11: 1782 PASS, 0 FAIL, 0 ERROR; due FutureWarning pandas nelle fixture.
- La modifica corregge un'incoerenza contrattuale, non autentica i riferimenti né deduce automaticamente missed opportunity da dati di mercato. Score invariato 58,00%; nessuna modifica alle regole o al trading live.

## 2026-12-02 — Correzione scoring Performance su evidenza test

- Verificato che la soglia pubblicata `TESTED` richiede contract e negative-path test passati; il run source-backed rappresentativo appartiene alla soglia `OPERATIONAL`. Il gate Performance aveva erroneamente richiesto quel run per superare `INTEGRATED`.
- Focused paper execution/performance/feedback: 41 PASS per PIT valuation, FX/currency separation, R completeness, link decision/scenario, hash/tamper/duplicate/cutoff. Full suite: 1782 PASS, 0 FAIL, 0 ERROR; due warning pandas fixture.
- Performance passa a TESTED (75%), totale ponderato **59,00%**. Nessun credito OPERATIONAL, nessuna affermazione di edge o readiness a trading; mancano paper run source-backed e validazione costi/spec indipendente.

## 2026-12-02 — Incident lifecycle del runtime batch

- Integrato `runtime_incident_ledger` nel `runtime-shadow-batch`: cicli simbolo falliti aprono incidenti persistenti hash-chained; resume dello stesso batch è idempotente; un successivo ciclo completato risolve l'incidente. Veto di rischio non è classificato come incidente di infrastruttura.
- Aggiunto `runtime-incidents verify` per hash-chain e active incidents; runbook aggiornato. Focused ops/CLI: 11 PASS; full suite Windows/Python 3.11: 1786 PASS, 0 FAIL, 0 ERROR; due FutureWarning pandas fixture.
- Runtime Operations resta PARTIAL, score 59,00%: mancano scheduling/runner periodico e alert delivery esterna; nessun task scheduler installato o lanciato.

## 2026-12-02 — Gate Risk e Replay avanzati a TESTED

- Eseguito il gruppo mirato congiunto risk/replay: **102 PASS**. Copre snapshot e provenance cutoff-bound, stop-risk candidato/portfolio, pending LIMIT, prenotazioni cumulative di margine e daily-loss, veto fail-closed, replay PIT, fingerprint dataset, costi, split cronologici, freshness preflight, report immutabili e diagnostica held-out.
- Applicando la scala già pubblicata, contratti e test negativi passati corrispondono a TESTED; l'assenza di fonti/dataset reali resta il requisito OPERATIONAL. Risk e Replay avanzano da INTEGRATED a TESTED: score **63,00%**.
- Non sono stati verificati indipendentemente i dati del conto o i costi broker, non sono supportati pending non-LIMIT e non è stato eseguito un replay storico rappresentativo. La suite completa più recente sul codice invariato: **1786 PASS, 0 FAIL, 0 ERROR**; la tranche odierna aggiorna solo stato e documentazione.

## 2026-12-02 — Ingestion e retrieval Knowledge avanzati a TESTED

- Eseguito il gruppo PDF/knowledge: **28 PASS**. Copre registry, ingestione, OCR queue, copertura e integrità del manifest, indicizzazione locale per pagina, citazioni con hash documento e retrieval cutoff-aware.
- Un fixture PDF sintetico percorre estrazione → manifest/chunk → ricerca → citazione pagina/hash; contenuti non revisionati restano `UNREVIEWED`. Negative path include pagine OCR mancanti, manifest alterati/incompleti, hash duplicati, provenienza mancante e contenuto futuro/non disponibile al cutoff.
- Knowledge source ingestion passa da PARTIAL a TESTED e il punteggio da **63,00% a 68,00%**. I PDF reali dell'utente non sono stati accessibili né processati; nessuna conclusione metodologica o regola è stata derivata dal fixture. Methodology resta PARTIAL.

## 2026-12-02 — Supervisor periodico shadow e gate Operations TESTED

- Implementato `runtime-scheduler run`: cicli periodici review-only, processo separato per `runtime-shadow-batch`, un checkpoint/report per ciclo, lock globale, journal hash-chained STARTED/COMPLETED/FAILED, resume con stesso cycle ID e cutoff dopo interruzione, alert locale durevole e riuso del ledger incidenti per errori per simbolo. `runtime-scheduler verify` controlla la catena e i cicli pendenti.
- Runbook aggiornato con avvio esplicito, prova one-cycle, stop/restart e audit. Non è stato installato un task/servizio Windows e non sono state configurate notifiche esterne.
- Focused operations: **20 PASS**. Full Windows/Python 3.11: **1791 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas nelle fixture. Operations passa da PARTIAL a TESTED: weighted score **70,00%**.
- OPERATIONAL resta aperto: nessun run periodico rappresentativo con feed/broker e recovery su macchina reale; tutti i path mantengono disabilitato il trading live e l'invio ordini.

## 2026-12-03 — Snapshot RSS/Atom e news nel runtime shadow

- Aggiunto `news-rss-ingest`: legge feed RSS/Atom HTTPS configurati dall'utente, conserva SHA-256 del payload e snapshot immutabili, distingue `published_at` dall'`available_at` assegnato al primo fetch e limita i contenuti per dimensione, timeout, DNS pubblico e redirect same-host.
- Il runtime carica soltanto record disponibili al cutoff e nel perimetro strumento configurato; il packet e l'AI locale ricevono le notizie come claim non verificati, con invito a controllare le fonti primarie. Nessun sentiment, causalità o segnale viene inventato.
- Test mirati: **13 PASS**; suite completa Windows/Python 3.11: **1804 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti nelle fixture. Non è stato eseguito un fetch live o configurato un provider reale.

## 2026-12-03 — Registry di feed ufficiali e verifica internet

- Aggiunto `examples/official_news_feeds.json` con Fed Monetary Policy, BLS Latest Releases e BEA News Releases, ricavati dalle directory ufficiali publisher. Aggiornata `MIATS_NEWS_CONNECTOR.md` con provenienza, comando d'uso e limiti.
- Il loader deduplica copie immutate dello stesso articolo mantenendo la prima disponibilità osservata; config JSON rifiuta chiavi duplicate/ID malformati. Test mirati news/runtime **15 PASS**.
- Verifica read-only live: Fed 15 record, BEA 51 record; BLS ha risposto HTTP 403 in questo ambiente. Nessun contenuto è stato persistito dalla verifica live e non è stata aggirata la risposta BLS. Suite completa: **1806 PASS, 0 FAIL, 0 ERROR**, due warning pandas nelle fixture.
- Il gate ponderato non cambia: i feed live sono verificati in una singola lettura, ma manca la raccolta pianificata con retention/recovery e review editoriale delle notizie. Nessuna notizia viene trattata come segnale o causa.

## 2026-12-03 — Options-chain snapshot provider-supplied

- Aggiunto `options-snapshot-import` con schema provider-neutral, lineage provider/source/venue/product/settlement/multiplier, expiry, strike, CALL/PUT, OI/volume e quote cutoff-bound. Snapshot content-addressed e hash-verified; il runtime carica solo input già ricevuti al cutoff.
- Output stratifica OI per scadenza/strike, espone copertura dei Greeks e classifica P0 OI-only/P1 Greeks con model dichiarato. Dealer side resta `UNKNOWN`, GEX `NOT_COMPUTED`; nessun gamma flip o hedge flow sintetizzato. AI locale riceve queste caveat.
- Test mirati options/perception/runtime: **14 PASS**; suite completa **1811 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti nelle fixture. Nessun provider reale o feed opzioni autenticato è configurato; importatore accetta snapshot locali.

## 2026-12-03 — Hardening trasporto e output del secondo adapter AI locale

- Uniformato il percorso `operational_review_cycle` ai confini del reasoner locale: endpoint ammessi solo HTTP loopback IPv4/IPv6 su `/api/generate`, proxy ambientali disabilitati, redirect rifiutati, timeout finito/positivo, risposta limitata a 8 MiB e JSON rifiutato in caso di chiavi duplicate o costanti non standard.
- La validazione rifiuta riferimenti fonte vuoti o non presenti nell'insieme di evidence ID fornito; l'assenza di un registro di prove non rende valide citazioni arbitrarie. Le risposte restano review-only e non possono autorizzare ordini.
- Test mirati adapter/output/operational cycle: **13 PASS**. Suite Windows/Python 3.11: **1815 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas nelle fixture.
- Al primo passaggio Ollama non era ancora installato e il corpus PDF reale non era disponibile; i paragrafi successivi registrano l'installazione e il test locale effettivo. Qualità semantica su fonti reali resta da valutare. Nessun credito operativo aggiunto; score invariato a 70,00%.

## 2026-12-03 — Ciclo Ollama locale end-to-end e contratto risposta vincolante

- Installato Ollama 0.40.19 tramite lo script PowerShell ufficiale dopo verifica della firma `Ollama Inc.`; API risponde in loopback. Scaricato `qwen2.5:7b` (4,7 GB) e verificato il completamento dal runtime.
- La prima chiamata reale ha rivelato due incompatibilità: il modello ignorava lo schema richiesto e il brief operativo spingeva un secondo formato. Il contratto è stato portato in coda al prompt completo; per output senza fatti/fonti la richiesta ora esplicita `INSUFFICIENT_DATA`, dati mancanti e condizione NO-TRADE. L'output validator richiede esattamente i campi previsti, rifiuta campi extra e citazioni non registrate, e non accetta ipotesi vuote.
- Registro degli ID ammessi ora ricorsivamente gli `evidence_id` presenti nel bundle; un `evidence_ids=[]` esplicito resta vuoto. Il timeout predefinito del runtime shadow passa a 180 secondi perché i prompt locali 7B sul PC hanno richiesto circa 45–75 secondi.
- `operational_review_cycle` realmente eseguito con Qwen: `LIMITED` per assenza di mercato; `RESPONSE_RECEIVED`, `VALIDATED_REVIEW_ONLY`; 5 gap dichiarati, 1 condizione NO-TRADE, zero fonti inventate. Execution/order/live sono `false`.
- Test mirati local AI/perception/output/operational review: **25 PASS**; suite completa Windows/Python 3.11: **1817 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas nelle fixture.
- Non viene dichiarata qualità su dati reali: i PDF restano inaccessibili, nessuna fonte di mercato reale è stata usata nel prompt di prova, performance locale non ancora misurata su run ripetuti. Score resta **70,00%**; trading live disabilitato.

## 2026-12-03 — News ufficiali archiviate, citabili dal modello locale

- Eseguito `news-rss-ingest` sui feed Fed/BLS/BEA ufficiali: Fed **15** e BEA **51** articoli persistiti in `data/news_feeds` (cartella locale, ignorata da Git); BLS restituisce HTTP 403 e non viene aggirato. Migliorato il report error per conservare il codice HTTP del publisher.
- `load_news_evidence` aggiunge in sola vista runtime un ID stabile `NEWS-<story_id>` collegato ai content hash del record e dello snapshot; l'evidenza persistita resta immutata. Il registro fonti dell'adapter raccoglie questi ID dal bundle e il validator ne respinge altri.
- Passato il modello locale un claim BEA reale, con event time e first-seen distinti: Qwen ha citato l'ID esatto, lo ha classificato come claim non verificato, ha dichiarato assenza di dati prezzo e ha prodotto `VALIDATED_REVIEW_ONLY`; nessuna direzione di mercato inferita.
- Test mirati news/local AI **32 PASS**; suite completa **1818 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas nelle fixture. Nessun incremento del 70%: un'acquisizione singola non dimostra scheduler, copertura stabile o qualità macro/news su cicli rappresentativi. Nessun feed BLS bypassato e live trading disabilitato.

## 2026-12-03 — Ciclo operativo AI deduplicato e riparazione schema limitata

- Allineati gli output structures del `systemwide_operational_brief` e del `supervisory_brief` al medesimo contratto JSON canonico (`local-agent-analysis-validation/0.1.0`); versioni dei brief portate a 0.2.0. Il modello ora riceve una singola copia della percezione e i soli vincoli/sommari operativi necessari, senza percezione duplicata in due brief annidati.
- L'adapter permette un solo tentativo di rigenerazione se il primo output fallisce lo schema. La correzione comunica soltanto i codici d'errore validator, mai il testo del modello precedente; il secondo output ripassa lo stesso validator e resta respinto se incompleto.
- Ripetuto il `operational_review_cycle` reale su tre news ufficiali Fed/BEA: `RESPONSE_RECEIVED`, `VALIDATED_REVIEW_ONLY`, `schema_repair_attempts=0`, cita i tre ID `NEWS-…` esatti, ipotesi `INSUFFICIENT_DATA`, un gap prezzo, una condizione NO-TRADE; tutte le autorizzazioni operative sono false.
- Test mirati local AI/operational/systemwide: **25 PASS**. Suite completa Windows/Python 3.11: **1821 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas nelle fixture. Score resta **70,00%**. Nessuna evidenza prezzi, OCR/PDF, trasmissione macro o decisione finanziaria reale è stata inferita.

## 2026-12-03 — Diagnostica MT5 read-only e timeout bounded

- `mt5-check` non stampa più metadati broker/conto: restituisce JSON sanitizzato, stato connessione, codice e categoria; errore di connessione dà exit code 2.
- `MT5Adapter.connect()` usa il timeout esplicito di 15 secondi e classifica i codici MetaQuotes senza riflettere il testo vendor. `-10005` è IPC timeout; `-6` è authorization failed, senza inferire la causa. La protezione MT5 che blocca autotrading via Python deve restare attiva.
- Il controllo nel PC ha restituito prima `-10005` e al retry `-6`. Nessuna funzione account/posizioni chiamata, nessuna barra scaricata. Il feed broker non è verificato e le analisi prezzo-backed non sono operative.
- Aggiunta guida `MIATS_MT5_CONNECTION_DIAGNOSTICS.md`; suite Windows/Python 3.11: **1828 PASS, 0 FAIL, 0 ERROR**, due FutureWarning preesistenti di fixture. Score invariato **70,00%**, nessun credito operativo attribuito.

## 2026-12-03 — Citazione news obbligatoria nell'output AI e verifica BLS locale

- La ripetizione locale Qwen sullo stesso pacchetto di tre news ufficiali ha mostrato una lacuna concreta: tre output su tre erano schema-validi ma non citavano alcuna news disponibile. Il validator controllava solo che gli ID presenti fossero autorizzati.
- Aggiornato il contratto local-agent: quando `news_evidence.items` contiene record cutoff-eligible, la risposta deve citare almeno un ID `NEWS-…` esatto. Un ID di altra fonte non soddisfa il requisito; omissione attiva l'unico retry già consentito, poi la risposta è rifiutata. Test deterministici del request builder, validator e trasporto.
- Retest reale Qwen sul medesimo cutoff/evidence set: `VALIDATED_REVIEW_ONLY`, nessun retry, due ID news esatti citati su tre, tre dati mancanti, una condizione NO-TRADE; sistema `BLOCKED` per assenza OHLC. Tutti i flag authorization/order/live restano falsi. Evidenza singola di miglioramento, non ancora stabilità semantica.
- Verifica della source ufficiale BLS: pagine CPI ed Employment Situation e termini consultati; il fetch locale CPI ha restituito HTTP 403. Nessun fallback/bypass e nessuno snapshot BLS scritto. Source Registry resta conservativo; ICS non parsato.
- Suite completa Windows/Python 3.11: **1831 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas preesistenti nelle fixture. Score invariato **70,00%**: nessun run prezzi-backed, feed BLS o corpus PDF reale.

## 2026-12-03 — Import OHLC CSV isolato e runtime shadow end-to-end

- Aggiunto `import-candles-csv`: conserva CSV e SHA-256, normalizza OHLC con timezone dichiarata, valida geometria e provenance, crea dataset Parquet immutabile separato da MT5 e restituisce la root da passare al runtime. La riga finale è esclusa perché la chiusura non è provabile dal file; volume sconosciuto è separato e non alimenta feature tick-volume. Generazioni diverse per fonte/configurazione/hash; reimport idempotente verifica manifest e fingerprint Parquet.
- Il fixture importato è stato fatto passare dal runtime shadow completo. Questo ha scoperto due difetti non coperti prima: `forecasts` veniva letto prima della sua assegnazione e il journal opportunità confrontava timestamp UTC equivalenti come stringhe (`Z` vs `+00:00`). Entrambi corretti; il ciclo produce un packet hash e resta `BLOCKED` per assenza di event/risk/portfolio evidence, come richiesto dalle guardie. Nessun bypass o autorizzazione ordini.
- I test coprono CSV→Parquet→preflight→shadow packet, schema/timezone/DST, deduplica, volume semantics, immutabilità/tamper e cutoff equivalenti. Suite completa Windows/Python 3.11: **1848 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas già presenti nelle fixture. Il fixture è sintetico e non attribuisce affidabilità a provider o prezzi reali.
- Score resta **70,00%**: manca ancora un dataset XAUUSD/Nasdaq CFD reale, MT5 è disconnesso, il calendario BLS locale resta HTTP 403, gli export TradingView e gli 86 PDF non sono disponibili. Runbook: `docs/MIATS_CSV_CANDLE_IMPORT.md`.

## 2026-12-03 — Verifica integrità CSV al consumo runtime

- Il controllo d'integrazione successivo ha trovato due gap pratici: la root restituita dall'import include il livello `ohlc/` mentre il runtime cercava direttamente `ohlc/<timeframe>`; inoltre il runtime non ricontrollava il dataset dopo l'import. Il runbook non era quindi sufficiente a garantire il percorso documentato end-to-end.
- Il runtime ora accetta la root dichiarata dal comando, risolve il sottoalbero strumento, verifica hash del CSV raw, hash del manifest e fingerprint/numero righe del Parquet prima della lettura analitica. Una generazione riconosciuta come importata con file mancanti, link simbolici o mismatch viene fermata fail-closed. Il packet registra `market_data_integrity=VERIFIED`; gli archivi MT5 standard mantengono lo stato `NOT_APPLICABLE`.
- Aggiunto test end-to-end usando proprio la root restituita e regression che altera una barra Parquet valida ma diversa: il primo ciclo produce packet review-only `BLOCKED` per input non forniti, il secondo è rifiutato per fingerprint mismatch. Tutti i flag execution/order/live restano falsi.
- Suite completa Windows/Python 3.11: **1849 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas nelle fixture preesistenti. `git diff --check` PASS. Dataset usato sintetico; nessuna verifica di provider, autenticità prezzi o performance.
- Score resta **70,00%**. Prossimo gate con impatto reale: ottenere dataset storico rappresentativo XAUUSD/Nasdaq, eseguire import e verificare diversi cicli shadow con feed e input cross-domain; risolvere separatamente MT5/BLS/PDF/TradingView.

## 2026-12-03 — Ingestione news point-in-time collegata al supervisore periodico

- Completato un wiring operativo prima assente: `runtime-scheduler run` accetta opt-in `--news-feed-config-json` e `--market-data-root`. Per ogni nuovo ciclo esegue il fetch RSS/Atom e solo dopo fissa il cutoff `as_of`; gli snapshot conservano first-seen effettivo e possono essere visibili nello stesso ciclo senza timestamp retrodatati.
- Il journal hash-chained STARTED lega il cutoff a feed-config SHA-256, feed IDs e raw payload SHA-256, senza registrare i feed URL. Al restart il context viene riusato con cutoff originale, senza nuovo fetch. Feed config modificata durante fetch, output parziale/errore, o lista feed vuota non viene promossa a PASS.
- Su ingestione incompleta il batch shadow disponibile viene comunque prodotto per non perdere la review di mercato; il ciclo viene classificato `COMPLETED_WITH_FAILURES`, emette alert `NEWS_INGESTION_INCOMPLETE` e conserva feed mancanti/hash. Lo stato scheduler e l'exit code segnalano quindi che la vista news non era completa. La root CSV può essere passata al batch periodico per simbolo.
- Test mirati scheduler/news **15 PASS**; suite completa Windows/Python 3.11: **1852 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas preesistenti nelle fixture. Test coprono ordine fetch→cutoff, resume con contesto/cutoff congelati, provenance senza URL, partial ingestion con batch conservato e root OHLC forwarded. `git diff --check` PASS.
- Non è stata lanciata una routine periodica in background né installato un task Windows. Questo wiring è opt-in; non garantisce affidabilità provider, copertura di siti non configurati, interpretazione AI del news status o accuratezza di forecast. Score invariato **70,00%**.

## 2026-12-03 — Invocazione opzionale dell'AI locale nei batch schedulati

- Il percorso singolo runtime supportava già l'adapter Ollama locale, mentre `runtime-shadow-batch` e `runtime-scheduler` non lo propagavano. Aggiunti `--invoke-local-model`, `--local-model`, endpoint loopback e timeout esplicito a entrambi i comandi; il modello va dichiarato e non viene invocato per default.
- Il batch passa l'opzione a ogni ciclo simbolo in sequenza. L'endpoint è validato come loopback HTTP `/api/generate`; output resta advisory, validato da schema/evidence citations e separato dai gate deterministici di rischio/decisione.
- Esteso il checkpoint identity con metadata runtime (root dati e configurazione del reasoner): resume con model/endpoint/root diversi viene rifiutato, prevenendo il riuso silenzioso di packet da configurazioni incompatibili.
- Test mirati batch/scheduler **23 PASS**; suite completa Windows/Python 3.11: **1853 PASS, 0 FAIL, 0 ERROR**, due FutureWarning preesistenti nelle fixture. Test verificano propagazione impostazioni e incompatibilità checkpoint. Non è stato lanciato un nuovo run Ollama/mercato via scheduler; il backend già eseguito in precedenza non prova questo nuovo wiring reale.
- Runtime rimane review-only; nessun output LLM può autorizzare execution e tutti i flag order/live sono falsi. Score invariato **70,00%**; servono test multi-ciclo su dati reali, misura qualità delle risposte e review operatore.

## 2026-12-03 — Import point-in-time e contesto LLM limitato

- L'import CSV OHLC ora rifiuta barre con timestamp di apertura successivo al momento `retrieved_at` (fornito o acquisito all'import), prevenendo timestamp futuri nel backfill. `retrieved_at` deve essere ISO timezone-aware.
- La percezione completa resta conservata nel packet di audit; la richiesta all'AI locale usa una vista distinta e limitata a 12.000 caratteri, con righe recenti OHLC/feature, news e conoscenza troncate esplicitamente, riassunti multiscala e un registry delle sole evidenze effettivamente visibili. Il validator delle citazioni riceve lo stesso registry inviato al modello.
- La vista compatta mantiene anche gli scenari forniti come `items` e i relativi `evidence_ids`; il test controlla limite dimensionale, righe recenti, omissioni dichiarate e rifiuto di riferimenti non visibili.
- Il smoke scheduler su fixture sintetica ha individuato e corretto un output incompleto nella review multi-asset quando i candidati sono insufficienti. L'AI Qwen 2.5 7B su CPU non ha risposto entro 180 secondi al contesto integrale (circa 1 MB); quel timeout ha motivato la compattazione. La vista del packet reale salvato rientra ora a 11.483 caratteri su 12.000, ma l'invocazione diretta Qwen 2.5 7B su CPU è ancora andata in timeout a 60 secondi (`PROVIDER_UNAVAILABLE`): il blocco ora è la capacità/velocità dell'inferenza, non la dimensione del contesto. Nel secondo ciclo di smoke l'ingestione dei feed Fed/BLS/BEA è risultata incompleta; lo scheduler ha correttamente registrato l'errore e mantenuto l'output review-only.
- Suite completa Windows/Python 3.11: **1856 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas già presenti nelle fixture. `git diff --check` PASS. Dataset usato sintetico; nessuna fonte/prezzo rappresentativa o qualità strategica dimostrata. Score resta **70,00%**.
- Tutti i flag di autorizzazione, invio ordini e live trading restano falsi. Il prossimo gate è una prova bounded con contesto compatto e AI locale, su cicli ripetuti e dati prezzo rappresentativi; servono inoltre PDF reali, input TradingView e una strategia d'apprendimento validata fuori campione.

## 2026-12-04 — Runtime AI locale allineato al contratto canonico

- L'ispezione dei call-site ha rilevato che il runtime shadow invocava il vecchio validator generico (`claims`/`scenarios`), mentre il contratto canonico definisce dieci campi d'analisi e obbliga citazioni news, missing-data e condizioni NO-TRADE. Sia il runtime shadow sia `offline_intelligence_cycle` ora preparano e invocano `local_model_adapter` con lo stesso contratto usato dal ciclo operativo.
- La richiesta compatta ha limite 4.500 caratteri e conserva al massimo un'ultima barra/feature per timeframe, swing recente, scenari, news disponibili e una riga di ciascuna memoria giornaliera/settimanale/mensile. Ricalcola il registry dopo ogni sezione omessa. L'AI deve riportare almeno un fatto se sono presenti feature prezzo; item testuali e scenari devono rispettare tipi e campi obbligatori. Gli ID non visibili o citazioni news mancanti causano rifiuto/retry.
- Qwen 2.5 7B sul PC locale (i7-14700, 32 GB RAM, GPU integrata) riceve `num_ctx=4096` e `num_predict=768`. Il client esegue al massimo una riparazione, anche per JSON malformato, nel budget totale del timeout; l'exit resta bounded e review-only.
- Evidenza reale d'integrazione: import CSV sintetico di **401** barre XAUUSD M15, verifica runtime `market_data_integrity=VERIFIED`; runtime ha prodotto `RESPONSE_RECEIVED` / `VALIDATED_REVIEW_ONLY`, nessuna riparazione, in 42 s quando il vecchio shape contract era in uso. Ripetendo il packet salvato con il contratto canonico e le nuove guardie, Qwen ha richiesto una riparazione e ha poi prodotto risposta valida in **106 s**, includendo un fatto prezzo osservato, dati mancanti e condizione NO-TRADE. Tutti i flag autorizzazione/ordini/live sono falsi. Il ciclo shadow resta `BLOCKED` per gli input di rischio/eventi/portfolio non forniti; la fixture è sintetica, non prova qualità strategica.
- Test mirati local agent/model/runtime/offline: **71 PASS** nell'ultimo gruppo mirato, comprendendo schema JSON, campi, citazioni registrate, notizie, prezzo, retry singolo, timeout totale e preparazione del ciclo offline. Suite completa Windows/Python 3.11: **1864 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas nelle fixture preesistenti; `git diff --check` PASS. Score resta **70,00%**: l'AI locale è ancora una capability `TESTED`, non OPERATIONAL; servono cicli ripetuti con dati rappresentativi e review di qualità.

## A-413 — Memoria delle revisioni AI locali

Il ciclo shadow recupera fino a tre revisioni locali precedenti dello stesso strumento dal proprio archivio content-addressed. Sono ammesse solo risposte validate, hash del packet e nome file coerenti, cutoff strettamente precedente al ciclo corrente e corrispondenza dello strumento. La memoria compatta conserva tesi, fatti dichiarati, alternative, incertezze e condizioni di non-trading; gli esiti di mercato restano nel distinto ledger multi-scala e non vengono confusi con l'autovalutazione del modello. Il prompt richiede esplicitamente di trattare quelle revisioni come output AI, non fatti.

La memoria è consultiva e limitata agli ultimi tre record; record corrotti, non validati, futuri, dello stesso cutoff o di altro strumento vengono ignorati. Nessun aggiornamento automatico di pesi, metodi o parametri è consentito. Sono stati aggiunti test su cutoff, integrità, validazione e strumento. Il punteggio di completamento resta 70,00% fino a prove operative ripetute e audit della qualità su dati reali.

## A-414 — Outcome diagnostici per le ipotesi AI

Le revisioni locali validate includono ora gli scenari strutturati nel contesto storico. A ogni ciclo, MIATS valuta gli scenari BULLISH/BEARISH precedenti contro chiusure H1 successive a 1, 3 e 5 barre: l'ancora è l'ultima chiusura disponibile al momento della revisione e una chiusura successiva è matura solo al successivo timestamp di apertura entro il cutoff corrente. Gli outcome sono hashati e persistiti nel packet del ciclo e una versione compatta viene fornita all'AI per la diagnosi.

La misura è una sonda direzionale fissa H1, non pretende di rispettare l'orizzonte libero scritto dallo scenario e non prova skill del modello, causalità, P&L o negoziabilità. Restano esclusi spread, costi, sizing, stop e fill; scenari e orizzonti sovrapposti sono dipendenti. Scenari neutrali non sono conteggiati come errori direzionali. Test mirati coprono cutoff, barre non chiuse, maturità e allineamento; suite completa in esecuzione per questa tranche.
Verifica A-414: suite completa Windows/Python 3.11 **1869 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas nelle fixture preesistenti; test mirati **57 PASS** e `git diff --check` PASS. Il punteggio resta 70,00%: l'evaluator verifica il contratto tecnico su fixture, ma non dimostra qualità predittiva o comportamento su una serie live/storica rappresentativa.
## A-415 — Profilo RSS macro pronto all'uso

Aggiunto `config/news_feeds_us_macro.example.json` con feed primari ufficiali: Federal Reserve Monetary Policy, BEA News Release, BLS CPI, Employment Situation e Latest Numbers. Gli URL sono fonti selezionate in modo esplicito, non un crawler generico; l'intero profilo va passato con `--news-feed-config-json` al supervisor per aggiornare i feed a ogni nuovo ciclo. La prima verifica effettiva ha importato tutti e cinque i feed e il loader runtime ha trovato evidenze per XAUUSD e NAS100, senza errori d'integrità.

La prova operativa ha anche rivelato due difetti dell'ingestione: alcuni server rispondono correttamente solo con un header `Accept` RSS/XML esplicito, e un payload invariato causava una collisione immutabile a ogni polling perché cambiava first-seen. Il client ora dichiara i formati RSS/Atom e la persistenza deduplica lo stesso payload verificandone digest e contenuto normalizzato, mantenendo lo snapshot e il primo timestamp disponibili. Una variazione di scope o contenuto normalizzato a parità di hash resta un errore. Ripetuto il comando end-to-end con esito COMPLETED su tutti i feed.

Questi feed riportano release/headline e riassunti, non sostituiscono le serie numeriche versionate, il calendario macro con revisioni, il testo completo delle notizie o l'accesso a social. Vanno trattati come evidenza di fonte primaria con la copertura effettivamente disponibile, non come una lettura esaustiva delle news.
Verifica A-415: fetch reale completato due volte con esito COMPLETED su tutti e cinque i feed; i record restano caricabili senza errori hash per XAUUSD e NAS100. Suite completa Windows/Python 3.11 **1871 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti; test RSS mirati **9 PASS** e `git diff --check` PASS. Il punteggio resta 70,00%: una cattura reale verifica trasporto, parsing, provenance e persistenza, non la copertura continua o l'utilità predittiva delle notizie.
## A-416 — Prima macro acquisition strutturata end-to-end

Dopo il controllo delle specifiche ufficiali, eseguiti i collector locali con il gate di source review: BLS API v1 per CPI/occupazione (117 osservazioni, 2022–2026), Treasury XML nominale (3.374 righe normalizzate) e reale (1.205). `analyze-macro` ha poi ricostruito il file point-in-time: 4.696 osservazioni, 641 feature, grafo con 5.337 nodi e 1.282 relazioni. `_load_optional_macro_evidence_graph` del runtime ha ricaricato il contesto come `AVAILABLE`, senza errori, a cutoff corrente.

La prova live ha rilevato e corretto un `KeyError` nel riepilogo CLI: `analyze-macro` stampava un market briefing che non veniva prodotto da quel comando. Il calendario HTML BLS è rimasto indisponibile in questo ambiente (HTTP 403); il contesto riporta quindi zero eventi calendario, zero consensus pre-release e zero release actual/revision ledger. BLS API v1 ha un ritardo dichiarato di un giorno e restituisce valori/footnote, non timestamp di pubblicazione o metadata completi; le serie restano utilizzabili come contesto storico e non come sorpresa macro intraday. Il registry delle fonti mantiene lo stato `DISCOVERED`, senza auto-promozione a VERIFIED.

Comandi riproducibili: `sync-bls-series --start-year 2022 --end-year 2026 --source-verified`; `sync-treasury-rates --year 2026 --curve nominal --source-verified`; ripetere con `--curve real`; quindi `analyze-macro`. Suite completa Windows/Python 3.11 **1871 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas preesistenti; `git diff --check` PASS. Nessun aumento del 70%: dati Treasury senza publish time, assenza release/consensus/actual ledgers e calendario BLS indisponibile impediscono di attestare copertura macro end-to-end.
## A-417 — Refresh macro schedulato con cooldown e journal

`runtime-scheduler run` ora supporta `--refresh-macro`, `--macro-refresh-interval-seconds` e `--macro-lookback-years`. L'opzione acquisisce BLS API CPI/payroll per un intervallo massimo di 10 anni, curve Treasury nominale/reale dell'anno corrente e ricostruisce il grafo macro prima del cutoff del ciclo. Cooldown di default 24 ore, minimo cinque minuti; lo stato integrity-hashed vive nell'archivio macro condiviso e il lock globale serializza supervisor concorrenti. Il default giornaliero limita la creazione di snapshot immutabili quando il payload è identico; intervalli più brevi restano configurabili. Restart e cicli successivi riusano lo snapshot fino a scadenza, senza fetch a ogni barra.

Il journal conserva status/count/hash del refresh, senza URL o payload. Un'acquisizione parziale genera `COMPLETED_WITH_FAILURES` e alert, mentre il batch review-only prosegue con evidenze disponibili. Corretto anche lo status finale del supervisor, che prima riportava `COMPLETED` pur avendo incrementato `cycles_failed`. Calendario BLS HTML, consensus e release actual/revision restano fuori dal refresh; nessun indicatore di copertura assente viene inferito. Il source registry resta `DISCOVERED`.

Test mirati `test_macro_source_refresh.py` e `test_runtime_scheduler_macro_refresh.py` verificano integrità/cooldown, primo refresh, skip dopo cooldown, journal minimizzato, alert sul parziale e continuazione del batch. Suite completa Windows/Python 3.11: **1875 PASS, 0 FAIL, 0 ERROR**; due FutureWarning pandas preesistenti nei test di input preflight. `git diff --check` verificato prima del commit.

## A-418 — Retry e invalidazione del profilo refresh macro

Il cooldown precedente trattava allo stesso modo gli esiti completi e parziali: un errore BLS poteva ritardare un nuovo tentativo di 24 ore. Inoltre il lookback non faceva parte dell'identità dello stato, quindi modificarlo non forzava il recupero degli anni aggiuntivi. Lo stato ora memorizza profilo (fonti/lookback) e status; profilo diverso forza il refresh, mentre un tentativo PARTIAL riprova dopo 15 minuti per default (minimo configurabile cinque minuti), mantenendo l'intervallo normale di 24 ore per acquisizioni complete. I file di stato precedenti senza i campi nuovi vengono considerati non completi e il profilo mancante forza un refresh iniziale.

Test mirati **82 PASS** su memoria stato, hash, cutoff futuro, input intervallo non finito, cooldown completo, retry parziale, cambio lookback, compatibilità/migrazione stato precedente e scheduler. Suite completa Windows/Python 3.11: **1877 PASS, 0 FAIL, 0 ERROR**; due FutureWarning pandas preesistenti nelle fixture di preflight. `git diff --check` PASS.

## A-419 — Gate point-in-time per snapshot opzioni

Il loader opzioni filtrava per `received_at` ma non verificava che l'istante di mercato `as_of` fosse anch'esso visibile al cutoff, né che non fosse successivo al momento di ricezione. Ora il validatore rifiuta `as_of > received_at`; il loader verifica la stessa relazione anche su archivi persistiti e non rende visibile una chain se uno dei due timestamp supera il cutoff. Un record con hash valido ma timestamp semantici incoerenti viene escluso e segnalato come issue, non interpretato come evidenza mancante senza spiegazione.

Test mirati options/perception/runtime: **58 PASS** su cutoff futuri, timestamp incoerenti e contratti precedenti. Suite completa Windows/Python 3.11: **1878 PASS, 0 FAIL, 0 ERROR**; due FutureWarning pandas preesistenti nelle fixture di preflight; `git diff --check` PASS. Dealer side, GEX e hedge flow restano UNKNOWN/NOT_COMPUTED; nessun provider options live è configurato.

## A-420 — Acquisizione CFTC COT e positioning runtime point-in-time

Implementato `cftc_cot.py` per due report futures-only distinti: Disaggregated COMEX Gold (CFTC contract code `088691`) e TFF CME NASDAQ MINI (`209742`). Il comando gated `sync-cftc-cot --report GOLD|NASDAQ --source-verified` scarica raw JSON ufficiale, verifica schema/codici/classificazioni, preserva il payload SHA-256 e scrive snapshot immutabili. Lo scheduler `--refresh-macro` aggiorna anche questi due archivi; il profilo/cooldown include COT e gli errori parziali attivano il retry già implementato.

Il runtime carica fino a 104 record COT cutoff-eligible per XAUUSD e NAS100, nel packet completo e nel contesto compatto dell'AI locale. `report_date` e `available_at` restano distinti: tutti i dati storici scaricati ora sono first-seen dal sistema al momento della acquisizione e non entrano in replay precedenti. Retry parziali riusano lo status delle fonti già acquisite con lo stesso profilo e ritentano soltanto quelle fallite; il grafo macro si ricostruisce solo quando BLS/Treasury cambia o il build precedente era fallito. Contratti futures sono proxy correlati, non spot/CFD; tassonomie Disaggregated/TFF restano separate; non si inferiscono dealer intent, GEX o segnali. Il registry CFTC resta `DISCOVERED`.

Verifica live CLI: 1.071 report rows per serie; seconda acquisizione identica su entrambe le serie è risultata idempotente (`snapshot_inserted=false`) e ha conservato il first-seen originale. Aggiunto schema snapshot v0.2 con `evidence_id` per la citazione del modello; migrazione automatica di snapshot v0.1 verifica nuovamente raw/hash e mantiene il retrieval originale. La migrazione live delle due serie ha conservato `available_at` 2026-12-18T12:05Z. Loader runtime `AVAILABLE`, 104 record per strumento, zero issue, ultima data provider 2026-12-14. Test mirati **136 PASS** su parser/hash/cutoff/proxy/tassonomie/scheduler/perception/runtime/migrazione. Suite completa Windows/Python 3.11: **1892 PASS, 0 FAIL, 0 ERROR**; due FutureWarning pandas preesistenti nelle fixture di preflight; `git diff --check` PASS.

## A-421 — BEA release calendar point-in-time integrato

Implementato `bea_calendar.py` sul calendario ufficiale BEA: parser allowlisted del markup, conversione `America/New_York`→UTC, orari programmati distinti dal primo retrieval MIATS, raw HTML e snapshot con SHA-256, cutoff as-of, verifica raw→normalizzato e deduplica delle versioni evento invariate. `sync-bea-release-calendar --source-verified` conserva il registry `DISCOVERED`; `analyze-macro` carica gli eventi nella sezione `bea_release_calendar` e li include nel macro evidence graph senza inferire pubblicazione effettiva, consenso o bias.

Acquisizione reale del 18 dicembre 2026: 4 eventi dal calendario BEA; `analyze-macro` ha ricostruito il contesto come `AVAILABLE`, 4.696 osservazioni, 641 feature e 5.341 nodi macro complessivi. Il calendario è una finestra mobile; riferimento periodo e timestamp actual non vengono dedotti. `python -m market_intelligence.cli` non partiva per un `__main__` collocato prima di un handler registrato; spostato il bootstrap alla fine del modulo e verificata la CLI.

Suite completa Windows/Python 3.11: **1897 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas già presenti; `git diff --check` PASS. Commit `76798df7`. Weighted score resta **70,00%**: l’implementazione del calendario non dimostra copertura macro completa o utilità predittiva.

## A-422 — Refresh BEA nel supervisore e consegna al reasoner locale

`runtime-scheduler --refresh-macro` acquisisce ora il calendario BEA, lo include nel profilo/registro delle fonti, nel cooldown e nel retry selettivo e ricostruisce il macro graph quando l’agenda viene aggiornata. Il calendario HTML BLS resta fuori dal refresh automatico perché questo ambiente riceve HTTP 403. Il runtime prepara fino a 12 release prossime note al cutoff nel `macro_context_status`, che viene passato anche al contesto compatto dell’AI locale; eventi futuri nel tempo ma acquisiti dopo il cutoff non diventano visibili, e release con orario già trascorso non sono presentate come imminenti.

Test mirati scheduler/calendar/reasoner **82 PASS**; suite completa Windows/Python 3.11: **1900 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti; `git diff --check` PASS. Commit `4a9a4f6d` e `802ccbbd`, branch `main` pulito e aggiornato. Weighted score resta **70,00%**; la fonte BEA resta `DISCOVERED`, il feed BLS calendar manca, e consensus/actual revisioni non sono ancora automatizzati.

## A-423 — Compatibilità degli snapshot BEA già acquisiti

Il nuovo parser normalizzava correttamente le due parti visuali delle etichette BEA in `News`/`Data`, ma il primo snapshot live della stessa release era stato scritto prima della correzione come `N ews`/`D ata`. La verifica raw→normalizzato rifiutava quindi l'archivio locale. Il loader ora riconosce e normalizza soltanto queste due varianti storiche note; ogni altro campo deve ancora uguagliare la riparsificazione del raw HTML. Aggiunta regressione dedicata.

Verifica live: `analyze-macro` ricarica lo snapshot storico e torna `AVAILABLE`, 1 calendario BEA e 5.341 nodi macro. Suite completa Windows/Python 3.11 **1901 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas preesistenti; `git diff --check` PASS. Il punteggio resta **70,00%**; il fix preserva dati già acquisiti e non aggiunge credito di copertura o accuratezza.

## A-424 — Prima release actual BEA verificata ed estratta end-to-end

Usata la notizia `NEWS-9fff46f07174fc86e6336238b52a33125c0788628a6e939d0e2a4f84ea3eb879` solo come indice al comunicato primario. `verify-macro-release` ha controllato sul sito BEA titolo, periodo e avviso embargo per “Personal Income and Outlays, October 2026”; esito `VERIFIED_PUBLISHED`, embargo dichiarato 2026-11-25 13:30Z, pagina acquisita per la prima volta da MIATS il 2026-12-18T12:36:38Z. Il record resta `EXTERNAL_REFERENCE_UNVERIFIED` rispetto a una specifica versione del calendario; `actual_published_at` non viene riempito per inferenza.

La tabella primaria `tbl_001_2c4f0c2fb65d738b`, fingerprint `2c4f0c…90fa6`, è stata ispezionata e usata con selettori esatti per registrare due actual HTML: PCE price index m/m = **0,3%**, core PCE price index m/m = **0,3%**. Entrambi sono `INITIAL`, riferimento `2026-10`, unità PERCENT, release verification `56fb27c6…8acbd`; la semantica stagionale resta `AS_PUBLISHED_NOT_ASSERTED` e il rate basis è `PERCENT_CHANGE_FROM_PRECEDING_MONTH`. Il timestamp `available_at` è quello dell’estrazione MIATS (12:38:03Z), non quello del comunicato.

`analyze-macro` ha poi caricato 2 actual iniziali e aggiunto i nodi/archi al Macro Evidence Graph: 5.344 nodi e 1.284 archi. Il ledger esclude entrambi al cutoff 12:38:00Z e li include a 12:38:04Z. La pagina BEA indica update del 9 dicembre e revisioni dei mesi precedenti; l’osservazione resta first-seen nel nostro sistema il 18 dicembre e non ricostruisce un archivio storico di vintages. Nessun consensus o surprise è disponibile, quindi non viene calcolato.

I dati live sono nell’archivio locale ignorato da Git; la procedura e gli ID sono documentati qui per audit locale. Weighted score resta **70,00%**: un singolo comunicato e due estrazioni manualmente selezionate non provano automazione ricorrente, copertura vintage o qualità predittiva.

## A-425 — Actual macro prioritari nella vista AI compatta

La verifica su packet reale ha evidenziato che il Macro Evidence Graph da oltre 5.300 nodi veniva eliminato dalla compressione a 4.500 caratteri, portando via anche il contesto macro che l’AI locale doveva leggere. `_load_optional_macro_evidence_graph` ora prepara un sommario cutoff-eligible degli actual dal grafo; il compattatore conserva in una sezione breve le prossime release e fino a quattro actual con evidence ID, metrica, valore, unità, periodo, fase, `available_at`, release verification, hash e URL sorgente. Il testo di sistema chiede citazione dell’ID e distinzione tra tempo publisher, first-seen e legame calendario esterno non verificato. Il grafo completo resta nel packet di audit; quando eccede il limite, il reasoner riceve il sommario prioritario.

Verifica live sul contesto locale XAUUSD: entrambi gli actual BEA PCE `0.3%` sono presenti nel compact reasoner context, insieme alle release future; dimensione **4.300 caratteri**. Test di regressione in `test_local_agent_perception.py` forza un graph sovradimensionato e controlla che i valori/citazioni restino nel contesto. Suite completa Windows/Python 3.11 **1902 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas preesistenti; `git diff --check` PASS. Weighted score resta **70,00%**: la consegna corretta dell’evidenza non certifica l’interpretazione del modello o performance.
