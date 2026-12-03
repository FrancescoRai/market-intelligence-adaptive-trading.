# HANDOFF — CONTINUITÀ TRA CHAT
Aggiornato: 2026-11-24

## Contesto
Sistema personale di Market Intelligence & Adaptive Trading per XAUUSD e Nasdaq CFD, local-first su Windows, MT5 primo adapter. Repository privato: `FrancescoRai/market-intelligence-adaptive-trading.`.

## Prima di riprendere
1. Leggere README e tutti i documenti in `docs/`.
2. Verificare ultimo commit su `main` e coerenza tra documenti e codice.
3. Leggere il registro fino all'ultima voce.
4. Non chiedere all'utente di ripetere decisioni già registrate.
5. Non iniziare codice se fase documentale/contratti non approvati.

## Stato corrente — checkpoint 23 novembre 2026
- Repository privato con Data Foundation locale già presente: acquisizione MT5 read-only, storage SQLite/Parquet e moduli quantitativi iniziali (features, structure, regime, liquidity, sessions, FVG, IPDA, Market State/MTF e methodology).
- La fase corrente è la review cross-source dei tre Pine e la chiusura documentale dei contratti pre-adapter; le sei famiglie sono state confrontate in prima stesura.
- Nessun adapter dei tre Pine è stato implementato e nessun runtime è stato modificato durante l'audit cross-source.
- La suite esistente è stata estesa con test causali per FVG, sessioni e liquidity state tracker; nessun test è stato eseguito.
- Gate pre-adapter NON CHIUSO. Non iniziare nuovi adapter o modifiche runtime prima della review e dell'approvazione documentale.

## Decisioni vincolanti
No PR, no branch di lavoro, no merge request, no GitHub Actions; commit diretti su main. Local-first e costi minimi. Risk Engine deterministico e non aggirabile. Nessun live senza validazione, shadow/paper e autorizzazione. LLM event-driven, non a ogni tick. Nessun majority vote. Non cambiare regole dopo una perdita. Forecast versionati e probabilità solo con definizione e calibrazione. Rispettare limiti dei dati CFD.

## Prossime attività — checkpoint corrente
1. Review complessiva della matrice cross-source e risoluzione delle decisioni aperte elencate in docs/17 §32.
2. Completare la verifica dei call-site residui e delle fonti Pine canoniche; mantenere esplicite le incertezze realtime/TradingView.
3. Proseguire la mappatura dei test già presenti rispetto ai 97 casi docs/18; scrivere soltanto i test mancanti per primitive esistenti, senza eseguirli.
4. Specificare i contratti definitivi per Reference Registry, FVG/BPR lifecycle, Feature Registry, Session Engine, Volume Registry e acceptance.
5. Solo dopo chiusura del gate e approvazione documentale, pianificare gli adapter in piccoli incrementi.

## Prompt di ripresa
"Riprendi dal repository privato FrancescoRai/market-intelligence-adaptive-trading. Leggi README, docs/17 §22–32, docs/13 §5.22–5.41, Registro e Handoff. Verifica main e stato codice. Le sei famiglie cross-source sono state confrontate in prima stesura; il gate pre-adapter è NON CHIUSO. Procedi dalla review delle decisioni aperte in docs/17 §32, scrivi test deterministici ma non eseguirli. Nessuna PR/branch/Actions/CI, nessuna modifica runtime o adapter prima dell'approvazione. Aggiorna Registro e Handoff a ogni milestone."


## Pubblicazione iniziale GitHub — 2026-11-23
I documenti di baseline sono stati pubblicati nel repository privato sul branch main. README aggiornato; aggiunti .gitignore e segnaposto README per src/, config/ e tests/. Il codice applicativo non è stato avviato. Consultare il registro per i commit e i limiti della baseline.


## Aggiornamento 2026-11-23 — Revisione documentale v0.4
- La Master Architecture è stata ampliata sulla base della Specifica Tecnica Madre sorgente.
- Commit: `cac65202d0ad86c85490fecaaed6dce3546a10ae`.
- Non considerare ancora completato il pacchetto documentale: i documenti specialistici 01–08 devono essere sviluppati in modo analitico, sezione per sezione, dalle rispettive fonti originali.
- Regola per la prosecuzione: non comprimere i requisiti in descrizioni generiche. Per ogni sezione documentare scopo, input, elaborazioni/regole, output, provenienza e temporalità, errori/limiti, dipendenze, criteri di accettazione e fase di realizzazione quando presenti nella fonte. Conservare i punti non specificati come TBD, senza inventare parametri.
- Conflitto architetturale aperto: PostgreSQL/pgvector nella Specifica Madre rispetto a SQLite + Parquet + DuckDB nella specifica Local Runtime. Decisione corrente solo provvisoria.
- Prossimo punto di ripresa: espandere il documento 01 — Market Intelligence Engine, poi procedere con 02 Macro & Historical, 03 Knowledge & Methodology, 04 Historical Memory, 05 Research, 06 Risk/Trade/Execution, 07 Agent Governance e 08 Local Runtime. Verificare inoltre separatamente il contenuto e la relazione tra le due fonti sorgenti di Data Architecture/Local Runtime.


## Aggiornamento 2026-11-23 — Specifica MIE
- Master Architecture v0.4 pubblicata.
- Nuovo documento `docs/01_MARKET_INTELLIGENCE_ENGINE.md` pubblicato con specifica sezione per sezione.
- Commit MIE: `55994bd1be257a56f4b50f0e68eefcb5c629c477`.
- Il pacchetto resta in completamento: non procedere al codice.
- Prossima sezione da sviluppare: Macro & Historical Intelligence Engine usando la fonte originale `Testo incollato (5).txt`.


## Fonte documentale integrale 00–10 — 23 novembre 2026

Prima di proseguire, consultare `docs/PACCHETTO_DOCUMENTALE_INTEGRALE_00-10.md`: contiene la trascrizione integrale del PDF `Trading note.pdf` di 177 pagine, organizzata con separatori delle pagine originali. Comprende i documenti 00–10 e conserva anche eventuali versioni ripetute presenti nella fonte. Non usare i precedenti riepiloghi come sostituti della fonte.

Il file integrale è già presente su `main`. Il successivo lavoro consiste nel verificare e riallineare gli undici file specialistici separati, preservando tutto il contenuto della fonte, senza ridurli a riassunti. Non avviare sviluppo software finché la chiusura documentale non è verificata.


## Ripresa operativa aggiornata — 23 novembre 2026

La fonte integrale `docs/PACCHETTO_DOCUMENTALE_INTEGRALE_00-10.md` e gli undici file autonomi `docs/00_*_SOURCE.md`–`docs/10_*_SOURCE.md` sono presenti su `main`. I file individuali sono estrazioni testuali delle pagine del PDF, non riscritture sintetiche. Per il Documento 00 sono state mantenute entrambe le versioni presenti nella fonte.

**Prossimo passo obbligatorio:** verificare che ciascun file individuale copra esattamente le pagine assegnate e che il testo corrisponda al pacchetto integrale; quindi confrontare i documenti 00–10 per individuare sovrapposizioni, contraddizioni, dipendenze e decisioni aperte. Non correggere o armonizzare le fonti senza registrare esplicitamente la discrepanza e la decisione approvata.

**Metodo di lavoro:** modifiche dirette ai file su `main`, senza PR, branch, Actions o CI. Prima di lavorare da un secondo PC, sincronizzare con `main`; evitare modifiche simultanee allo stesso file. Ogni batch deve aggiornare questo Handoff e il Registro. Non iniziare lo sviluppo del codice prima della chiusura documentale e dei contratti architetturali.


## Stato implementazione aggiornato — 23 novembre 2026

Il progetto è passato dalla preparazione documentale allo sviluppo del primo componente operativo: **Data Foundation / acquisizione MT5 read-only**.

File aggiunti:
- `pyproject.toml`
- `src/market_intelligence/__init__.py`
- `src/market_intelligence/__main__.py`
- `src/market_intelligence/settings.py`
- `src/market_intelligence/storage.py`
- `src/market_intelligence/mt5_adapter.py`
- `src/market_intelligence/cli.py`
- `.env.example`

Comandi previsti:
- `python -m market_intelligence status`
- `python -m market_intelligence mt5-check`
- `python -m market_intelligence sync-candles --symbol SYMBOL --timeframe M15 --bars 1000`

Lo storage operativo usa SQLite; le candele OHLC sono archiviate in Parquet. L'adapter MT5 è read-only. Nessun invio ordini, Risk Engine o LLM è implementato in questa slice. Il codice non è ancora stato eseguito sul PC dell'utente: l'installazione e la verifica MT5 sono il prossimo checkpoint pratico.

**Metodo aggiornato:** non ripetere audit generali dei Markdown. Consultare la fonte solo quando serve a implementare un componente o risolvere una decisione tecnica. Priorità allo sviluppo incrementale di capacità funzionanti, con verifiche mirate e aggiornamento del Registro/Handoff a ogni milestone.


## Aggiornamento Data Foundation — 23 novembre 2026

La prima slice è stata ampliata:
- MT5 scarica solo candele chiuse (position 1), non la candela corrente in formazione.
- `quality.py` applica controlli deterministici su schema, timestamp, OHLC, tick volume e provenienza.
- I dati Parquet sono organizzati in partizioni giornaliere e aggiornati tramite merge per timestamp, evitando duplicati tra download sovrapposti.
- La CLI mostra il report di qualità e blocca l'archiviazione se il batch non supera i controlli.
- Test locali aggiunti in `tests/test_quality.py`; non eseguiti e non coperti da CI.

**Limite dichiarato:** il refresh corrente scarica una finestra recente di barre e la fonde con lo storico esistente. Il recupero incrementale tramite cursore/ultimo timestamp e la diagnostica dei gap sono ancora da implementare.

**Prossima attività tecnica:** installazione e verifica locale; quindi cursore incrementale, controlli di copertura temporale e gap per timeframe. Dopo questa milestone, iniziare Market Intelligence Engine con swing/struttura e misure riproducibili.


## Ripresa operativa — Data Foundation cursor milestone (23 novembre 2026)

- Codice attuale su `main`: cursore SQLite persistente per source/symbol/timeframe; CLI lo legge e lo aggiorna dopo Parquet + sync-run riusciti.
- M1–D1 usano una finestra di fetch stimata dal tempo trascorso dal cursore, con overlap di due barre; non è un range MT5 esatto e va verificato con test simulati e sul terminale reale.
- W1/MN1 restano su refresh a finestra `--bars`.
- Gap diagnostics produce esclusivamente `GAP_CANDIDATE_REQUIRES_SESSION_CALENDAR`; non è un verdetto di dato mancante. Serve calendario sessioni/festività broker per distinguere chiusure legittime.
- Test aggiunti ma NON eseguiti. Nessun runtime verificato sul PC; nessuna Actions/CI.
- Prossime attività: testare il calcolo della finestra incrementale con adapter MT5 simulato, controllare copertura e recupero dopo interruzioni lunghe, poi costruire Market Intelligence Engine (prima struttura/swing multi-timeframe).
- Regola invariata: MT5 read-only; nessun invio ordini, nessun live trading.


## Ripresa operativa — prima slice MIE (23 novembre 2026)

- Nuovo modulo `src/market_intelligence/features.py`: true range, ATR, realized volatility, candle range/body, swing high/low confermati.
- Regola anti-look-ahead: ogni swing ha `pivot_time` e `confirmed_at`; non può essere considerato noto prima di `confirmed_at`.
- CLI: `python -m market_intelligence analyze-features --symbol XAUUSD --timeframe M15`. Legge le partizioni OHLC Parquet e produce `features/<symbol>/<timeframe>/feature_bars.parquet` e `swing_events.parquet`.
- Parametri configurabili: `--swing-left`, `--swing-right`, `--atr-period`, `--volatility-period`, `--bars`. I default sono valori tecnici iniziali, non soglie operative o parametri validati.
- Test MT5 simulati e test feature aggiunti ma NON eseguiti. Nessuna verifica su terminale reale, nessuna Actions/CI.
- Prossimo passo: costruire struttura HH/HL/LH/LL e BOS/CHoCH con eventi causali, poi livelli di liquidità e market state. Nessun ordine o live trading.


## Aggiornamento MIE — struttura swing (23 novembre 2026)

- `structure.py` classifica gli swing in HH/HL/LH/LL e uguaglianze (EQH/EQL).
- Rileva break di swing confermati tramite close crossing e distingue break iniziale, BOS e CHoCH rispetto alla direzione precedente. Questa è la prima logica strutturale, non ancora una definizione completa di trend/regime.
- Temporalità: MT5 usa timestamp di apertura barra. Swing confermato soltanto all'apertura successiva alla chiusura della barra destra; break disponibile all'apertura successiva alla candela che ha chiuso oltre il livello. Non usare pivot_time come disponibilità dell'informazione.
- `analyze-features` salva feature bars, swing events classificati e structure events.
- Test aggiunti, non eseguiti. Prossimo: test end-to-end, snapshot Market State versionato, livelli giornalieri/sessione. No ordini/live.


## Aggiornamento MIE — liquidity e Market State v0.1 (23 novembre 2026)

- Nuovo `liquidity.py`: Previous Day/Week/Month High/Low, calcolati da periodi UTC completati. I livelli hanno `available_at` e non vengono esposti prima del primo dato del periodo successivo.
- Limite: periodi UTC provvisori, non rollover/session calendar del broker; session highs/lows, holiday calendar e POC/VAH/VAL non implementati.
- Nuovo `market_state.py`: snapshot JSON schema `0.1.0`, con latest OHLC, feature, swing/eventi confermati, livelli già disponibili, data quality, incertezze e missing information.
- CLI `analyze-features` produce anche `previous_period_levels.parquet` e `market_state.json`.
- Regime/direzione/volatilità/sessione sono deliberatamente `UNKNOWN` fino ai moduli di classificazione dedicati.
- `src/README.md` aggiornato con comandi e output.
- Test aggiunti ma NON eseguiti. Nessun test locale, nessun MT5 reale, nessuna CI/Actions.
- Prossimo: regime classifier deterministico e liquidity swing-level state machine; successivamente multi-timeframe alignment. No execution/live.


## Aggiornamento MIE — regime detection (23 novembre 2026)

- `regime.py`: regime euristico deterministico con directional efficiency e ATR ratio: TREND/RANGE/COMPRESSION/EXPANSION/TRANSITION/UNKNOWN.
- Parametri CLI: `--regime-efficiency-period` (20) e `--regime-baseline-period` (50); soglie nel modulo sono iniziali, non calibrate.
- Warm-up insufficiente = UNKNOWN. Market State integra il regime solo se disponibile entro `as_of`; direzione e sessione restano UNKNOWN.
- `analyze-features` ora applica quality gate ai dati storici e salva `regime_bars.parquet` oltre agli output precedenti.
- Test aggiunti ma NON eseguiti. Nessuna CI/Actions, nessun runtime MT5 verificato.
- Prossimo: state machine livelli di liquidità, EQH/EQL con tolleranza tick-size/ATR, test dei livelli, poi multi-timeframe e session calendar.


## Aggiornamento MIE — regime e storico Market State (23 novembre 2026)

- Classificatore `regime.py`: TREND/RANGE/COMPRESSION/EXPANSION/TRANSITION/UNKNOWN da directional efficiency e ATR ratio. Soglie heuristic, non calibrate; warm-up = UNKNOWN.
- Market State schema 0.1.0 integra regime e volatility state; direction/session restano UNKNOWN.
- SQLite ora conserva `market_state_snapshots` append-only, hash SHA-256 e deduplicazione contenuto. `market_state.json` è solo la vista latest.
- `analyze-features` applica qualità OHLC prima dell'analisi e registra ogni snapshot.
- Test aggiunti ma NON eseguiti. Nessuna CI/Actions o validazione locale.
- Prossimo: stati dei livelli di liquidità e equal highs/lows; poi multi-timeframe/session context.


## Aggiornamento MIE — liquidity pool lifecycle (23 novembre 2026)

- `liquidity.py` crea pool candidate di Equal Highs / Equal Lows da almeno due swing confermati. La tolleranza è il massimo tra tick-size × ticks e ATR alla conferma × quota ATR; parametri configurabili, non calibrati.
- Disponibilità del pool = conferma del membro più recente, evitando look-ahead.
- Lifecycle eventi: ACTIVE → TESTED → SWEPT o BROKEN. Gli eventi diventano osservabili all'apertura della barra successiva. INVALIDATED non è inferito.
- CLI integra pool e transizioni nello snapshot Market State e produce `swing_liquidity_pools.parquet` e `liquidity_state_events.parquet`.
- Parametri CLI: `--tick-size`, `--liquidity-tolerance-ticks`, `--liquidity-tolerance-atr`. Impostare tick-size solo dopo aver letto le specifiche reali del simbolo broker.
- Test aggiunti ma NON eseguiti. No CI/Actions, no runtime reale.
- Prossimo: MTF context builder point-in-time; ogni timeframe deve contribuire solo con informazioni già disponibili all'istante di analisi.


## Aggiornamento MIE — multi-timeframe context (23 novembre 2026)

- `multi_timeframe.py` costruisce contesto point-in-time da archivi feature per timeframe.
- Regola: timestamp OHLC = apertura; una barra contribuisce solo dal successivo bar open. L'ultima barra di ciascun file senza successiva è esclusa anche se il suo timestamp è precedente ad `as_of`.
- Direzione per timeframe deriva dall'ultimo evento BOS/CHoCH già disponibile; regime/efficiency/volatility sono letti dalla stessa barra completata.
- Output alignment: evidenza coerente, conflitto, o evidenza insufficiente. Nessun voto di maggioranza e nessuna scelta automatica di direzione.
- CLI: `python -m market_intelligence analyze-mtf --symbol XAUUSD --timeframes W1,D1,H4,H1,M15,M5,M1`; output `multi_timeframe_context.json`.
- Test aggiunti, NON eseguiti. Prima di questo comando occorre aver eseguito `analyze-features` sui singoli timeframe.
- Prossimo: framework sessioni configurabile per broker/strumento e output contract MIE più ricco. Nessun trading execution.


## Aggiornamento MIE — session range framework (23 novembre 2026)

- Nuovo `sessions.py`: session high/low per definizioni esplicite di timezone/start/end, incluse sessioni overnight. Usa IANA timezone database e quindi conversione DST.
- Non sono predefiniti orari di Asia/Londra/New York come regole broker. `config/sessions.example.json` è un esempio da adattare, non un calendario certificato.
- Le sessioni incomplete non producono livelli; disponibilità dal primo bar open osservato a/oltre l'end configurato.
- CLI: `analyze-features --sessions-config config/sessions.json`; output `session_levels.parquet` e livelli nello snapshot.
- Test aggiunti, NON eseguiti.
- Prossimo: output contract MIE con gerarchia Facts/Measurements/Events/Interpretations/Hypotheses/Conditions e snapshot per timeframe.


## Aggiornamento operativo — Knowledge Engine e corpus PDF (23 novembre 2026)

Il corpus della Libreria è stato contato: 87 PDF totali, di cui 86 pertinenti al trading (84 nella cartella TRADING 📈, più Trading note.pdf e Sistema Istituzionale di Trading Oro-Nasdaq.pdf); un PDF EdilMotion è escluso. Questo è un inventario Library, NON una prova che i file siano presenti sul PC o già studiati dal runtime.

Il componente responsabile della lettura è il **Knowledge & Methodology Engine (KME)**. Deve acquisire i PDF, verificare hash e pagine, estrarre testo/OCR, isolare definizioni, regole, esempi e casi studio, indicizzare e fornire evidenze citabili agli specialisti. Market Analyst, Methodology Analyst, Scenario Analyst e Research Reviewer sono consumatori distinti; nessun singolo agente deve improvvisare una lettura totale del corpus.

Fonti consultate per IPDA: `Market_Maker_Secrets_e_Book_compressed.pdf` e `ilide.info-basic-of-crt-pr_...`. Le fonti descrivono Dealing Range, IRL, ERL, BSL/SSL e imbalance. Non trattare le transizioni IRL↔ERL come certezza o regola universale.

Nuovi file su main:
- `docs/05_KNOWLEDGE_METHODOLOGY_ENGINE.md`
- `src/market_intelligence/knowledge.py`
- `src/market_intelligence/ipda.py`
- `tests/test_ipda.py`

Il classificatore IPDA è una prima lente geometrica point-in-time, non un sistema completo IPDA e non un segnale. Mancano ingestion/OCR del corpus, casi studio strutturati, FVG, range selection e integrazione agenti. Test non eseguiti; nessun test runtime o PC dichiarato.

### Prompt per la prossima chat
Riprendi il repository privato `FrancescoRai/market-intelligence-adaptive-trading.` sul branch main. Rispetta sempre: italiano, commit diretti su main, niente PR/branch/Actions/CI, non eseguire test ora (aggiungerli sì), non dichiarare verifiche non svolte, nessun live trading o invio ordini. Non ripetere audit documentali generali: sviluppa il sistema concretamente.

Stato: Data Foundation MT5 read-only e prime feature MIE presenti; swing/struttura/regime/liquidità EQH-EQL/sessioni/MTF implementati con test non eseguiti. Nuovi moduli KME e IPDA: `knowledge.py`, `ipda.py`, test `test_ipda.py`; specifica `docs/05_KNOWLEDGE_METHODOLOGY_ENGINE.md`. Corpus Library: 86 PDF pertinenti al trading (84 nella cartella TRADING 📈 + Trading note.pdf + Sistema Istituzionale di Trading Oro-Nasdaq.pdf); il conteggio non implica che siano importati/estratti localmente.

Prossimo obiettivo: costruire il Source Registry locale e la pipeline di importazione PDF con SHA-256, deduplica, page count, estrazione testo, OCR selettivo e report di copertura per ogni pagina. Ogni definizione, regola e caso studio deve conservare documento, hash, pagina, sezione, testo sorgente e stato di verifica. Distinguere CASE_STUDY da EXAMPLE e da CONCEPT. Poi implementare FVG/imbalance causalmente e collegare dealing range, IRL/ERL, BSL/SSL, swing, EQH/EQL e FVG. Non confondere una classificazione dentro/fuori range con la validità metodologica del livello. Per ogni regola IPDA mantenere alternative, condizioni, invalidazioni e controevidenze. Non inventare che i PDF sono già letti dal runtime. Aggiornare Registro e Handoff a ogni milestone.


## Aggiornamento tecnico — FVG causale (23 novembre 2026)

Aggiunti `src/market_intelligence/fvg.py` e `tests/test_fvg.py`. Il detector identifica imbalance a tre candele bullish/bearish e rende l'evento disponibile solo all'apertura della candela successiva alla terza, evitando look-ahead. È ancora standalone: non integrato in CLI, Market State, lifecycle di mitigazione o IRL/ERL. Test aggiunti ma non eseguiti.

Prossimo passo immediato: integrare FVG nel pipeline MIE e nello snapshot per timeframe; poi aggiungere lifecycle mitigated/filled con definizioni esplicite e test point-in-time. Non classificare automaticamente ogni FVG come target valido o IRL senza dealing range e contesto.

## Aggiornamento operativo — ontologia universale (23 novembre 2026)

Correzione architetturale importante: IPDA/IRL/ERL è soltanto un caso di applicazione. Il KME deve catalogare e applicare la stessa procedura a ogni metodologia e concetto contenuto nelle fonti, anche quelli non ancora emersi nelle conversazioni.

Nuovo modulo `src/market_intelligence/methodology.py`:
- Ontologia seed multi-dominio (struttura, liquidità, imbalance, supply/demand, range/time, Wyckoff, volume, price action, quantitativo, risk, macro, intermarket).
- Contratti per concetto, regola metodologica e assessment point-in-time.
- Stati espliciti: una voce parte da UNMAPPED e non diventa conoscenza verificata senza evidenze sorgente.
- Assessment con evidenze pro/contro, prerequisiti, condizioni, invalidazioni, alternative e missing inputs.

Test: `tests/test_methodology.py`, aggiunti ma non eseguiti.

**Prossimo obiettivo:** Source Registry e ingestion dei PDF, estrazione esaustiva pagina per pagina e popolamento dell'ontologia dai documenti reali. La lista seed non sostituisce la scoperta automatica dei concetti presenti nelle fonti.


## Source Registry — implementazione iniziale

Nuovo modulo `src/market_intelligence/pdf_registry.py` con hash SHA-256, metadati PDF, estrazione pagina per pagina tramite pypdf e report copertura/OCR_REQUIRED. Extra di installazione: `pip install -e ".[pdf]"`. Test in `tests/test_pdf_registry.py`, non eseguiti.

Il registry non equivale ancora all'importazione degli 86 PDF. I documenti della Libreria ChatGPT non sono automaticamente file locali: per l'ingestion completa servirà trasferirli nel corpus locale e poi lanciare una scansione batch. OCR e analisi semantica non sono ancora implementati.


## Ripresa 2026-11-23 — Sorgenti Pine recuperate

Leggere anche `docs/13_MATRICE_TRACCIABILITA_PINE.md`. La fonte primaria è `Sistema Istituzionale di Trading Oro-Nasdaq.pdf` nella Libreria ChatGPT (67 pagine; SHA-256 della copia analizzata: `0ffb602f8f2ff4434ee50e0b8e1803008e3965028ba8dc963fcdc4408ad40cdc`). I tre codici sono: Contrarian Level Strength PRO v20 FIX, pp. 17–21; AMD, pp. 35–38; TrendSurfer Pro 8.6, pp. 38–57. Il titolo TrendSurfer riporta 8.6 mentre la dashboard riporta v.8.67: non normalizzare la discrepanza senza fonte.

La matrice v0.1 è un inventario per famiglie, NON la scomposizione completa funzione per funzione. Il prossimo lavoro è completare la tracciabilità dettagliata di tutti gli input, blocchi, formule, stati, funzioni/chiamanti, output, dipendenze, causalità/repaint, primitive condivise, test e limiti. Non implementare ancora i tre adapter.

Prime cautele già identificate: ATR Pine deve essere confrontato con ATR SMA in `features.py`; Order Flow CLS è stimato da OHLC e non è bid/ask delta; AMD FVG ha soglia ATR, retest e mitigazione oltre al FVG base; TrendSurfer Master Trend è una composizione di filtri già conteggiati; score/probabilità e statistiche Pine non sono calibrati; gestione trade resta separata dalla Market Intelligence. Test, runtime, backtest, CI e Actions non eseguiti.


## Ripresa 2026-11-23 — Requisito Operating Intelligence / Macro Surveillance

Leggere obbligatoriamente `docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md`, oltre ai documenti 11–13. Il prodotto deve sorvegliare i mercati e produrre briefing mattutini/settimanali e aggiornamenti intraday, integrando macroeconomia, banche centrali/Fed, CPI/PCE/NFP/FOMC, tassi e rendimenti reali, USD, intermarket, geopolitica, news, calendario, prezzo e struttura.

Per gli eventi economici costruire dossier pre-evento con consenso e snapshot point-in-time, precedenti/revisioni, indicatori anticipatori/nowcast documentati, scenari sopra/in linea/sotto le attese e canali di trasmissione per XAUUSD/Nasdaq; dopo l'evento confrontare actual e consenso e misurare reazione/follow-through/reversal. Non usare regole direzionali automatiche né percentuali non calibrate. Ogni scenario deve avere prove pro/contro, fonti, timestamp, trigger, invalidazione, orizzonte e incertezza. Conservare Forecast Ledger immutabile e no-trade.

AI per sintesi/ipotesi/critica; motori deterministici per misure e rischio. Nessun ordine reale e nessuna promessa di accuratezza 100%. La specifica macro è ora formalizzata, ma non implementata.

Priorità tecnica attiva: continuare la matrice Pine funzione-per-funzione, iniziando da Contrarian; nessun adapter finché la tracciabilità non è completa.


## Contrarian — prima scomposizione dettagliata

Consultare `docs/15_ANALISI_DETTAGLIATA_CONTRARIAN.md` e la matrice `docs/13_MATRICE_TRACCIABILITA_PINE.md`. L'analisi statica copre parametri/preset, livelli, approach/touch, strength, proxy pressione OHLC-volume, divergenza MACD, filtri, qualità livello, rejection/break/fake/sweep, MTF, decisione, score, stato trade/statistiche e alert. Non è ancora replica validata: verificare causalità pivot/MTF, gestione stato, collisioni di eventi, priorità decisionale e bias statistici. Proseguire con AMD; nessun adapter prima del confronto completo.


## Knowledge base metodologica

Non limitare l'intelligenza ai tre Pine Script. Studiare e tracciare gli 86 PDF pertinenti indicati nel progetto, conservando fonte/pagina, definizione, condizioni, controesempi, limiti e stato di validazione. Formalizzare anche CRT e MSNR (Malaysian Support and Resistance, role reversal) come metodologie candidate insieme a IPDA, Wyckoff e ai framework trovati nei documenti. Non assumere superiorità a priori: valutare contesto di applicabilità e risultati in replay/out-of-sample.


## Requisito aggiunto — memoria temporale, analisi ricorsiva e swing

Leggere le sezioni 18–20 di docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md. Il sistema deve analizzare ogni volta il giorno precedente, l'intera settimana di riferimento (lunedì include il venerdì precedente), l'intero mese e il regime storico. Gli orizzonti devono essere collegati, con cutoff/timezone/periodo/fonti dichiarati e confronto esplicito con briefing e forecast precedenti. Non ripartire da zero e non riscrivere il passato.

Per CPI/PCE/NFP/FOMC valutare anche scenari swing su oro e Nasdaq, distinguendo dato, pricing, reazione iniziale e follow-through. L'eventuale posizionamento istituzionale è un'ipotesi: richiede proxy indipendenti (COT con ritardo, OI/volumi, opzioni, flussi/ETF, dati price-volume), con limiti e interpretazioni alternative. Non attribuire intenzioni agli istituzionali dal solo prezzo. La proposta swing resta assessment condizionato, può concludere no-trade e richiede challenge/falsificazione. Nessun ordine reale.

L'utente richiede esplicitamente una revisione critica e non compiacente: evidenziare errori, contraddizioni, lacune e assunzioni deboli, anche quando ciò significa dissentire dalla sua ipotesi.


## Requisito aggiunto — ricerca esterna, sentiment e routing adattivo

Consultare le sezioni 21–22 di docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md e il capitolo corrispondente nel Blueprint. Integrare confronto critico con ricerca accademica/istituzionale, economisti, strategist, trader e community; citare fonti e timestamp, distinguere fatti/interpretazioni/previsioni e cercare attivamente argomenti contrari.

Progettare un modulo separato per retail/social sentiment (Reddit e altre piattaforme candidate) e valutare Finnhub per news/calendario/dati in base agli endpoint effettivi. Non presumere API gratuite, copertura o licenze: verificare termini, limiti, latenza, storico e costo prima degli adapter. Il contrarian retail è un'ipotesi da validare out-of-sample, mai una regola automatica o prova di flussi istituzionali. Attenzione ai vecchi placeholder statici (es. LONG 82%): non sono dati reali e vanno esclusi.

Introdurre un Router adattivo: lettura macro/swing, Wyckoff, CRT, MSNR, IPDA/AMD, trend e contrarian possono coesistere su timeframe diversi, con trigger/invalidazioni distinti e deduplicazione delle evidenze. Un unico Risk/Position Manager deterministico mantiene autorità sul rischio. Nessun ordine reale.


## AMD — scomposizione tecnica prima tranche

La matrice `docs/13_MATRICE_TRACCIABILITA_PINE.md` ora include AMD-01…AMD-13, flusso causale, parametri, mapping con primitive esistenti e rilievi AMD-G01…AMD-G12. Punto importante: il Pine dichiara `fvgZones = array.new<FvgZone>()` senza `var`, possibile problema di persistenza da verificare in TradingView. Pending retest senza expiry/invalidation, gestione intrabar e statistiche BE richiedono attenzione. Non implementare adapter né modificare runtime finché l'audit dei tre sorgenti non è completo.

Confronto repository: `src/market_intelligence/fvg.py` è già un detector FVG a tre candele causale, con disponibilità al bar open successivo; AMD va modellato come filtro/contestualizzazione + state machine + zone lifecycle, non come un secondo detector FVG. `sessions.py` gestisce timezone IANA/DST; è preferibile al fixed UTC offset del Pine. `features.py` usa ATR rolling SMA e non replica Pine `ta.atr`.



### AMD — esito della verifica causale approfondita

La rilettura del Pine completo ha precisato i rischi: `fvgZones` è dichiarato senza `var` (a differenza degli array trade/pending), quindi il lifecycle delle zone FVG non persiste tra barre; il pattern FVG può essere confermato dopo uno sweep pur includendo candele precedenti allo sweep; BE/trailing modificano lo stop con high/low della stessa barra prima del test d'uscita; il limite maxPyramid esclude i pending nonostante il tooltip dichiari il contrario; i breakeven incrementano anche il contatore vittorie; sessioni basate su offset UTC fisso e assegnate con priorità TF1/TF2/TF3; retest assegna un fill teorico sul bordo senza sequenza intrabar dimostrabile. Tutto documentato come AMD-G01 e AMD-G13…G18 in `docs/13_MATRICE_TRACCIABILITA_PINE.md`.

Vincolo per l'implementazione futura: un FVG deve portare i timestamp delle tre candele e l'available_at; lo sweep deve avere un timestamp point-in-time; la regola di sequenza deve essere esplicita. Zone, pending setup e simulazione trade sono lifecycle distinti. Nessun adapter finché non è concluso anche TrendSurfer e la matrice completa.



### TrendSurfer — stato audit

È iniziata l'analisi dettagliata in `docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md`. La prima tranche copre filtri globali, MT Candles, score volatilità, ATR Mode, Butterworth, VIDYA/volume, sweep, BPR, OB, Master Trend e sessioni. Da verificare con particolare attenzione: pairing BPR tra FVG dello stesso/opposto tipo; request.security HTF e disponibilità causale; doppio conteggio dei filtri compositi; semantica reale di volume e sessioni. La scomposizione funzione-per-funzione non è conclusa: nessun adapter prima del completamento dell'audit.


### TrendSurfer — seconda tranche audit completata (23 novembre 2026)

Consultare le sezioni 12–18 di docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md e la matrice docs/13_MATRICE_TRACCIABILITA_PINE.md (TS-G01…TS-G14).

Risultati: ricostruiti Sweep 1 (wick breach + close reclaim) e Sweep 2 (close oltre swing e successivo rientro), timestamp causale dei pivot, aggiornamento lastSweepBar solo dopo filtri; BPR pairing c1–c4 senza controllo esplicito della direzione opposta e possibile pairing multiplo; HTF BPR request.security senza contratto esplicito di barra chiusa/lookahead; Session Engine con range default di 15 minuti, external rejection a due fasi e midline rejection; TP consensus a cinque conferme correlate, anomalous TP separati; Trade Manager con partial, BE/trailing dalla barra successiva e assunzioni OHLC.

Correzione importante: il codice commenta esplicitamente che BE e trailing sono attivi dalla candela successiva. Non affermare che lo stop appena aggiornato possa essere colpito nella stessa candela; resta però impossibile ricostruire la sequenza intrabar dai soli OHLC. Il modello non include un fill engine realistico e costi completi.

Prossimo lavoro: completare audit Order Block (creazione, lifecycle, invalidazione, overlap, rejection, MTF e call site), funzioni TP secondarie, input/call site e alertcondition. Poi fare una revisione incrociata finale dei tre script e chiudere la matrice prima di qualsiasi adapter. Non modificare runtime e non creare adapter finché la tracciabilità non è completa.

Vincoli invariati: commit diretti su main; niente PR/branch/merge/Actions/CI; aggiungere test ma non eseguirli; nessun live trading o invio ordini; niente probabilità calibrate senza validazione. Registro aggiornato in docs/03_REGISTRO_AVANZAMENTO.md.


### TrendSurfer — audit Order Block (23 novembre 2026)

Aggiornati docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md sezioni 19–20 e docs/13_MATRICE_TRACCIABILITA_PINE.md con TS-G15…TS-G22.

Punto critico: il tooltip descrive l'ultima candela opposta all'impulso, ma il codice seleziona il minimo low (bullish) o massimo high (bearish) nel lookback senza controllare il colore. La box è disegnata retroattivamente dalla base candle ma diventa disponibile sulla barra impulso. Il filtro overlap controlla solo zone same-side; il touch non mitiga; invalidazione su close oltre il bordo o expiry. Rejection usa wick estremo dentro la zona e close-extreme > soglia, non wick-only; funzione non esplicitamente confermata a close, benché gli alert siano once_per_bar_close. Lo z-score non ha fallback esplicito per deviazione standard nulla.

Prossimo: audit di tutte le funzioni residue, input e call site (inclusi TP, alert, session helpers e dipendenze), poi revisione incrociata completa della matrice. Non implementare adapter/runtime prima del completamento. Conservare distinzione tra comportamento del Pine e validità metodologica di un Order Block.

Vincoli invariati: commit diretti su main; niente PR/branch/Actions/CI; test solo scritti, non eseguiti; nessun live trading/ordine.


## Requisito prodotto non negoziabile — Market Intelligence oltre i tre indicatori

Non perdere la visione complessiva già formalizzata in docs/11_BLUEPRINT_OPERATIVO_MARKET_INTELLIGENCE.md e docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md. L'obiettivo non è tradurre tre indicatori in un bot di segnali: è una Market Intelligence autonoma che sorveglia XAUUSD/Nasdaq e integra price action/struttura/liquidità/volatilità multi-timeframe, macro/Fed/banche centrali, CPI/PCE/NFP/FOMC, rendimenti nominali/reali e Treasury, USD/DXY, intermarket, geopolitica, news/calendario, ricerca Internet e social/crowd sentiment.

I tre Pine sono adapter/evidence providers specializzati: TrendSurfer (trend, pullback, continuation, sweep/BPR/OB/session/TP), AMD (accumulazione-manipolazione-espansione e FVG sequenziale), Contrarian (livelli, approach, pressione OHLC proxy, sweep/rejection). Non sono tre voti BUY/SELL né il cervello del sistema. Ogni evidenza deve portare provenance, timestamp, available_at, timeframe, formula, filtri e dipendenze; il Router deve evitare doppio conteggio e può scegliere più framework o nessuno. CRT, MSNR, IPDA, Wyckoff e altri concetti estratti dai PDF restano metodologie candidate da formalizzare e validare.

L'Operating Intelligence deve produrre briefing mattutini/settimanali, monitoraggio intraday su cambiamenti significativi, dossier pre/post evento, scenari condizionati, analoghi storici e Forecast Ledger point-in-time immutabile. Per CPI/PCE/NFP/FOMC distinguere previsione del dato, consenso snapshot, pricing, reazione iniziale e follow-through/reversal; non applicare regole meccaniche dato→direzione.

External Research & Crowd Intelligence è parte integrante, non accessoria: cercare fonti ufficiali, accademiche, economisti, strategist, trader e community; raccogliere Reddit/altre piattaforme e valutare Finnhub/provider solo dopo verifica di endpoint, copertura, termini, latenza, storico e costo. Separare attenzione/volume social, direzione, intensità, dispersione, bot/spam/duplicati, qualità campione e timestamp. Non fondere sentiment retail con COT/OI/opzioni/flussi istituzionali e non dedurre intenzioni istituzionali dal sentiment o dal prezzo. L'ipotesi contrarian va validata out-of-sample e non genera ingressi autonomi. Ogni tesi deve subire challenge con argomenti contrari e può concludere no-trade.

AI per ricerca, sintesi, ipotesi, confronto e falsificazione; calcoli, eventi, ledger e rischio con componenti deterministiche. Un solo Risk/Position Manager centrale. Nessun ordine reale. Non dichiarare probabilità calibrate senza validazione. I placeholder statici (es. LONG 82%) sono dati non validi.



### TrendSurfer — aggiornamento entry router/session LTF (23 novembre 2026)

Consultare docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md sezioni 21–24 e docs/13_MATRICE_TRACCIABILITA_PINE.md TS-G23…TS-G34. Corretto il conteggio TP: otto componenti possibili, cinque attive di default; minTPConfirmations=5 equivale al quorum completo delle cinque attive. K-Candle è body engulfing, PD level touch è intrabar, i master filter variano per detector, alertcondition e alert() possono avere frequenze differenti. Entry mode del Trade Manager seleziona numerosi detector; Anomalous TP mappa marker bear→entry long e marker bull→entry short. First Stochastic/MT Candle sono transizioni. MT Line First Touch non attende close. Session ranges possono usare intrabar 1m via request.security_lower_tf e fallback OHLC chart.

Prossimo: inventario esaustivo degli input (nome/default/range/effetto), ricostruzione call graph e dipendenze per ogni segnale, alertcondition/alert() con frequenza, poi revisione incrociata dei tre Pine e chiusura matrice. La visione prodotto in cima a questo handoff è requisito non negoziabile e va mantenuta durante tutto il lavoro: Market Intelligence macro/intermarket/news/web/social sentiment, research debate, storico e Forecast Ledger, Router multi-metodologia; i tre Pine sono solo fornitori di evidenze specializzate. Non ridurre il prodotto a indicator bot.


## Requisito prodotto prioritario — integrazione completa della Market Intelligence

Leggere docs/17_CONTRATTO_INTEGRAZIONE_MARKET_INTELLIGENCE.md insieme a docs/11_BLUEPRINT_OPERATIVO_MARKET_INTELLIGENCE.md e docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md. Questo requisito è centrale e non va perso mentre si completa l'audit Pine.

Il sistema finale non deve essere un combinatore di tre segnali. TrendSurfer, AMD e Contrarian forniranno evidenze specializzate con provenance, available_at, filter mask e dipendenze; non voti BUY/SELL. TrendSurfer contribuisce trend/momentum/session/rejection/BPR/OB; AMD la sequenza range-manipolazione-imbalance; Contrarian la qualità/interazione livelli e le reazioni. Evitare doppio conteggio e mantenere le differenze semantiche del sorgente.

La Market Intelligence deve inoltre sorvegliare macro/Fed/CPI/PCE/NFP/FOMC, tassi nominali/reali, USD, intermarket, geopolitica, news e calendario; cercare sul web fonti ufficiali, accademiche, analisti, strategist e trader per stress-testare gli scenari; raccogliere social/crowd sentiment (Reddit e altre piattaforme candidate) con qualità campione, bot/spam/duplicati, copertura, timestamp e limiti. Finnhub e Reddit API sono candidati da verificare, non integrazioni gratuite/approvate. Distinguere retail sentiment da sell-side consensus, COT, OI, opzioni e flussi. Nessun contrarian automatico.

Il Router adattivo deve valutare macro/swing, TrendSurfer, AMD/IPDA, Contrarian, Wyckoff, CRT, MSNR e framework emersi dagli 86 PDF, per timeframe e contesto, mantenendo trigger/invalidazioni distinti e deduplicando evidenze. AI per ricerca/sintesi/critica; calcoli e Risk Engine deterministici. Scenari con pro/contro, fonti, trigger, invalidazione, orizzonte, incertezza e no-trade. Forecast Ledger point-in-time immutabile e valutazione successiva.

Sequenza: non interrompere l'audit statico attivo; completare la matrice dei tre Pine, poi schema canonico evidenze/provenance e Market State, poi adapter metodologici, KME e provider esterni verificati, Scenario Intelligence/Forecast Ledger, Router e briefing event-driven. Non implementare provider né dichiarare social sentiment reale finché non sono verificate API, licenze, costi e copertura. Nessun adapter prima della matrice completa; nessun runtime/ordine reale ora.


### TrendSurfer — configurazione default e gate (23 novembre 2026)

Consultare docs/16 sez. 25 e docs/13 rilievi TS-G35…TS-G38. I tre time filter sono attivi 06–14/14–22/22–06 con UTC+1 fisso, ma non sono le session ranges Tokyo/London/NY da 15 minuti. BPR display/HTF è attivo mentre BPR Master Filter è off; sweep detector e filtro EMA interno sono attivi mentre Sweep Master Filter è off. TP: cinque moduli attivi (RSI, Stoch, SuperTrend, CCI, Price Action) e quorum 5; correlazione alta, non cinque prove indipendenti. Trade Manager default: Master Trend entry, RR fisso, SL Percent 0.1%, RR 3, BE/trailing/partial/overlap off, showSweepRR off. Non assumere che i default siano validati o raccomandati.

Prossimo audit: inventario esaustivo input e call-site residui, tutte le alertcondition/alert() con frequenza e doppioni, livelli PDH/PDL/PDC e segnali triangolari/volume strength, quindi revisione incrociata finale. La visione prodotto e i requisiti macro/social/router sono ora consolidati anche in docs/17: leggerlo insieme a docs/11 e docs/14; non ridurre il prodotto al combinatore dei Pine.


### TrendSurfer — PD levels, triangle signals e Volume Strength

Consultare docs/16 sezioni 26–27 e docs/13 TS-G39…TS-G43. PDH/PDL/PDC derivano da daily precedente del provider con [1]/lookahead_on e confine provider-specific; touch OHLC è intrabar e c'è mismatch tra tooltip bar close e alert once_per_bar. I triangoli sono catena IIR/Butterworth + EMA/Stochastic + candela + volume relativo + master filters. Volume Strength è un modulo separato con volume/SMA20×5, clamp 1–10, EMA750 come contesto direzionale: non è order flow.

Prossimo: completare inventario input/call-site e catalogo alert completo, inclusi duplicazioni alertcondition/alert(), frequenze e trigger intrabar/close; quindi revisione incrociata conclusiva TrendSurfer. La visione prodotto completa resta in docs/17 e non deve essere persa.


### TrendSurfer — alert catalogue e storico eventi

Consultare docs/16 sezioni 28–29 e docs/13 TS-G44…TS-G48. Catalogate famiglie alert; alertcondition e alert() coesistono e possono duplicare notifiche se entrambi abilitati. Frequenze e gate differiscono; Volume Strength usa once_per_bar_close, PD touch usa once_per_bar nonostante tooltip bar-close. Last Signal Table non è un registro completo. Trade Manager alert sono notifiche di simulazione, non esecuzioni.

Prossimo: inventario completo input/call site e alert residuali, quindi revisione finale della matrice TrendSurfer e confronto con Contrarian/AMD per sovrapposizioni e primitive condivise. Mantenere la visione end-to-end in docs/17 (macro, internet research, social sentiment, Router, scenari e Forecast Ledger).


### TrendSurfer — inventario input

Consultare docs/16 sezione 30 e docs/13 TS-G49…TS-G50. L'estrazione ha contato 268 input univoci: 123 bool, 58 color, 44 int, 20 float, 15 string, 6 session e 2 timeframe, suddivisi in 17 gruppi. Il conteggio non chiude la mappatura: ogni input va associato a default, range/enum, call site e impatto su calculation/state/display/alert. I parametri hardcoded vanno censiti separatamente. Non classificare toggle come puramente visuali senza verificarne i call site.

Prossimo: completare mappatura input→funzioni/call site e alert, poi revisione finale di TrendSurfer e confronto incrociato con AMD/Contrarian. Contratto prodotto end-to-end in docs/17: macro, ricerca internet, social listening, Router, scenari e Forecast Ledger sono requisiti centrali.


### TrendSurfer — Telegram webhook wrapper

Consultare docs/16 sezioni 31–32 e docs/13 TS-G51…TS-G53. tgWrap produce testo o JSON per webhook Telegram, ma Pine non effettua HTTP: la delivery dipende da TradingView. Bot token solo nell'URL webhook protetto, mai in sorgente/input/messaggi; chat_id è dato di configurazione. Escaping JSON parziale, non replicare: usare serializer standard e secret store. Nessun webhook configurato.

Prossimo: chiudere inventario call-site/input/alert e revisione incrociata; poi definire contratti comuni e primitive, senza ancora implementare adapter.


### TrendSurfer — entry e Trade Manager approfonditi

Consultare docs/16 sezioni 33–34 e docs/13 TS-G54…TS-G57. showSweepRR è il gate del ramo di simulazione (default false), non solo display. Entry = close per la maggior parte dei trigger, prezzo linea teorico per First Touch. SL: Percent default 0.1%, Pips o Wick Buffer; pipSize deriva da syminfo e può divergere dal broker/CFD MT5. TP: RR fisso default 3R, Swing Mode usa previous swing valido o fallback, modalità a evento non hanno TP price. Non trasferire questi default nel Risk Engine.

Prossimo: completare call-site/parametri hardcoded e revisione finale dei tre Pine; preservare visione prodotto in docs/17.


### TrendSurfer — parametri hardcoded

Consultare docs/16 sezioni 35–36 e docs/13 TS-G58…TS-G61. Non tutti i periodi sono input: Master Trend EMA4/5/21/SMA50/EMA55/EMA89/EMA750 + RSI14; ATR Mode usa EMA(TR,750), Butterworth 20/2, VIDYA 10/20 con ATR200 e band_distance=0 (bande collassate), K-Candle Stochastic 10/3 vs TP Stochastic 14/3/3, volume SMA20×5 e SuperTrend istanze separate. Non unificare ATR/Stochastic/SuperTrend solo per nome.

Prossimo: call-site mapping completo dei 268 input, parametri hardcoded e alert; quindi revisione finale TrendSurfer e crosswalk tra tre indicatori. Contratto di prodotto in docs/17 resta vincolante.


### Crosswalk evidenze tra i tre Pine

In docs/17 sezione 14 è stata aggiunta la matrice TrendSurfer/AMD/Contrarian per trend, sweep, FVG/BPR, livelli, rejection, volume, volatilità, sessioni, momentum e trade management. Il Router deve ragionare su un grafo primitive→eventi→adapter e deduplicare le evidenze dipendenti, non sommare i segnali. Stesso sweep/break o FVG condiviso non è automaticamente conferma indipendente. Metodologie swing e intraday possono coesistere con trigger/invalidazioni separati.


### TrendSurfer — BPR approfondito

Consultare docs/16 sezioni 37–38 e docs/13 TS-G62…TS-G66. Pairing BPR non impone FVG opposti; può creare più BPR dallo stesso FVG e riusare sorgenti. Il filtro EMA è solo display: BPR invisibili restano attive per il master filter. Candidati FVG senza expiry temporale; bprCount limita box BPR. HTF request.security va trattato provisional fino a close HTF. Prima di replicare decidere la semantica BPR attesa e conservare provenance delle FVG sorgente.


### TrendSurfer — Sweep input mapping e Swing TP

Consultare docs/16 sezioni 39–40 e docs/13 TS-G67…TS-G71. Due pattern: same-bar wick breach/reclaim e delayed re-entry basato su close precedente fuori e close corrente dentro. Pivot ha origin_time retrodatato ma available_at solo dopo N barre. lastSweepBar si aggiorna solo su sweep finale filtrato; il Master Filter è N barre da sweep qualificato. Filtri locali EMA/VIDYA/VWAP sono distinti dai master globali. Swing TP usa il pivot precedente; se fallback RR, tpBar può restare legato al pivot precedente e la linea grafica essere fuorviante.

Prossimo: proseguire mappatura input→call site e audit delle famiglie rimanenti; poi revisione incrociata. Mantenere docs/17 come specifica di prodotto completa.


### TrendSurfer — Trade Manager input map e alert timing

Consultare docs/16 sezioni 41–42 e docs/13 TS-G72…TS-G74. showSweepRR è gate della simulazione; show* per lo più UI, enableBE/trailing/partial modificano stato. Entry non ha gate close globale e alert è once_per_bar: può notificare trigger intrabar poi ritirato. Trade Update misura high/low excursion e non close/fill. BE/trailing diventano efficaci dalla barra successiva. Non trasferire la simulazione nel Risk Engine.


### TrendSurfer — TP System

Consultare docs/16 sezioni 43–44 e docs/13 TS-G75…TS-G78. Otto componenti hardcoded; cinque ON e quorum 5 (tutte le attive), non probabilità né prove indipendenti. TP ha filter mask propria (time/VWAP/MT Candle, anomalous bypass) e non eredita tutti i master filters. Dual quorum favorisce bullish per `not tpBullSignal` nel ramo bear. Anomalous TP è usato come entry contrarian incrociata; exit event conta soltanto TP normali. Conservare evento TP e consumer distinti.


### TrendSurfer — Session Engine rejection

Consultare docs/16 sezioni 45–46 e docs/13 TS-G79…TS-G82. I toggle showTokyo/London/NewYork sono anche data gate: disattivandoli non si creano livelli. External Rejection = close break del bordo + flag persistente + wick retest con corpo oltre il bordo. Midline Rejection = wick/body sulla metà range senza breakout precedente. Il loop restituisce solo il primo match e non espone session/level ID. Preservare event provenance e level IDs nell'adapter.


### TrendSurfer — timezone mismatch

TS-G83 in docs/13 e docs/16 sez. 46.1: tooltip sessioni suggerisce asset timezone automatico, ma getTimezoneString con useUTC=true default usa UTC+1 fisso senza DST; syminfo.timezone solo se useUTC=false. Impatta time filters/sessioni/statistiche. Non copiare: MIE userà timezone IANA e DST.


### TrendSurfer — Master Trend, BF, VIDYA, KCandle (23 novembre)

Consultare docs/16 sezioni 47–52, docs/13 TS-G84…TS-G96 e docs/17 sezione 15. Master Trend state, crossover trigger e Current Trend sono semantiche distinte ma correlate. MT Line Rejection (wick/body close) e First Touch (intersezione OHLC intrabar) sono eventi diversi; Best MT Hour è solo simulazione RR1:1 semplificata. BF/VIDYA rejection hanno detector e filter mask specifiche. VIDYA volume è candle-direction proxy; accumulatori na fino al primo flip. KCandle è body engulfing; showKCandleLines gates anche alert e Golden Area è annidata. Separare sempre calculation/display/alert e registrare filter mask per call site.

Prossimo: completare l'audit Order Blocks (candidatura, selezione candle, overlap, mitigation, rejection e input call-site), poi inventario finale delle funzioni e revisione incrociata. Il Router resta obbligato a integrare macro, news, intermarket, ricerca web e social sentiment: gli indicatori tecnici sono solo un dominio di evidenza.


### TrendSurfer — Order Blocks

Consultare docs/16 sezioni 53–54, docs/13 TS-G97…TS-G104 e docs/17 sezione 16. Detector: z-score close-change su 20, threshold 1.5, breakout close; base candle selezionata per lowest low/highest high nel lookback, senza requisito di colore opposto (tooltip non corrisponde). Zona intero high-low, box retrodatata ma disponibile solo alla barra impulso. Side visibility toggle gates creation; overlap check same-side only. Invalidation close oltre bordo, expiry 100 barre. Rejection richiede low/high dentro zona, non wick oltre bordo. Creation/rejection filter mask differiscono. Non trattare OB come prova di ordini istituzionali; preservare provenance/available_at.

Prossimo: audit finale di funzioni/call site residui e matrice input completa; poi crosswalk dei tre Pine, decisioni semantiche e design adapter. Nessun runtime/test/CI.

### TrendSurfer — Order Blocks, BPR In/Out ed Entry Router

Consultare docs/16 sezioni 53–54 e docs/13 TS-G97…TS-G104 per OB; docs/16 sezioni 59–61 e docs/13 TS-G115…TS-G117 per BPR/Entry Router. Master Filters e filter mask sono in docs/16 sezioni 55–58 e docs/13 TS-G105…TS-G114. OB: la zona base non è l'ultima candela opposta; bull seleziona low minimo, bear high massimo nel lookback. Il filtro EMA è doppio (close impulso + bordo estremo della zona). Overlap controllato solo nella stessa direzione; mitigazione su close oltre il bordo lontano; expiry quando age > max_age. Rejection richiede il wick endpoint dentro la zona e il flag aggregato perde l'ID della zona. I toggle show_bullish_ob/show_bearish_ob influenzano la creazione, non solo il disegno.

BPR In/Out è una transizione close-to-close, filtrata da time/BPR EMA/MT Candle/SuperTrend. L'entry BPR Out aggiunge passesAllMasterFilters e può essere respinta anche se l'evento/alert Out è valido. Entry Signal Router ha filter mask differenti per modalità: non introdurre un filtro universale e registrare sempre quali gate hanno qualificato il trigger. showSweepRR abilita il ramo di simulazione, non soltanto la visualizzazione.

Prossimo gate: chiudere il mapping puntuale input→call-site dei restanti gruppi (inclusi alert, display/data gates e parametri hardcoded), poi revisione finale incrociata dei tre sorgenti. Non creare adapter/runtime prima del completamento e della review della matrice.

La sezione 14.2 di docs/17 traduce questi rilievi in vincoli adapter: provenance/lifecycle OB, BPR source IDs e transizioni close-to-close, separazione event validity/entry eligibility, filter mask versionate e stati provisional/confirmed. Consultarla prima di disegnare i contratti evento definitivi.


### TrendSurfer — Master Filters e filter masks

Consultare docs/16 sezioni 55–56, docs/13 TS-G105…TS-G110 e docs/17 sezione 17. Default: EMA750 e MT Candles ON; VWAP/BF/BPR/Sweep/SuperTrend/VolScore/ATR Mode OFF. Volatility Score è ATR14 relativo a SMA ATR con periodo adattivo per timeframe, non probabilità. passesAllMasterFilters non è universale: ogni detector ha maschera differente. ST filter passa quando la linea è na; nel MIE missing/unknown non deve diventare pass. Ogni evento deve registrare filter_mask effettiva, call_site e snapshot config/dati.

Prossimo: continuare inventario call-site residui e verificare tutti gli alert/indicatori secondari, poi consolidare la crosswalk dei tre Pine e decisioni semantiche pre-adapter.


### TrendSurfer — matrice filter mask cross-call-site

Consultare docs/16 sezione 57, docs/13 TS-G111…TS-G114 e docs/17 sezione 18. Non esiste filter mask universale: Master Trend, MT rejection/first touch, ST flip, OB create/reject, BF/VIDYA, session, EMA750, Sweep, triangoli, Volume Strength, KCandle, BPR alerts e TP consumer hanno combinazioni differenti. ST flip non applica ST Master gate perché l'evento sorgente è proprio il flip. Separare raw observation → detector event → filter assessment per consumer → opportunity → alert → paper simulation.

### TrendSurfer — alert delivery e Telegram

Consultare docs/16 sezioni 28–32 e 62–63, docs/13 TS-G118 e docs/17 sezione 14.3. Molte famiglie duplicano la stessa condizione tra alertcondition() e alert(); TradingView può quindi inviare due notifiche se vengono creati entrambi i tipi di alert. Frequenze once_per_bar e once_per_bar_close hanno semantiche diverse. tgWrap/tgJsonSW coprono solo Trade Manager entry/lifecycle/update, non gli alert indicator-level. MIE deve separare evento canonico, policy temporale, formatter e provider; deduplica per event_id/idempotency key, JSON serializer reale, secret store e delivery log. Nessun alert è un fill o un ordine.

Stato audit TrendSurfer: rilievi univoci TS-G01…TS-G118. Restano inventario/call-site input residui, verifica finale dei tre Pine e review dei contratti evento. Nessun adapter/runtime prima del gate di audit completo.

### TrendSurfer — Triangle Signals e Volume Strength

Consultare docs/16 sezioni 64–65, docs/13 TS-G119…TS-G124 e docs/17 sezione 19. Il trigger triangolo usa IIR custom a sei stadi; Butterworth è un gate separato. Il detector mantiene un hard gate EMA750 anche se il Master EMA750 è OFF e richiede volumeScaled > 5 anche con il volume filter configurabile OFF. Triangle score e Volume Strength sono feature distinte. Volume Strength usa candle direction close>=open + filtro EMA, non aggressor-side; showVolStrengthLabels e hide-on-triangle sopprimono anche alert. Volume/SMA non disponibile = unknown, non zero.

Stato audit TrendSurfer: rilievi univoci TS-G01…TS-G124. Prossimo: completare la mappatura input/call-site residua (soprattutto display/data gates e alert secondari), poi review finale incrociata dei tre Pine e dei contratti evento. Nessun adapter/runtime prima del gate completo.

### TrendSurfer — Time Filters, VWAP break, EMA750 rejection e TP visuals

Consultare docs/16 sezioni 66–68, docs/13 TS-G125…TS-G130 e docs/17 sezione 20. I tre Time Filter sono un OR; tutti OFF equivale a nessun filtro. I background sono solo display e hanno priorità 1→2→3. VWAP Breaking Candles colora soltanto la barra quando open/close attraversano VWAP; non è un entry detector. showEMA750Rejection è invece un gate del detector (oltre a label/alert/entry) e non applica VWAP Master. tpAnomalyLineExtension governa anche la validità temporale delle entry sulle linee TP anomale; non trattarlo come puro display.

Stato audit TrendSurfer: rilievi univoci TS-G01…TS-G130. Prossimo: completare il call-site mapping residuo delle 268 dichiarazioni input, in particolare input di presentation con side effect e alert settings, quindi review incrociata finale dei tre Pine.

### TrendSurfer — Alerts Settings input map

Consultare docs/16 sezioni 28–32 e 69–70, docs/13 TS-G131 e docs/17 sezione 21. I 27 toggle Alerts Settings sono mappati ai rispettivi detector e canali. enablePDAlert è un input separato (PD touch once_per_bar); entryAlertSW/alertSweepTPSL/tradeUpdateAlertSW appartengono al Trade Manager. alertcondition() non contiene una frequenza Pine: è la UI TradingView a configurare la frequenza; alert() ha frequenza esplicita nel codice. Separare event_time/available_at da delivery time/frequency.

Stato audit TrendSurfer: rilievi univoci TS-G01…TS-G131. Restano input/call-site residui e review incrociata dei tre Pine prima degli adapter.

### TrendSurfer — indice completo dei 268 input

Consultare docs/16 sezione 71 e docs/13 sezione 5.32. Sono elencati tutti i 268 input univoci con gruppo sorgente e sezioni audit/call-site principali; conteggio gruppi verificato = 268. Questo chiude l'indice delle dichiarazioni, non la review finale semantica di ogni side effect né la verifica Pine realtime. Prossimo gate: revisione incrociata Contrarian/AMD/TrendSurfer, identificazione primitive condivise e decisione dei contratti evento/adapter. Non implementare adapter/runtime prima della review.

### Revisione incrociata dei tre sorgenti — avviata

Consultare docs/17 sezioni 22–24 e docs/13 sezione 5.33. La crosswalk distingue primitive comuni da definizioni non equivalenti: trend, sweep/liquidità, FVG/BPR, livelli/OB, rejection, volume, volatilità, sessioni, momentum e trade management. Il modello deve mantenere un raw event unico e collegare le interpretazioni metodologiche, senza doppio conteggio. La sezione 24 contiene il gate di completamento pre-adapter.

Prossimo: verificare ciascuna famiglia congiuntamente sui tre documenti sorgente (Contrarian docs/15, AMD docs/13 + PDF source, TrendSurfer docs/16), registrare conflitti e primitive riutilizzabili, poi finalizzare il contratto evento. Nessun adapter/runtime fino alla chiusura del gate.

### Cross-source decision register

Consultare docs/17 sezione 25 e docs/13 sezione 5.34. Ogni famiglia è classificata come primitive riutilizzabile, adapter/state machine specifica o output legacy da non importare. La condivisione richiede equivalenza di formula, unità, causalità, available_at, dati richiesti, missingness e lifecycle; il nome comune non è sufficiente. Prossimo: trasformare questa matrice in una lista di decisioni aperte/chiuse per ciascuna primitive e definire test causali di replay prima del codice adapter.

### Cross-source audit 1/6 — Liquidity, Swing e Sweep

Completata la prima famiglia. Consultare docs/17 sezione 26 e docs/13 sezione 5.35. Non unificare i tre pattern:
- TrendSurfer: pivot swing confermato; same-bar wick reclaim oppure delayed close re-entry.
- Contrarian: livello profilo nearest; wick breach ATR 0.05 + close reclaim same-bar.
- AMD: range rolling compresso; prima escursione oltre un bordo; FVG successivo con close rientrata, ma la prima candela FVG può precedere la manipulation.

La primitive condivisa è la misurazione OHLC-reference con eventi atomici, non un booleano sweep. Conservare reference type/ID, origin_time, available_at, pattern variant, filter mask, source events e correlation group. Sweep Master TrendSurfer è stato derivato da sweep qualificato, non nuova evidenza. Nessun runtime modificato.

Prossima famiglia: FVG e BPR, confrontando primitive FVG base, soglia ATR AMD, retest/mitigation e pairing BPR TrendSurfer. Dopo ogni famiglia aggiornare docs/17, docs/13, Registro e Handoff.

### Cross-source audit 2/6 — FVG e BPR

Completata la seconda famiglia. Consultare docs/17 sezione 27 e docs/13 sezione 5.36. FVG geometrico 3-candle è la base comune; TrendSurfer aggiunge middle-close filter per i FVG candidati BPR, AMD aggiunge soglia ATR, range boundary e manipulation precedente. Contrarian non genera FVG/BPR nel sorgente.

Decisioni: FVG base + predicate versionati; available_at del detector Python resta all'open della barra dopo la terza candela, mentre Pine può essere provisional intrabar. Separare FVG source zone, BPR composite zone e AMD pending retest. BPR conserva source_fvg_ids e pairing version; il pairing sorgente può usare FVG same-direction, generare più BPR e riutilizzare FVG. Display EMA BPR non è validità. AMD-G01 array fvgZones senza var resta difetto statico da confermare su TradingView; non replicare.

Prossima famiglia: livelli, zone e Order Blocks. Confrontare Level Registry esistente, profili manuali CLS, accumulation bounds AMD, PD/session/swing levels e OB TrendSurfer; mantenere lifecycle e origine differenti.

### Cross-source audit 3/6 — Levels, Ranges e Order Blocks

Completata la terza famiglia. Consultare docs/17 sezione 28 e docs/13 sezione 5.37. Decisione: Reference Registry tipizzato con PointLevel, RangeReference e ZoneReference; il Registry comune identifica e traccia gli oggetti, ma i detector mantengono lifecycle specifici.

CLS: point levels manuali profilati 4×6, nearest dinamico, pesi utente e matching ticker substring. AMD: accumulation range rolling aggiornato barra per barra, non due livelli statici; primo breach blocca il lato opposto. TrendSurfer: PDH/PDL/PDC, session high/low, swing/pivot, OB zone e altri oggetti non equivalenti. OB è una zona price-action con origine retrodatata ma available_at alla barra impulso, invalidazione close-through/expiry e overlap same-side.

liquidity.py contiene previous-period levels, swing pools e tracker point-level; sessions.py session highs/lows IANA. Sono primitive utili, ma non ancora un Registry generale. Nessun runtime modificato.

Passaggio completato nella famiglia 4/6: Trend e Momentum (docs/17 §29; docs/13 §5.38).

### Cross-source audit 4/6 — Trend e Momentum

Completata la quarta famiglia. Consultare docs/17 sezione 29 e docs/13 sezione 5.38. TrendSurfer Master Trend table, trigger crossover e Current Trend condividono input e non sono conferme separate. BF è IIR custom, VIDYA usa CMO/volume candle-direction, KCandle è body engulfing; Stochastic TP e Master usano istanze differenti. CLS usa SuperTrend come contesto (blocco OFF di default), MTF EMA9/21 e MACD divergence con pivot confermati. AMD usa EMA750 solo come gate direzionale, non ha un motore trend/momentum autonomo.

Runtime attuale: features/regime/structure coprono OHLC/TR/ATR SMA, realized vol, range/body, swing causali, efficiency/ATR ratio e structure breaks; EMA/RSI/Stochastic/MACD/SuperTrend/VIDYA/BF non sono ancora Feature Engine canonici. Nessun trend score universale; specificare Feature Registry e correlation groups prima di implementare.

Passaggio completato nella famiglia 5/6: Rejection e Acceptance (docs/17 §30; docs/13 §5.39).

### Cross-source audit 5/6 — Rejection e Acceptance

Completata la quinta famiglia. Consultare docs/17 sezione 30 e docs/13 sezione 5.39. Non esiste un rejection event universale: CLS usa wick breach/reclaim, fake break multi-bar e sweep con soglia; AMD usa manipulation + FVG e retest OHLC (non rejection); TrendSurfer ha detector distinti MT/BF/VIDYA/EMA750/OB/session external/session midline, first touch e BPR In/Out.

Primitive geometriche atomiche: wick_touch, wick_penetration, body_side, close_side, same_bar_reclaim, close_break, failed_break/reentry, break_retest_hold, zone_endpoint_inside. Acceptance non è una close oltre il livello: serve una regola esplicita di persistenza/retest/hold nel MIE. Preservare reference IDs, line/zone IDs, sequenze e filter mask per detector/alert/entry. Nessun runtime modificato.

Passaggio completato nella famiglia 6/6: Volatilità, Sessioni e Volume (docs/17 §31; docs/13 §5.40).

### Cross-source audit 6/6 — Volatilità, Sessioni e Volume

Completata la sesta famiglia. Consultare docs/17 sezione 31 e docs/13 sezione 5.40. ATR14 Pine RMA non equivale ad ATR SMA repository; TrendSurfer usa anche ATR14/SMA adattiva, EMA(TrueRange,750) in ATR Mode e ATR200 per VIDYA. Sessioni: AMD UTC+2 fisso, TrendSurfer UTC+1 fisso per time filters e 15m windows per Tokyo/London/NY, CLS senza session gate operativo identificato; sessions.py usa IANA/DST. Volume: CLS relative volume/OHLC pressure proxy, TrendSurfer triangle score/Volume Strength/VIDYA candle-direction accumulation, AMD non usa volume nella sequenza principale; repository non ha ancora Volume Feature Registry feed-aware.

Decisioni: ATR Feature Registry con varianti nominate; Session Engine IANA con profili legacy versionati; Volume Feature Registry con exchange/broker/tick/unknown e missingness esplicita. I fallback legacy CLS non devono diventare neutral score sintetici nel dato canonico. Nessun runtime modificato.

**Le sei famiglie di confronto sono state documentate.** Prossimo gate: review complessiva della matrice e dei contratti, identificazione delle contraddizioni/decisioni residue, definizione di test causali deterministici (scrittura soltanto, non esecuzione) e approvazione documentale prima di qualsiasi adapter.

## Review complessiva e gate pre-adapter — stato corrente

Le sei famiglie sono state confrontate in prima stesura. La review consolidata è in docs/17 sezione 32 e docs/13 sezione 5.41. **Il gate NON è chiuso**: non iniziare adapter o runtime.

Priorità successive:
1. Risolvere/registrare decisioni residue per Reference Registry, FVG/BPR lifecycle e pairing, Feature Registry, acceptance semantics, ATR variants, Session Engine profiles e Volume Feature Registry.
2. Completare il controllo delle dipendenze/call-site residui dei tre sorgenti e chiarire la copertura statica dei PDF vs sorgenti Pine canonici.
3. Scrivere test deterministici per i casi elencati in docs/17 §32.3, senza eseguirli.
4. Definire fixture/replay e policy provisional/confirmed; verifiche TradingView mirate (AMD-G01, HTF/realtime) restano esplicitamente non eseguite.
5. Studiare progressivamente il corpus 86 PDF; concetti senza fonte restano UNMAPPED.
6. Riallineare Registro, Handoff, matrice e README a ogni milestone.

Vincoli invariati: niente merge/PR/branch, niente Actions/CI, niente test eseguiti, niente ordini reali. Nessuna modifica runtime o adapter è stata effettuata in questa fase.

### Piano test causali cross-source

Creato docs/18_PIANO_TEST_CAUSALI_CROSS_SOURCE.md con casi deterministici per tutte le sei famiglie e per provenance/idempotenza. Consultare anche docs/17 §33 e docs/13 §5.42. Il piano è scritto; test non implementati e non eseguiti. Le parity Pine richiedono sorgenti canoniche/fixture TradingView. Il gate §32 resta NON CHIUSO.

Prossimo lavoro: review dei casi docs/18 e decisione dei contratti aperti, poi scrittura dei test (senza esecuzione) prima degli adapter. Nessuna modifica runtime/adapter fino all'approvazione.


## Checkpoint operativo — 23 novembre 2026: prima tranche test causali

Stato repository verificato su `main`; suite già esistente individuata prima di modificare i test. Estesi:
- `tests/test_fvg.py`: confini stretti bullish/bearish e OHLC invalido high<low.
- `tests/test_sessions.py`: DST Europe/Rome spring-forward, ora ripetuta fall-back, finestre sovrapposte.

Mappatura aggiornata in `docs/18_PIANO_TEST_CAUSALI_CROSS_SOURCE.md` §12. La mappatura distingue copertura piena, parziale e casi non implementabili senza adapter/componenti mancanti. I 97 casi non sono tutti implementati.

**Test non eseguiti.** Nessun runtime modificato, nessun test run, nessuna Actions/CI, nessun TradingView/replay/backtest, nessun ordine. Nessun adapter autorizzato; gate pre-adapter NON CHIUSO.

Commit: `a5349e2f9b0177460f03da9f57203c840b820972`, `75a937ea4da4472527e72b299a02768c9ab76130`, `8ce408aa2f56728186f2c77762084c2dc52b937d`, `91e138d634cb4deaa96104c8775dc8aa22a237e7`, `c41bfbaee4b84043bf4002c000b8f1fa06aee655`.

Prossimo: seconda tranche di test solo per comportamenti già presenti e poi decisioni architetturali residue; niente adapter finché il gate non sarà chiuso.


## Aggiornamento checkpoint — 23 novembre 2026: liquidity state tracker

Aggiunti in `tests/test_liquidity_states.py`:
- `test_level_interactions_before_available_at_are_ignored`: non conteggiare interazioni antecedenti alla disponibilità causale del livello.
- `test_equal_low_pool_uses_symmetric_sweep_and_break_rules`: verifica la transizione low-side SWEPT → BROKEN.

La mappatura è in docs/18 §12. Questi test coprono la primitive MIE, non sono parity dei tre Pine. Test scritti ma non eseguiti; nessuna modifica runtime; gate pre-adapter NON CHIUSO.

Commit: `8b99cec8e86b932e39b529b239ab416c978cb940`, `764da7ac895a44ffa33522ad2d51faa8bf86058d`, `42915055a3586dfc39410c879d32711508d1f045`.


## Nuovo checkpoint — 23 novembre 2026: catalogo metodologie e Reference Map

**Correzione di rotta vincolante:** non concentrare lo sviluppo sui test FVG o sulle sole primitive già codificate. Questi test sono manutenzione tecnica limitata e non rappresentano il completamento della Market Intelligence.

Nuovo documento principale: `docs/19_CATALOGO_METODOLOGIE_E_REFERENCE_MAP.md`. Leggerlo integralmente insieme a docs/05, docs/11, docs/14 e docs/17 §34.

Perimetro da coprire: Price Action e supporti/resistenze; livelli statici/dinamici e multi-timeframe; sessioni/opening range; VWAP session/anchored; Volume/Market Profile, POC/VAH/VAL/HVN/LVN; Wyckoff e schematics; ICT/SMC/PD Arrays/IPDA; CRT e varianti; liquidity; supply/demand/OB; Auction Market Theory; order flow/microstruttura; trend/momentum/volatilità; macro/intermarket, news/social/positioning; risk/validation; ulteriori metodologie scoperte negli 86 PDF.

Principio architetturale: Market observations → deterministic primitives → pattern detectors → methodology interpretation → context/regime → scenarios → opportunity assessment → risk/evaluation. Conservare le definizioni attribuite alle fonti, i conflitti, le varianti, i prerequisiti e le invalidazioni. Non sommare come indipendenti più interpretazioni della stessa osservazione.

**Prossima attività prioritaria:** avviare l'inventario approfondito di Price Action/supporti-resistenze e Reference Map (livelli multi-timeframe/istituzionali, sessioni, VWAP e Volume/Market Profile), partendo dai documenti e dagli 86 PDF. Non passare subito a un nuovo batch di test FVG. Poi formalizzare Wyckoff, ICT/SMC/IPDA e CRT con fonti e schede separate.

Nessuna modifica runtime o adapter in questa milestone. Test già scritti restano non eseguiti. No PR/branch/Actions/CI, no backtest, no ordini. Aggiornare Registro/Handoff/README a ogni milestone.


## Checkpoint successivo — 23 novembre 2026: Price Action e Reference Map

Nuovo documento: `docs/20_PRICE_ACTION_REFERENCE_MAP.md`, collegato da docs/19 e docs/17 §35.

Contiene il primo contratto funzionale dettagliato per:
- livelli puntuali, zone, range, benchmark e cluster;
- Price Action e supporti/resistenze, swing, role reversal, trendline e canali;
- PDH/PDL, weekly/monthly levels, session/overnight levels, opening range e initial balance;
- VWAP session/weekly/monthly/anchored e bands;
- Volume Profile/Market Profile, POC, VAH/VAL, HVN/LVN;
- futures/options/positioning-derived references con provider e timestamp;
- interazioni prezzo-reference, causalità, lifecycle, confluence e invalidazioni;
- requisiti specifici per XAUUSD e Nasdaq CFD.

La Reference Map è un servizio condiviso per più metodologie, non un generatore di segnali. Nessuna reference è “istituzionale” senza provenienza. Le definizioni di supporto/resistenza, VWAP e Profile devono essere verificate sulle fonti e sui feed prima di implementare.

**Prossimo:** matrice comparativa delle definizioni Price Action/S&R nelle fonti del corpus, quindi dettaglio delle varianti VWAP e Volume/Market Profile e dei requisiti provider. Poi Wyckoff schematics e ICT/SMC/CRT, non come semplici etichette ma con schede complete. Nessun runtime/adapter in questa fase; test non eseguiti.


## Checkpoint source-backed — 23 novembre 2026: corpus 86 PDF

La Libreria è stata verificata direttamente: 87 PDF totali (84 in `/TRADING 📈/`, 3 nella root); escluso il PDF EdilMotion restano 86 candidati al corpus trading.

Nuovi documenti:
- `docs/21_INVENTARIO_CORPUS_86_PDF.md`: inventario file con Source ID, nome, percorso, famiglia candidata, stato UNREVIEWED e possibili duplicati.
- `docs/22_ANALISI_FONTI_PRICE_ACTION_WYCKOFF_ICT_CRT.md`: prima estrazione con pagine e differenze da fonti Price Action, Wyckoff, ICT/SMC, CRT e Volume/VWAP.

Evidenze da non perdere: Wyckoff in Depth pp.24–35 descrive support/resistance, linee, role reversal e range, ma precisa che non ogni range è accumulazione/distribuzione; pp.37–44 presenta schematics ideali e varianti, non pattern rigidi. La fonte tratta VPOC/VWAP e Profile alle pp.225–226; i claim di magnetismo/ordini pendenti sono affermazioni dell'autore, non fatti universali. How To Trade Price Action collega S/R a swing pivots e trendline/canali. ICT glossary e CRT PDFs richiedono formalizzazione per fonte e confronto tra varianti.

Non dichiarare studiati gli 86 PDF: mancano ancora hash/page count completi, deduplica, estrazione pagina per pagina, OCR/figure e review integrale. Gli estratti semantici sono solo primo accesso alle fonti.

**Priorità:** completare PA/S&R e Reference Map con confronto delle fonti; approfondire VWAP/Volume Profile e livelli istituzionali; poi Wyckoff, ICT/SMC, CRT e tutte le altre metodologie trovate nel corpus. Proseguire anche con macro/intermarket/news/social/Forecast Ledger: la Market Intelligence non si riduce alla parte tecnica.

Nessuna modifica runtime o adapter; nessun test eseguito; no Actions/CI, backtest o ordini.


## Aggiornamento fonti — Price Action e Wyckoff page-level

Docs/22 è stato approfondito con lettura diretta:
- How To Trade Price Action PDF pp.126–134: round numbers, 52-week extremes, moving average/Fibonacci references, role reversal, HTF S/R, prior-session levels e channels.
- Wyckoff in Depth PDF pp.24–35 e 37–44: horizontal S/R, axis lines, trendlines, channels, break non conclusivo, neutral ranges e schematics flessibili.
- IL METODO DI RICHARD WYCKOFF PDF pp.8–11: varianti di accumulazione/distribuzione e casi senza eventi classici.

Nuove decisioni: il Reference Registry deve distinguere livelli psicologici, calculated levels, dynamic benchmark, HTF mapped references e prior-session levels; i break non sono reversal automatici; range neutrali e schematics incompleti sono stati validi. Test derivati saranno scritti solo dopo formalizzazione, senza esecuzione.

Prossimo: completare il confronto PA/S&R, dettagliare VWAP/Profile/auction, quindi Wyckoff, ICT/SMC e CRT multi-fonte. Continuare in parallelo il workstream macro/intermarket/news/social e Forecast Ledger. Non tornare a concentrare la roadmap su FVG.


## Nuovo approfondimento — CRT variants e SMC Order Blocks

Docs/22 è stato esteso con lettura diretta:
- Basic of CRT PDF pp.57–72: variante 3-candle, HTF POI/liquidity, purge/rejection, vincolo body-close, time element, DOL e cinque sottotipi distinti (3C, 2C aggressive, multiple-candle, inside-bar, third-candle purge/revert).
- Smart Money Concept 4.0 Pro PDF pp.152–165, 177–178, 208–209: OB classico, breaker, primary impulse OB, micro-range OB, validation imbalance/non-mitigated e POI composito.

Non codificare un unico CRT o OB generico. Le varianti hanno selection rule e lifecycle diversi; OB+FVG/POI possono condividere le stesse osservazioni e non vanno contati come conferme indipendenti. Le affermazioni su ordini istituzionali restano narrative attribuite, non fatti dimostrati da OHLC.

Prossimo: confronto completo delle fonti CRT e ICT/SMC, poi Wyckoff/PA e volume/auction. Nessuna modifica runtime o adapter; test non eseguiti.


## Checkpoint aggiornato — 23 novembre 2026: matrice comparativa metodologie

### Stato verificato
- Repository: FrancescoRai/market-intelligence-adaptive-trading. — branch main.
- Nuovo documento: docs/23_MATRICE_COMPARATIVA_PRICE_ACTION_METODOLOGIE.md.
- Commit di creazione docs/23: 5167812b777493685c0ab2674e5e10f43a35f9cd.
- La matrice confronta Price Action, Wyckoff, ICT/SMC e CRT su reference/range, eventi, sequenze, prerequisiti, primitive condivisibili e semantiche da non equiparare.
- Fonti page-level consultate in questa tranche: How To Trade Price Action PDF pp.114–134; Wyckoff in Depth pp.24–35 e 37–44; Il metodo di Richard Wyckoff pp.8–11; Smart Money Concept 4.0 Pro pp.152–165, 177–178 e 208–209; Basic of CRT pp.57–72.
- README, docs/19, docs/20 e docs/22 collegati alla nuova matrice.

### Decisioni vincolanti
1. La geometria e gli eventi grezzi possono essere condivisi; la semantica metodologica no, salvo equivalenza dimostrata dalle fonti.
2. Touch, wick breach, close beyond, reclaim, retest, displacement e mancata prosecuzione restano eventi distinti.
3. False breakout/reclaim, Spring/UT, liquidity raid/sweep e CRT purge non sono sinonimi.
4. Un range può restare neutrale/non classificato; non forzare Wyckoff accumulation/distribution.
5. POI è una categoria composita, non un detector atomico. OB, breaker, micro-range OB e FVG restano definizioni versionate.
6. La variante CRT esaminata non definisce tutti i CRT: i cinque sottotipi richiedono schede separate.
7. Il Router può mantenere letture concorrenti, partial applicability, insufficient data o no-opportunity; non usa majority vote.
8. Nessuna modifica runtime/adapter e nessun test in questa milestone.

### Prossima attività
Completare il Batch A Price Action/S&R attraverso le fonti tecniche restanti (Murphy, Defendi, Nison, Ross, Supply & Demand e testi pertinenti), fissando pagine, definizioni, varianti e controesempi. Aggiornare docs/23 e docs/22 soltanto con evidenze source-backed. Successivamente completare il confronto multi-fonte Wyckoff, ICT/SMC e CRT, quindi approfondire VWAP/Profile e requisiti dati/provider. Non tornare a una roadmap dominata dai test FVG.
 

## Nota di accuratezza delle fonti — 23 novembre 2026

La matrice docs/23 distingue ora esplicitamente pagina PDF e pagina stampata del libro Price Action. I riferimenti S/R, livelli calcolati, role reversal, proiezione HTF e canali sono stati ricontrollati sulle pagine PDF 123–134 (libro pp.114–125); market bias su PDF pp.114–117 (libro pp.105–108). Commit di correzione: 877f4f90351d984f7c87b6dae927a54b95326f89.


## Checkpoint Price Action aggiornato — fonte Defendi

Nuova fonte parzialmente letta: G. Defendi, L'analisi tecnica e i mercati finanziari, PDF pp.101–129 (SRC-PA-02). Aggiunti in docs/22 §17 e docs/23 i riferimenti a S/R statici/dinamici, lettura volumetrica dei test, canali, breakout e pullback. Aggiornato docs/21 §10 con Library IDs e stato parziale. Non dichiarare il libro completo, VERIFIED o REVIEWED; hash SHA-256 non calcolato.

Punto metodologico da preservare: la spiegazione dell'autore su posizioni long/short, stop-loss e pressione dei compratori/venditori è una sua interpretazione del volume, non una misura diretta dell'aggressor flow. Il sistema deve conservare questa distinzione.

Commit principali: docs/23 3681183270254954c29d75b300feed006350f95f; docs/22 054ea55bbeb9356305cd92369d20178aeeedd2cc; docs/21 543276a2aa58c31f00de2e379bcd5e33ba411abf.

Prossimo: completare il confronto con Murphy, Nison, Ross e le restanti fonti Price Action/S&R; aggiornare la matrice solo con evidenze page-level.


## Vincolo di continuità — audit integrale Markdown ancora aperto

La lettura dei documenti centrali e delle sezioni operative rilevanti è stata effettuata per questa milestone, ma non dichiarare che ogni file Markdown del repository sia già stato letto integralmente. Restano da passare sistematicamente i documenti archivistici SOURCE 00–10 e PACCHETTO_DOCUMENTALE_INTEGRALE_00-10.md, verificando che non contengano requisiti o decisioni non riportati nei documenti operativi aggiornati. Prima di nuove modifiche architetturali, completare questo audit senza duplicare o sovrascrivere le specifiche correnti.


## Checkpoint Price Action — Nison aggiunto

Nuova fonte parziale SRC-PA-03: Steve Nison, Japanese Candlestick Charting Techniques (1991), file Library ultimatecandlestickbible.pdf. Evidenze recuperate alle pagine stampate 185–193 e 201–207: trendline, S/R, test, volume/durata e change of polarity con volume/open interest. Documenti aggiornati: docs/21 §11, docs/22 §18, docs/23 e docs/20.

Paginazione PDF e figure restano da verificare. Esiste un secondo file Library Nison simile: non dichiarare duplicazione senza hash/confronto. Non convertire test count, volume, OI e durata in uno score composito arbitrario. Nessuna modifica runtime/adapter; nessun test.

Prossimo: completare la lettura delle fonti Price Action/S&R già in Library (Murphy, ulteriori sezioni Defendi, Price Action Breakdown e fonti di Market Profile), verificando i riferimenti pagina. Poi aggiornare la matrice e i criteri di qualità/lifecycle; solo dopo chiudere l'audit Markdown residuo e definire il gate di implementazione.

## Checkpoint istituzionale — 23 novembre 2026

Nuovo documento centrale: docs/24_INSTITUTIONAL_MARKET_STRUCTURE_POSITIONING_EXECUTION.md. La MIE deve ragionare anche da prospettiva istituzionale: partecipanti e mandati differenti, microstruttura, order book/liquidità, inventory e hedging, futures/basis/curve, options/dealer positioning, COT, execution benchmark, market impact e macro/intermarket.

Non ridurre “istituzionale” a ICT/SMC o a etichette smart money. Distinguere osservazione, metrica derivata, inferenza e ipotesi causale. Il solo OHLC/volume CFD non permette di identificare aggressor, dealer inventory, stop run intenzionali o flussi istituzionali. OI aggregato non è direzionale; options OI non dà il segno del dealer gamma; COT è ritardato e deve essere point-in-time; VWAP può essere benchmark di execution ma non prova difesa istituzionale del livello.

Fonti consultate parzialmente: Defendi PDF pp.293–299 (volume/OI/COT) e pp.332–337 (intermarket); I consigli dei grandi trader PDF pp.263–266 (categorie COT e limiti su futures finanziari); estratto preliminare VWAP da Advanced Techniques in Day Trading. Aggiornati docs/19, 20, 21, 22 §19 e 23 §8. Nessuna fonte dichiarata completamente REVIEWED/VERIFIED.

Prossima attività: approfondire fonti primarie e ufficiali su market microstructure, order book, execution/market impact, COT per mercato e options positioning; verificare concretamente quali dati sono ottenibili per il feed MT5/CFD e quali richiedono provider esterni. Poi costruire capability matrix XAUUSD/Nasdaq, mantenendo distinti CFD, spot, futures e options. Proseguire l'audit Markdown residuo e il confronto cross-methodology.

Vincoli invariati: docs/17 gate pre-adapter NON CHIUSO; nessun adapter/runtime; nessun test eseguito; niente Actions/CI; nessun merge/deploy/live.

## Checkpoint Data Capability MT5 e fonti ufficiali — 23 novembre 2026

Creato docs/25_DATA_CAPABILITY_MATRIX_MT5_BROKER_INSTITUTIONAL.md e collegato da README, docs/17 §38, docs/19 e docs/24.

Punto tecnico verificato: MetaQuotes Python API espone `market_book_add/get/release`, oltre a copy_ticks/copy_rates. Questo rende possibile testare il DOM del simbolo sul terminale, ma non prova che il broker fornisca profondità per XAUUSD/Nasdaq CFD o che il book sia exchange-consolidated. DOM snapshot ≠ MBO/queue history; tick volume CFD ≠ exchange volume; quote update ≠ aggressor trade classification.

Punto COT aggiornato: CFTC distingue Disaggregated (commodity) da TFF (financial futures). Le categorie TFF includono Dealer/Intermediary, Asset Manager/Institutional, Leveraged Funds, Other Reportables e Nonreportables. CFTC definisce OI aggregato long uguale a OI short; combined options/futures usa futures-equivalent via delta. La pubblicazione tipica tradizionale è venerdì 15:30 ET su dati martedì, ma il comunicato CFTC 9316-26 annuncia piano semiweekly entro fine 2026 per dati lunedì/mercoledì riferendosi ai mercati agricoli: non assumere rollout identico per TFF/metalli.

CME references: Gold GC = 100 troy oz; MGC = 10 oz; E-mini Nasdaq NQ = $20 × Nasdaq-100, tick 0.25. CFD broker, spot, futures e opzioni restano mapping distinti.

Prossimo lavoro: verificare la capability effettiva sul terminale MT5 (simboli, specifiche, tick coverage, DOM subscription/levels/update frequency, timezone/sessioni) in sola lettura, senza ordini. Se il terminale non è accessibile in chat, non inventare esiti: predisporre una checklist/diagnostic locale e attendere output dell'utente. Successivamente definire il data-source capability matrix per ogni benchmark esterno e passare alle fonti microstructure/execution più profonde.

Vincoli: nessuna modifica runtime/adapter; gate docs/17 ancora aperto; nessun test/CI/Actions; nessun ordine live.

## Ultimo aggiornamento — Microstruttura ed execution (docs/26)

Leggere [docs/26_MICROSTRUCTURE_AND_INSTITUTIONAL_EXECUTION_RESEARCH.md](26_MICROSTRUCTURE_AND_INSTITUTIONAL_EXECUTION_RESEARCH.md) come riferimento corrente per microstruttura ed execution istituzionale. Il documento distingue market structure (prezzo/asta) da market microstructure (quote, ordini, trade, book, matching); tratta liquidità come tightness/depth/immediacy/resiliency/price impact/execution quality; definisce limiti di imbalance, absorption, aggressor classification e VPIN; formalizza execution VWAP/TWAP/POV, arrival price, implementation shortfall e cost ledger.

Fonti primarie e accademiche: BIS (FX OTC e internalizzazione), FCA (dealer/HFT FX), CME (depth non sufficiente da sola), SEC (execution quality), Ranaldo & Santucci de Magistris (liquidità FX), Andersen & Bondarenko (limiti VPIN). Trasferibilità per asset class da dimostrare: risultati FX OTC ≠ futures Nasdaq ≠ CFD broker.

Aggiornati docs/17 §39, docs/19, docs/24 §14 e README. Non sono stati implementati adapter/runtime né eseguiti test/CI/Actions; nessun ordine o deployment. Il gate pre-adapter di docs/17 resta aperto. Prossimo lavoro: proseguire audit documentale del contratto e delle fonti già censite, quindi preparare una capability checklist read-only per il terminale MT5 senza presumere esiti.

## Ultimo aggiornamento — Dealer positioning, opzioni e price discovery (docs/27)

Leggere [docs/27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md](27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md). Il documento estende la lente istituzionale su dealer/market maker/HFT, internalizzazione OTC, opzioni e inventory, GEX/DEX/gamma hedging, price discovery cross-market e auction NOII.

**Correzione concettuale da preservare:** OI per strike/expiry non rivela il lato dealer né l'hedge netto. GEX, DEX e gamma flip costruiti da OI sono stime model-based, dipendenti da assunzioni di ownership, sign, expiry, Greeks e cross-hedging. Un dealer può compensare su futures, ETF, altre scadenze o desk affiliate. Non descrivere call wall/put wall come ordini o supporti/resistenze certi. Cboe ha analizzato specificamente SPX 0DTE: non generalizzare risultati a NQ/XAU o altri periodi.

**FX OTC:** BIS 2025 descrive un mercato frammentato con forte internalizzazione dealer; la vista MT5/CFD non è consolidata. FCA OP63 documenta ruoli differenti di HFT e dealer nel campione FX studiato, senza implicare una legge universale.

**Auction:** Nasdaq Opening/Closing Cross e NOII sono processi/feed ufficiali di venue; servono subscription, timestamp, schedule version e campi di imbalance/indicative price. Non presumere disponibilità nel feed MT5/CFD.

Aggiornati docs/17 §40, docs/19, docs/24 §15, docs/26 §14 e README. Prossimo lavoro: continuare audit sistematico delle fonti e definire un piano di capability audit read-only per MT5 e benchmark esterni (GC/NQ/options/NOII), senza ordini né runtime. Nessun provider options o positioning scelto; nessun test/CI/Actions, runtime/adapter, ordine o deployment. Gate pre-adapter docs/17 aperto.

## Ultimo aggiornamento — Institutional positioning, capital flows e intermarket (docs/28)

Leggere [docs/28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md](28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md). Il documento approfondisce COT, categorie CFTC, OI/spreading, ETF/fund/official flows, funding/leverage/repo, basis trade, intermarket XAUUSD/Nasdaq, relazioni condizionali, regimi e Market Profile.

**Regole da preservare:** COT è snapshot del martedì pubblicato generalmente venerdì, quindi non è live. La classificazione CFTC descrive il business purpose prevalente dichiarato e non la motivazione del singolo trade; non assumere “Commercial = contrarian” o “Managed Money = trend follower”. Net position non è esposizione economica completa: conservare gross long/short, spreading, net, %OI, changes e trader counts. Il combined futures/options converte le opzioni in futures-equivalent tramite delta factors. Le classificazioni storiche Disaggregated sono state in parte backcastate, con accuratezza che decresce andando indietro.

Distinguere stock di posizione, flusso, funding, hedging e liquidità. Un aumento AUM non equivale a inflow; short futures può essere gamba di basis/hedge. Evidenza Fed/IMF su Treasury basis trade è caso di studio sul funding/leverage, non prova trasferibile automaticamente a XAU/NQ.

Intermarket: non fissare correlazioni universali (gold/USD, Nasdaq/yields). Stimare relazioni per strumento, frequenza, regime e timestamp; no causalità da correlazione. Market Profile TPO e Volume Profile volume-at-price sono distinti; 70% value area e responsive/initiative sono convenzioni/interpretazioni, non verità universali o identità del partecipante.

Aggiornati docs/17 §41, docs/19, docs/26 §15, docs/27 §13, README e registro. Prossimo lavoro: approfondire Auction Market Theory/Market Profile e definire una matrice di ipotesi intermarket per XAUUSD/NQ con dataset, proxy, timestamp, regime, falsificazione e criteri di validazione. Nessun provider flussi scelto; nessuna capability aggiuntiva verificata. Nessun runtime/adapter, test, CI/Actions, ordine o deployment. Gate pre-adapter docs/17 resta aperto.

## Ultimo aggiornamento — Auction Market Theory e Market Profile (docs/29)

Leggere [docs/29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md](29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md). La tranche definisce TPO vs Volume Profile, namespace POC/VAH/VAL, session template, balance/imbalance, acceptance/rejection, Initial Balance, responsive/initiative, value migration, composite profiles, VWAP e NOII.

**Regole da preservare:** TPO misura tempo/periodi a prezzo; Volume Profile misura volume scambiato a prezzo. POC/VAH/VAL non vanno esposti senza metrica, feed, sessione e algoritmo. 70% è convenzione, non legge. CME chiarisce che volume futures non rivela buy/sell o open/close. Tick volume CFD è broker-specific e non exchange volume. Acceptance/rejection richiede persistenza e più dimensioni di evidenza, non una wick o un close. Responsive/initiative sono inferenze, non identità di istituzionali.

Separare continuous double auction/CLOB, Market Profile e call auction formale. Nasdaq NOII riguarda Opening/Closing Cross dei titoli eleggibili sul Nasdaq Market Center, con feed in abbonamento; non è consolidato e non è un proxy diretto per NQ futures o CFD. Le aste dei componenti non sono un unico book Nasdaq-100.

Aggiornati docs/17 §42, docs/19, docs/20, docs/24 §16, docs/26 §16, docs/27 §14, README e registro. Prossimo lavoro: costruire una matrice completa di ipotesi falsificabili per XAUUSD e Nasdaq, legando Price Action, Wyckoff, ICT/SMC/CRT, AMT/Profile, VWAP, order flow, positioning e macro/intermarket senza doppio conteggio; poi capability audit read-only su feed/MT5. Nessuna capability verificata; nessun adapter/runtime, test, CI/Actions, ordine o deployment. Gate docs/17 pre-adapter resta aperto.

## Ultimo aggiornamento — Financial Plumbing, Fed, Treasury Supply & Options Expiry (docs/30)

Leggere [docs/30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md](30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md). Nuova tranche: separazione policy stance / balance sheet policy / implementation; reserves, TGA, ON RRP, SRF, repo, collateral e MMF; Treasury supply, refunding, auctions, buybacks e dealer capacity; opzioni e expiry complete (AM/PM, fixing, exercise, settlement, pin risk); Greeks, hedge demand, 0DTE e risultati empirici non univoci; sovrapposizione calendari e meccanismi non-classici.

**Punto di vista da preservare:** non trasformare la ricerca in narrativa “istituzionali cacciano stop”. Studiare vincoli economici osservabili: chi deve finanziare, coprire, ridurre, consegnare, regolare o riequilibrare una posizione, su quale mercato e in quale finestra. Nessuna intenzionalità coordinata senza evidenza. Le strutture tecniche (OB, S/R, FVG, Wyckoff, ICT/SMC/CRT, VWAP, AMT) restano importanti come osservazioni/interpretazioni, ma non sono spiegazioni causali automatiche.

**Fed:** non confondere riserve aggregate con liquidità distribuibile/capacità repo. La nota Fed Aug 2026 trova associazioni tra emissione/dealer holdings e repo spreads nel proprio campione; non è segnale diretto XAU/NQ. La Fed Oct 2026 mostra che issuance aumenta dealer balance sheet per inventory e financing, con persistenza differente.

**Opzioni:** OI non rivela dealer side. GEX/gamma flip sono stime model-based se non esiste inventory diretta. Gamma può attenuare o amplificare a seconda del segno, netting, cross-hedging e liquidità. Evidenze 0DTE sono discordanti e specifiche SPX/SPY; non generalizzare a NDX/NQ o Gold. Expiry richiede AM/PM, fixing, last trade, exercise, assignment e settlement.

Aggiornati docs/17 §43, docs/19, docs/24 §17, docs/27 §15, docs/28 §14, README e registro. Prossimo lavoro: costruire matrice unificata di causal mechanisms e ipotesi falsificabili per XAUUSD/NQ, preservando OB/SR/Wyckoff/ICT/SMC/CRT/AMT/VWAP e aggiungendo Fed/funding/options/expiry/dealer/auction. Poi capability audit read-only delle fonti reali. Nessun runtime/adapter, test, CI/Actions, ordine o deployment; gate docs/17 resta aperto.


## Ultimo aggiornamento — Knowledge Acquisition & Research Library (docs/31)

Leggere [docs/31_KNOWLEDGE_ACQUISITION_RESEARCH_LIBRARY_EVIDENCE_GROUNDED_INTELLIGENCE.md](31_KNOWLEDGE_ACQUISITION_RESEARCH_LIBRARY_EVIDENCE_GROUNDED_INTELLIGENCE.md). È stato formalizzato il modo in cui il sistema deve acquisire, conservare, interrogare e applicare conoscenza tecnica e istituzionale. Il principio fondamentale è che il modello AI non è la knowledge base: la conoscenza persistente deve essere esterna, versionata, citabile e auditabile.

**Corpus tecnico:** gli 86 PDF censiti in docs/21 sono il corpus iniziale fornito dall'utente. Inventario e ricerca semantica non equivalgono a studio completo: page-level review, OCR, figure e casi studio restano parziali. Il sistema non può dichiarare di conoscere integralmente Wyckoff, ICT/SMC, CRT, Price Action o altre famiglie finché la copertura non è misurata e revisionata.

**Corpus istituzionale:** docs/24–30 definiscono i domini da studiare (microstruttura, dealer/inventory, opzioni/Greeks/expiry, COT/flows, AMT/Profile, Fed/repo/Treasury/financial plumbing), ma le ricerche web seed non costituiscono ancora una biblioteca completa assimilata. Occorre costruire Source Registry con fonti primarie (Fed/NY Fed/Treasury/BIS/CFTC/SEC/CME/venue), letteratura accademica e working papers distinti, risultati contrari, campioni, limiti e versioni.

**Contratto epistemico:** distinguere OBSERVED, SOURCE_CLAIM, DERIVED, ESTIMATED, INFERRED, HYPOTHESIS, NARRATIVE e UNKNOWN. La pipeline deve poter restituire KNOWLEDGE_GAP, DATA_GAP e NOT_TRANSFERABLE. Una regola documentata non è automaticamente formalizzata, implementabile, testata o validata.

Aggiornati docs/31, README e docs/17 §44. Commit docs/31 `5f2645545d50cfe3017cbe776995ca3da077938f`; README `bb59f50f7f9dd17de321c3a327dd840c79e0f0a5`; docs/17 `7b3707062bc9d772a0272cf363ccb859ae3abff7`. Registro e handoff aggiornati nella tranche corrente.

**Vincoli invariati:** nessuna nuova modifica runtime/adapter; nessun test/CI/Actions; nessun ordine o deployment. Gate pre-adapter docs/17 aperto.

**Prossime attività:** (1) Source Registry unificato e piano di studio page-level degli 86 PDF; (2) registro bibliografico istituzionale docs/24–30; (3) Knowledge Record schema e ontology cross-domain; (4) matrice unificata di meccanismi causali/ipotesi falsificabili per XAUUSD e NQ. Conservare tutte le metodologie tecniche classiche (OB, S/R, Wyckoff, ICT/SMC, CRT, IPDA, VWAP, AMT/Profile) e collegarle ai meccanismi istituzionali senza confondere correlazione e causalità.


## Ultimo aggiornamento — Research Acquisition Roadmap & Curated Source Bibliography (docs/32)

Leggere [docs/32_RESEARCH_ACQUISITION_ROADMAP_CURATED_SOURCE_BIBLIOGRAPHY.md](32_RESEARCH_ACQUISITION_ROADMAP_CURATED_SOURCE_BIBLIOGRAPHY.md). Decisione di processo: non chiedere all'utente di individuare o fornire nuovi libri. Il sistema/assistente deve partire dalle lacune della Market Intelligence, individuare fonti primarie e accademiche, verificare accessibilità/qualità, cercare risultati contrari e creare dossier source-backed. Preferire fonti pubbliche/open access; non cercare copie pirata e non acquistare abbonamenti/dataset senza approvazione.

La bibliografia seed copre nove domini: PA/S&R; Wyckoff; ICT/SMC/IPDA/CRT; AMT/Profile/VWAP; microstruttura/execution; dealer/options/Greeks/expiry; Fed/Treasury/repo/collateral; positioning/COT/flows; macro/intermarket. Sono stati identificati riferimenti ufficiali Fed, BIS, NY Fed, CFTC e CME e una survey accademica sulla microstruttura fixed-income. Identificato non significa acquisito, letto o assimilato: gli stati devono restare espliciti.

Priorità: P0 fondamenta microstruttura/fixed-income/repo/options/data provenance/research methods; P1 target XAUUSD/NQ e mapping GC/NQ/options/COT/intermarket; P2 studio page-level degli 86 PDF e formalizzazione metodologie; P3 flussi più avanzati (CTA, vol-control, ETF rebalances, cross-currency basis, collateral reuse, margin procyclicality).

Commit docs/32: `1e658cb482ed10a4a78fb3cdcbbac4d5e5479f8a`. Prossimo passo: creare Source Registry unificato e Research Gap Register con ogni domanda, priorità, fonti candidate, dati, stato e criteri di chiusura. Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment; gate docs/17 aperto.


## Ultimo aggiornamento — Source Registry & Research Gap Register (docs/33)

Leggere [docs/33_SOURCE_REGISTRY_AND_RESEARCH_GAP_REGISTER.md](33_SOURCE_REGISTRY_AND_RESEARCH_GAP_REGISTER.md). È stato creato il primo registro operativo delle fonti e delle lacune di ricerca.

**Source Registry:** schema di Source ID stabili e metadati per provenienza, autore/ente, versione, mercato, locator, accesso, acquisizione, hash, estrazione, review, limiti e relazioni. I seed Fed/NY Fed/BIS/CME/CFTC/Cboe e la survey fixed-income sono marcati in modo prudenziale DISCOVERED: non è attestata acquisizione o assimilazione. Gli 86 PDF restano censiti in docs/21 e devono essere riconciliati uno per uno con Library ID e metadati effettivi.

**Research Gap Register:** 23 domande A–I, con priorità, decisioni dipendenti, fonti candidate, dati richiesti e criteri di chiusura. Priorità immediata: definizioni PA e ICT/SMC/CRT, standardizzazione AMT/Profile, osservabilità microstrutturale, limiti delle inferenze options/dealer, specifiche expiry, meccanismi Fed/repo e metodologia COT. Nessuna lacuna è dichiarata chiusa e nessun edge è dimostrato.

Commit docs/33: `684c9fc1d546a7f2828f38b9b9a364bc71bfd25a`. Prossimo lavoro: riconciliazione dei 86 PDF e verifica dei locator/versioni dei seed; poi dossier source-backed sui gap P0, con evidenze contrarie e mapping separato XAUUSD/GC e Nasdaq/NQ.

Vincoli invariati: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment; gate pre-adapter docs/17 aperto.


## Ultimo aggiornamento — Riconciliazione metadata-only del corpus 86 PDF (docs/34)

Leggere [docs/34_RICONCILIAZIONE_CORPUS_86_PDF.md](34_RICONCILIAZIONE_CORPUS_86_PDF.md) insieme a docs/21 e docs/33.

Sono stati verificati i record canonici `SRC-001`…`SRC-086`: 86 righe, 86 ID univoci, nessuna lacuna nella sequenza. La tabella completa di docs/34 conserva filename, percorso Library, famiglia candidata, stato inventario e collegamenti Library esplicitamente citati. Cinque record hanno un Library ID individuale riportato in docs/21; questo non prova né esclude l'accessibilità degli altri. Gli stati storici page-level per SRC-005, SRC-022, SRC-024, SRC-025 e SRC-084 restano parziali e limitati alle pagine specificate.

I possibili duplicati/versioni (Wyckoff, Trading in the Zone, Murphy e Nison) restano gruppi da verificare: nessuna deduplicazione binaria è stata eseguita. Non sono disponibili in questa tranche i bytes di tutti i PDF, quindi non sono stati calcolati hash, dimensioni o page count e non è stata eseguita nuova estrazione/OCR.

Commit docs/34 corretto: `63fe3312a180babb35ab05ec935cb91e986219a8`. Prossimo passo: ottenere accesso autorizzato ai file Library tramite i relativi strumenti, completare la mappatura dei Library ID e acquisire/estrarre per batch, iniziando dalle fonti PA/S&R e poi Wyckoff/ICT/SMC/CRT. Non chiedere all'utente di procurare testi già presenti nella sua Libreria.

Vincoli invariati: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment; gate docs/17 aperto.


## Ultimo aggiornamento — Dossier source-backed Price Action Galen Woods (docs/35)

Leggere [docs/35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md](35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md). È stata recuperata dalla Library la fonte SRC-024: `How To Trade Price Action.pdf`, Library ID `libfile_0fb99a745d808191926f5d5dbdc62af4`, versione 1, 143 pagine. Testo letto in questa tranche: PDF pp.2–50; docs/21 riporta una precedente lettura parziale pp.114–134. Totale non significa review completa: le pagine intermedie restano da coprire e le figure non sono state sottoposte a visual review sistematica.

La fonte è utile per una tassonomia ampia di PA: OHLC, range/body/wicks, swing, S/R, trendline/channel, pattern di barra, contesto a due/tre barre, test dei livelli e failure of expectation. Il punto importante è che l'autore stesso avverte contro il pattern-label fixation: il sistema deve descrivere prima geometria e sequenza, poi assegnare interpretazioni metodologiche. Le affermazioni su buying/selling pressure da wick e “trapped traders” sono interpretazioni dell'autore, non dati diretti su aggressor side o posizioni.

Commit docs/35: `d3710db7d7651e95b2afce4101112041e14325b7`. Prossimo lavoro: continuare review page-level SRC-024 e confrontare PA/S&R con Murphy, Defendi, Nison, Wyckoff e ICT/SMC/CRT. Nessun pattern è validato e nessun edge è dimostrato.

Vincoli: nessun runtime/adapter, test, CI/Actions, backtest, ordine o deployment; gate docs/17 pre-adapter aperto.


## Checkpoint 2026-11-23 — SRC-024 Galen Woods, review testuale estesa

La review testuale di How To Trade Price Action.pdf (SRC-024; Library ID libfile_0fb99a745d808191926f5d5dbdc62af4; 143 pagine) è stata estesa fino alle pp.2–143. Docs/35 contiene la mappa claim/pagine e le nuove sezioni su bar/candlestick/chart patterns, strategie oltre i pattern, S/R multi-origine, canali e trading records ex-ante/ex-post. La review delle figure non è sistematica e non è stata eseguita alcuna validazione empirica: non dichiarare edge.

Decisioni da preservare: pattern ≠ strategia; market bias/context separato dal pattern; S/R come zone con provenance e lifecycle; wick e trapped traders non provano aggressor side o posizioni; le interpretazioni vanno attribuite alla fonte; i record ex-ante devono essere separati dagli outcome ex-post. Non equiparare automaticamente pattern PA a Spring/UTAD, sweep/MSS o CRT.

Prossime attività: confronto con le altre fonti PA/S&R in Library (Murphy, Defendi, Nison e testi correlati), quindi dossier Wyckoff e ICT/SMC/CRT; mantenere aggiornati README, Registro e Handoff. Nessun test, Actions/CI, backtest, runtime/adapter, ordine o deployment. Gate docs/17 ancora aperto.


## Checkpoint 2026-11-23 — Dossier comparativo iniziale Defendi/Nison/Wyckoff

Creato docs/36_DOSSIER_COMPARATIVO_FONTI_DEFENDI_NISON_WYCKOFF.md. Fonti Library identificate: Defendi (477 pp., Library ID libfile_604036d8ff1081919103de6398a79ed5; lette pp.2–18); Steve Nison (316 pp., Library ID libfile_80534675c3f88191bc91b758f0a46a8d; lette pp.1–18, p.15 non restituita dall'estrazione); Villahermosa Chaves (248 pp., Library ID libfile_5f7404cdf660819180a208173e981f35; lette pp.2–18). Sono review iniziali, non complete.

Defendi collega grafici, volume, breadth, COT/OI, sentiment, trading-system evaluation e intermarket/macro. Wyckoff/Villahermosa struttura onde, trend/range, fasi ed eventi; le narrative su operatori professionali e intenti non sono osservazioni dirette. Nison è la fonte specialistica per candlestick, da leggere nei capitoli specifici. Alias Source ID nel dossier sono provvisori e non ancora canonizzati in docs/33.

Prossima tranche: leggere Defendi cap.1–2 (Dow, grafici, S/R, trend, volumi), Nison capitoli sui pattern candlestick e Villahermosa capitoli su trading ranges/strutture/leggi/eventi. Poi aggiornare docs/22–23 e il Source Registry, dopo controllo duplicati. Vincoli invariati; gate docs/17 aperto.


## Checkpoint 2026-11-23 — Seconda tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con lettura page-level: Defendi pp.19–45, Nison pp.19–40, Villahermosa/Wyckoff pp.19–45. Regole da preservare: un reversal pattern è solo potential trend change; Nison riconosce definizioni soggettive/versioni diverse; Wyckoff range può essere non classificabile; Spring/UTAD richiedono struttura e fase, non sono sinonimi di wick/sweep; trendline/canali devono mantenere anchors e fitting rule; volume va contestualizzato al feed. La narrative di intenti professionali resta source claim/ipotesi senza dati diretti.

Review parziali, non validazione: Defendi pp.2–45/477, Nison pp.1–40/316, Villahermosa pp.2–45/248. Prossima tranche: continuare Defendi cap.2 (grafici, trend, S/R, volumi), Nison pattern di reversal e Villahermosa tre leggi/eventi/fasi; poi consolidare le definizioni in docs/22–23 e verificare Source Registry docs/33. Vincoli invariati, gate docs/17 aperto.


## Checkpoint 2026-11-23 — Terza tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con review page-level: Defendi PDF pp.46–70, Nison pp.41–65, Villahermosa/Wyckoff pp.46–70. Punti da preservare:
- Gann angles dipendono da scala/normalizzazione prezzo-tempo; Fibonacci/AB=CD/Gartley/Three Drives condividono swing e non sono conferme indipendenti.
- Hammer/Hanging Man condividono geometria ma dipendono dal trend precedente; Nison richiede particolare conferma per Hanging Man. Engulfing ha varianti/tolleranze e non deve diventare label rigida senza definizione versionata.
- Wyckoff distingue passive liquidity, aggressive execution e liquidity withdrawal. Book snapshot non prova assorbimento; volume aggregato non identifica partecipanti o aggressor side.
- Cause/effect, Point & Figure count ed effort/result sono framework/proiezioni da testare; non tutti i range sono campagne, né volume alto prova “professional money”.

Review cumulativa: Defendi pp.2–70/477; Nison pp.1–65/316; Villahermosa pp.2–70/248. Review incompleta; visual review non sistematica; nessuna validazione empirica. Leggere docs/36 §14–16.

Prossima tranche: continuare Defendi dal cap.2 (grafici, trend, supporti/resistenze e volume); Nison proseguire con altri reversal/continuation patterns; Villahermosa approfondire eventi/fasi e criteri di test. Successivamente consolidare docs/22–23 e verificare duplicati/alias in docs/33 prima di assegnare Source ID canonici. Non forzare chiusura gate docs/17.

Vincoli invariati: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment; gate pre-adapter docs/17 aperto.


## Checkpoint 2026-11-23 — Quarta tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con review page-level: Defendi PDF pp.71–90, Nison pp.66–85, Villahermosa/Wyckoff pp.71–90. Leggere docs/36 §17–19.

Decisioni da preservare:
- Le barre OHLC richiedono session template, timezone, boundary e regole di aggregazione esplicite; volume e close daily non sono comparabili automaticamente tra equity, futures e CFD.
- P&F e Kagi dipendono da box/reversal parameters; Heikin Ashi è trasformazione sintetica e non va usata per prezzi eseguibili, stop o Risk Engine. Le trasformazioni della stessa price stream non sono conferme indipendenti.
- Nison Stars, Doji Stars, Abandoned Baby, Shooting Star e Inverted Hammer dipendono da gap, sessione, trend context e conferma. Conservare misure e varianti, non solo label.
- Wyckoff: Spring/Upthrust non obbligatori; reaccumulation vs distribution e redistribution vs accumulation possono restare ambigue. Le narrative su strong/weak hands e professional control sono SOURCE_CLAIM/HYPOTHESIS.

Review cumulativa: Defendi pp.2–90/477; Nison pp.1–85/316; Villahermosa/Wyckoff pp.2–90/248. Incompleta; visual review non sistematica; nessuna validazione empirica. Alias Source ID provvisori, da riconciliare con docs/33.

Prossima tranche: continuare Defendi dal punto raggiunto su Heikin Ashi e poi proseguire su trend/indicatori; Nison da p.86 su Inverted Hammer e pattern successivi; Villahermosa da p.91 per la sequenza dettagliata degli eventi Wyckoff. Poi consolidare docs/22–23 e verificare docs/33. Gate docs/17 resta aperto.

Vincoli invariati: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Quinta tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con review page-level: Defendi PDF pp.91–110, Nison pp.86–105, Villahermosa/Wyckoff pp.91–110. Leggere docs/36 §20–22.

Decisioni da preservare:
- Heikin Ashi è ricorsiva e smussata: mantenere raw OHLC e HA derived con formula/versione/seed distinti; mai usarla come prezzo eseguibile.
- Trendline: pivot anchors, fitting, tolleranze e confirmation time espliciti. Break geometrico non equivale a reversal. S/R statiche/dinamiche sono reference zone, non prova di pressione/intent.
- Volume aggregato non dimostra nuove aperture/chiusure, aggressor side o identità. Tenere source, venue, unità, sessione e comparabilità.
- Nison: Inverted Hammer richiede contesto downtrend e conferma; Harami non è Inside Day; Harami Cross è variante; Tweezers richiedono matching tolerance e contesto; Belt-Hold iniziato a p.105, da proseguire.
- Wyckoff: PS/PSY/SC/BC sono candidate/potential prima della conferma Phase A; reazione e Secondary Test sono successivi e necessari per confermare. Climax non è automaticamente estremo finale; exhaustion va distinta come variante/ipotesi. Attribuzioni a professional traders restano source claims.

Review cumulativa: Defendi pp.2–110/477; Nison pp.1–105/316; Villahermosa/Wyckoff pp.2–110/248. Incompleta; visual review non sistematica; nessuna validazione empirica. Alias Source ID provvisori da riconciliare con docs/33.

Prossima tranche: Defendi pp.111–130 (scenari support/resistance e indicatori/volume); Nison pp.106–125 (Belt-Hold, continuation patterns); Villahermosa pp.111–130 (climax, Automatic Rally/Reaction, Secondary Test e sequenza Phase A). Poi consolidare docs/22–23 e verificare docs/33. Gate docs/17 resta aperto.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Sesta tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato: Defendi pp.111–130, Nison pp.106–125, Villahermosa/Wyckoff pp.111–130. Leggere docs/36 §23–25.

Punti da preservare:
- Defendi: canali = trendline primaria + return line; breakout e accelerazione sono eventi separati; target di ampiezza canale è proiezione geometrica, non previsione certa. Breakout può essere seguito da pullback/role reversal, ma non è garantito. Stop cascade/short squeeze non deducibili da OHLCV.
- Nison: Belt-Hold, Upside-Gap Two Crows, Mat-Hold, Three Black Crows, Counterattack Lines, Three Mountains/Rivers e Buddha. Definizioni source-specific, gap body vs session, geometria, contesto e conferma distinti. Un reversal indicator può segnalare fine trend senza inversione direzionale.
- Wyckoff: Automatic Rally vs Automatic Reaction (namespace separati), range boundaries, Secondary Test Phase A e test Phase B. Volume/range contraction sono feature; causal story su covering/professionals non osservata direttamente. Finché il range non risolve, classificazioni accumulation/distribution possono restare ambigue.

Review cumulativa: Defendi pp.2–130/477; Nison pp.1–125/316; Villahermosa/Wyckoff pp.2–130/248. Incompleta; figure non verificate sistematicamente; nessuna validazione empirica. Alias Source ID provvisori da riconciliare con docs/33.

Prossima tranche: Defendi pp.131–150; Nison pp.126–145; Villahermosa pp.131–150. Poi consolidare docs/22–23 e verificare docs/33. Gate docs/17 resta aperto.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Settima tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con Defendi pp.131–150, Nison pp.126–145 e Villahermosa/Wyckoff pp.131–150. Leggere docs/36 §26–28.

Decisioni da preservare:
- Gap vs lap distinti; gap classification breakaway/runaway/exhaustion richiede contesto/outcome. Nei mercati quasi-continuous, session boundary può creare gap artificiale. Distinguere session gap, feed discontinuity e ICT FVG.
- H&S, Cup & Handle, double/triple top-bottom richiedono swing graph, neckline/threshold fitting e tolerance versionata; breakout/completion e target projection separati.
- Nison windows/gapping side-by-side sono continuazione source-specific; non FVG automaticamente.
- Wyckoff VSA No Demand/No Supply non coincide funzionalmente con Secondary Test. Spring/UTAD richiedono contesto Phase C e successivo esito di breakout secondo la definizione di Villahermosa; wick/sweep non basta. Ordinary Shakeout è reaccumulation/uptrend, non Spring classico post-downtrend. Narrative su professional actors e assorbimento restano ipotesi.

Review cumulativa: Defendi pp.2–150/477; Nison pp.1–145/316; Villahermosa/Wyckoff pp.2–150/248. Incompleta; visual review non sistematica; nessuna validazione empirica. Alias Source ID provvisori da riconciliare con docs/33.

Prossima tranche: Defendi pp.151–170; Nison pp.146–165; Villahermosa pp.151–170. Poi consolidare docs/22–23 e verificare docs/33. Gate docs/17 resta aperto.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Ottava tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con Defendi pp.151–170, Nison pp.146–165, Villahermosa/Wyckoff pp.151–170. Leggere docs/36 §29–31.

Decisioni da preservare:
- Double/triple top-bottom completano solo al break del livello intermedio; swing/tolerance/neckline versionati. Diamond, Three Peaks/Dome House, spike e Three Drives hanno formalizzabilità differente; nessuna regola del tre universale.
- Triangoli/wedge: misure di convergenza, anchors, durata, volatilità e breakout distinte; 2/3 dell'apice è euristica da testare.
- Nison windows sono gap di barre/sessione, non ICT FVG automaticamente. Doji dopo advance può segnalare perdita di momentum o congestione, non per forza reversal.
- Wyckoff: UTAD/Upthrust e test; SOS/SOW maggiori rompono range, minori no. Breakout resta potential finché test successivo non conferma. Separare impulso, test, acceptance e knowledge time per evitare look-ahead. SOS/SOW bar non prova institutional flow.

Review cumulativa: Defendi pp.2–170/477; Nison pp.1–165/316; Villahermosa/Wyckoff pp.2–170/248. Incompleta; visual review non sistematica; nessuna validazione empirica. Alias Source ID provvisori da riconciliare con docs/33.

Prossima tranche: Defendi pp.171–190; Nison pp.166–185; Villahermosa pp.171–190. Poi consolidare docs/22–23 e verificare docs/33. Gate docs/17 resta aperto.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Nona tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con Defendi pp.171–190, Nison pp.166–185 (estrazione parziale), Villahermosa/Wyckoff pp.171–190. Leggere docs/36 §32–34.

Punti da preservare:
- Defendi: flag/pennant/rectangle come pause da testare; oscillatori overbought/oversold non invertono automaticamente; divergenza è warning. Momentum/ROC/RSI/MACD e MA derivano dallo stesso price series, quindi dependency group/anti-double-counting. SMA/WMA/EMA formula e seed espliciti.
- Nison: Doji dopo advance può indicare perdita di equilibrio o congestione, non reversal certo. L'estrazione delle pp.166–185 è parziale e va ripresa.
- Wyckoff: LPS/LPSY subtype dopo shake, in-range e post-breakout; cinque fasi A–E. Phase B può variare durata; Phase C può avere varianti minor/strict da versionare; Phase D breakout non equivale a Phase E, che inizia dopo confirmation. Non inferire institutional positioning da price action.

Review cumulativa: Defendi pp.2–190/477; Nison pp.1–185/316 (pp.166–185 estrazione incompleta); Villahermosa/Wyckoff pp.2–190/248. Visual review non sistematica; nessuna validazione empirica. Alias Source ID provvisori da riconciliare con docs/33.

Prossima tranche: Defendi pp.191–210; riprendere Nison pp.166–185 con chunk più piccoli e poi pp.186–205; Villahermosa pp.191–210. Gate docs/17 resta aperto.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Decima tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con Defendi pp.191–210, Nison pp.166–185 (rilettura correttiva: testo estratto ora recuperato), Villahermosa/Wyckoff pp.191–210. Leggere docs/36 §35–37.

Decisioni da preservare:
- Medie mobili: separare slope/flattening, ordinamento fast/slow, crossover, close cross e retest. Fascio MA e multi-timeframe non moltiplicano le fonti informative: stessa price series.
- RSI: formula/smoothing/period/input/warm-up espliciti; soglie 70/30 sono convenzioni source-specific. Overbought/oversold non è reversal; divergenza è warning e richiede pivot pairing causale.
- MACD: configurazione 12/26/9 dichiarata; EMA seed, input e histogram formula espliciti. MACD/RSI/ROC/MA condividono il prezzo, quindi dependency lineage e ablation.
- Nison: Doji long-legged/Rickshaw/Gravestone, High-wave, Doji S/R e Tri-star. L'autore dichiara soggettività; definizioni rigorose e varianti permissive devono restare distinte. Multiple-technique confluence non equivale a indipendenza statistica: swing anchors e price series possono sovrapporsi.
- Wyckoff: context/structure/trading areas e fasi C/D/E; la posizione nella struttura cambia il significato degli eventi. Significant bar scomposta in range relativo, volume relativo, close location e break reference; institutional intent/presence è inferenza, non ground truth.
- Le narrative su grandi operatori che cercano zone di liquidità per chiudere inventory restano ipotesi dell'autore; richiedere order/inventory/flow data per testarle.

Review cumulativa: Defendi pp.2–210/477; Nison pp.1–185/316; Villahermosa/Wyckoff pp.2–210/248. Visual review sistematica non eseguita; nessuna validazione empirica/edge. Alias Source ID provvisori da riconciliare con docs/33.

Prossima tranche: Defendi pp.211–230; Nison pp.186–205; Villahermosa/Wyckoff pp.211–230. Poi proseguire fino a completamento, riconciliare docs/33 e aggiornare docs/22–23. Gate docs/17 resta aperto.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Undicesima tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con Defendi pp.211–220, Nison pp.186–195, Villahermosa/Wyckoff pp.211–220. Leggere docs/36 §38–40.

Decisioni da preservare:
- MACD: Differential/Signal cross, zero-line cross, divergence, histogram e price-structure confirmation sono eventi separati. Histogram = Differential − Signal, quindi non è una fonte indipendente.
- Nison confluence: una singola candela può produrre più label (shooting star/harami/tweezer ecc.); collegare a stessa barra/swing/reference area e non moltiplicare la prova.
- Trendline: anchor selection/fitting, tolerance, timeframe, lifecycle dei test e volume normalization espliciti. Touch count non prova resting liquidity.
- “Market is never wrong” è filosofia source-specific, non dogma statistico.
- Wyckoff significant-bar reversal: rottura dell'estremo della barra che rappresenta il controllo; è trigger potenziale, non regime reversal automatico.
- Risk 1% suggerito dall'autore e R:R positivo non sono default universali. Position sizing deve usare tick value, contract multiplier, conversione valuta, spread, commissioni, slippage e gap risk.
- Entry, protective stop, target, scenario invalidation e trailing policy sono distinti. Market/stop/limit dipendono da semantica broker/venue; fill e prezzo non sono garantiti.
- Nessun ordine o execution test è stato eseguito.

Review cumulativa: Defendi pp.2–220/477; Nison pp.1–195/316; Villahermosa/Wyckoff pp.2–220/248. Visual review sistematica non eseguita; nessuna validazione empirica/edge. Alias Source ID provvisori da riconciliare con docs/33.

Prossima tranche: Defendi pp.221–240; Nison pp.196–205; Villahermosa/Wyckoff pp.221–230. Continuare il dossier e poi riconciliare Source Registry e matrici. Gate docs/17 resta aperto.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Dodicesima tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con Defendi pp.221–230, Nison pp.196–205, Villahermosa/Wyckoff pp.221–230. Leggere docs/36 §41–43.

Decisioni da preservare:
- Stochastic Fast/Slow: formula completa, lookback, smoothing, soglie versionate, input e zero-range/missing-data policy. La formula %D stampata da Defendi va conservata come source claim e riconciliata con implementazioni standard, senza correggerla silenziosamente.
- Stochastic 80/20, %K/%D cross e divergence non sono reversal automatici; in trend forti possono produrre segnali controtrend prematuri.
- RSI/MACD/Stochastic/MA sono derivazioni della stessa OHLC series: dependency lineage e ablation, niente majority vote.
- Bollinger Bands introdotte solo a p.230: leggere il seguito prima di formalizzare squeeze/breakout e parametri.
- Trendline: includere geometrie non standard; candlestick + trendline + S/R sulla stessa area sono evento composto con lineage.
- Spring/Upthrust Nison sono source-specific; non equivalgono automaticamente a Wyckoff strict, ICT sweep o CRT. Separare penetration, reclaim, acceptance, retest e follow-through.
- Precedenti swing high/low non sono resting orders osservati. VPOC è volume storico eseguito; VWAP è benchmark medio ponderato, non prova pending orders o difesa istituzionale.
- Profile/VWAP data contract: feed, venue, session, volume type, window, binning, anchor, timezone e algorithm version; no trasferimento automatico futures/CFD/spot.
- Take-profit via climax/Phase A/liquidity zones è policy candidata, non universale. I case studies non dimostrano edge; volume in calo non prova assenza di supply.

Review cumulativa: Defendi pp.2–230/477; Nison pp.1–205/316; Villahermosa/Wyckoff pp.2–230/248. Visual review sistematica non eseguita; nessuna validazione empirica/edge. Alias Source ID provvisori da riconciliare con docs/33.

Prossima tranche: Defendi pp.231–250; Nison pp.206–215; Villahermosa/Wyckoff pp.231–240. Continuare poi con riconciliazione Source Registry e matrici. Gate docs/17 resta aperto.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Tredicesima tranche Defendi/Nison/Wyckoff

Docs/36 aggiornato con Defendi pp.231–240, Nison pp.206–215, Villahermosa/Wyckoff pp.231–240. Leggere docs/36 §44–46.

Decisioni da preservare:
- Bollinger: SMA/MA, lookback, deviazione standard (sample/population), multiplier, input, timeframe e warm-up espliciti. Bandwidth/%B derivano dalle stesse bande. Squeeze non dà direzione e non prova short squeeze/long liquidation.
- DMI/ADX: definire Wilder smoothing, +DM/−DM, TR, DI, DX, ADX, seed e warm-up. ADX misura forza, non direzione; +DI/−DI sono direzionali. Soglie 20/22 source-specific e discrepanza Defendi conservata.
- Nison scouting parties/beachhead sono metafore per price behavior; non inferire identità/intento di grandi trader da close/penetration.
- Change of Polarity: reference lifecycle con break, acceptance, retest e response. Non convertire retroattivamente support/resistance. Test count, volume e OI sono feature separate; OI non è volume e non è direzionale.
- Wyckoff Phase B/C può essere ambiguo; mantenere candidate labels e risolvere con eventi successivi senza look-ahead.
- Strutture minori legate a parent structure/timeframe/pivot lineage. Volume/Weis Waves/VPOC/gap/momentum separati da absorption/institutional interest/urgency narrative.
- Gap nei case studies richiede session calendar; non equiparare gap sessionale a FVG.

Review cumulativa: Defendi pp.2–240/477; Nison pp.1–215/316; Villahermosa/Wyckoff pp.2–240/248. Visual review sistematica non eseguita; nessuna validazione empirica/edge. Alias Source ID provvisori da riconciliare con docs/33.

Prossima tranche: Defendi pp.241–260; Nison pp.216–225; Villahermosa/Wyckoff pp.241–248 (ultime pagine). Poi completare la review, fare riconciliazione Source Registry e aggiornare docs/22–23 e Reference Maps. Gate docs/17 resta aperto.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Quattordicesima tranche e completamento review testuale Wyckoff

Docs/36 aggiornato con Defendi pp.241–250, Nison pp.216–225, Villahermosa/Wyckoff pp.241–248. Leggere docs/36 §47–49.

Decisioni da preservare:
- DMI/ADX: il testo presenta setup non perfettamente coerenti (ADX crescente sotto 22 vs sopra 22). Mantenerli come ipotesi distinte da testare, non appianare.
- Parabolic SAR: specificare EP/AF, update/reset/clamp/reversal/warm-up; sempre-long/short non è regime classifier. Separare linea SAR, stop teorico e protective order broker.
- Market Breadth richiede universe/constituents point-in-time, survivorship control, corporate actions, sessione e feed. Non applicarlo impropriamente a XAUUSD spot/CFD; distinguere Nasdaq-100, Nasdaq Composite e exchange-wide breadth.
- Change of Polarity: zone width e lifecycle; Fibonacci retracement richiede swing anchors causali. 50% è convenzione, non rapporto Fibonacci. Candlestick/SR/Fibonacci possono condividere gli stessi prezzi.
- Multi-timeframe/fractality non equivale a indipendenza: mantenere lineage tra stesso mercato, swing e viste temporali.
- Review testuale Villahermosa/Wyckoff pp.2–248/248 completata; visual review figure non sistematica. Bibliografia genera research leads, non fonti già studiate. Wyckoff 2.0 non acquisito.
- Review complessiva ancora in corso: Defendi pp.2–250/477; Nison pp.1–225/316; Wyckoff pp.2–248/248.

Prossima tranche: Defendi pp.251–270; Nison pp.226–235. Poi completare Nison e Defendi, fare visual review mirata, riconciliare Source Registry docs/33 e aggiornare docs/22–23 e Reference Maps. Non assegnare ancora Source ID canonici agli alias provvisori.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment. Gate docs/17 resta aperto.


## Checkpoint 2026-11-23 — Quindicesima tranche Defendi/Nison

Docs/36 aggiornato con Defendi pp.251–260 e Nison pp.226–235. Leggere docs/36 §50–52.

Decisioni da preservare:
- Breadth: universi NYSE, S&P500, Nasdaq exchange, Nasdaq Composite e Nasdaq-100 non sono intercambiabili. Serve constituent history point-in-time, corporate actions, survivorship control, session calendar e feed.
- A/D Line, A/D Ratio, A/D Volume Line e New High–New Low sono metriche distinte; non aggregarle in score senza validazione. A/D Volume Line non è futures delta/CVD.
- Breadth divergence è warning di partecipazione, non prova di accumulazione/distribuzione istituzionale o reversal.
- Per NQ scegliere un universo coerente e dichiarato (es. Nasdaq-100 constituents point-in-time); non usare generic “Nasdaq breadth”.
- SMA/WMA/EMA, dual MA, MACD, spread, histogram e cross sono derivazioni della stessa price series; dependency lineage/ablation obbligatori.
- Overbought può risolversi lateralmente; crossover è ritardato e non garantisce inversione.
- Nison pp.234–235: nomenclatura signal/main MACD line potenzialmente ambigua nell'estrazione; visual review figure prima di formalizzare.
- Tutti gli indicatori richiedono input, period, smoothing, seed, warm-up, session/timezone e missing-data policy.

Review cumulativa: Defendi pp.2–260/477; Nison pp.1–235/316; Wyckoff pp.2–248/248 (testuale). Visual review non sistematica; nessuna validazione empirica/edge. Alias Source ID provvisori da riconciliare con docs/33.

Prossima tranche: Defendi pp.261–280; Nison pp.236–245. Continuare fino a completamento dei due testi, poi visual review mirata, riconciliazione Source Registry e aggiornamento docs/22–23/Reference Maps. Gate docs/17 resta aperto.

Vincoli: nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment.


## Checkpoint 2026-11-23 — Sedicesima tranche Defendi/Nison

Docs/36 aggiornato con Defendi pp.261–270 e Nison pp.236–245; leggere §53–55.

Nuovi punti metodologici:
- McClellan Oscillator = differenza EMA 19/39 applicata a breadth net advances/declines normalizzata; formula nel PDF presenta ambiguità/refuso, verificare prima di codificare.
- Summation Index è cumulazione del McClellan, quindi dipendente e non indipendente.
- Hindenburg Omen è regola composita/warning da sottoporre a base-rate, falsi positivi, lead time e OOS; non assumere crash prediction.
- New High/Low, McClellan, Summation e Omen richiedono universe point-in-time, constituent history, delistings, corporate actions, denominatore, sessione.
- TRICK = breadth intraday uptick minus downtick; non confondere con TRIN/Arms Index.
- RSI, Stochastic, Momentum e candlestick sono price-derived. Overbought/oversold dipende dal regime; un trend nuovo può restare estremo.
- Stochastic richiede specifica variante Fast/Slow/Full, smoothing e ordine dei calcoli; le piattaforme possono differire.
- Futures FX session gaps influenzano candlestick: definire session/timezone e distinguere gap sessionali da eventi intraday.

Review cumulativa: Defendi pp.2–270/477; Nison pp.1–245/316; Wyckoff pp.2–248/248 (testuale). Visual review non sistematica; nessuna validazione empirica/edge. Alias Source ID provvisori da riconciliare in docs/33.

Prossima tranche: Defendi pp.271–290; Nison pp.246–255. Continuare senza runtime/adapter, test/CI/Actions, backtest, ordini o deployment. Gate docs/17 aperto.


## Checkpoint 2026-11-23 — Diciassettesima tranche Defendi/Nison

Docs/36 aggiornato con Defendi pp.271–280 e Nison pp.246–255; leggere §56–58.

Nuove regole:
- TRIN = (Advances/Declines)/(Advancing Volume/Declining Volume), breadth-volume ratio cross-sectional. Distinto da TRICK e da delta/CVD su singolo future. Specificare universe, volume source, session e zero handling.
- Total/Equity/Index Put-Call sono universi diversi. Volume ratio non rivela buyer/seller, opening/closing, dealer/customer, hedge/speculation o direzione netta; non inferire retail vs institutional dal solo ratio. Le soglie Defendi sono source-specific.
- Breadth sopra SMA20/50/200 richiede constituent universe point-in-time e survivorship control.
- Momentum assoluto dipende da strumento, tick size, periodo e unità.
- OBV è volume cumulato con segno dato dal close-to-close; non è CVD/delta e non prova accumulazione.
- Distinguere exchange/contract volume, trade count, quote/tick update count e broker-specific MT5 tick volume. Il tick volume del broker non va interpretato senza verifica.
- Volume futures può essere influenzato da ritardo di pubblicazione, spread trading, contract month e option arbitrage.
- Session template/timezone modifica OHLC e pattern, soprattutto FX/futures.

Review cumulativa: Defendi pp.2–280/477; Nison pp.1–255/316; Wyckoff pp.2–248/248 (testuale). Visual review non sistematica; nessuna validazione empirica/edge. Alias Source ID provvisori da riconciliare in docs/33.

Prossima tranche: Defendi pp.281–300; Nison pp.256–265. Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment; gate docs/17 aperto.


## Checkpoint 2026-11-23 — Diciottesima tranche Defendi/Nison

Docs/36 aggiornato con Defendi pp.281–290 e Nison pp.256–265; leggere §59–61.

Nuovi punti:
- BPI è quota P&F bullish signals, dipendente da box size, reversal, scaling, price input e universe; non è semplice advance/decline breadth.
- VIX spot/VXN, IV surface, realized volatility, VIX futures e term structure sono oggetti distinti. IV non è direzionale; VIX-equity inverse correlation può rompersi nelle code.
- VIX futures riflettono aspettative del VIX alla scadenza e term structure/carry; roll yield può dominare. Non equivalgono a VIX spot o short equity.
- Futures OI è outstanding contracts (conteggiato una volta); non è direzionale, non indica capitale netto né chi è aggressor, dealer inventory o stop. Prezzo+OI non prova trapped traders o stop cascade.
- Elliott Wave: conteggi concorrenti e soggettivi; point-in-time labels, revision history, invalidation e dependency degli swing anchors.
- Market Profile introdotto come TPO in periodi da 30 minuti; distinto da Volume Profile, order book e call auction.

Review cumulativa: Defendi pp.2–290/477; Nison pp.1–265/316; Wyckoff pp.2–248/248 (testuale). Visual review non sistematica; nessuna validazione empirica/edge. Alias Source ID provvisori da riconciliare in docs/33.

Prossima tranche: Defendi pp.291–310; Nison pp.266–275. Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment; gate docs/17 aperto.


## Checkpoint 2026-11-23 — Audit repository runtime ↔ documentazione ↔ test (tranche 1)

Leggere prima `docs/37_AUDIT_REPOSITORY_RUNTIME_CROSSWALK.md`.

### Stato verificato
- Repository privata, branch `main`; tree SHA audit iniziale: `6bc23b63aef5134ad1efb7a9d63d6cbcecea97be`.
- Inventariati staticamente 17 moduli Python runtime e 13 file test (61 funzioni `test_*` per nome).
- Nessun test/import/lint/replay/backtest/Actions/CI eseguito.
- Nessuna modifica runtime effettuata.
- Audit rileva potenziali difetti/disallineamenti da approfondire: `Path` non importato nel ramo session config della CLI; livelli sessionali concatenati in `all_reference_levels` ma non consumati; FVG/IPDA isolati dalla pipeline; Market State limitato; assenza di Evidence Registry, Scenario Engine, Forecast Ledger, Macro/News/Intermarket, Risk/Execution e Knowledge Acquisition runtime.
- Questi sono gap rispetto alla visione, non autorizzazioni a implementare subito ogni componente.

### Vincolo bloccante
Docs/17 §32.4: gate pre-adapter **NON CHIUSO**. Non implementare adapter TrendSurfer, AMD o Contrarian, BPR, sweep qualification, OB/rejection/acceptance o parity trend/momentum finché non siano completate review e approvazione.

### Prossimo lavoro obbligatorio
1. Audit statico riga-per-riga della Data Foundation: `mt5_adapter.py`, `quality.py`, `storage.py`, `settings.py`, `cli.py`; verificare requisiti docs/00–02, docs/11, docs/17 e docs/25.
2. Audit della pipeline MIE: `features.py`, `structure.py`, `liquidity.py`, `sessions.py`, `regime.py`, `market_state.py`, `multi_timeframe.py`.
3. Mappare ogni requisito a file/funzione/test/stato: IMPLEMENTED_STATICALLY, PARTIAL, MISSING, BLOCKED_BY_GATE, NOT_VERIFIABLE.
4. Solo dopo, proporre correzioni circoscritte delle primitive già autorizzate; aggiornare i test scritti senza eseguirli e mantenere il gate adapter.
5. Aggiornare sempre docs/37, Registro, Handoff e README quando cambia lo stato.

### Commit
- Audit doc: `6a58e5ba60aac6ec5f8cb425bdbdf4f50481a6ba`.
- README: `edf55089edb479d2b994c973635b071a440dab61`.
- Registro: `57e68e58aaa95b1ecd55310e811751d502a964f9`.


## Aggiornamento audit — Data Foundation, seconda tranche (23 novembre 2026)

Docs/37 §9–10 aggiunge i rilievi statici A-009…A-020 su `settings.py`, `storage.py`, `mt5_adapter.py`, `quality.py` e `cli.py`.

Priorità da non perdere:
- P0 integrità: non nascondere duplicati/ordine feed prima del quality gate; non avanzare cursor se il backfill è potenzialmente troncato; rifiutare NaN/inf; risolvere unicità strumenti con server NULL; migrazioni SQLite reali; protocollo crash-recovery per Parquet + sync + cursor.
- P1 correttezza/audit: Path mancante nella CLI; session levels non consumati nel Market State; freschezza dato separata da evaluation as_of; ingest failure con fase/contatori reali; calendario broker per gap.
- P2: W1/MN1 cursor policy, minimizzazione account login, side-effect symbol_select e terminal/account info.

Non applicare patch multiple in un unico blocco. Ogni rischio deve avere contratto, modifica focalizzata, test deterministico scritto e mapping nel registro. Non eseguire test/import/lint finché il vincolo è attivo.

Commit docs/37: `813f087dccb81245a0cda4f73e33f1f675d9f65c`; Registro aggiornato con commit `be0b92125872fb90da7c8e20c0f440d96672c86e`.

Prossimo: audit statico completo della pipeline MIE e dei test associati; mantenere chiuso il lavoro sugli adapter Pine fino alla chiusura formale di docs/17 §32.4.


## Aggiornamento audit — pipeline MIE, terza tranche (23 novembre 2026)

Docs/37 §11–12 contiene A-021…A-029.

**P0 da affrontare prima di ampliare il sistema:**
- Market State seleziona l'ultima barra anche se successiva ad `as_of`: rischio lookahead nello snapshot.
- MTF marca AVAILABLE qualunque timeframe con almeno una barra causalmente disponibile, ma non calcola freshness/staleness; può esporre contesto vecchio come attuale.

**P1 da formalizzare:**
- ordinamento silenzioso input e quality contract non uniforme;
- formule ATR/realized volatility senza metadata registry sufficiente;
- swing/pivot e structure break ancora primitive limitate;
- clustering liquidity pool senza policy stabile per centro, merge/split e identity;
- session config con edge case non esplicitati;
- regime euristico da mantenere descrittivo, non predittivo/validato.

Non confondere queste primitive con adapter TrendSurfer/AMD/Contrarian o con un motore ICT/Wyckoff/SMC. Docs/17 §32.4 resta bloccante.

Commit docs/37: `dff9f6062087fb914dd5da4234f96127fd017f7a`; Registro: `7dcffb3cda3b531723191cfdbce1bbd0e76f4bfa`.

Prossimo lavoro: verificare copertura test dei rilievi P0/P1, audit dei moduli methodology/knowledge/pdf_registry e confronto con docs/05, docs/19, docs/31, docs/33; nessun test eseguito.

## Ripresa operativa — audit test coverage e Knowledge/Methodology (23 novembre 2026)

Leggere docs/37_AUDIT_REPOSITORY_RUNTIME_CROSSWALK.md §10 e riprendere da qui.

### Risultati
- La mappatura esplicita di docs/18 §12 copre solo una porzione del piano: FVG-001…004/009…010/parte 012; SWP-001 parziale; REF-001…004 parziale; VSV-004…007. BPR, sweep adapters, OB, trend/momentum parity, rejection/acceptance, gran parte volume/ATR e event graph restano senza implementazione o bloccati.
- Il test Market State non chiude A-021: verifica il filtro eventi futuri, non l'assenza di OHLC futuro nello snapshot.
- MTF non ha ancora una policy di freshness/staleness dimostrata: A-029 aperto.
- methodology.py è tassonomia/contratto seed, non Methodology Router.
- knowledge.py contiene record minimi, non KME completo; provenance/version/hash/localizzatori/review/controevidenze sono incompleti.
- pdf_registry.py è utility locale di estrazione testo; non fa OCR, layout/figure, ingestion batch, review o retrieval. Ha inoltre punti di robustezza da progettare (doppio hash, source_id libero, path assoluto, temp file fisso, assenza fsync/recovery).
- Nuovi rilievi: A-030…A-034. Consultare docs/37 §10.7 per dettaglio.

### Vincoli
- Nessun test/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment.
- Nessuna modifica runtime durante l'audit.
- Docs/17 §32.4: gate pre-adapter NON CHIUSO. Non implementare adapter TrendSurfer/AMD/Contrarian o altre logiche metodologiche bloccate.
- Ogni futura correzione deve essere singola, motivata da requisito/rischio, accompagnata da test deterministico scritto e mappatura documentale; i test non si eseguono.

### Prossimo passo
Completare la matrice puntuale di tutti i 97 Test ID docs/18 e verificare i contratti Source Registry/Evidence Registry rispetto a docs/05, docs/31 e docs/33. Poi ordinare la remediation per severità, senza saltare direttamente a nuovi detector.

## Ripresa operativa — matrice 97 Test ID completata (23 novembre 2026)

Fonte normativa: docs/18 §12.1. La matrice individuale di tutti i 97 ID è stata aggiunta e ricontrollata staticamente rispetto ai 13 file tests/*.py.

Esito: 7 COPERTO, 9 PARZIALE, 81 ASSENTE / GATE. Coperti: FVG-001…004, FVG-010, VSV-006, VSV-007. Parziali: FVG-009, FVG-012, SWP-001, REF-001…004, VSV-004…005. Non considerare i test generici come parity dei detector o copertura di casi non implementati.

Nessun test è stato eseguito. Restano attivi i divieti su import, lint, replay, backtest, CI/Actions, MT5, ordini e deployment. Docs/17 §32.4 resta NON CHIUSO.

Prossimo passo: costruire backlog di remediation ordinato per rischio e dipendenze. Prima priorità A-021 (Market State OHLC selezionato oltre as_of), poi A-029 (freshness/staleness MTF), quindi i P0 Data Foundation A-009/A-010/A-012/A-014/A-015/A-016. Una patch per volta, test deterministico scritto ma non eseguito; nessun adapter metodologico finché il gate non è formalmente chiuso.


## Ripresa operativa — A-021 Market State remediation (23 novembre 2026)

### Stato effettivo su main
- `src/market_intelligence/market_state.py` aggiornato: la barra OHLC è disponibile solo al timestamp del successivo bar open (convenzione MT5 e docs/18 §2).
- Lo snapshot seleziona solo `available_at <= as_of`; feature e regime sono allineati alla barra selezionata.
- Nessuna barra chiusa disponibile → `observations.status=INSUFFICIENT_DATA`, `latest_ohlc=null`, regime UNKNOWN e motivazione esplicita.
- Ripristinate nel solo `market_state.py` le sequenze letterali `\\n` che malformavano il file.
- Test aggiunti in `tests/test_market_state.py`, ma **non eseguiti**.

Commit runtime: `3e1352d812e35ccaff02d940b8c1e0765b72a9d0`.
Commit test: `71aca7b671b9f7686c61b3556d5430dd96c1602a`.

### Rilievi ancora aperti
- A-022: ordinamento silenzioso/duplicati input.
- A-029: freshness/staleness MTF.
- Anomalia di sequenze letterali `\\n` rilevata in `src/market_intelligence/cli.py`; non corretta in questa tranche. Audit separato prima di intervenire.
- Restano aperti gli altri P0 Data Foundation A-009/A-010/A-012/A-014/A-015/A-016.

### Vincoli invariati
Nessun test/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment. Docs/17 §32.4 NON CHIUSO: nessun adapter metodologico.

### Prossimo passo
Audit statico mirato della struttura e integrità di `cli.py` (senza eseguirlo), poi ripresa di A-029 o del P0 con priorità più alta secondo le dipendenze emerse. Non dichiarare validata la patch finché i test restano non eseguiti.


## Ripresa operativa — CLI syntax remediation (23 novembre 2026)

Stato su `main`:
- `src/market_intelligence/cli.py`: ripristinati 21 newline reali che erano memorizzati come sequenze letterali `\\n`.
- `tests/test_cli.py`: aggiunto test statico di parsabilità tramite `ast.parse`; non eseguito.
- Inventario: 14 file test, 64 funzioni `test_*` per nome.
- Commit runtime: `0990932a42a4cef05ca107309e6c1f395d5cafd1`.
- Commit test: `3fb53c15d172f80281437e52e7cea54632060800`.

Non considerare il file validato: non sono stati eseguiti test, import, lint, CI/Actions.

### Prossimo lavoro obbligatorio
Continuare l'audit statico della CLI, poi affrontare separatamente:
1. A-001 — import `Path` mancante nel ramo `--sessions-config`.
2. A-002 — session levels concatenati ma non consumati dal Market State.
3. A-010/A-018 — gestione cursor/backfill troncato e contatori/phase delle sync failure.
4. Normalizzazione silenziosa in `cmd_analyze_features`, in relazione ad A-022/A-023.

Una sola correzione per volta, con test deterministico scritto ma non eseguito. Docs/17 §32.4 resta NON CHIUSO: nessun adapter metodologico.


## Ripresa operativa — A-001 CLI Path import (23 novembre 2026)

A-001 corretto staticamente su `main`: `cli.py` importa ora `Path` da `pathlib`, necessario per il ramo `--sessions-config`. Aggiunto test AST in `tests/test_cli.py`, non eseguito.

Commit runtime: `8c1617ad7f3503e193c00572196d5f8fc5b3a444`. Commit test: `f1be9af309599b4df0758755a59870dd4fd1be43`.

Prossimo: audit mirato A-002 e contratto di composizione dei livelli sessionali nel Market State. Non passare a nuove metodologie/adapter; docs/17 §32.4 resta NON CHIUSO. Nessun test/import/lint/CI/Actions.


## Ripresa operativa — A-002 Reference Levels (23 novembre 2026)

A-002 implementato staticamente su `main`:
- CLI passa `all_reference_levels` (previous-period + session levels) al Market State.
- Snapshot aggiunge `reference_levels`, con filtro PIT su `available_at <= as_of`.
- `liquidity_levels` rimane invariato per compatibilità.
- Versione schema snapshot: `0.2.0`.
- SQLite conserva il payload JSON completo senza necessità di alterare la tabella.
- Test deterministico aggiunto/aggiornato in `tests/test_market_state.py`, non eseguito.

Nessun test/import/lint/CI/Actions o runtime avviato. Prossimo: verificare staticamente gli altri call-site di `build_market_state` e i consumer del payload/versione; poi riprendere A-010/A-018 cursor e sync failure. Docs/17 §32.4 resta NON CHIUSO; nessun adapter metodologico.


Inventario corrente: 14 file test, 65 funzioni `test_*` per nome (conteggio statico, test non eseguiti). Market State schema `0.2.0`, nuovo campo aggregato `reference_levels`; legacy `liquidity_levels` conservato.


## Ripresa operativa — A-010 cursor truncation guard (23 novembre 2026)

A-010 corretto staticamente su `main`:
- `cmd_sync()` non avanza più il cursore quando `fetch_meta.cursor_lag_may_be_truncated` è true.
- Le barre ricevute passano dal quality gate e vengono persistite; sync status `PARTIAL_CURSOR_HELD`, cursore precedente conservato, exit code 2.
- Helper `_cursor_advance_allowed()` aggiunto in `cli.py`.
- Due test deterministici in `tests/test_cli.py`, scritti ma non eseguiti.

Commit runtime: `eb8c6af79dab39a2b2d8f686ef2c3c831e58bddc`. Commit test: `e247baa13fa4cb000510b24aacf8526a070ccae1`.

Inventario statico: 14 file test, 67 funzioni `test_*`.

### Prossimo rischio
A-018 — failure accounting: il ramo `except` di `cmd_sync()` registra sempre `received_bars=0`, timestamp null e output_path null anche se l'eccezione si verifica dopo il fetch o dopo la scrittura Parquet. Prima di modificarlo, definire come rappresentare le fasi FETCHED/VALIDATED/PERSISTED/CURSOR_ADVANCED e i contatori effettivi senza dichiarare successo una sync incompleta.

Vincoli invariati: nessun test/import/lint/CI/Actions/MT5/replay/backtest; docs/17 §32.4 gate pre-adapter NON CHIUSO.

## Ripresa operativa — A-018 failure accounting (23 novembre 2026)

A-018 corretto staticamente su main:
- cmd_sync() mantiene fase (STARTED, FETCHED, VALIDATED, PERSISTED, CURSOR_ADVANCED, CURSOR_HELD) e registra barre ricevute, timestamp e percorsi Parquet effettivamente disponibili in caso di FAILED.
- Il record finale SUCCESS / PARTIAL_CURSOR_HELD viene scritto dopo l'operazione sul cursore: un errore nell'avanzamento non lascia un falso record di successo.
- Due test deterministici aggiunti per failure prima del fetch e dopo persistenza; NON eseguiti.
- Commit runtime: 734f9271d05ebb1790d42c37233a201d3be49e8a; correzione collocazione inizializzazione: 4e236cb161b1052abe60ad0a837325338a3918fe.
- Commit test: 0800c0030f01641edf450bd6abf5f7c90ee5f161.

Limiti da preservare:
- A-016 resta aperto: Parquet, cursore e sync ledger non sono atomici/recoverable. Se il cursore avanza e la successiva scrittura del ledger fallisce, il record FAILED espone phase=CURSOR_ADVANCED; non è ancora una recovery transazionale.
- Un errore dentro save_parquet() prima del ritorno può non restituire l'elenco delle partizioni già scritte; serve il protocollo A-016.
- Inventario statico: 14 file test, 69 funzioni test_*; nessun test eseguito.

Prossimo passo: riprendere A-016 con audit statico del protocollo crash-recovery tra scrittura Parquet, sync ledger e cursore. Non implementare adapter metodologici: docs/17 §32.4 resta NON CHIUSO. Nessun test/import/lint/CI/Actions/MT5/replay/backtest.


## Ripresa operativa — A-016 crash-recovery ingestione (23 novembre 2026)

Leggere docs/37 sezione **A-016 — protocollo di recuperabilità**.

Audit fresh di main:
- `save_parquet()` pubblica le partizioni una per volta; i file temporanei hanno nome fisso.
- Il cursore SQLite e `data_sync_runs` sono aggiornati in operazioni separate.
- Non esistono run ID/journal persistente o recovery manager.
- `analyze-features` legge direttamente il layout Parquet e non filtra ingestioni incomplete.
- A-018 migliora il failure accounting, ma non ripristina un cursore già avanzato e non recupera partizioni parzialmente pubblicate.

### Invarianti A-016
1. Journal/run ID persistente prima della prima pubblicazione.
2. Staging univoco per run, non leggibile dai consumer.
3. Commit marker/manifest atomico o equivalente, rispettato da tutti i reader.
4. Cursore e stato terminale del run nella stessa transazione SQLite, dopo verifica di tutte le partizioni.
5. Recovery idempotente obbligatorio prima di nuove sync e letture analitiche.
6. Stati ambigui o artefatti incoerenti bloccano fail-closed; mai avanzare il cursore per inferenza.

### Prossima sequenza
- Prima audit e remediation A-015: migrazioni SQLite effettive, versionate e atomiche.
- Poi mappare tutti i reader Parquet e definire il protocollo compatibile con layout/Windows.
- Solo dopo implementare A-016 in patch piccole: journal/schema, staging, publish/commit, recovery/read barrier, test deterministici scritti ma NON eseguiti.
- Non implementare una soluzione parziale che lasci `analyze-features` leggere dati non committed.

Vincoli: nessun test/import/lint/CI/Actions/MT5/replay/backtest; nessuna operazione di trading; docs/17 §32.4 gate pre-adapter NON CHIUSO.


## Ripresa operativa — A-015 migration runner SQLite (23 novembre 2026)

Leggere docs/37 sezione **A-015 — audit del sistema di migrazioni SQLite**.

### Stato verificato su main
- `storage.py` esegue `executescript(SCHEMA)` e inserisce sempre versioni 1 e 2 in `schema_migrations`.
- Non esistono script/funzioni numerati realmente eseguiti, dispatch per versione, pre/postcondition, rollback esplicito o blocco versione futura.
- `CREATE TABLE IF NOT EXISTS` non aggiorna tabelle preesistenti.
- I test correnti coprono DB nuovi, non database legacy o failure injection.
- Nessuna modifica runtime/schema DB effettuata.

### Prossimo passo operativo
1. Ricostruire la storia effettiva dello schema dalle revisioni Git e dai documenti; non attribuire retroattivamente significato alle versioni 1 e 2.
2. Definire il baseline legacy supportato con controlli strutturali completi (tabelle, colonne, indici, constraint).
3. Implementare migration runner forward-only con bootstrap DB nuovo e upgrade legacy convergenti; rollback e versione aggiornata nella stessa transazione.
4. Scrivere test per DB vuoto, DB legacy, dati preservati, failure/rollback, versione futura, schema ambiguo e rerun; NON eseguirli.
5. Solo dopo chiusura A-015 iniziare A-016.

Vincoli: nessun test/import/lint/CI/Actions/MT5/replay/backtest; nessuna operazione di trading; docs/17 §32.4 gate pre-adapter NON CHIUSO.


## Ripresa operativa — A-015 ricostruzione storica SQLite (24 novembre 2026)

La storia Git di `storage.py` è stata ricostruita in docs/37, sezione A-015. Le cinque revisioni disponibili dimostrano:
- S1: schema iniziale con `instruments` e `data_sync_runs`, marker 1;
- S2: aggiunta `sync_cursors`, marker 2;
- S2+MS: aggiunta `market_state_snapshots` e indice, senza marker 3;
- le altre due revisioni non modificano il DDL.

**Non implementare ancora il migration runner.** Prima completare il fingerprint strutturale esatto (tabelle, colonne, PK, UNIQUE, indici e foreign key) per S1, S2 e S2+MS; verificare i consumer e i test storage; definire l'adozione sicura di S2+MS come schema legacy non versionato. Non attribuire retroattivamente al commit snapshot una migrazione 3 già eseguita.

Matrice preliminare:
- DB vuoto → bootstrap tramite migration registry;
- S1 esatto → upgrade ordinato;
- S2 esatto → upgrade ordinato;
- S2+MS esatto con marker 1/2 → adozione solo dopo fingerprint completo;
- schema/marker discordanti o parziali → fail closed;
- versione futura/sconosciuta → fail closed.

A-016 resta bloccato da A-015. A-014 (UNIQUE con `server NULL`) non va risolto incidentalmente nel migration runner.

**Prossima attività concreta:** fingerprint strutturale e verifica dei consumer/fixture esistenti; poi progettazione e implementazione incrementale del migration runner. Test deterministici da scrivere ma NON eseguire. Nessun test/import/lint/CI/Actions/MT5/replay/backtest/ordine/deployment. Docs/17 §32.4 resta NON CHIUSO.

Commit docs/37: `141018abd497b3f42b17fb684a39bfa1b1c4ac59`.
Commit docs/03: `daf4d8249de33a0f21676e67f22b9b4f706be3ec`.


## Ripresa A-015 — fingerprint strutturale completato (24 novembre 2026)

docs/37 §A-015 ora specifica il fingerprint read-only completo per S1, S2 e S2+MS, le classi EMPTY/LEGACY_S1/LEGACY_S2/LEGACY_S2_MS_UNVERSIONED/AMBIGUOUS/FUTURE_OR_UNKNOWN e i consumer diretti.

Consumer runtime: `cli.py` attraverso `SQLiteStore`. Consumer test diretti: `tests/test_market_state.py` e `tests/test_quality.py`. La scansione statica non ha trovato altri consumer SQL diretti.

La futura v3 deve:
- creare `market_state_snapshots` su S2;
- adottare la tabella già presente su S2+MS soltanto dopo fingerprint esatto, aggiungendo il marker v3 come registrazione attuale dell'adozione;
- non ricreare, svuotare o riscrivere righe esistenti;
- usare bootstrap EMPTY attraverso lo stesso registry;
- fallire chiusa su schema ambiguo, marker discordanti o versioni future.

**Prossima attività:** implementare il riconoscitore read-only e migration registry in `storage.py`, mantenendo le API esistenti; scrivere i test deterministici senza eseguirli. A-016 rimane bloccato. A-014 resta separato. Docs/17 §32.4 resta NON CHIUSO.

Commit docs/37: `99f5369c56d1603f2939afaf6df87da5d1b72e30`.
Commit docs/03: `54eebc707d05ea9f3298f9d760092a0ff7677e69`.


## Ripresa A-015 — migration runner iniziale presente (24 novembre 2026)

`src/market_intelligence/storage.py` contiene ora il registry v1/v2/v3 con bootstrap EMPTY, fingerprint read-only, riconoscimento S1/S2/S2+MS, adozione S2+MS tramite marker v3 e migrazioni transazionali con rollback. Le API esistenti di `SQLiteStore` sono mantenute.

Nuovo `tests/test_storage_migrations.py` copre bootstrap, upgrade S1/S2, adozione S2+MS, conservazione dati, idempotenza, schema ambiguo/parziale, marker discordanti, indice inatteso, versione futura e rollback.

**Stato non negoziabile:** i test sono stati scritti ma NON eseguiti. Nessun import, lint o runtime check eseguito. A-015 non è chiuso né validato. Prima della chiusura occorre:
1. review statica approfondita del runner e delle PRAGMA SQLite;
2. completare casi limite marker negativi/mismatch e verifiche su oggetti/schema inattesi;
3. chiedere autorizzazione esplicita per eseguire i test e solo allora eseguirli;
4. correggere eventuali difetti e ripetere la verifica autorizzata.
A-016 resta bloccato. A-014 è separato. Docs/17 §32.4 resta NON CHIUSO.

Commit docs/37: `cd6d488e1b25192fb1c111db788cf376899b6b9d`.
Commit docs/03: `33be258ee8aac69687cf07c3e05d54db4780978f`.


### Correzione casi marker A-015

È stato aggiunto un test per marker negativo. Poiché la tabella conforme definisce `version INTEGER PRIMARY KEY`, duplicati e valori testuali non sono rappresentabili in uno schema conforme; un DDL che li consentisse deve essere rifiutato dal fingerprint. Non dichiarare coperti test separati per marker duplicati/testuali. La query di inventario usa il prefisso SQLite interno letterale con GLOB.


### Ulteriore review statica fingerprint A-015

Il fingerprint è stato esteso a `PRAGMA table_list` (rowid/STRICT) e `PRAGMA index_xinfo` (ordine e collation); è stato aggiunto un test per collation inattesa e uno per marker negativo. Test NON eseguiti. La compatibilità PRAGMA sull'ambiente target rimane da verificare con autorizzazione esplicita. A-015 non è chiuso.


## Handoff aggiornato — A-015 review statica (24 novembre 2026)

HEAD verificato prima di questa tranche: `c64c1b0cfaa56731117655fd4f754b0f4b757424`.

### Ultima modifica
- `storage.py`: corretto `_normalize_default()` affinché non rimuova whitespace all'interno dei literal SQL; parentesi esterne rimosse solo se avvolgono davvero l'intera espressione.
- `tests/test_storage_migrations.py`: aggiunto test per preservazione whitespace nei literal e distinzione tra default semanticamente diversi.
- Commit runtime: `10953c03af57a2e2defd2248e17a9958fae1dfd9`.
- Commit test: `0a706ec891c3bb6327fd843496b577ad39244e76`.
- Test NON eseguiti; nessun import/lint/CI avviato.

### Rilievo aperto che impedisce la chiusura A-015
Le PRAGMA usate dal fingerprint non rilevano vincoli CHECK aggiuntivi nella definizione SQL delle tabelle. Un DDL con CHECK inatteso potrebbe mantenere invariati colonne e indici e superare il riconoscitore. Prossimo intervento: aggiungere confronto controllato delle definizioni DDL in `sqlite_master` (o meccanismo equivalente), preservando compatibilità con le forme S1/S2/S2+MS dimostrate dalla storia Git; scrivere fixture negativa. Non eseguire test senza autorizzazione esplicita.

### Stato e vincoli
- A-015: implementazione iniziale presente, review statica ancora aperta, non validato.
- A-016: bloccato fino alla chiusura verificata di A-015.
- A-014: separato, non correggere incidentalmente l'unicità con `server IS NULL`.
- Docs/17 §32.4: gate pre-adapter NON CHIUSO; vietati adapter metodologici bloccati.
- Nessun test/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment senza autorizzazione esplicita.
- Proseguire in parallelo con componenti bot indipendenti dal gate, senza ripartire da zero e senza trasformare l'audit in un'attività fine a sé stessa.


### Ultimo avanzamento A-015 — CHECK constraints

- `storage.py`: aggiunto scanner lessicale del DDL `sqlite_master` per rifiutare CHECK inattesi, senza falsi positivi da stringhe/identificatori quotati o commenti.
- `tests/test_storage_migrations.py`: aggiunta fixture negativa con CHECK inatteso e verifica di fail-closed senza mutazioni.
- Commit runtime: `56ea12d51caea54f19e6ea016a809d0fe247363b`.
- Commit test: `9baa68f0807774537d002d526c09c50212871b41`.
- Test NON eseguiti.
- Residuo: valutare altre clausole/constraint DDL non rappresentati dalle PRAGMA; il rilevamento CHECK è mirato, non un parser/compare completo dello schema. A-015 non è chiuso.


### Ultimo micro-fix A-015 — scanner CHECK

- Corretto in `storage.py` il salto dei commenti SQL `--`: il newline cercato è ora il carattere reale, non la sequenza letterale backslash+n.
- Aggiunti due test: falso positivo CHECK in commento/literal e rilevamento CHECK effettivo.
- Commit runtime: `066247c4fa437f38b180fa78c7d84ed1d7934068`.
- Commit test: `77031182d34b911608b8035785a597c8c1ae9cc6`.
- Test non eseguiti; A-015 resta aperto.


### A-015 — fingerprint DDL canonico aggiunto

- `storage.py` confronta ora il DDL `sqlite_master` delle tabelle e degli indici espliciti con le definizioni attese, dopo tokenizzazione conservativa.
- Il confronto rileva drift non esposto dalle PRAGMA, inclusa collation su colonna non indicizzata.
- I token non quotati sono normalizzati senza distinzione di case; contenuto e case dei token quotati sono preservati.
- Test aggiunti per collation inattesa, case-sensitive literals e token quotati; tutti NON ESEGUITI.
- Commit runtime: `3303a73e`, `468c79ed`, `4707c353`.
- Commit test: `fbf54348`, `066764c9`, `94f8779e`.
- La canonicalizzazione può rifiutare DDL semanticamente equivalente con quoting diverso: comportamento fail-closed intenzionale.
- A-015 non è chiuso; richiede autorizzazione ed esecuzione test. A-016 resta bloccato.


### A-015 — correzione suite e rollback v3

- Corretto il test collation: eliminato il riferimento all'helper non definito, sostituito con verifica diretta `_fingerprint_matches(...)`.
- Aggiunta failure injection v3 per S2 e S2+MS: verifica rollback di DDL/marker e preservazione della tabella snapshot e delle righe in caso di adozione.
- Eliminato lo scanner CHECK duplicato: il confronto canonico del DDL completo è il controllo unico delle clausole DDL non rappresentate dalle PRAGMA.
- Test NON ESEGUITI; nessuna validazione runtime.
- Commit runtime `b1b16c4f`; test `6974c344`, `dbb050ce`.
- A-015 resta aperto; A-016 bloccato.


### Linea di costruzione bot — Risk Engine position sizing

- Nuova specifica: `docs/38_RISK_ENGINE_POSITION_SIZING_CONTRACT.md`.
- È il primo nucleo deterministico isolato: calcolo della size candidata, non approvazione trade e non execution.
- Formula: stop distance/tick size × tick value avverso nella valuta conto + cost buffer esplicito; budget da equity × risk fraction approvata; volume quantizzato per difetto sulla griglia broker.
- Prima del runtime: verificare semantica e valuta del tick value MT5/broker; mappare i campi esistenti; definire account snapshot, costi e open positions; completare Risk Gate e test.
- Non usare il generico `tick_value` come dato loss-side verificato senza prova. Non aggiungere fallback basati su contract size.
- Nessun codice runtime o test è stato modificato/eseguito; nessuna operatività.


### Risk Engine — dipendenze MT5 da risolvere

La review statica ha confermato che lo storage salva il tick value generico, non un loss-side esplicito; l'account context non acquisisce equity, balance o free margin; non esiste uno snapshot versionato delle posizioni aperte. Non implementare sizing finché questi dati non hanno semantica, unità, valuta, timestamp e freshness verificati. Prossimo task: data contract read-only per account, instrument risk specification e open-position exposure. Nessun ordine.


### Risk Engine — input snapshots formalizzati

- Nuovo `docs/39_RISK_INPUT_SNAPSHOTS_CONTRACT.md`: AccountSnapshot, InstrumentRiskSnapshot, OpenPositionExposureSnapshot.
- Distinguere sempre raw broker fields da normalized fields; account_info/positions_get falliti da valori zero o lista vuota; stop assente da rischio zero.
- Snapshot immutabili con provenance, observed_at, freshness, quality, account scope e cross-snapshot skew.
- MT5 mappings sono candidate da verificare, non implementate/verificate.
- Prossimo lavoro: progettare persistenza append-only e adapter read-only; test da scrivere ma non eseguire senza autorizzazione.


### A-036 — mapping contract size MT5

Il campo reale MT5 è `trade_contract_size`; il persistence layer leggeva erroneamente `contract_size`. Corretto il mapping verso la colonna SQLite `contract_size` e scritto `tests/test_storage_instruments.py`. Test NON eseguito. Restano separati tick value loss/profit e valuta/unità verificata. Nessuna migrazione schema.


### Risk snapshots — implementazione iniziale

- `src/market_intelligence/risk_snapshots.py`: normalizzatori puri e dataclass frozen per AccountSnapshot, InstrumentRiskSnapshot, OpenPositionExposureSnapshot.
- `MT5Adapter.read_risk_snapshots(symbol, account_scope=..., tick_value_metadata_by_symbol=...)`: metodo read-only, richiede adapter già connesso; acquisisce specifiche di tutti i simboli presenti nelle posizioni e del simbolo richiesto. Non seleziona simboli né invia/modifica ordini.
- Non presumere valuta/unità tick: passare metadati verificati per simbolo. Senza tali metadati, InstrumentRiskSnapshot è PARTIAL. Freshness rimane UNKNOWN finché non viene implementata policy.
- Test scritti ma NON ESEGUITI: `tests/test_risk_snapshots.py`, `tests/test_mt5_risk_snapshots.py`, `tests/test_storage_instruments.py`.
- Nessuna persistenza snapshot; A-015 ancora non validato. Non invocare MT5 senza autorizzazione.



### Aggiornamento 2026-11-24 — Risk Snapshot Persistence

- Nuovo contratto: `docs/40_RISK_SNAPSHOT_PERSISTENCE_CONTRACT.md`.
- La persistenza è progettata come registro append-only: snapshot immutabili + capture group + membership. Identità canonica/hash, retry idempotenti, collisioni con rollback, transazione atomica, query point-in-time e minimizzazione dei dati.
- Le capture COMPLETE/PARTIAL/FAILED descrivono la copertura dell'acquisizione, non autorizzano il Risk Engine. Non appiattire observed_at diversi e non trasformare query fallite in zero/empty.
- Il contratto NON è implementato. Non creare tabelle o migrazione SQLite v4 finché A-015 non è validato e autorizzato. A-016 resta bloccato.
- Prossima attività: review docs/40 e pianificazione di A-015 con autorizzazione esplicita prima di eseguire qualunque test. Continuare a costruire componenti reali del bot in parallelo, evitando un audit infinito.
- Divieti invariati: no PR/branch/Actions, no test/import/lint/replay/backtest senza autorizzazione, no chiamate MT5, no ordini o trading.



### Aggiornamento 2026-11-24 — Candidate Position Sizing runtime

- Nuovo modulo `src/market_intelligence/risk_engine.py`: `calculate_candidate_position_size(account, instrument, policy, proposal)`.
- API pura: input AccountSnapshot + InstrumentRiskSnapshot, RiskPolicy esplicita e TradeProposal esplicita. Output immutabile con reason codes, snapshot IDs, budget, perdita per lotto, volume teorico/candidato e utilizzo budget.
- Decimal end-to-end; richiede snapshot VALID/FRESH, identità broker/server/account_scope coerente, tick loss-side nella valuta conto con unità esplicita e cost buffer dichiarato. Volume quantizzato per difetto su griglia broker ancorata a volume_min.
- Test aggiunti in `tests/test_risk_engine.py`; NON ESEGUITI.
- Il componente non valuta posizioni aperte, pending orders, margine, rischio aggregato, drawdown, perdita giornaliera, correlazioni o spread. Non è Risk Gate completo e non può autorizzare ordini.
- Persistenza snapshot: solo contratto docs/40, non implementata. A-015 ancora non validato; nessuna migrazione v4.
- Prossima attività: review statica del nuovo sizing e dei test, correggere eventuali difetti senza eseguire test; poi progettare la composizione del Risk Gate (non la execution). Nessun MT5, test/import/lint/CI o ordine senza autorizzazione.



### Aggiornamento 2026-11-24 — Risk Gate Portfolio Admission

- Nuovo contratto: `docs/41_RISK_GATE_PORTFOLIO_ADMISSION_CONTRACT.md`.
- Il Gate è distinto da candidate sizing e Execution Engine. Output consentiti: ELIGIBLE_FOR_EXECUTION_REVIEW (non APPROVED), BLOCKED, INSUFFICIENT_DATA, HUMAN_REVIEW_REQUIRED.
- Deve controllare tutte le posizioni aperte e i pending orders, rischio per trade/simbolo/portafoglio, margine post-trade, daily loss, drawdown, limiti numero posizioni, freshness/skew e lineage.
- Gap da costruire: PendingOrderExposureSnapshot; margin estimator post-trade verificato per broker/simbolo; daily P&L/high-water-mark ledger; costi residui per posizione; Risk Gate Policy esplicita approvata. Senza questi input il Gate deve fail-closed e non può emettere ELIGIBLE_FOR_EXECUTION_REVIEW.
- **Non implementare ora il runtime:** docs/17 §32.4 è NON CHIUSO e vieta modifiche runtime/adapter prima dell'approvazione documentale complessiva. Questa tranche aggiunge solo il contratto e allinea la roadmap.
- Divieti invariati: no test/import/lint/replay/backtest senza autorizzazione, no CI/Actions, no chiamate MT5, no ordini/trading. A-015 non validato; docs/40 resta solo specifica.
- Prossimo passo: formalizzare i contratti mancanti (pending orders, margin estimation, daily risk ledger) e allineare il gate documentale; non creare un Gate runtime anticipato.



### Aggiornamento 2026-11-24 — Pending Order Exposure

- Nuovo contratto: `docs/42_PENDING_ORDER_EXPOSURE_SNAPSHOT_CONTRACT.md`.
- Definisce snapshot degli ordini pendenti separato dalle posizioni aperte: query/coverage, volume residuo, partial fill, tipi ordine, trigger/stop, OCO/bracket, riconciliazione e freshness/skew.
- Non dedurre OCO da magic/comment. Non ignorare ordini UNKNOWN o non valutabili; non trasformare query ERROR in zero ordini. Partial fill deve essere riconciliato con le posizioni per evitare double counting.
- Runtime non implementato: nessuna query MT5, nessun test, nessuna persistenza. Docs/17 §32.4 resta NON CHIUSO e vieta nuove modifiche runtime/adapter.
- Prossimi gap Risk Gate: margin estimator post-trade verificato e daily P&L/high-water-mark ledger; poi review documentale completa e chiusura formale del gate.


### Aggiornamento 2026-11-24 — Margin Estimation

- Nuovo contratto: `docs/43_MARGIN_ESTIMATION_CONTRACT.md`.
- Definisce stima del margine incrementale e post-trade specifica per broker/account/simbolo; distingue initial, maintenance, used/free, margin level, hedged e pending-order margin.
- Richiede metodo documentato/verificato, account mode netting/hedging, regole tier, valuta margine e conversion snapshot FX, posizioni e pending orders, scenari baseline/fill/partial fill, freshness e skew.
- Vietato usare formule generiche basate solo su leverage/contract size o assumere compensazioni OCO/hedge non verificate. ESTIMATED non significa APPROVED o garantito.
- Nessun runtime o test aggiunto/eseguito; nessuna chiamata MT5/order_calc_margin. Docs/17 §32.4 resta NON CHIUSO e continua a bloccare nuove modifiche runtime/adapter.
- Prossimo gap documentale: Daily Risk Ledger (P&L giornaliero, equity high-water mark, depositi/prelievi, calendario/timezone e snapshot point-in-time). Dopo i contratti mancanti: review complessiva e chiusura formale del gate, non implementazione anticipata.


### Aggiornamento 2026-11-24 — Daily Risk Ledger

- Nuovo contratto: `docs/44_DAILY_RISK_LEDGER_CONTRACT.md`.
- Specifica P&L realizzato/non realizzato, commissioni/swap/fee, depositi/prelievi/credit, daily loss, equity HWM e drawdown con eventi append-only e ricostruzione point-in-time.
- Richiede trading calendar broker-specifico (timezone IANA, reset, overnight, festività/DST), formula daily loss approvata, metodo HWM cash-flow-adjusted e riconciliazione con deal history/statement/account snapshots.
- Event time e available_at restano distinti; eventi tardivi/correttivi non riscrivono snapshot storici. Query fallita non equivale a zero eventi; differenze non spiegate richiedono riconciliazione.
- Nessun runtime o test aggiunto/eseguito; nessun accesso MT5. Docs/17 §32.4 resta NON CHIUSO; A-015 e persistenza docs/40 restano non validati/non implementati.
- Prossimo passo: consolidare la review dei contratti Risk Gate docs/38–44 e i relativi crosswalk, identificare le dipendenze ancora mancanti, poi affrontare il gate documentale complessivo. Non implementare runtime/adapter finché docs/17 §32.4 non è formalmente chiuso.



### Aggiornamento 2026-11-24 — FVG collegato alla pipeline MIE

- Implementazione reale: `cli.py analyze-features` calcola la primitive FVG condivisa e salva `fvg_events.parquet`.
- `market_state.py` integra gli eventi nella collection `fair_value_gaps`, filtrata su `available_at <= as_of`; schema `0.3.0`.
- Test aggiunti in `tests/test_market_state.py` e `tests/test_cli.py`, NON ESEGUITI.
- FVG resta geometrico e source-agnostic: nessuna qualificazione AMD/BPR, nessun setup/ordine.
- Docs/17 §32.4 ora blocca gli adapter metodologici ma consente primitive condivise e integrazione pipeline. Non usare più il gate come blocco generale allo sviluppo del prodotto.
- Prossimo lavoro: completare il lifecycle FVG condiviso (touch/partial mitigation/full mitigation/invalidation con definizioni separate e timestamp causali) e poi collegare la primitive nel grafo delle evidenze, prima di affrontare qualsiasi adapter proprietario.
- Divieti invariati: non eseguire test/import/lint/CI/Actions, non chiamare MT5, non fare replay/backtest e non inviare ordini senza autorizzazione esplicita.


### Aggiornamento 2026-11-24 — FVG interaction lifecycle

- `fvg.py` ora include `track_fvg_interactions`: eventi first-touch, midpoint, far-edge e close-beyond-far-edge, una sola volta per tipo/FVG.
- Causalità: usa soltanto barre chiuse e assegna `available_at` all'open della barra successiva; l'ultima barra non chiusa/non confermata è esclusa.
- `cli.py analyze-features` persiste `fvg_interactions.parquet`; `market_state.py` espone `fvg_interactions` filtrato al cutoff. Schema `0.4.0`.
- Validazione input statica rafforzata: OHLC finiti, FVG ID univoci, direzione, limiti e midpoint coerenti.
- Test aggiunti, NON ESEGUITI. Nessun MT5, import, lint, CI o ordine eseguito.
- Prossimo lavoro: usare le primitive e i relativi eventi per costruire un Evidence Graph comune (identity, dependencies, source, epistemic class, support/contrary links), integrandolo nel Market State. Non aggiungere contratti se non servono a un blocco concreto.


## Handoff — Evidence Graph Engine prima tranche (24 novembre 2026)

HEAD aggiornato nel repository `main` dopo questa tranche; leggere i file correnti prima di ulteriori modifiche.

### Codice aggiunto/aggiornato
- `src/market_intelligence/evidence_graph.py` — builder deterministico point-in-time.
- `src/market_intelligence/cli.py` — costruzione Evidence Graph dentro `analyze-features`; cutoff condiviso `analysis_as_of`.
- `src/market_intelligence/market_state.py` — campo `evidence_graph` e schema `0.5.0`.
- `tests/test_evidence_graph.py` — determinismo, cutoff, duplicati, relazioni esplicite.
- `tests/test_market_state.py` — schema e pass-through grafo.
- `tests/test_cli.py` — wiring CLI.
- README, src README, Registro e Crosswalk aggiornati.

### Contratto runtime effettivamente presente
- Collections: swing_points, structure_events, fair_value_gaps, fvg_interactions, liquidity_pools.
- ID nodo SHA-256 troncato su namespace + identità sorgente; identità composte per swing e structure event.
- Ogni nodo mantiene source collection/identity, instrument/timeframe, event_time, available_at, epistemic class, source, detector version e payload.
- Archi: `INTERACTS_WITH` via FVG ID; `BREAKS_LEVEL_DEFINED_BY` via pivot time esplicito e solo se il riferimento allo swing è univoco.
- Nessuna inferenza support/contrary, nessuna correlazione da prossimità, nessuna probabilità o decisione di trading.
- Il grafo usa lo stesso cutoff di Market State; eventi futuri esclusi.

### Stato di validazione e vincoli
- Test aggiunti ma NON ESEGUITI.
- Non sono stati eseguiti import, lint, runtime check, CI/Actions, replay, backtest o operazioni MT5.
- Nessun ordine, deployment o trading.
- Non dichiarare il componente validato finché non autorizzata e completata l'esecuzione dei test.
- Non riaprire il lavoro in soli contratti: proseguire con implementazione concreta, review statica, test scritti e documentazione aggiornata.

### Prossimo passo consigliato
Review statica mirata di `evidence_graph.py` (normalizzazione payload, identità composte, edge lookup e comportamento su frame vuoti); correggere i difetti trovati senza eseguire test. Poi integrare reference/session levels e liquidity state con chiavi esplicite e un evidence bundle descrittivo. Mantenere chiuso il gate per adapter metodologici proprietari.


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


### Scenario Engine — note operative aggiuntive

- Modulo src/market_intelligence/scenario_engine.py; funzione evaluate_scenarios(evidence_graph, scenario_definitions).
- CLI: analyze-features --scenarios-config path/to/scenarios.json; formato scenario-config/0.1.0. Il file config/scenarios.example.json contiene una lista vuota, senza trigger fittizi.
- Condizioni: source_collection, field, operator, value, opzionale min_matches. Operatori whitelist: eq, neq, in, gt, gte, lt, lte.
- Sorgenti usate da trigger e invalidazioni sono automaticamente richieste. Il motore verifica available_at <= as_of e timeframe coerente.
- Stati: INSUFFICIENT_DATA, NOT_CONFIGURED, WAITING, WATCH, ACTIVE, INVALIDATED. ACTIVE non è segnale né autorizzazione.
- horizon_minutes non determina ancora expiry; serve definire e implementare la semantica di inizio/validità scenario.
- Test tests/test_scenario_engine.py scritti, NON ESEGUITI.


### Multi-Timeframe Evidence Integration — unificazione dei dossier (24 novembre 2026)

- Aggiunta `merge_evidence_graphs()` in `evidence_graph.py`: unisce i grafi per timeframe mantenendo `timeframe` originale su ogni nodo, cutoffs sorgente e provenance.
- I nodi successivi al cutoff MTF vengono esclusi; gli archi sono mantenuti soltanto se entrambi gli estremi sono presenti. ID duplicati e mismatch di strumento/timeframe sono rifiutati.
- Il comando `analyze-mtf` è ora registrato nel CLI (prima esisteva la funzione ma non il subcommand nel parser). Legge i Market State dei timeframe richiesti, aggrega Evidence Graph e costruisce dossier BULLISH/BEARISH multi-timeframe.
- Nessun voto tra timeframe: l'allineamento resta descrittivo e i conflitti sono conservati. Le sorgenti prive di snapshot graph sono elencate separatamente; la copertura incompleta non viene trasformata in conferma.
- Test aggiunti per merge, cutoff, collisioni ID e wiring CLI, NON ESEGUITI.


## Checkpoint aggiornato — 24 novembre 2026

### Stato runtime corrente
- Evidence Graph schema 0.2.0: il grafo MULTI conserva copertura delle sorgenti per timeframe e rifiuta nodi con identità instrument/timeframe incoerente.
- Scenario Engine schema 0.2.0: scenari MULTI con elenco timeframe, condizioni trigger/invalidation che indicano ciascuna il proprio timeframe e required_sources per coppia sorgente/timeframe.
- analyze-mtf supporta --scenarios-config e incorpora la valutazione nel file multi_timeframe_context.json (schema 0.2.0). Il loader accetta config 0.1.0 e 0.2.0.
- I timeframe non votano tra loro. Le condizioni sono congiuntive; timeframe/sorgenti richieste mancanti producono INSUFFICIENT_DATA. Una sorgente presente senza eventi non è prova contraria.
- Test aggiunti/aggiornati, ma NON ESEGUITI. Nessun import/lint/CI/replay/backtest/MT5/ordine.

### A-015 / A-016
- A-015: migration runner SQLite v1/v2/v3 presente; fingerprint, adozione S1/S2/S2+MS, transazioni e rollback implementati. Test scritti ma non eseguiti; A-015 NON CHIUSO.
- A-016: ancora bloccato fino alla validazione autorizzata e chiusura di A-015.
- Docs/17 §32.4: gate pre-adapter NON CHIUSO. Nessun adapter TrendSurfer/AMD/Contrarian e nessuna logica metodologica proprietaria.

### Prossima linea di sviluppo
Avviare Macro/Intermarket in modo incrementale: prima definire il data contract comune per serie, release/eventi, revisioni, consenso/actual/surprise, timestamp point-in-time, unità, frequenza, fonte, licenza/costo e copertura; poi verificare fonti zero-cost-first e soltanto dopo implementare un adapter realmente utilizzabile. Integrare progressivamente le evidenze nel grafo e negli scenari, senza placeholder statici o valori inventati.

Continuare ad aggiornare questo Handoff, docs/03 e docs/37 dopo ogni tranche. Non eseguire test o altri comandi vietati senza autorizzazione esplicita.


## Checkpoint — Macro Data Acquisition prima tranche (24 novembre 2026)

### Implementato su main
- macro_data.py: MacroObservation schema 0.1.0, Decimal, provenienza, unità, frequenza, geografia, date/timestamp distinti, vintage/revision fields, epistemic class e gate known_by(cutoff).
- treasury_rates.py: adapter read-only feed XML U.S. Treasury per curve nominali e reali giornaliere; parsing Atom/OData, missingness per serie, raw payload hash e snapshot JSON.
- CLI: sync-treasury-rates --year YYYY --curve nominal|real --timeout 30.
- Test scritti: test_macro_data.py, test_treasury_rates.py, wiring in test_cli.py. NON ESEGUITI.

### Vincolo temporale
Il feed non viene assunto come fonte di publication timestamp storico o vintage/revision history. published_at=null; available_at=retrieved_at con FIRST_OBSERVED_BY_SYSTEM. Le osservazioni sono utilizzabili solo dopo la prima acquisizione, mai retrodatate. Source Registry ID SRC-TREASURY-DAILY-RATES-XML-2026-A resta DISCOVERED. Nessun download live è stato eseguito.

### Prossimo sviluppo
1. Review statica e verifica feed/campi/licenza quando sarà possibile eseguire un download autorizzato.
2. Costruire feature curve (slope nominale e breakeven proxy) soltanto con date/maturity identiche e disponibilità point-in-time; etichettare le assunzioni.
3. Aggiungere le fonti CPI/occupazione/crescita con actual, consensus timestamped e vintage solo quando i provider li rendono verificabili.
4. Integrare MacroObservation e feature nel grafo Evidence senza mescolare timeframe o inferire causalità.
5. Aprire GAP-I01/I02 soltanto dopo dataset e test causali adeguati.

Non eseguire test, import, lint, CI, backtest o MT5 senza autorizzazione esplicita.


### Estensione Macro checkpoint — feature curve e analisi locale (24 novembre 2026)

- Aggiunto macro_features.py: 2s10s nominal slope e 10Y nominal-minus-real breakeven proxy, basis points.
- Aggiunto load_treasury_snapshots(): verifica raw XML hash e observation identity prima di usare gli snapshot.
- Nuovo comando analyze-macro --as-of ISO-8601; output data/macro/macro_context.json.
- Solo dati con exact observation_date e available_at <= cutoff; niente interpolazione o forward-fill.
- Il breakeven è un proxy e non una misura pura di expected inflation. Nessuna correlazione/causalità o direzione su XAUUSD/Nasdaq.
- Test aggiunti/estesi in test_macro_features.py, test_treasury_rates.py e test_cli.py; NON ESEGUITI.
- Source Registry resta DISCOVERED; nessun download live e nessuna validazione endpoint/licenza.
- Audit A-037 = contratto/adattatore; A-038 = feature engine. A-036 è un issue precedente relativo al mapping MT5 contract size.


### Source gate Treasury

La fonte Treasury resta DISCOVERED. sync-treasury-rates è bloccato per default; --source-verified è richiesto solo dopo review manuale documentata di endpoint, field mapping, termini/licenza e copertura. La flag non aggiorna il Source Registry e non certifica da sola la fonte. Nessun download live è stato eseguito.


### Treasury XML source review refinement

Il field map nominale include BC_1_5MONTH (aggiunto dal Treasury nel 2025). I campi Atom updated a livello feed/entry sono conservati come raw metadata e non vengono confusi con published_at. Test fixture aggiornato ma non eseguito; acquisizione live resta bloccata fino a review documentata della fonte.


## Handoff aggiornato — Macro Evidence Graph (24 novembre 2026)

HEAD di `main` aggiornato con A-039. Prima di proseguire, leggere i file correnti: non assumere che i commit successivi siano stati validati a runtime.

### Implementato
- `src/market_intelligence/macro_evidence_graph.py`: grafo macro US daily con nodi separati per osservazioni e calcoli; relazioni esplicite DERIVED_FROM.
- `macro_features.py`: esporta le osservazioni selezionate point-in-time nel contesto per rendere il lineage ricostruibile.
- `cli.py analyze-macro`: costruisce il grafo e lo include in `data/macro/macro_context.json`; stampa conteggi nodi/archi.
- Test in `tests/test_macro_evidence_graph.py`, wiring CLI in `tests/test_cli.py`, coverage in `tests/README.md`.
- Documentazione aggiornata in docs/02 e docs/37 (A-039), più Registro.

### Semantica e limiti
- Scope macro separato: `US_MACRO_DAILY`, strumento logico `US_MACRO`, timeframe `DAILY`.
- Epistemic class: source observation = OBSERVATION; derived curve feature = CALCULATION.
- Ogni feature deve referenziare gli observation ID esatti. Dipendenze mancanti, duplicate, fuori cutoff, di data diversa o temporalmente impossibili bloccano la costruzione.
- Nessun support/contrary, causalità, direzione, probabilità, scenario o trade signal viene inferito.
- Il grafo macro NON viene ancora unito ai grafi XAUUSD/Nasdaq intraday o MTF: manca una policy di allineamento e freshness cross-asset validata.
- Treasury Source Registry resta DISCOVERED; `--source-verified` rimane gate manuale, nessun download live eseguito.

### Stato di validazione / divieti
- Test scritti ma NON ESEGUITI. Nessun import/lint/runtime check/CI/Actions/replay/backtest.
- Nessun accesso MT5, ordine, deployment, PR, branch o merge.
- Continuare commit diretti su main, tranche piccole, documentazione aggiornata e senza eseguire verifiche vietate.

### Prossimo lavoro
1. Review statica completa di `macro_evidence_graph.py`, `macro_features.py` e wiring CLI; correggere eventuali difetti senza eseguire test.
2. Continuare lettura integrale dei Markdown rimanenti; non dichiarare completata la revisione totale finché ogni file non è stato letto.
3. Studiare fonti per CPI/PCE/employment, calendari ufficiali, actual/revision e consenso timestamped; distinguere i dati ufficiali dal consenso proprietario e non inventare aspettative.
4. Integrare il macro evidence nel Scenario Engine solo con regole esplicite di time alignment, freshness e dipendenze; mai appiattire il daily macro in un voto direzionale intraday.

Visione invariata: sistema completo Market Intelligence & Adaptive Trading per XAUUSD/Nasdaq, non un combinatore di indicatori. Macro/Fed/event risk, intermarket, ricerca esterna, crowd sentiment, metodologie multiple, scenari concorrenti, Forecast Ledger e Risk Engine deterministico sono parti centrali. I tre Pine sono soltanto provider metodologici specializzati.

### A-039 — nota di review statica

Il grafo valida anche la coerenza availability_basis/temporal_integrity_status e i timestamp di pubblicazione quando dichiarati; ricalcola l'identità delle osservazioni, richiede dependency ID stringa e confronta source_ids della feature con le fonti effettive dei nodi dipendenza. Test aggiuntivi scritti ma NON ESEGUITI. Non dichiarare validazione runtime.

## Handoff aggiornato — BLS CPI/Employment Adapter (24 novembre 2026)

### Implementato su main
- src/market_intelligence/bls_data.py: BLS Public Data API v1 read-only per due serie allowlisted: CUSR0000SA0 (CPI-U all items SA) e CES0000000001 (total nonfarm employment SA).
- Parser e snapshot raw/normalized con SHA-256, footnotes, M13 escluso, controlli su response/serie/periodi/duplicati e loader point-in-time.
- Deduplica osservazioni identiche tra acquisizioni; revisioni con valore differente sono record first-seen distinti con available_at di acquisizione.
- CLI sync-bls-series --start-year --end-year --source-verified; il gate blocca la richiesta di rete in assenza di flag.
- analyze-macro carica gli snapshot BLS locali e aggiunge le osservazioni al Macro Evidence Graph giornaliero.
- Source Registry SRC-BLS-PUBLIC-DATA-API-V1-2026-A registrato come DISCOVERED. Documenti aggiornati: README, src README, docs/02, docs/17, docs/33, docs/37, docs/03/04 e tests README.

### Semantica e limiti
- CPI series: CUSR0000SA0, CPI-U U.S. city average all items seasonally adjusted, index 1982–84=100.
- Payroll series: CES0000000001, total nonfarm all employees seasonally adjusted, migliaia di occupati.
- API v1: 25 query/day, 25 series/query, 10 anni/query; ritorna osservazioni e footnotes ma non series metadata o vintage timestamp; documentato un giorno di lag tra pubblicazione e disponibilità API.
- published_at=null; available_at=retrieved_at con FIRST_OBSERVED_BY_SYSTEM. Nessun release time retrodatato.
- Non sono implementati CPI m/m/y/y, payroll monthly change, unemployment, consensus, forecast, surprise o release calendar. Non inventare consenso o surprise.
- BLS observations entrano nel grafo come OBSERVATION; nessuna feature macro BLS è ancora calcolata.

### Validazione e divieti
- Test scritti ma NON ESEGUITI. Nessun download live, import, lint, CI/Actions, replay/backtest, MT5, ordine o deployment.
- Treasury e BLS Source Registry restano DISCOVERED; --source-verified è conferma manuale e non promuove il registro.
- Nessuna PR/branch/merge; commit diretti su main.

### Prossimo lavoro
1. Review statica di bls_data.py, loader snapshot e wiring analyze-macro; correggere eventuali difetti senza eseguire test.
2. Implementare feature mensili BLS con selezione point-in-time delle revisioni e dipendenze esplicite, mantenendo CPI index change e payroll level change distinti.
3. Studiare un calendario release ufficiale BLS/BEA con timezone e revisioni schedule; non usare il solo API observation timestamp come release timestamp.
4. Il consenso (median/mean/dispersion/revisions) richiede provider separato con historical snapshots e licenza/costo verificati. Nessun valore atteso fittizio.

Visione end-to-end invariata: Market Intelligence per XAUUSD/Nasdaq, macro/Fed, eventi, intermarket, research/crowd intelligence, metodologie multiple, scenari e Forecast Ledger; Risk Engine deterministico. Nessun sistema ridotto a tre segnali o a un bot BUY/SELL.

## Handoff aggiornato — BLS Macro Feature Engine (24 novembre 2026)

### Implementato su main
- bls_data.py: BLS API v1 CPI-U all items SA (CUSR0000SA0) e total nonfarm SA (CES0000000001); parser, raw/normalized snapshots SHA-256, loader as-of, footnotes, M13 escluso, revisioni first-seen.
- bls_features.py: CPI SA m/m %, CPI SA y/y % e total nonfarm employment level change m/m in migliaia; esatti lag mensili, no interpolation, missing input espliciti, selezione revisione più recente nota al cutoff.
- macro_evidence_graph.py distingue observation_id (contenuto) e observation_version_id (contenuto + first-seen available_at); conserva revisioni/reversioni e collega feature a versioni esatte.
- analyze-macro integra BLS snapshots, BLS features e Treasury features nello stesso Macro Evidence Graph US_MACRO_DAILY; grafo resta separato dai grafi intraday/MTF.
- Tests: test_bls_data.py, test_bls_features.py, test_macro_evidence_graph.py e test_cli.py aggiornati. Tutti NON ESEGUITI.
- Source Registry BLS e Treasury restano DISCOVERED; source-verified è gate manuale e non promuove il registro.

### Semantica importante
- CPI m/m e y/y sono calcolati dalla serie CPI-U all-items seasonally adjusted. Non rinominare come official headline NSA.
- Payroll feature è differenza dei livelli CES total nonfarm SA in migliaia, non il consensus surprise del report NFP.
- available_at è first-seen API retrieval. BLS API v1 documenta un giorno di lag; non fornisce vintage timestamp o release timestamp nella risposta.
- observation_id identifica i campi contenuto; observation_version_id identifica la specifica versione osservata al suo available_at. Il grafo conserva entrambe e non collassa reversioni a valori già osservati.
- Ogni feature è CALCULATION, dipende da observation_version_id esatti e ha available_at pari al massimo degli input. Se manca il mese precedente/12 mesi prima non si interpola.
- Nessun consenso, forecast, surprise, direzione, probabilità o decisione operativa viene prodotto.

### Validazione e divieti
- Test scritti ma NON ESEGUITI; nessun import/lint/runtime check/CI/Actions/download live/replay/backtest.
- Nessun MT5, ordine, deployment, PR, branch o merge; commit diretti su main.

### Prossimo lavoro
1. Review statica completa di bls_data.py, bls_features.py, macro_evidence_graph.py e analyze-macro; correggere eventuali difetti senza eseguire test.
2. Acquisizione di un calendario release ufficiale BLS/BEA con timezone, schedule updates e release timestamp, separato dall'API values endpoint.
3. Ricerca provider consensus con snapshot storici di median/mean/dispersion/revisions, actual/expected, timestamp e licenza/costo. Non costruire consensus sintetico.
4. Dopo la review fonti, estendere eventi CPI/PCE/NFP/FOMC e collegarli allo Scenario Engine con point-in-time, senza appiattire macro daily in un voto intraday.

Visione invariata: Market Intelligence completa per XAUUSD/Nasdaq, macro/Fed/event risk, intermarket, research/crowd intelligence, metodologia multi-framework, scenari e Forecast Ledger; Risk Engine deterministico.

## Handoff — A-042 archive metadata point-in-time

- load_treasury_snapshots ora accetta as_of e filtra anche conteggi/metadata degli snapshot futuri; analyze-macro passa as_of al loader Treasury e BLS.
- Gli snapshot oltre cutoff vengono verificati ma non esposti nell'output storico; nessun conteggio futuro può influenzare il consumer.
- Test aggiunti ma NON ESEGUITI; audit A-042 in docs/37. Non eseguire test/import/lint/CI/Actions.

## Handoff — A-043 raw-to-normalized integrity

- Treasury e BLS loader rianalizzano il raw payload e confrontano metadata e record normalizzati completi; non si affidano soltanto a hash raw e observation ID.
- Test di normalized tampering con ID ricalcolati aggiunti ma NON ESEGUITI.
- Questo prova coerenza della trasformazione raw→normalized, non autenticità della fonte. Nessun import/test/lint/CI/Actions eseguito.

### Ricerca fonti release calendar

- docs/33 registra BLS schedule pages + ICS e BEA Release Schedule come DISCOVERED.
- BLS schedule tables espongono reference month/date/time; calendario aggiornato dinamicamente. ICS field mapping e timezone devono essere verificati prima del parser.
- BEA schedule espone date/time per GDP e PIO/PCE; singoli comunicati riportano embargo EDT/EST. Event schedule availability va separata da scheduled_at e actual publication time.
- Nessun adapter calendar e nessun provider consensus implementati o acquisiti live.

## Handoff — BLS Release Calendar Engine (A-044)

### Implementato
- src/market_intelligence/economic_calendar.py: parser allowlisted BLS CPI + Employment Situation schedule pages; reference month/date/time; America/New_York -> UTC.
- Validazione orario 08:30 ET per entrambi i PFEI; conversione DST tramite IANA ZoneInfo.
- Event model distingue scheduled_at, available_at (first-seen retrieval) e actual_published_at (sempre null, actual_release_verified false).
- Raw HTML + normalized snapshots SHA-256; raw-to-normalized verification; cutoff as-of; dedup unchanged snapshots; preserves changed schedules and later reversions.
- CLI sync-bls-release-calendar --release-type CPI|EMPLOYMENT_SITUATION --source-verified, blocked without manual confirmation.
- analyze-macro include release_calendar con eventi futuri conosciuti al cutoff, oltre a Treasury/BLS features.
- Tests test_economic_calendar.py e CLI wiring tests aggiunti ma NON ESEGUITI.

### Limiti
- Solo due pagine BLS supportate; nessun BLS ICS parser perché il payload text/calendar non è stato ispezionato; nessun BEA calendar adapter.
- Scheduled time non prova actual publication. Actual release detector non esiste; actual_published_at null.
- Nessun consenso, surprise, event risk score o directional bias. Source Registry resta DISCOVERED.
- Nessun fetch live, import, test, lint, CI/Actions, replay/backtest, MT5, ordine o deployment.

### Prossimi passi
1. Review statica riga per riga di economic_calendar.py, CLI e test; correggere i difetti senza eseguire test.
2. Estendere il calendario BEA PIO/PCE e GDP con timezone esplicitamente verificato per singola pagina.
3. Implementare actual-release observation separata: verificare timestamp del comunicato pubblicato, non inferirlo dal calendario.
4. Ricercare provider consensus con median/mean/dispersion e forecast revisions storiche, timestamp e licenza/costo.
5. Collegare gli eventi macro a scenario/event-risk engine senza trasformarli in bias direzionale.

Visione invariata: sistema completo Market Intelligence + Adaptive Trading per XAUUSD/Nasdaq, macro/Fed/event risk, intermarket, research/crowd intelligence, metodologie multiple, scenari, Forecast Ledger e Risk Engine deterministico.

### Hardening A-044

- Il calendario distingue la cronologia delle revisioni dal set corrente dell'ultima pagina BLS acquisita. Le prossime release usano il set corrente; l'assenza dalla pagina non viene etichettata come cancellazione.
- Endpoint Employment Situation corretto al path canonico `empSit.htm` (case-sensitive). Nessun fetch live.

## Handoff — A-045 Windows timezone/locale portability

- economic_calendar.py usa mapping esplicito mesi inglesi e parsing numerico, non strptime dipendente dalla locale italiana.
- pyproject.toml dichiara tzdata>=2024.1 per ZoneInfo America/New_York su Windows.
- Test locale-independent aggiunto ma NON ESEGUITO; nessuna dipendenza installata o import eseguito.
- Il loader BLS calendar lega i nomi dei file a timestamp retrieval/hash e rifiuta snapshot con ordinamento ambiguo per la stessa pagina. Test non eseguiti.



## Handoff — 24 novembre 2026: visione 360° e Forecast Ledger

Riferimento prodotto vincolante: docs/11_BLUEPRINT_OPERATIVO_MARKET_INTELLIGENCE.md, nuova sezione "Visione vincolante: Market Intelligence a 360° e sviluppo integrato". Integrare con docs/14, docs/17, docs/19, docs/24–30, docs/31, docs/33 e audit Pine docs/13–16. Non chiedere nuovamente all'utente di ripetere la visione.

Obiettivo: piattaforma di intelligence completa, non segnalatore BUY/SELL. Deve ricostruire lo storico prima della data di avvio, mantenere memoria giornaliera/settimanale/mensile e multi-timeframe, monitorare macro/Fed/Cina/geopolitica, intermarket, corporate drivers Nasdaq, options/expiry/gamma, positioning, news e crowd intelligence solo con dati/fonti verificabili. Le prospettive retail/istituzionale/experienced trader sono lenti distinte con evidenze e limiti, non personaggi né presunte intenzioni. Analizzare anche giornate senza setup e decisioni NO_TRADE. Replay causale ex ante separato da outcome ex post.

Tre metodi: Contrarian Level Strength PRO v20 FIX; AMD; TrendSurfer Pro 8.6/8.67 (version discrepancy aperta). Usare primitive comuni e creare adapter solo dopo chiusura del gate docs/17 §32.4. Non copiare score/probabilità, non duplicare FVG, non contare filtri correlati come evidenze indipendenti. Per AMD distinguere candidate, sequence/lifecycle e variante strict-sequential. Per TrendSurfer distinguere trend state persistente da nuovo evento/ingresso.

Repository esterna: https://github.com/Jakeschincariol/day-trader-skill è un repertorio di pattern selettivi, non dipendenza runtime. No import massivo; Claude Code/Alpaca/Yahoo non devono diventare vincoli. Randomized time machine non è causal replay né prova predittiva.

Nuovo codice su main:
- src/market_intelligence/forecast_ledger.py
- tests/test_forecast_ledger.py
Il ledger salva forecast/no-trade immutabili, cutoff e refs disponibili, hash payload e outcome separati dopo il termine dell'orizzonte. È file-based JSON, non ancora integrato in CLI/Scenario Engine; nessuna calibrazione o replay è implementata da questa slice.

Prossima attività concreta: collegare il ledger al risultato di analyze-mtf senza mutare gli snapshot storici, quindi sviluppare un Market History/Context loader per ricostruire il contesto precedente alla data di avvio. Prima di collegare, ispezionare CLI e storage correnti; non modificare SQLite/A-016 finché il gate di migrazione non lo consente. Proseguire in parallelo la review completa dei Pine e la ricerca di fonti per options/news/corporate intelligence.

Vincoli: test/import/lint/replay/backtest/CI/Actions/MT5/ordini/deployment NON ESEGUITI; nessuna PR e nessun merge; nessun adapter Pine prima del gate.



## Handoff — 24 novembre 2026: Market History Context implementato

Nuovi file:
- src/market_intelligence/market_history.py
- tests/test_market_history.py

Modificato:
- src/market_intelligence/cli.py: analyze-mtf ora integra historical_context e accetta --history-days (default 90) e --history-timezone (default UTC).

Il modulo aggrega barre chiuse disponibili al cutoff in periodi daily/weekly/monthly, per ogni timeframe disponibile. La disponibilità di ogni barra segue la regola già usata dal runtime: la barra è conoscibile all'apertura della barra successiva. Le aggregazioni sono periodi di calendario e NON sessioni broker. L'output è in multi_timeframe_context.json.

Per una prima ricostruzione storica, assicurarsi che gli archivi OHLC siano stati acquisiti prima della data di avvio e che analyze-features sia stato applicato all'intero archivio (default --bars 0). Poi analyze-mtf può produrre il contesto precedente al cutoff. Questo non ricostruisce retroattivamente news/macro/options se i relativi snapshot point-in-time non esistono.

Prossimo sviluppo: estendere il replay a episodi e domini point-in-time; poi definire un execution simulator separato con fill, spread, commissioni, slippage, stop/target e rischio prima di produrre metriche P&L. Non implementare adapter Pine prima del gate docs/17 §32.4.


## Handoff — 24 novembre 2026: Forecast Ledger integrato in analyze-mtf

Nuovo modulo:
- src/market_intelligence/forecast_integration.py

Modificati:
- src/market_intelligence/scenario_engine.py: conserva trigger_definitions, invalidation_definitions, required_sources e evaluation quando presente.
- src/market_intelligence/cli.py: aggiunge --record-forecast-ledger, opt-in esplicito di analyze-mtf.

Regole:
- Il flag richiede --scenarios-config; ogni scenario deve avere un oggetto evaluation non vuoto.
- Il flag rifiuta un --as-of esplicito: non si registrano replay storici come forecast live.
- Scenario ACTIVE → FORECAST condizionale; tutti gli altri stati noti (WATCH, WAITING, INVALIDATED, INSUFFICIENT_DATA, NOT_CONFIGURED) → NO_TRADE riferito a quello scenario. Non c'è majority voting.
- Ogni record include evaluation predefinita, trigger/invalidation, evidence refs e available_at, hash del grafo e del contesto storico, issued_at e orizzonte.
- I record vengono tutti costruiti e validati prima delle scritture; la scrittura è immutabile e idempotente per record. Non c'è atomicità multi-file in caso di errore filesystem a metà batch.

Uso futuro, non eseguito:
miat analyze-mtf --symbol NAS100 --timeframes D1,H4,H1,M15 --scenarios-config <file.json> --record-forecast-ledger
Non aggiungere --as-of a questo comando. Ogni scenario JSON deve includere evaluation, ad esempio:
"evaluation": {"metric": "scenario_state", "success_condition": "..."}.
La semantica effettiva dell'evaluation deve essere definita dalla metodologia e implementata dall'outcome evaluator; il ledger congela il criterio ma non lo interpreta né calcola outcome.

Test in tests/test_forecast_integration.py e tests/test_cli.py scritti ma NON ESEGUITI. Nessun comando CLI eseguito, nessun import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment.


## Handoff — 24 novembre 2026: Outcome Evaluator implementato (prima metrica)

Nuovi file:
- src/market_intelligence/outcome_evaluator.py
- tests/test_outcome_evaluator.py

Modificati:
- src/market_intelligence/forecast_ledger.py: evaluation schema forecast-evaluation/0.1.0 e status CONDITION_MET / CONDITION_NOT_MET.
- src/market_intelligence/cli.py: comando evaluate-forecast.
- test_forecast_ledger.py, test_forecast_integration.py, test_cli.py.

Prima regola supportata:
{
  "schema_version": "forecast-evaluation/0.1.0",
  "metric": "closed_bar_threshold",
  "timeframe": "M15",
  "field": "close",
  "operator": "gt",
  "threshold": 21000
}

L'evaluator usa l'ultima barra la cui chiusura è provata dall'apertura della barra successiva entro horizon_end. Non usa barre successive al cutoff dell'orizzonte. Se non trova una barra eleggibile registra INDETERMINATE, mai CONDITION_NOT_MET per assenza dati. L'outcome conserva la stessa evaluation rule congelata. Il risultato NON misura redditività, P&L, slippage o edge; profitability_assessment resta NOT_EVALUATED.

Uso futuro, non eseguito:
miat evaluate-forecast --forecast-id <forecast_id>
Opzionale: --evaluated-at <ISO-8601>, purché sia successivo alla fine dell'orizzonte.
Il comando legge soltanto l'archivio locale features/<instrument>/<timeframe>/regime_bars.parquet e non effettua connessioni MT5 o download.

Test scritti ma NON ESEGUITI. Nessun comando CLI/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.


## Handoff — 24 novembre 2026: Causal Scenario Replay implementato

Nuovi file:
- src/market_intelligence/replay.py
- tests/test_replay.py

Modificati:
- src/market_intelligence/cli.py: comando replay-scenarios.
- tests/test_cli.py: coverage statica del comando.

Il replay legge Parquet features, structure events e market_state.json per ogni timeframe richiesto. Richiede che ogni timeframe abbia sia l'archivio feature sia il relativo grafo. La timeline viene generata dal clock timeframe usando la successiva apertura barra come available_at della close precedente. A ogni cutoff:
1. ricostruisce il contesto multi-timeframe;
2. filtra il grafo alle sole evidenze disponibili al cutoff;
3. rivaluta gli scenari configurati;
4. salva status, coverage, node IDs e hash del grafo.

Il report è immutabile, con replay_id deterministico e hash degli input. Il comando non effettua fetch live, MT5, ordini o backtest. È un replay causale degli stati dello Scenario Engine, non una simulazione P&L o una validazione statistica dell'edge.

Uso futuro, non eseguito:
miat replay-scenarios --symbol NAS100 --timeframes D1,H4,H1,M15 --start-at <ISO-8601> --end-at <ISO-8601> --clock-timeframe M15 --scenarios-config <file.json>
Step e limite opzionali: --step-bars 1 --max-snapshots 2000.

Test scritti ma NON ESEGUITI. Nessun comando CLI, import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.


## Handoff — 24 novembre 2026: Forecast Quality Report

Nuovo modulo:
- src/market_intelligence/forecast_analytics.py
- tests/test_forecast_analytics.py

Modificati:
- src/market_intelligence/cli.py: comando forecast-report.
- tests/test_cli.py.

Il report legge solo i record Forecast Ledger e i relativi outcome. Separa FORECAST e NO_TRADE, scenario_id e fingerprint evaluation. Espone conteggi, pending, outcome status più recente, indeterminate e observed_condition_match_fraction sui soli outcome CONDITION_MET/CONDITION_NOT_MET. Gli outcome multipli restano conservati; il report usa il più recente per la sintesi e conta tutta la history.

La frazione osservata è descrittiva e non è una probabilità predittiva. Una condizione raggiunta su un record NO_TRADE non significa automaticamente che non operare fosse sbagliato. Nessun P&L, win rate, expectancy, profit factor, drawdown, spread o slippage viene calcolato.

Uso futuro, non eseguito:
miat forecast-report
Opzionale: --output data/reports/forecast_quality.json

Test scritti ma NON ESEGUITI. Nessun comando CLI/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.


## Handoff — 24 novembre 2026: Risk Engine policy validity hardening

Modificati:
- src/market_intelligence/risk_engine.py
- tests/test_risk_engine.py
- docs/38_RISK_ENGINE_POSITION_SIZING_CONTRACT.md

RiskPolicy ora richiede account_scope, valid_from, valid_until e approval_reference. TradeProposal richiede proposed_at. La policy deve essere valida all'istante proposed_at, con finestra semiaperta [valid_from, valid_until), e deve corrispondere allo scope account dello snapshot. La reference di approvazione viene conservata nell'output ma non è verificata crittograficamente.

Non confondere questa funzione con il Risk Gate: il modulo continua a calcolare soltanto candidate position size. Non considera posizioni già aperte, pending orders, margine incrementale, daily loss, drawdown, correlazioni o limiti aggregati. Freshness FRESH è un'etichetta dello snapshot; TTL e max skew restano policy esterne. MT5Adapter continua a produrre freshness UNKNOWN, quindi i suoi snapshot reali non alimentano automaticamente il sizing.

Test aggiornati/scritti ma NON ESEGUITI.

## Handoff — 24 novembre 2026: Macro point-in-time nel Causal Replay

**Nuova capacità implementata (codice e test scritti, non eseguiti):**
- `replay.py` accetta gli archivi di osservazioni macro e, per ogni cutoff della timeline tecnica, ricostruisce il Macro Evidence Graph separato.
- Treasury e BLS sono selezionati usando first-seen `available_at`; le feature sono ricalcolate al cutoff e le osservazioni future restano escluse.
- Ogni snapshot del replay conserva un riepilogo riproducibile del grafo macro: schema/scope, conteggio nodi/archi, node IDs, SHA-256, coverage e ultime feature con data, disponibilità, unità, formula e observation dependencies.
- `cmd_replay_scenarios` carica localmente gli archivi Treasury/BLS e aggiunge gli hash dei file al set di input del replay. Nessuna chiamata di rete.
- I test aggiunti coprono l'archivio vuoto, il caso macro non fornito e una osservazione BLS che diventa visibile solo dal cutoff uguale/successivo alla sua prima disponibilità.

**Limiti da mantenere espliciti:**
- Il grafo macro resta separato dal grafo tecnico. Non fonderli con `merge_evidence_graphs`, non convertire macro daily in voto intraday.
- Il replay non ricostruisce publication timestamps o vintages storiche assenti. I dati Treasury/BLS usano la prima acquisizione del sistema.
- Il calendario BLS è ancora fuori dal replay; actual publication detector, consensus provider e surprise non sono implementati.
- Non sono inclusi ancora news, geopolitica, options/flow, positioning e corporate events.
- Il replay rimane scenario-state analysis, non backtest, P&L, execution simulation, probabilità o edge.

**Prossima tranche concreta:**
1. Estendere la memoria episodica del replay con transizioni di stato e recupero esatto per strumento/timeframe/regime/scenario, senza similarity score non validati.
2. Aggiungere il calendario release BLS come dominio di eventi schedulati separato, preservando `scheduled_at`, first-seen `available_at` e `actual_published_at = null` finché non esiste prova.
3. Proseguire con i domini macro mancanti e selezione fonti consensus/vintage prima di qualsiasi surprise.
4. Proseguire Risk Gate solo con snapshot/semantiche broker verificabili; non simulare pending order o margine con formule inventate.

Test scritti ma NON ESEGUITI. Non sono stati eseguiti import, lint, CLI, replay, backtest, CI/Actions, MT5, ordini o deployment.

## Handoff — 24 novembre 2026: Episodic Memory derivata dal Causal Replay

Il report di replay include ora:
- `evidence_bundles` bullish/bearish per ogni cutoff, con evidenze supporting/contrary/neutral/unclassified. La direzione è classificata soltanto da campi espliciti; nessun voto o score.
- `episodes` costruiti raggruppando sequenze contigue dello stesso scenario e stato. Gli ID sono deterministici e legati al replay sorgente.
- Ogni episodio conserva scenario/ipotesi/stato, intervallo dei cutoff, timeframe disponibili, ID evidenze tecniche/macro, metadati delle evidenze, hash del macro graph, feature/dependencies, valutazioni trigger/invalidation iniziali/finali e disaccordi.
- Decisione = NOT_RECORDED; outcome = NOT_EVALUATED; review = NOT_RECORDED. Non inferire operazioni o decisioni dal solo stato ACTIVE/WAITING.
- `completeness=PARTIAL_REPLAY_EPISODE`: non è ancora la memoria HIME completa prevista dalla fonte.

**Distinzione temporale importante:** `replay_cutoff_interval` registra i cutoff di conoscenza del replay, non il valid time di un evento di mercato. I singoli event_time restano nelle evidenze; available_at/retrieved_at restano nelle fonti archiviate. Non aggiungere timestamp fittizi.

**Prossimi passi:** integrare Forecast/No-Trade Ledger e outcome evaluator con episodi decisionali distinti; registrare anche le decisioni di non-operatività; aggiungere trade events solo dopo un futuro gate di autorizzazione; implementare recupero esatto di casi storici per regime/volatilità/struttura/sessione/livelli/eventi/macro/metodologia, senza similarity score non validati. La memoria semantica resta opzionale e non sostituisce la memoria relazionale.

## Handoff — 24 novembre 2026: BLS Release Calendar nel replay e negli episodi

- `cmd_replay_scenarios` carica gli snapshot locali BLS release calendar da `data/macro/release_calendar/bls` tramite `load_bls_release_snapshots(as_of=None)`; loader esistente verifica raw HTML, hash e normalizzazione.
- Il replay accetta `release_events` e, a ogni cutoff, seleziona solo versioni con first-seen `available_at <= cutoff`. Per ogni release_type usa l'ultimo snapshot completo disponibile entro quel cutoff, preservando anche la rimozione di eventi.
- Il report espone `release_calendar` separato dal macro observation graph, con eventi noti/upcoming, event_version_id, scheduled_at, timezone, available_at e SHA-256.
- Gli episodi raccolgono le versioni di schedule incontrate e i digest/event IDs all'inizio e alla fine.
- `actual_published_at` resta null e `actual_release_verified=false`; il tempo schedulato non viene mai assunto come prova di pubblicazione.
- Il CLI include gli hash dei file del calendario tra gli input del replay.
- Test scritti per una modifica di calendario che diventa visibile soltanto al suo available_at. Test NON ESEGUITI.

Limiti: solo calendario BLS CPI/Employment Situation; actual publication detector e consenso/expected restano mancanti. Non generare surprise, volatilità attesa o bias direzionali.

## Handoff — 24 novembre 2026: ricerca esatta della Episodic Memory

Nuovo modulo `episodic_memory.py` e CLI `search-replay-memory`.
- Filtri: `--symbol` obbligatorio; opzionali `--scenario-id`, `--status`, `--hypothesis`, `--start-at`, `--end-at`, `--limit`.
- Match esatto, niente vector search, embedding o ranking per somiglianza.
- Ricerca esclusivamente nei report locali `data/replays`.
- Verifica replay_id dal digest dei parametri e corrispondenza source_replay_id dell'episodio.
- La risposta dichiara che il contenuto del report non è autenticato crittograficamente; non presentare la verifica del replay_id come prova anti-tampering.
- Test scritti in `tests/test_episodic_memory.py` e `tests/test_cli.py`, NON ESEGUITI.

Uso futuro, non eseguito:
`miat search-replay-memory --symbol NAS100 --scenario-id amd_distribution --status ACTIVE --hypothesis BEARISH --limit 25`

Limiti: episodi parziali da replay, nessuna decisione/outcome/review se non registrati; nessuna similarità semantica; non sostituisce la Historical Case Library completa.

## Checkpoint GitHub — 24 novembre 2026

Ultimo commit codice/test verificato: `dba96f2903d37777661d4fcb2a07f28563f97089`. Il branch `main` era 74 commit avanti rispetto al checkpoint `53af94536cab274fbaeaca26aa4170049ca8a10e` al momento del confronto. Dopo questo checkpoint sono stati aggiornati anche i documenti di handoff/registro/audit.

Nessun test, import, lint, CLI, replay, backtest, CI/Actions, connessione MT5, ordine o deployment è stato eseguito. I test sono solo scritti.
## Ultimo checkpoint verificato — 24 novembre 2026

HEAD codice/test: `ca93b68485ae440d0cddadbd8599c3d647726289`. Sono stati aggiunti successivi commit documentali di checkpoint; verificare HEAD corrente prima di riprendere.

Ultime correzioni:
- replay_id incorpora hash dei contenuti macro e degli snapshot completi BLS;
- il replay BLS usa l'ultimo snapshot completo per release type, preservando aggiunte, revisioni e rimozioni;
- riepiloghi schedule/evidence per cutoff compatti; le versioni complete vengono aggregate negli episodi;
- ricerca esatta locale della memoria episodica implementata, senza similarity ranking.

Prima di altre modifiche: rileggere le sezioni A-053–A-056, `docs/04_HISTORICAL_INTELLIGENCE_MEMORY_ENGINE.md`, `src/market_intelligence/replay.py`, `src/market_intelligence/episodic_memory.py` e la funzione `cmd_replay_scenarios`. Test NON ESEGUITI; non avviare test/CI/runtime senza autorizzazione.

## Handoff — Decision Memory / No-Trade Sessions (A-057)

Implementato `src/market_intelligence/decision_memory.py` con due record immutabili:
- `decision-record/0.1.0`: decision_at/recorded_at/information_cutoff, actor, decision type, rationale, scenario refs, forecast refs, analysis/evidence refs, disagreements, risk assessment, authorization observation e context refs.
- `no-trade-session/0.1.0`: intervallo sessione, closure reason, decision IDs e execution verification.

CLI:
`miat record-decision --input decision.json`
`miat close-no-trade-session --input session.json`

Storage: `data/decisions`, `data/no_trade_sessions`; Forecast Ledger resta in `data/forecast_ledger`. Le decisioni con forecast_refs verificano il riferimento contro quel ledger, stesso strumento e temporalità coerente.

**Regola di sicurezza:** `TRADE_CANDIDATE` non piazza ordini né autorizza esecuzioni. `NO_TRADE_DECLARED` non prova zero esecuzioni: solo `RECONCILED_ZERO` con evidenze o `USER_ATTESTED_ZERO` con identità attestante documentano una verifica, mentre `NOT_VERIFIED` resta esplicitamente non verificato.

Test scritti ma NON ESEGUITI. Non avviare import/lint/CLI/test/CI/runtime senza autorizzazione.

Ulteriore hardening A-057: `APPROVED_EXTERNALLY` richiede approval_reference, scope e un `approval_evidence_ref` presente tra le evidenze disponibili al decision cutoff. È una osservazione di autorizzazione esterna, non un permesso concesso dal modulo. Ogni decision record espone `execution_status=NOT_PERFORMED_BY_DECISION_MEMORY`.

Esempi JSON dimostrativi aggiunti:
- `examples/decision_memory/no_trade_decision.example.json`
- `examples/decision_memory/no_trade_session.example.json`

Sono esempi statici, non record runtime. Prima di usarli vanno sostituiti ID, cutoff, timestamp, evidenze, attore e motivazione con dati reali disponibili; il valore NOT_VERIFIED non prova zero esecuzioni.

Ricerca relazionale aggiunta:
- `miat search-decision-memory --symbol NAS100 [--decision-type ...] [--scenario-id ...] [--start-at ...] [--end-at ...] [--limit ...]`
- `miat search-no-trade-sessions --symbol NAS100 [--execution-verification NOT_VERIFIED|RECONCILED_ZERO|USER_ATTESTED_ZERO] [--start-at ...] [--end-at ...] [--limit ...]`

Sono filtri esatti, senza embeddings/similarity. Le sessioni restano dichiarazioni con stato di verifica esplicito.

### Collegamento episodi e decisioni — tranche A-057

`search_replay_episodes` accetta ora `decision_root` e `forecast_root`. La ricerca CLI `search-replay-memory` li passa entrambi e restituisce `decision_memory_linkage` per ogni episodio.

Criteri di collegamento esatti: stesso source_replay_id, scenario_id, strumento e decision_at dentro replay_cutoff_interval. Le No-Trade Sessions sono incluse solo se referenziano una decisione collegata e se i relativi intervalli si sovrappongono. È una vista di query; il report immutabile non viene modificato. NOT_RECORDED non prova che non sia stata presa una decisione.

La vista `decision_memory_linkage` include ora anche i forecast e gli outcome raggiungibili dai `forecast_refs` delle decisioni collegate: episodio → decisione → forecast → outcome. Gli outcome restano record immutabili separati; CONDITION_MET/CONDITION_NOT_MET non rappresentano P&L, win rate o edge.

Nota di integrità: SHA-256 rileva mismatch del payload ma non è una firma digitale. Attore, approval evidence, broker reconciliation e user attestation sono riferimenti/asserzioni registrati, non autenticati indipendentemente dal modulo.
## Checkpoint codice/test — 24 novembre 2026

HEAD codice/test: `bc9ae7c341a2be1337256d32383cbd7ec1d7e38f`, 71 commit ahead dal precedente checkpoint `d92f52d9d503456ac3c45f0667dd13136340476e`.

La tranche A-057 è ora integrata nella ricerca degli episodi: collegamenti esatti a decisioni, forecast, outcome e No-Trade Sessions. Rileggere `decision_memory.py`, `episodic_memory.py`, i comandi CLI e `tests/test_decision_memory.py` / `tests/test_episodic_memory.py` prima di proseguire. Test NON ESEGUITI; non eseguire runtime/CI senza autorizzazione.



## Handoff — A-017 account identifier minimization (24 novembre 2026)

A-017 è stato corretto staticamente nel percorso di output MT5:
- `MT5Adapter.account_context()` non restituisce più `login`;
- `cmd_mt5_check()` stampa il contesto senza identificativo account;
- aggiunto `test_account_context_omits_account_login` in `tests/test_mt5_risk_snapshots.py`.

Commit:
- `c953f5339d33daa6d4b62bcf61508c35037d8174` — rimozione login dal contesto;
- `61ee95e263d834123a24154c441300b8d89b1d59` — test statico;
- `1243f489c323bf2f59de213b0e7cd2b0e25a55d8` — aggiornamento audit;
- `1c4208e146153b541d754f3cf80e7b098bbed7b0` — registro.

Test NON ESEGUITO. Nessun import/CLI/MT5/lint/CI/Actions. La correzione copre il percorso corrente; resta una verifica statica più ampia di log e report preesistenti.


## Handoff — Macro Release Verification, Consensus & Surprise (A-058)

Design baseline created in `docs/45_MACRO_RELEASE_VERIFICATION_CONSENSUS_SURPRISE_CONTRACT.md`.

Source review:
- BLS schedule exists for CPI/Employment Situation; actual page verification is still missing.
- BEA official release schedule and article pages expose GDP/PCE and other releases; articles include publisher-declared embargo timestamps.
- Federal Reserve FOMC calendar/materials provide statements, implementation notes, press conferences, SEP and minutes as distinct event types.
- Finance Calendar is a candidate only. Free is schedule-only; Starter is USD 4.99/month; historical survey aggregates are not equivalent to event-matched market consensus. No subscription/API key/live request.

Next implementation order:
1. Publisher-neutral release verification record and parser.
2. BLS actual release verification for CPI and Employment Situation.
3. BEA release schedule and article verification.
4. Point-in-time consensus observation contract and provider-neutral Decimal surprise calculation.
5. Only after source/rights review, optional provider adapter and live acquisition.

Keep schedule, publisher-declared release time, first_seen_at, available_at and actual_published_at separate. No backdating. No automatic bullish/bearish inference. No tests executed; all tests must remain authored-only unless the user explicitly changes the restriction.



## Handoff aggiornato — Macro Release Verification (24 novembre 2026)

Ultimo checkpoint GitHub verificato dopo la tranche: `a2c1ccf2dcde298c07b4b899ff6cfd17fd42cc68`.

Il checkpoint dell'altra chat (`1b89e74...`) era superato: `main` conteneva già 19 commit aggiuntivi, inclusa la prima implementazione di `release_verification.py`, il CLI `verify-macro-release` e i nodi nel Macro Evidence Graph.

### Lavoro svolto in questa sessione
- Review statica del verifier, del wiring CLI e del Macro Evidence Graph.
- Corrette regex raw-string con escape errati.
- Impedito il follow di redirect verso host/path non allowlisted prima dell'invio della richiesta.
- Spostato `observed_at` a dopo il fetch riuscito.
- Aggiunti test per publisher statement mancante, redirect esterno e ordine temporale del timestamp nel CLI.
- Aggiornati README, docs/02, docs/14, docs/33, docs/37 e docs/45.

### Stato e limiti
- Il verifier registra la prima disponibilità osservata dal sistema e non retrodata `available_at`.
- `actual_published_at` resta null; il record non ha ancora tutti i campi del target contract (`event_version_id`, classificazione della publisher statement).
- Nessuna acquisizione live è stata eseguita; BLS/BEA source review e Source Registry approval restano aperti.
- BEA schedule, FOMC verification, consensus ledger, provider consensus e Decimal surprise engine non sono implementati.
- News/geopolitica/social intelligence non hanno ancora ingestion runtime.
- Risk Gate completo resta assente; candidate sizing non è un Risk Gate.

### Regole operative
Nessun test/import/lint/CLI/replay/backtest/CI/Actions/MT5/ordine/deployment senza autorizzazione. Test authored ma NON ESEGUITI. Nessun merge o PR; commit diretti su main secondo le regole del repository.

### Prossima sequenza
1. Terminare il crosswalk documentale e verificare che README, Registro, Handoff e audit descrivano lo stesso HEAD.
2. Completare il contratto di release verification: event_version_id, source-statement kind, collegamento a schedule/event version e stati di errore persistiti.
3. Definire il provider-neutral consensus observation ledger con first_seen/available_at e snapshot pre-release immutabili.
4. Implementare Decimal surprise con unità, reference period, seasonal adjustment, rate basis e release stage comparabili; revisioni precedenti separate.
5. Solo dopo la review delle fonti e dei termini, valutare un adapter consensus. Nessun account o abbonamento senza approvazione.
6. In parallelo, progettare il News/Geopolitical Intelligence Engine come dominio separato, con deduplica, fact/claim distinction, source provenance e point-in-time availability.



## Ultimo checkpoint documentale — 24 novembre 2026

HEAD `main` verificato: `2977188539ad7c20846f4b0d504aab8a95b856bb`.

Sono stati riallineati docs/12, docs/17 §51, docs/45, docs/37, docs/14, docs/02, docs/33 e README rispetto alla prima tranche di Macro Release Verification. Il prompt di ripresa ora distingue esplicitamente l'infrastruttura source-agnostic ammessa da docs/17 §32.4 dagli adapter metodologici ancora bloccati.

Prossimo lavoro immediato: completare l'envelope event_version_id/source-statement kind e il collegamento alle versioni del calendario; poi consensus observation ledger point-in-time e Decimal surprise. Successivamente News/Geopolitical Intelligence. Risk Gate resta dipendente da pending orders, margin estimator e daily risk ledger. Nessun provider consensus selezionato e nessuna acquisizione live.


## Handoff — 24 novembre 2026: Macro Release Verification envelope v0.2 (A-060)

Completata una tranche source-agnostic sul contratto di verifica release:
- schema `macro-release-verification/0.2.0`;
- `event_version_id`, `event_version_source_id`, `event_version_link_status`;
- `publisher_statement_kind` = `EMBARGO_NOTICE` / `RELEASE_STATEMENT` / `NONE`;
- BLS CLI verifica il collegamento alla versione esatta presente nell'archivio locale e confronta evento, release type, reference period e source ID;
- BEA conserva un riferimento esterno ma lo marca `EXTERNAL_REFERENCE_UNVERIFIED` perché il calendario BEA non è ancora implementato;
- ID sintetici derivati sono marcati `UNLINKED`, mai come collegamento calendario;
- il Macro Evidence Graph espone i nuovi campi;
- record v0.1 immutabili restano leggibili e sono etichettati `LEGACY_UNLINKED` / `LEGACY_UNCLASSIFIED`.

Test scritti ma NON ESEGUITI. Nessuna acquisizione live, nessun import/lint/CLI/replay/backtest/CI/Actions/MT5/ordine/deployment.

**Prossimo lavoro concreto:** implementare il provider-neutral Consensus Observation Ledger append-only con identità rigorosa di evento/metric/unit/reference period, source/provider family, first_seen_at/available_at e cutoff eligibility; poi Decimal Surprise e prior revision delta. Non selezionare né attivare provider a pagamento. In parallelo, definire News & Geopolitical Intelligence come dominio separato. Risk Gate resta vincolato a pending-order exposure, margin estimation e daily risk ledger.


### A-060 — follow-up di validazione statica

Ulteriore hardening del Macro Evidence Graph: accetta esplicitamente soltanto gli schemi release v0.1/v0.2; un linkage locale dichiarato verificato deve includere il source ID; una release eleggibile pubblicamente non può avere classificazione publisher `NONE`. Aggiunti test per linkage nel grafo, source ID mancante e gate CLI BLS. Commit: `4ca3c6e`, `bdcb0a0`, `a8f431a`. Test NON ESEGUITI.


## Handoff — 24 novembre 2026: A-061 Consensus Observation Ledger

Implementato un primo ledger provider-neutral di aspettative macro e collegato alla pipeline:
- `src/market_intelligence/consensus_ledger.py` con schema `macro-consensus-observation/0.1.0`, record append-only, Decimal, identità metrica/unità/periodo/seasonal adjustment/rate basis/release stage, provider/source family/source edition, aggregation method, source hash e timestamp.
- Il sistema assegna first_seen_at e available_at; non accetta timestamp di disponibilità o cutoff flag forniti dal chiamante. Il loader calcola `cutoff_verified` solo con `as_of` esplicito.
- Storico provider senza prova della disponibilità storica non è pre-release eligible.
- CLI `record-consensus-observation` accetta un file locale e richiede `--source-verified`; non fa fetch. BLS event version viene verificata sul calendario locale; fonti esterne restano unverified.
- `analyze-macro` carica il ledger. Macro Evidence Graph v0.3 rappresenta schedule versions e consensus observations con edges esatti quando la versione è verificata.
- Aggiunti test per immutabilità, Decimal, cutoff, stati non eleggibili, tampering, graph linkage e CLI. Test NON ESEGUITI.

**Prossimo blocco obbligatorio:** Official Macro Actual Observation Ledger + estrazione di valori numerici da comunicati ufficiali verificati, con distinzione first print/revision e provenienza raw. Solo dopo implementare Decimal Surprise e prior revision delta separati. Non attivare provider a pagamento; News & Geopolitical Intelligence resta dominio successivo separato. Risk Gate non va anticipato senza pending orders, margin e daily ledger.


### A-061 — provenance refinement

Il consensus ledger richiede ora `source_reference`. Il primo CLI calcola l'hash dei campi normalizzati e lo dichiara come `NORMALIZED_INPUT_FIELDS`, non come hash del body provider raw. `provider_updated_at` resta un timestamp dichiarato dalla fonte; `first_seen_at` è assegnato localmente. `source_family_count` non equivale al numero di provider. Test aggiunti per questi contratti ma NON ESEGUITI.


### A-061 — ultimo hardening statico

I valori consensus entrano solo come stringhe decimali, non float. Il Macro Evidence Graph verifica che la versione calendario collegata fosse già disponibile al first_seen del record; non è consentito usare retroattivamente uno snapshot calendario acquisito dopo. Test aggiunti per entrambi i casi, NON ESEGUITI. Commit: `b7da34f`, `75b6027`, `aaa2902`, `d235f96`, `e756893`.


### A-062 — Official Macro Actual Observation Ledger

Creato il ledger actual macro immutabile e collegato a `analyze-macro`. CLI `record-macro-actual` accetta trascrizione manuale confermata da release page già verificata e pubblica. Publisher, URL e raw evidence hash derivano dal record di verifica; first_seen/available vengono assegnati al momento della trascrizione. `INITIAL` e `REVISION_n` sono record separati; una revisione può essere pubblicata da un evento successivo ma resta legata allo stesso metric/reference period. Macro Evidence Graph v0.3 rappresenta actual, provenienza e catena revisioni. Test aggiunti ma NON ESEGUITI. Non è ancora estrazione automatica e non calcola surprise.

**Prossimo blocco:** publisher-specific actual extraction parsers con prove di posizione/semantica tabella, quindi crosswalk metrica actual↔consensus. Solo dopo surprise Decimal e prior revision delta separati.


The actual ledger distinguishes the measured `reference_period` from `publisher_release_reference_period` of the document publishing the value. This is required for later reports that revise prior periods. The publisher period is derived from the verified release page and is not user-editable.


### A-063 — Exact publisher HTML table extraction

Aggiunti inspector locale e parser esatto per tabelle di release ufficiali già verificate. `inspect-macro-release-tables` mostra fingerprint e preview; `extract-macro-actual` estrae solo con fingerprint, coordinate e label/header esatti, dopo conferma `--source-verified`. Nessun fuzzy matching; raw cell text e affissi numerici sono conservati e ricontrollati da ledger e graph. Non esistono ancora mapping metrici di produzione per CPI/PCE/Employment e le pagine BLS Employment separate richiedono un artefatto di evidenza collegato. Test sintetici NON ESEGUITI; nessuna pagina reale processata.


### A-063 — handoff aggiornato

Ora esiste un primitivo deterministico per ispezionare ed estrarre celle numeriche da tabelle HTML ufficiali già verificate: `inspect-macro-release-tables` e `extract-macro-actual`. La selezione richiede fingerprint SHA-256, coordinate e label/header esatti; il valore viene ricontrollato contro il raw cell text e la provenienza è legata al release verification ID/hash. Non è fuzzy matching né auto-discovery. Test sintetici NON ESEGUITI; nessun HTML reale processato.

**Prossimi passi obbligatori:**
1. Implementare un archivio di supplementary release evidence, perché alcune tabelle ufficiali BLS (ad esempio Employment Summary Table B) sono pagine separate dalla pagina principale del comunicato.
2. Eseguire `inspect-macro-release-tables` localmente su snapshot ufficiali verificati CPI e BEA PIO; creare selector pack versionati per tabella/riga/colonna e metric semantics. Non inventare fingerprint o coordinate prima dell'ispezione reale.
3. Aggiungere fixture HTML ufficiali archiviate e test deterministici dei parser/selector, poi una crosswalk semantica actual↔consensus.
4. Solo dopo strict comparability, implementare Decimal surprise e prior revision delta separati.
5. Non attivare provider a pagamento; nessun test, import, lint, CLI, rete, replay, backtest, CI/Actions, MT5, ordine o deployment senza autorizzazione.


**Hardening A-063:** `extract-macro-actual` richiede ora anche `expected_cell_text`; la cella estratta deve coincidere con il testo raw revisionato prima che il valore numerico venga persistito.



## Handoff — 24 novembre 2026: A-064 Supplementary Official Release Evidence

HEAD di partenza: `6d7a05297a281e7414f8d58156fb27b0870654ca` (A-063 raw-cell confirmation gate).

### Lavoro A-064 predisposto
- Nuovo modulo `macro_supplementary_evidence.py`, schema `macro-supplementary-release-evidence/0.1.0`.
- Archivio append-only di HTML supplementare acquisito localmente, collegato a una release parent verificata tramite `parent_release_verification_id`, `event_id` ed esatto `event_version_id`.
- Stesso publisher e allowlist HTTPS host/path; URL supplementare distinto dalla pagina primaria.
- Richiesti `evidence_role`, `expected_page_title`, `expected_reference_period_label` e `expected_page_marker`; i marker devono essere presenti nel testo visibile.
- `first_seen_at` e `available_at` assegnati localmente; raw HTML SHA-256 e byte count ricontrollati in lettura.
- CLI `record-macro-supplementary-evidence --input ... --source-verified` legge un file HTML locale e non effettua richieste di rete.
- `inspect-macro-release-tables --verification-id ... --supplementary-evidence-id ...` permette di ispezionare la pagina secondaria usando lo stesso parser fingerprint/exact-cell inventory.
- `analyze-macro` carica le evidenze al cutoff; Macro Evidence Graph aggiunge il nodo supplementare e un edge `SUPPLEMENTARY_EVIDENCE_FOR_RELEASE` verso il parent verificato.

### Confini da preservare
- Il supplementary record non è una seconda `VERIFIED_PUBLISHED` release e non prova un proprio `actual_published_at`.
- La relazione alla release parent è confermata manualmente con `--source-verified`; i marker sono controlli esatti di presenza, non una classificazione semantica automatica.
- A-064 non abilita ancora `extract-macro-actual` a leggere la pagina supplementare: l'exact-cell extractor resta collegato alla pagina primaria. L'actual ledger non deve attribuire alla pagina primaria l'hash di una pagina secondaria.
- Nessuna pagina BLS/BEA reale è stata acquisita o processata in questa tranche.

### Verifiche
Test deterministici aggiunti ma NON ESEGUITI. Nessun import, lint, CLI, rete, replay, backtest, CI/Actions, MT5, ordine o deployment eseguito.

### Prossima sequenza
1. Completare static review di A-064 e poi estendere `extract-macro-actual` per scegliere primary o supplementary evidence, mantenendo parent verification ID e source evidence URL/hash distinti.
2. Aggiornare `macro_actual_ledger.py` e Macro Evidence Graph affinché un actual da supplementary page punti al parent release e al supplementary evidence node, verificando entrambi gli hash.
3. Solo dopo ispezionare snapshot ufficiali CPI e BEA PIO locali e definire selector pack versionati reali.
4. Poi Employment Situation Summary Table B, crosswalk actual↔consensus e infine Decimal surprise/prior revision delta separati.
5. Nessun provider a pagamento, test/CLI/network/import/lint/CI/Actions/MT5 o execution senza nuova autorizzazione.
Commit di implementazione A-064 su `main`: `be79cdd7681a9c1ecad101d4e10c4a49c19bff51`.



## Handoff — 24 novembre 2026: A-065 supplementary exact-cell extraction

A-065 estende `extract-macro-actual` alla pagina supplementare selezionata da `supplementary_evidence_id` nel JSON input. La CLI carica l'evidenza tramite `load_supplementary_release_evidence`, che verifica parent release, event version, marker, URL allowlisted e raw hash. Il valore estratto è attribuito al raw HTML supplementare effettivamente letto.

### Provenienza actual
- `release_verification_id`, `event_id`, `event_version_id` e `publisher_release_reference_period` continuano a riferirsi alla release parent.
- `source_reference` e `source_evidence_sha256` si riferiscono alla pagina effettiva da cui la cella è stata estratta.
- `supplementary_evidence_id` è presente solo quando si usa una pagina secondaria.
- Macro Evidence Graph collega l'actual al parent release e al nodo supplementary con due edge distinti; il parent edge non dichiara che l'hash della pagina primaria sia l'hash della pagina secondaria.
- Actual ledger schema `0.2.0` accetta anche i record `0.1.0` legacy; supplementary provenance richiede `0.2.0`. Macro Evidence Graph schema `0.5.0`.

Test authored, NOT EXECUTED. Nessuna pagina reale acquisita, nessun selector pack reale, nessun test/import/lint/CLI/rete/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.

### Prossima attività
Static review della nuova doppia provenienza e poi prima acquisizione locale controllata di pagine BLS CPI e BEA Personal Income and Outlays già passate da release verification. Eseguire inspector e definire selector pack versionati solo da fingerprint/coordinate osservati. Dopo CPI/PCE, processare Employment Situation Summary Table B tramite supplementary evidence. Non calcolare Decimal surprise finché actual↔consensus crosswalk non prova comparabilità rigorosa.
Commit di implementazione A-065 su `main`: `721557cee16caf62c2071054bc50252ac081c81d`.


## Handoff — 24 novembre 2026: A-066 Market State structural direction

A-066 aggiunge una prima direzione strutturale causale nel Market State. La direzione deriva esclusivamente dall'ultimo evento strutturale disponibile con `resulting_trend` pari a BULLISH o BEARISH, entro il cutoff `as_of`. Non viene dedotta dal colore dell'ultima candela né dal regime euristico.

Il record espone:
- `market_state.direction`: BULLISH, BEARISH o UNKNOWN;
- `market_state.direction_status`: AVAILABLE, NO_DIRECTIONAL_EVIDENCE, INSUFFICIENT_DATA o CONFLICTING_EVIDENCE;
- `market_state.direction_evidence`: timestamp e nome dell'evento che giustifica la direzione, se disponibile.

Se non esiste una barra OHLC completata, la direzione resta UNKNOWN. Se eventi all'ultimo timestamp disponibile sono discordanti, il sistema non sceglie arbitrariamente: resta UNKNOWN e marca il conflitto. La direzione è riferita al timeframe in input; non è ancora allineamento multi-timeframe, scenario, previsione o trade signal.

Versioni: Market State schema 0.8.0; analysis mie-0.2.0. Test deterministici aggiunti ma NON ESEGUITI. Nessun import/lint/CLI/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.

Commit:
- implementazione: `ccd1ea66cf3db7db8c526a8f577f7d21a6da1107`;
- versionamento analysis: `28bc09e655d0c4dc16c2013c51344ec178c33c6e`;
- test: `3c840ee98d1fa564eee20108ddfac15f44f9df64`.

**Prossima attività concreta:** costruire il collegamento multi-timeframe tra contesto superiore, struttura intermedia e struttura operativa, conservando divergenze e disponibilità temporale. Non convertire una direzione singola in decisione operativa.

## Handoff — 24 novembre 2026: A-067 Multi-Timeframe Context v0.3.0

Il modulo multi_timeframe.py esisteva già, ma la review ha rilevato che:
1. gli eventi strutturali erano filtrati soltanto con il cutoff globale as_of, non con il timestamp fino al quale la barra completata di quel timeframe era effettivamente disponibile;
2. un conflitto di direzione allo stesso timestamp poteva lasciare esposto un evento selezionato arbitrariamente;
3. l'accordo tra le sole direzioni presenti poteva apparire completo anche quando un altro timeframe non aveva evidenza direzionale.

A-067 corregge questi punti:
- ogni timeframe usa il proprio ultimo bar_available_at come limite causale per gli eventi;
- eventi con timestamp nullo o successivo a tale limite sono esclusi;
- conflitti nello stesso timeframe generano direction_status=CONFLICTING_EVIDENCE e non selezionano un evento rappresentativo;
- conflitti tra timeframe restano espliciti;
- un timeframe privo di direzione rende l'aggregato PARTIAL_DIRECTIONAL_EVIDENCE, non un consenso artificiale;
- nessun voto di maggioranza e nessuna direzione viene convertita in trade.

Schema multi-timeframe-context/0.3.0. Test deterministici aggiunti ma NON ESEGUITI. Nessun import/lint/CLI/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.

Commit:
- implementazione: 8e237e2cbaedace0857a3b3deacac3e9fd7d53fa;
- test: 1e6fd957f6fdf02c5d41210adefeec444ae86835;
- hardening del conflitto: 4c3b9273e404616d574aa00ff8283724cd7e95dd.

**Prossima attività concreta:** esaminare e collegare il Methodology Engine al contesto multi-timeframe: ogni metodologia deve dichiarare applicabilità, evidenze, contraddizioni, orizzonte e informazioni mancanti, senza fondere Wyckoff, ICT/SMC, CRT, IPDA/AMD, Price Action e gli altri framework in un punteggio unico.

## Handoff — 24 novembre 2026: A-068/A-069 Methodology Runtime e Market State

### A-068 — Methodology Runtime v0.1.0

Nuovo modulo `src/market_intelligence/methodology_runtime.py`.

API principale: `evaluate_methodology_rules(evidence_graph, runtime_rules, instrument=..., timeframe=...)`.

Ogni `MethodologyRuntimeRule` combina:
- un `MethodologyRule` con evidence_ids della fonte e stato SOURCE_ONLY/FORMALIZED/IMPLEMENTED/RESEARCH_VALIDATED;
- predicati espliciti con source_collection, field, operator, value, ruolo SUPPORTS/CONTRADICTS e timeframe;
- perimetro strumenti/timeframe supportato e identificativo della variante della fonte.

Gli esiti distinguono APPLICABLE, PARTIALLY_APPLICABLE, NOT_APPLICABLE, INSUFFICIENT_DATA e UNVALIDATED. I nodi futuri o privi di node_id/source_collection sono rifiutati. La valutazione multi-timeframe completa richiede graph MULTI, timeframe espliciti nei predicati e copertura di tutti i timeframe richiesti. Le regole SOURCE_ONLY non diventano APPLICABLE. Applicabilità non significa edge statistico, probabilità o ordine.

Non sono state inventate regole specifiche per Wyckoff, ICT/SMC, CRT o IPDA: i predicati effettivi devono essere estratti dagli 86 PDF, attribuiti all'autore/variante, revisionati e poi formalizzati.

Test in `tests/test_methodology_runtime.py`: 8 casi aggiunti, NON ESEGUITI.

### A-069 — Market State v0.9.0 / analysis mie-0.3.0

`build_market_state` accetta ora `multi_timeframe_context` e `methodology_assessments`, li pubblica separatamente nello snapshot e verifica che cutoff e strumento siano coerenti. Conflitti MTF e copertura parziale/insufficiente vengono riportati nelle incertezze.

Test aggiunti in `tests/test_market_state.py`, NON ESEGUITI. Nessun import/lint/CLI/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.

Commit A-068:
- runtime: `a3b9505a4e46abed59286a3f3b06453cf84c277b`;
- test: `43ac7ba6ec5c11e4f2b6adf5483e85afc82479dc`;
- correzioni e test MTF: `c9a84a9bccc0592940bad40b18103e88dd25611b`, `951bd8cc40d48b288704d2fc46e7f4c24e746dbc`, `0c1deb92349d04ba29f40637c79ec77cde3b35fe`.

Commit A-069:
- integrazione Market State: `594612acbb827f45bab7b1cfd69fc3b98a342ccc`;
- test: `a37e38ce51c5646af3070d4f238b797225c53046`;
- validazione cutoff e strumento: `009fc236c5c3ad7a01cbf586b53591c1097990d0`.

**Prossima attività:** collegare l'Evidence Graph reale e il flusso di orchestrazione al runtime metodologico; quindi creare le prime schede fonte revisionate per le metodologie e i tre indicatori TrendSurfer Pro 8.6, AMD e Contrarian Level Strength PRO v20 FIX. Non promuovere regole a operative senza provenienza e verifica.


## Handoff — 24 novembre 2026: A-070 Methodology Runtime nella CLI

Il runtime metodologico è collegato alle due vie di analisi:
- `analyze-features --methodologies-config path.json`: valuta le regole contro il singolo Evidence Graph e include `methodology_assessments` nello snapshot Market State.
- `analyze-mtf --methodologies-config path.json`: valuta le regole contro il grafo unificato MULTI e aggiunge assessment/stato al file `multi_timeframe_context.json`.

Loader: `_load_methodology_runtime_rules` in `src/market_intelligence/cli.py`. Config schema `methodology-runtime-config/0.1.0`; esempio vuoto `config/methodologies.example.json`. I predicati supportano campi annidati come `payload.resulting_trend`; per regole multi-timeframe ogni predicato deve specificare il proprio timeframe.

Il template è vuoto intenzionalmente: nessuna regola Wyckoff/ICT/CRT/IPDA o dei tre indicatori va inventata. Prima servono estratti verificati, pagina e variante fonte, formalizzazione e review. Il motore non produce probabilità né trade signals.

Test CLI aggiunti ma NON ESEGUITI. Nessun test/import/lint/CLI/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.

Commit:
- CLI integration: `5062424b279e2f5f1f9b6714a493267d27b99873`;
- config scope validation: `31f243a51a0fd2000331cd83f1cbae2468499339`;
- empty config template: `c14e9610df50df6cfa3c51b5fdb1b359bf86791a`;
- tests: `f90436ddc9b6b38cbc26fde7e8590b26e752acc6`, `0fb64806d914dd98ec42ccbd6a5932fe1d8a37bc`.

**Prossima attività concreta:** esaminare il formato reale dei nodi Evidence Graph e delle tre sorgenti indicatori; costruire i primi adapter di evidenza source-backed e le relative schede di regola, senza inventare semantiche mancanti.


## Handoff — 24 novembre 2026: A-071 VWAP references

Nuovo modulo `src/market_intelligence/vwap.py`:
- `build_session_vwap(frame, sessions, ...)`: serie cumulativa per sessione, con timezone IANA, start/end espliciti, overnight e DST.
- `build_anchored_vwap(frame, ... anchor_time, anchor_id ...)`: anchor esplicito che deve coincidere con un bar open realmente osservato.
- Prezzo ponderato: close, typical, HL2 o OHLC4.
- Volume type obbligatorio e dichiarato: EXCHANGE_TRADE_VOLUME, BROKER_TICK_VOLUME o BROKER_REPORTED_VOLUME; il source resta esplicito. Il flag `DECLARED_NOT_INDEPENDENTLY_VERIFIED` evita di confondere una dichiarazione di feed con verifica indipendente.
- Ogni punto conserva bar_open_time, available_at (next bar open), derived_at (cutoff del calcolo), anchor/session metadata, volume type/source, cumulativi, formula version e stato.
- Barre non completate escluse; volume mancante/non finito/negativo sulle barre completate rifiutato.

In `analyze-features`, se viene passato `--sessions-config`, il runtime usa il campo MT5 `tick_volume` come `BROKER_TICK_VOLUME` e registra il VWAP session. L'output è scritto in `vwap_references.parquet`, aggiunto all'Evidence Graph e pubblicato in Market State. Nessun claim di equivalenza con VWAP futures/exchange.

Versioni: Evidence Graph 0.3.0; Market State 0.10.0; analysis mie-0.4.0; VWAP reference 0.1.0.

Test aggiunti ma NON ESEGUITI: 5 per VWAP, 1 graph, 2 Market State, 1 CLI. Nessun import/lint/CLI/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.

**Limiti aperti:** anchored VWAP non ha ancora un loader config/CLI; mancano VWAP bands, weekly/monthly profiles, Volume Profile e TPO/Market Profile. Non inventare volume exchange da tick volume CFD.


## Aggiornamento operativo — A-072 (24 novembre 2026)

- HEAD da verificare: ultimo commit noto dopo A-072; consultare GitHub prima di ogni modifica.
- Implementata proxy per sessione `BAR_VOLUME_PROXY_AT_PRICE` da barre OHLC, con POC/value area e cutoff causale. CLI: `analyze-features --profile-config config/volume_profile.example.json --sessions-config <sessioni.json>`.
- Output: `bar_volume_profile.parquet`; Evidence Graph 0.4.0; Market State 0.11.0; MIE 0.5.0.
- Non confondere con trade-level Volume-at-Price o TPO/Market Profile. Il volume di ogni barra è assegnato a un solo prezzo rappresentativo; MT5 tick volume è broker-specific.
- Test aggiunti ma NON ESEGUITI. Nessun CLI/import/backtest/Actions/MT5/ordine eseguito.
- GAP-D01 ancora aperto. Mancano feed trade-level, TPO, composite profile, IB, HVN/LVN, lifecycle e validazione incrementale.

- Hardening A-072: session window a durata zero rifiutata; ID del profilo ora cambia anche al variare di timezone/confini sessione; Evidence Graph riceve source e detector_version. Ultimo commit noto: `fa1753692a14e4d2ad97cc5bd1c0052834e776ab`.

## A-073 — checkpoint TPO proxy (24 novembre 2026)

- Implementato `src/market_intelligence/tpo_profile.py`: `build_session_bar_range_tpo()`, namespace `BAR_RANGE_TPO_PROXY`.
- CLI: `analyze-features --tpo-config config/tpo_profile.example.json --sessions-config <sessioni.json>`; output `bar_range_tpo.parquet`.
- Evidence Graph 0.5.0; Market State 0.12.0; MIE 0.6.0.
- TPO count una volta per bracket/bin; POC e value area TPO separati dai campi volume.
- Limite: OHLC [low, high] è proxy di range, non percorso trade-level; non è exchange-grade TPO. Barre che attraversano bracket rifiutate; ultima barra senza chiusura provata entro la sessione esclusa.
- Test aggiunti ma NON ESEGUITI. Nessuna esecuzione CLI/import/backtest/Actions/MT5/ordine.
- GAP-D01 resta aperto. Restano trade-level TPO/Volume-at-Price, Initial Balance, single prints, excess, composite/developing profile, acceptance/rejection e value migration.

- Commit A-073 ultimo verificato: `a3c0ee6bd108484354491953fc59370adf067a3f`. Il codice è stato aggiunto in commit precedenti; test scritti ma NON ESEGUITI. Ultimo controllo statico conferma modulo, CLI, Evidence Graph, Market State e test presenti.

- Test TPO aggiuntivo: `test_tpo_does_not_publish_unclosed_final_bar` (NON ESEGUITO), commit `95bbddeaea378b44de65b12975e124a88f4abbf3`.

- Ultimo HEAD verificato dopo la riconciliazione dei documenti A-073: `3456abeb687f0fea72e115863fb2fc72da073418`. Non eseguire test o comandi senza autorizzazione esplicita.

## A-074 — checkpoint Initial Balance (24 novembre 2026)

- Implementato `src/market_intelligence/initial_balance.py`: `build_session_initial_balance()`, namespace `INITIAL_BALANCE_OHLC`.
- CLI: `analyze-features --initial-balance-config config/initial_balance.example.json --sessions-config <sessioni.json>`; output `initial_balance.parquet`.
- Stati: DEVELOPING, COMPLETE, INSUFFICIENT_DATA. COMPLETE richiede tutte le barre attese e la prova della chiusura tramite timestamp della barra successiva. Nessuna interpolazione dei gap.
- Evidence Graph 0.6.0; Market State 0.13.0; MIE 0.7.0.
- Test aggiunti ma NON ESEGUITI; nessuna CLI/import/backtest/Actions/MT5/ordine eseguito.
- Limite: IB è un range descrittivo, non prova acceptance/rejection o breakout.

- Commit A-074 verificati: modulo `b0a9edebe67bc92318e0f2da3b52476ed57a6b8c`; CLI `65d69a8847d0496366a632fffb8387970ac04da6`; Evidence Graph `86de837e316330e180f4f9a23b0fa6933601a575`; Market State `e4c591eb08fe8deabd1ce61d3485f4b65c9aab34`; test final graph fix `795137122a47d7db073b386282442215de3db7fb`. Test ancora NON ESEGUITI.

- Correzione statica post-review del messaggio missing-columns in `initial_balance.py`: `128025e36d53995d503e49d0fbaab939a76c5fac`. Ultimo HEAD da verificare dopo l'aggiornamento documentale.

- HEAD aggiornato al termine della tranche A-074: `d540c18104b3893f19ed93d954639a243ef26d6e`.


## Checkpoint 2026-11-25 — A-075
- A-075 aggiunge un tracker indipendente per Initial Balance extensions: `src/market_intelligence/initial_balance_extensions.py`, default multipli 0.5/1/1.5/2.0; solo IB COMPLETE e barre post-IB completate causali.
- Output descriptive, namespace `INITIAL_BALANCE_EXTENSION_OHLC`; il raggiungimento è rilevato da OHLC high/low, senza inferire acceptance/rejection.
- Test: `tests/test_initial_balance_extensions.py`, 4 casi aggiunti, NON ESEGUITI.
- Documentazione: `docs/46_INITIAL_BALANCE_EXTENSION_TRACKER.md`; registro aggiornato.
- Non integrato ancora nella CLI, Evidence Graph o Market State. Non eseguiti import, test, lint, runtime, replay, backtest, Actions o MT5.
- Continuare con integrazione controllata e test dedicati; non aprire gate metodologico Pine né implementare adapter proprietari.


## Checkpoint 2026-11-25 — A-076
- Market State exposes `initial_balance_extensions` filtered by causal `available_at` cutoff and includes explicit uncertainty text.
- Evidence Graph registry includes source collection `initial_balance_extensions` (node type INITIAL_BALANCE_EXTENSION, identity extension_id).
- Tests added: 2 for Market State causal filtering/required availability; 1 graph registry test. NOT EXECUTED.
- Commits: `0f6390a0cb4a35a85cc6a49a54ce0302090fc229`, `3cdb2ba93e16147f926700074152a33b7f4efff7`, `61fc3c6230960396ec98f668ebccbe9c7aeb7032`, `24a1f8cf758e377a7a871003e8861a5397f3de6a`.
- Still not CLI/orchestrator wired; next step: complete command analyze orchestration for profile/TPO/IB/extension pipeline after reviewing call sites, then developing value migration.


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


## Aggiornamento 2026-11-25 — continuità sviluppo
- A-087: static review briefing e correzione aspettativa gate nel test; test NON eseguito. Documento docs/56.
- A-088: Decision Assembly contract preparatorio, docs/57 e richiamo docs/17 §32.8. Nessun codice decisionale o adapter proprietario aggiunto.
- Gate pre-adapter Pine ancora NON CHIUSO; sono ammesse primitive source-agnostic e infrastruttura comune come chiarito docs/17 §32.4.
- Prima di codificare il bridge: verificare shapes scenario, Decision Memory, Forecast Ledger e Risk contract; definire fixture/test deterministici (non eseguirli sotto vincolo attuale).
- Non assumere test/runtime passati; nessun live, backtest operativo o order permission.


## Ripresa aggiornata — A-089
A-089 implementa `src/market_intelligence/decision_assessment.py`, bridge deterministico per envelope normalizzato (briefing/scenari/evidenze). Controlla cutoff causale, identity, gate di briefing, singolo scenario ACTIVE, trigger/invalidation, copertura e horizon; hash input e assessment ID.

- Test `tests/test_decision_assessment.py` authored, NON ESEGUITI.
- Readiness non equivale a Risk approval. No sizing/ordine/execution. Nessun Pine adapter; gate §32.4 aperto.
- Limite: non è ancora collegato alla CLI; occorre integrare e validare l'envelope e collegarlo ai risk snapshots dopo le review contrattuali.
- Commit: modulo `921fdf3f`, test `ac6be644`, doc `325cfc3e`, fix `facddfd8`.


## Ripresa — A-090
A-090 aggiunge normalizzazione envelope per assessment a partire da MIE context, briefing e Evidence Graph. Controlla identity/cutoff e richiede node_id e available_at. 3 test authored, non eseguiti. Nessuna CLI wiring/runtime validata. Commit modulo `3775f2ec`, test `162b63d6`, documentazione `eda54dc4`.


## A-090 checkpoint — Decision Assessment integrated into analyze-mtf
The MTF CLI now builds the A-089 envelope from briefing, scenario results and merged evidence graph node IDs/availability; invokes assessment and writes `decision_assessment.json` atomically. CLI summary includes classification/path. Static wiring test authored. Test/runtime still NOT EXECUTED. Methodology adapter gate still open; assessment readiness never authorizes execution. Commit CLI `c6dcea87`, wiring test `645f74a3`, document `cd1afd69`.


## Ripresa operativa — A-091
- Gate portfolio exposure veto-only aggiunto in `src/market_intelligence/portfolio_exposure_gate.py`, test e documento A-091.
- Verifica snapshot validi/freschi, identità, copertura posizioni, stop verificato e floor margine opzionale.
- NON aggrega rischio monetario, posizioni correlate, ordini pendenti o impatto del candidato; non è execution/authorization.
- Test non eseguiti. Continuare verificando schema snapshot, wiring e lacune Risk Engine. Il gate pre-adapter proprietario resta aperto.


## A-092 static hardening
- Decision Assessment ora rifiuta implicitamente l'interpretazione NO_ACTION di stati scenario sconosciuti: operator review fail-closed.
- Regression test authored (non eseguito). Documento A-092 nel repository.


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


## Checkpoint aggiornato — 2026-11-25 (A-097)

- A-096 portfolio stop-risk aggregator sottoposto a review statica e hardening A-097: duplicate ticket, mismatch del simbolo snapshot, precisione Decimal esplicita, totale rischio aperto non esposto come completo se anche una posizione non è validata.
- Bridge sizing->portfolio aggiunto: accetta esclusivamente status `SIZED_CANDIDATE`, stima loss valida e snapshot account corrispondente.
- Tests authored, NON ESEGUITI. No runtime MT5, backtest, broker execution or live validation.
- Gate metodologico pre-adapter remains open; no proprietary Pine adapters.
- Riprendere con review di Risk Engine end-to-end (daily loss/drawdown, pending orders, margin projection, currency conversion, portfolio concentration/correlation) e collegamenti orchestration, senza trasformare readiness in permesso di trading.


## Checkpoint A-098 — 2026-11-25
- Added calculation-only daily loss guard (`daily_loss_guard.py`) with UTC session-day validation, threshold evaluation and report serialization. Tests authored, NOT EXECUTED.
- Guard not yet connected to persistent session anchor, broker snapshots, kill-switch or orchestration; it is not live protection until integrated and validated.
- A-097 portfolio aggregator source formatting corrected in the repository; static inspection only, tests not run.
- Next: audit account/session persistence and risk-policy config; integrate daily-loss + portfolio risk into decision pipeline, with explicit fail-closed status and no live execution.


## Checkpoint A-099 — 2026-11-25
- Implementata composizione fail-closed di assessment, candidate sizing, portfolio stop-risk e daily loss guard: Risk Review Envelope. Tutti i gate devono passare; altrimenti BLOCKED. Nessuna autorizzazione di esecuzione ('NOT_AUTHORIZED').
- Test authored, NOT EXECUTED. Next: data/session-anchor persistence, integration with CLI/orchestrator, risk-policy validation and a supervised offline workflow. Execution remains gated.


- A-098 CLI extension: `evaluate-daily-loss-guard --input FILE [--output FILE]` added. Exit 0 only if guard WITHIN_LIMIT; non-pass returns 2. Input is manually supplied JSON, not live verified snapshot. Parser test authored, NOT EXECUTED.


## Checkpoint 2026-11-25 — A-098
- A-097 hardening and sizing bridge: duplicate tickets, symbol match, full-position coverage and candidate snapshot alignment checks, plus diagnostic serialization. One source review caught a literal escaped newline in a calculation block; corrected it in a follow-up commit. No execution/test validation.
- A-098 account loss-limit veto added for daily session loss and peak-equity drawdown, with explicit baseline/session ID matching. No implicit timezone/reset derivation.
- Tests authored but NOT EXECUTED. Runtime and broker semantics remain unverified.
- Next: build guarded decision orchestration that requires Market Intelligence assessment, candidate sizing, portfolio stop-risk and account limits to all pass; connect read-only acquisition, never execution until safeguards validated.


## A-099 checkpoint — 2026-11-25
- Guarded decision assembly added: assessment readiness, candidate sizing, portfolio stop-risk and account loss-limit gates must all pass. Output remains NO_ORDER and only flags operator/paper review readiness.
- Tests authored, NOT EXECUTED. Next integration remains local runtime wiring, baselines/persistence, margin/pending-order coverage and paper-mode validation.


## A-100 — Risk baseline persistence (2026-11-25)
- Added SQLite `risk_baseline_store.py`: durable baseline keyed by account scope and UTC session date; session initialization is idempotent, peak equity advances only upward, missing baselines are rejected, finite positive equity is enforced.
- Tests authored in `tests/test_risk_baseline_store.py`, NOT EXECUTED. No broker/runtime verification.
- Contract/document `docs/69_A100_RISK_BASELINE_PERSISTENCE.md`.
- Next: wire store to verified read-only account snapshots and guarded review, configure session identity explicitly, and add integration/recovery tests.


## A-101 — Persisted baseline evaluation bridge (2026-11-25)
- `risk_baseline_evaluation.py` passes a matching persisted baseline to the existing account loss/drawdown evaluator; missing baseline or account/session mismatch fails closed.
- Tests authored `tests/test_risk_baseline_evaluation.py`, NOT EXECUTED. No broker/runtime validation.
- Document `docs/70_A101_BASELINE_EVALUATION_BRIDGE.md`.


## Checkpoint operativo aggiornato — 25 novembre 2026 (A-102)
- A-100 baseline persistence e A-101 evaluation bridge; A-102 CLI esplicita `risk-baseline initialize|observe|show`.
- Uso: `miat risk-baseline initialize --database PATH --account-scope SCOPE --session-date YYYY-MM-DD --equity VALUE --observed-at ISO_TIMESTAMP`; `observe` richiede gli stessi parametri; `show` non richiede equity/timestamp. SCOPE e session-date devono essere definiti dall'operatore. Non usare come automatismo di trading.
- Nessuna autorizzazione ordini, live execution o broker fetch. Il prossimo lavoro: evaluation/report guard integrato, snapshot provenance e test.
- Test e runtime restano NON ESEGUITI.


## A-103 — Persisted baseline risk evaluation
- Comando aggiunto: `miat evaluate-risk-baseline --database PATH --account-scope SCOPE --session-date YYYY-MM-DD --current-equity VALUE --max-daily-loss-fraction VALUE --max-drawdown-fraction VALUE`.
- È un evaluator snapshot, fail-closed, NO-ORDER e non autorizza trading. Input ancora manuali, non broker-verificati.
- Test aggiunto ma NON ESEGUITO.


## Ripresa — 25 novembre 2026, A-104–A-106
- Unificato review gate bundle (NO ORDER), persisted opportunity candidate lifecycle e metrics closed paper outcomes in R.
- Moduli nuovi: `readiness_bundle.py`, `candidate_lifecycle.py`, `paper_metrics.py`; test authored ma NON eseguiti.
- Nessun live trading. Readiness resta operator/paper-review; metrics non costituiscono validation.
- Documentazione batch: `docs/71_A104_A106_READINESS_CANDIDATE_PAPER_METRICS.md`.
- Prossimo: integrazione snapshot provenance/decision memory per candidate, paper record schema, workflow lifecycle, causal validation dataset/replay.


## A-107/A-108 checkpoint
- Reviewed readiness bundle against `guarded_decision_assembly.py`; hardening candidate storage with UTC normalization, strict JSON and rowcount concurrency checks.
- Paper metrics require valid closed outcome, finite R and chronological timestamps when supplied consistently.
- Added durable paper journal `paper_trade_store.py`: OPEN/CLOSED, append-only event log, stop-side checks, timestamps, R outcome and candidate linkage.
- Tests authored, NOT EXECUTED. Journal still manual/operator-supplied; no simulation/feed/broker or execution integration.
- Docs: `docs/72_A107_A108_LIFECYCLE_HARDENING_PAPER_JOURNAL.md`.
- Next: connect candidate→assessment/scenario/evidence provenance→paper trade record; implement deterministic replay/outcome lab, costs, and point-in-time validation.


## A-109 — Provenance linkage
- Added candidate provenance envelope connecting assessment, scenario and causal evidence refs with hash and cutoff validation. Test authored, NOT EXECUTED. Not wired automatically yet.
- Document `docs/73_A109_CANDIDATE_PROVENANCE_BRIDGE.md`. Next work: wire candidate creation and paper lifecycle orchestration; causal replay and outcome lab.


## A-110/A-111 handoff — 25 novembre 2026
- Provenance bridge hardened (schema v0.2), rejects timezone-naive cutoffs/observations and evidence after cutoff, recorded before cutoff, malformed identity or duplicate refs.
- Provenance-driven CandidateStore creation added. Candidate is created in CREATED state and retains envelope/hash; no implicit transitions.
- Supervised paper activation helper requires operator_reviewed=True, READY_FOR_PAPER status, and paper-only provenance flags before PAPER_ACTIVE transition. No broker/order permission.
- Test files authored but NOT EXECUTED. Local runtime/MT5/backtest and integration not verified.
- Current next focus: replay/outcome lab, point-in-time candle integrity, spread/slippage/commission model inputs, and independent static review of bridges. Do not activate Pine adapters; pre-adapter gate remains open.


## A-112/A-113 handoff — Causal replay
- Added deterministic OHLC replay primitive with causal cutoff, chronology/OHLC checks, gap rules, same-candle ambiguity handled stop-first and reported; costs supplied in R; unresolved trade returns OPEN_AT_REPLAY_END.
- Replay Lab runs batches and aggregates closed outcomes; open outcomes excluded from metrics and result ordering is chronological. Summary deliberately says validation NOT ESTABLISHED.
- Tests authored but NOT EXECUTED. OHLC is approximate, not tick simulation; no broker/runtime/backtest verification.
- Next: instrument-specific cost metadata and model, causal data splits/robustness; continue to preserve gate pre-adapter and no live orders.


## A-114/A-115 handoff
- Cost model computes explicit round-trip cash/R estimate from provided tick metadata, spread/slippage assumptions and commission. Assumptions are inputs, not broker-calibrated data.
- Chronological splitting helper partitions closed outcomes 60/20/20 (configurable) without shuffle and requires aware, unique timestamps. Not evidence of model validity.
- Tests authored but NOT EXECUTED. Continue integration and robustness, avoid test leakage and parameter selection from held-out data.


## A-116/A-117 checkpoint
- Replay Lab supports cost estimates from explicit A-114 inputs, with a mutually-exclusive explicit costs-R option and assumptions provenance. Replay schema v0.2.
- Chronological partition evaluation reports descriptive train/validation/test metrics and declares test held-out/no tuning. Statistical validation is NOT ESTABLISHED.
- Tests authored but NOT EXECUTED; no local runtime or MT5 verification.
- Next: integrate dataset provenance/source completeness metadata, preconditions and cross-workflow CLI; conduct static review of replay/cost/split assumptions; add robustness summaries without tuning against held-out data.


## A-118 checkpoint
- Static hardening ties the A-114 cost estimate's stop distance exactly to the replay entry-stop distance; mismatch rejected. Regression tests authored, NOT EXECUTED.
- Next: source/timeframe/candle snapshot provenance, complete dataset assembly and end-to-end replay reporting; preserve holdout and paper-only safeguards.


## A-119 checkpoint
- Static arithmetic review corrected A-116 cost-integration fixture expected net R (+2R gross, 0.4R costs, +1.6R net). Test authored, NOT EXECUTED.


## A-120 checkpoint — Replay Lab ordering integrity
- Replay Lab rifiuta setup IDs duplicati nel batch e normalizza i timestamp dei risultati CLOSED a UTC prima del calcolo metriche, prevenendo ordinamento lessicale errato in presenza di offset diversi. Schema replay-lab/0.3.
- Regression test authored, NON ESEGUITO. Runtime e backtest NON VERIFICATI.
- Documento: docs/78_A120_REPLAY_LAB_ORDERING_INTEGRITY.md.
- Next: integrazione provenance/dataset completeness e robustezza cross-workflow; non attivare trading live.


## A-121 checkpoint — Dataset provenance fingerprint
- Replay Lab schema 0.4; metadata provenance opzionali e fingerprint SHA-256 reproducibile sul payload esatto di setups e candle map; metadata non forniti dichiarati UNSPECIFIED.
- Test authored, NOT EXECUTED. Fingerprint non prova correttezza/completezza/autenticità.
- Documento docs/79_A121_REPLAY_DATASET_FINGERPRINT.md. Next: dataset assembly pipeline e runtime test locale.


## A-122/A-123/A-124 — Provenance repair note
- Review statica ha trovato source/test malformed nella integrazione fingerprint. Riparato codice e test; nessun test eseguito. Runtime NOT VERIFIED.
- Schema Replay Lab 0.4 fingerprint + metadata; serialization validation; test file riscritto.
- Doc docs/80_A122_A124_REPLAY_PROVENANCE_REPAIR.md. Continue prioritizing actual runtime verification and data assembly integration.


## A-125 — Replay arithmetic fixture
- Static review: 2R gross minus 0.1R cost = 1.9R; fixture assertion corrected. Test not executed. Doc docs/81_A125_REPLAY_EXPECTANCY_FIXTURE.md.


## A-126/A-127 — Replay UTC ordering regression
- Test offset normalization/naive rejection aggiunto; insertion malformata scoperta in review e riscritta. Tests NOT EXECUTED.
- Doc docs/82_A126_A127_UTC_SORT_REGRESSION.md; commit 77662b80b5f6773c3ef30a2afab9e83b5c45439.


## Continuità — A-129 quality gate
- OHLC quality validator hardened for non-finite values and malformed tabular inputs; per-bar zero-range warning introduced. Tests authored, not executed. See docs/84 and progress register.
- Priority: data assembly, candle completeness/timeframe gap semantics, provenance checks and integration of QualityReport into every ingestion/replay boundary. Verify with actual local tests before claiming runtime quality.


## A-130/A-131 checkpoint
- Dataset integrity primitive added: timestamp ordering/duplicates, gap diagnostics and optional freshness; does not mislabel weekend/session gaps. Supported timeframes limited to M1–D1 for gap logic.
- Replay preflight combines OHLC validator and coverage and emits READY/BLOCKED. It is not yet integrated into existing Replay Lab entrypoints; do not claim replay enforcement until integration and runtime tests.
- Tests authored, NOT EXECUTED. Next work: wire preflight into Replay Lab, dataset assembly and ingestion boundary, then local execution.


## A-132/A-133 continuation checkpoint
Replay Lab now supports an opt-in preflight gate using supplied normalized OHLC frames keyed by setup IDs; gate is not automatic unless callers supply frames. A dataset assembly primitive validates chunk quality and identity, merges chronologically, rejects overlapping timestamps, and produces a fingerprint manifest. Tests authored only, NOT EXECUTED. Runtime NOT VERIFIED. Next: enforce provenance/identity matching, calendar-aware gaps, integration into ingestion callers and local test execution.


## Continuità — checkpoint A-134–A-138 (25 novembre 2026)

Nuovi componenti su main: provenance/lineage manifest, explicit-calendar gap classification, integrated dataset pipeline, replay gated entry point e regression slice. Consultare Registro e docs/89–93. Tests authored but NOT EXECUTED. Il pipeline non è ancora collegato alla CLI MT5 o storage persistente; legacy Replay Lab resta opt-in preflight. Prima prossima tranche: verifica locale eseguibile/syntax/test suite, correggere difetti, persistenza lineage e wiring ingestion. Non attivare trading live.


## Checkpoint A-139–A-140

Lineage hash verification and safe JSON manifest export added (docs/94–95). Test code authored, NOT EXECUTED. These tools are not yet wired into MT5 ingestion or durable database persistence.


## A-141

MT5 `miat sync` now uses dataset pipeline and sidecar manifest lineage before cursor advance. See docs/96. Runtime and tests not executed; next verify source syntax, tests, manifest failure/recovery behavior, then persistent lineage integration.


## A-142–A-144 checkpoint

Checked sidecar loader, internal manifest consistency and sync read-back verification before cursor advancement added. See docs/97–99. Runtime/tests not executed; next work should prioritize executable validation and crash/failure recovery, not add more isolated modules.


## A-145 — Static sync recovery audit (25 novembre 2026)

Review statica di `cmd_sync` e Replay Lab. Evidenziata una finestra di inconsistenza: cursor advance precede `record_sync`; se il log SUCCESS fallisce, il cursore potrebbe essere avanzato senza audit SUCCESS coerente. Parquet può essere persistito prima del sidecar, ma cursor held favorisce retry (idempotenza da verificare). Errori nella registrazione failure sono silenziati best-effort. Audit `docs/100_A145_SYNC_RECOVERY_STATIC_AUDIT.md`. Nessun runtime/test eseguito: clone locale non disponibile per DNS.

Next: sync attempt idempotency, transactional cursor/audit state machine, failure journal visibility, crash-point tests e validazione runtime Windows/MT5.


## A-146 — Atomic sync audit/cursor transaction

`SQLiteStore.record_sync_and_advance_cursor()` writes the sync-run record and optionally advances the cursor in one SQLite transaction. `cmd_sync` uses this operation for SUCCESS and PARTIAL_CURSOR_HELD states. Failure during cursor update rolls back the audit insertion. Tests added in `tests/test_sync_atomicity.py` (not executed). Filesystem Parquet/manifest persistence remains outside the DB transaction; recovery/idempotency is the next task. Documentation: `docs/101_A146_ATOMIC_SYNC_AUDIT_CURSOR.md`.


## A-147 — Parquet persistence postconditions

`cmd_sync` now requires a nonempty output-path list and verifies each reported file exists before manifest creation or cursor progression. Documented in `docs/102_A147_SYNC_PERSISTENCE_POSTCONDITION.md`. Readability, durability, idempotency and crash recovery remain unverified.


## A-148/A-149 handoff
- Replay archive loader added (Parquet + checked sidecar, recomputed fingerprint, manifest consistency and replay preflight). No trading authorization; tests NOT EXECUTED.
- Cost-model edge-case tests authored: zero, invalid inputs, nonfinite and cost >1R. Inputs remain assumptions, not broker-calibrated.
- Next: A-150 integrated test/syntax audit; local test execution on Windows with project dependencies, resolve failures; archive recovery/idempotency tests; further wire replay gate into operational CLI. Live MT5 execution remains prohibited/unvalidated.


## A-150–A-151 continuity
- Preflight freshness policy hardening: fail-closed when max-age supplied without reference time; reject negative/nonfinite limits. Test authored, NOT EXECUTED.
- Replay cost-spec regression coverage authored: assumptions recorded, geometry consistency and malformed/duplicate inputs rejected. NOT EXECUTED.
- Next work prioritizes persistent recovery, idempotency and operational wiring. No live trading.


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


## Ripresa — A-155
- Review statica Forecast Quality report: aggregazioni isolate per mercato e timeframe oltre a tipologia, scenario ID e regola di valutazione.
- Test di regressione aggiunto, NON ESEGUITO.
- Doc A-155: `docs/106_A155_FORECAST_ANALYTICS_GROUP_ISOLATION.md`.
- Commit codice `adaaf98b0880facd0ceebafaee5da79ecc5204e`; test `b1aa247f8c344b058e070665c4a7cf9afa55c8a3`; doc `c1927d0bf7493714837fde2aad832ee3b3e058ca`.
- Next: approfondire Forecast outcome integrity, cost/coverage/data lineage, scenario review and Risk analytics. Non dichiarare test eseguiti.


## Ripresa — A-156
- Hardening split cronologico: valori frazione NaN/Infinity, booleani e non numerici respinti.
- Test regression added, not executed. Doc 107 A-156.
- Commit code `4fdb56eedb3803b184b57b85df04988c457d806e`, test `8deadac8b52b537393923fb2b275fe813509de92`, doc `9625b5ff15583d872cbb87943bbd5e98f4e3c1ca`.
- Continuare review replay causale, metriche, risk analytics e integrazione scenario; niente live.


## Continuazione A-157/A-158
- Replay partition reports esprimono metriche descriptive più ampie per tutti i 3 split: GP/GL, average/largest trade R, streaks, expectancy, PF, winrate, drawdown.
- Paper result timestamps normalizzati UTC e ordine validato in UTC, test offset timezone aggiunto.
- Tests authored, NOT EXECUTED.
- Doc 108/109.
- Priorità successive: scrutinare DD conventions, split boundaries/sample sizes, evaluation leakage, Risk aggregation and scenario outcome linkage.


## Continuazione — A-159/A-160: sviluppo sistema complessivo
- Non limitarsi a patch dei componenti già esistenti: proseguire su data, source research, methodologies, macro/intermarket, scenario, forecast, quantitative validation, risk, paper, monitoring, operations.
- Added build-program registry module (13 dependency-linked work packages) and tests authored, not executed. Planning status remains PLANNED_NOT_VERIFIED.
- Added docs 110 completion program, 111 multidisciplinary sprint and end-to-end acceptance gates.
- Code `f4ba37b8ae235c8283be41fbadf5b627b2f0b246`; tests `797750a45fb22db73699b506fce14f5a147a3e5d`; docs 110 `7d7279dc565b07924f4891e0fd1c1f7a54220fcf`, 111 `c41b53dd7b5dea2d48dea5f64424f89d752e9752`.
- Progress record updated commit `3e92a71aea7ccd7bac1982f57796eda17dfd54fc`.
- Next: broaden repo audit against these package/gates; select high-value gaps and deliver multiple implementations and research/ops artifacts. Test/runtime honesty; live remains disabled.


## Checkpoint A-161 — Build-program dependency graph
- `build_program_report()` è ora in versione schema 0.2.0 con DAG validation, topological order e dependency depth/critical path calcolati.
- I package restano PLANNED_NOT_VERIFIED; nessun gate è dichiarato superato e execution/live è disabilitato.
- Test aggiunti, non eseguiti. Riprendere verificando il DAG e poi sviluppare readiness/evidence gate aggregati solo collegati a evidenze reali, evitando duplicazioni e auto-approvazioni.


## Handoff A-162/A-163
- Nuovo `src/market_intelligence/readiness.py`: readiness basata su evidenza esplicita per acceptance criterion e stato delle dipendenze; conservativo, non autoritativo e senza autorizzazione di trading.
- `knowledge.py`: bundle validator cross-record per documenti ed evidenze, verifiche ID/pagine/status.
- Test aggiunti: `tests/test_readiness.py`, `tests/test_knowledge_bundle.py`; non eseguiti.
- Prossimo batch: integrazione readiness con registry di componenti e dati di stato reali, source acquisition manifest e workflow d'ingestione/review; niente status VERIFIED generato automaticamente.


## A-164 — Market Review composition (2026-11-26)
- `src/market_intelligence/market_review.py` compone evidence graph, scenario engine, directional evidence bundles, briefing e decision assessment in report fingerprinted.
- Test `tests/test_market_review.py` authored, NON ESEGUITI. Doc 115.
- Priorità: wiring CLI/runtime, output persistito, input MT5 reali, replay causale e collegamento scenario-outcome. Non aggiungere nuove primitive non necessarie prima di dimostrare questo flusso. Nessun risk approval/live.


## Visione e completamento capability — Doc 116
- Blueprint globale capability-based per MIATS, modes on-demand/daily/event/long horizon/research/paper/guarded-live; requirements di intelligence, macro, news, positioning, intermarket, metodologie, forecast outcome, risk e gate G1-G10.
- Next work prioritario: completare un flusso runtime verificabile e integrare domini, evitando nuove primitive ridondanti.


## A-165/A-166 — Market-review readiness regression audit
- Audit statico A-164: il decision assessment richiede criteri di invalidazione espliciti per un ACTIVE scenario per la readiness verso risk-review.
- Test A-165: fixture senza invalidazioni resta `ASSESSMENT_BLOCKED`, con reason esplicita.
- Test A-166: percorso positivo con invalidazione configurata e non matchata si attende `ASSESSMENT_READY_FOR_RISK_REVIEW`; `risk_review=NOT_PERFORMED`, execution `NOT_REQUESTED`.
- Tests authored, NOT EXECUTED. Doc `docs/117_A165_A166_MARKET_REVIEW_ASSESSMENT_REGRESSION.md`. Commit test A-165 `fd7f3457b59b7ad1d224ecf2cc0635968f5dfda6`, A-166 `872bee2339a960a5b231c454b02c856adc0802af`, doc `8b66ad124655f16978bba76ff08bb11de3a1bdf8.


## A-167 — Timeframe matching hardening
- Scenario condition matching now normalizes evidence-node timeframe strings (trim/uppercase) before comparison, avoiding silent mismatch from inconsistent labels.
- Regression test authored in `tests/test_scenario_engine.py`, NOT EXECUTED.
- Doc 118 and progress register updated. Code/test/doc commits recorded in progress register.
- Next convergence priority: wire frozen local MT5-derived evidence into a practical review output, audit freshness/coverage and provenance, and close forecast/risk integration gaps. Do not treat this fix as a runtime or trading-readiness gate.


## A-168 — Persisted Market Review CLI delivered
- CLI command `market-review-snapshot` accepts frozen evidence graph/context/scenario JSON and composes/persists a fingerprinted read-only report atomically under data/market_reviews/<instrument>/.
- Prints scenarios, decision classification, risk/execution status and report path. Does not acquire MT5 data or authorize trades.
- CLI test added (NOT EXECUTED). Doc 119; progress updated.
- Next concrete convergence: implement a snapshot loader/builder from the existing local feature + market_state archives into a compatible merged graph and context, then CLI can operate without hand-authored JSON. Follow with source freshness and risk integration, not duplicate utilities.
\n\n## 2026-11-26 — A-169: Market Review locale automatizzata\nIl comando `market-review-local --symbol XAUUSD --scenarios-config config/scenarios.json` (per esempio) usa l'archivio `data/market/features/<symbol>/multi_timeframe_context.json` prodotto da `analyze-mtf`, verifica identità simbolo e cutoff graph/context, quindi salva la Market Review. Richiede prima sync/analyze dei timeframe e `analyze-mtf`; non acquisisce dati, non esegue risk approval e non invia ordini.\n

## 2026-11-26 — A-170 Coverage/integrity Market Review
Report `coverage_integrity` introdotto: conteggi per source/timeframe, missing feature/graph timeframe, nodi invalidi/duplicati e post-cutoff. Flag severi BLOCKED; missing coverage REQUIRES_REVIEW. Test aggiunti ma non eseguiti.

- Correzione integrativa A-170: gate `EVIDENCE_INTEGRITY` è inserito nella briefing review-gates prima dell'assessment; coverage non `COVERAGE_REPORTED` blocca la readiness dell'assessment. Test aggiuntivo authored (non eseguito).


## 2026-11-26 — A-171 Review History
Comando `market-review-history --symbol SYMBOL --limit N` elenca report persistiti in ordine cronologico inverso, con status scenari, assessment e coverage. Read-only; test non eseguito.


## 2026-11-26 — A-172
Fix edge-case del limite zero nello storico Market Review; test aggiunto non eseguito.


## 2026-11-26 — A-173
Il comando history rifiuta `--limit` negativo; test aggiunto non eseguito.


## 2026-11-26 — A-174
Metadata missing-timeframes non strutturati vengono fail-closed come `INVALID_COVERAGE_METADATA`. Test aggiunto, non eseguito.


## 2026-11-26 — Baseline recovery batch
Static corrections published directly to main: Market Review coverage metadata validation; test discovery repairs in causal replay and paper metrics; partial malformed CLI multiline repairs. Commits: 848d481b341b9a14d63db6c11255306db7ab6198; d016ae09be1702bfed238a1e9deb4301014910b0; 2529eaad78b89bf44d85b9ef15524f42f651798c; 4e310dc3c74c5d031141acfa37ac834fea42c05b. Tests/runtime not executed. Continue scanning CLI and repository syntax defects; restore full compile and test collection before extending features.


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


## Ripresa operativa — 26 novembre 2026 (A-180)
- Forecast analytics ampliati con rollup per instrument/timeframe, includendo record count, coverage outcome, condizione campionata, status e indeterminate.
- Il grouping mantiene separate le coppie mercato/timeframe. I valori fraction null sono espliciti quando non c'è sample.
- Commit: runtime 731abb810fa06c347f9092a34f383b36a3cb9299; test 0fffe11642fd9633af54e3bb18e87984d3c23044.
- Test aggiunti ma non eseguiti; readback statico.
- Continuare con implementazione concreta e integrazione, batch multi-stream; evitare audit laterali ripetitivi.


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


## Handoff — A-185 bridge
Implementato il congelamento forecast da Market Review eleggibile e template esplicito, con writer immutabile già esistente. Comando: `miat freeze-review-forecast --review <review.json> --template <template.json>`. Il flusso richiede coverage pulita, assessment-ready e uno scenario ACTIVE. Prossimo sprint: collegare output del review snapshot a template validation/registry, outcome evaluator e pipeline causale; consolidare CLI e test execution su Windows. Non abilitare ordini live.


## Handoff — A-186
Batch outcome evaluation collegato al Forecast Ledger: jobs JSON con forecast_id, CSV locale e cutoff valutazione. Comando `miat evaluate-outcome-batch --jobs jobs.json`. Job isolati, outcome append-only, nessuna acquisition o execution. Prossimo: pipeline orchestrator con template registry, review → freeze → outcome e rollup, causal archive checks e integrazione Windows/MT5 read-only. Test ancora da eseguire localmente.


## Handoff — A-187
Pipeline orchestrator locale per freeze-review/template, outcome batch da CSV, lifecycle inventory e analytics; report hash/id, CLI `run-forecast-pipeline --config`. Test non eseguiti; prima validazione end-to-end Windows e audit input path/idempotency. No live execution.


## Handoff — A-188
Template Registry versionato con validation/resolve per instrument/timeframe. Orchestrator ora risolve template_id da registry, richiede scenario_id esplicito, e skip outcome job non maturi. Static readback/test runtime da completare; non eseguire live.


## Handoff A-189
Run-state persistence primitive added (state hash, config fingerprint, checkpoints, atomic snapshot, explicit resume identity). Not wired into orchestrator/CLI yet. Tests authored, not executed. Next: integrate checkpoints/resume into A-187 orchestration, make freeze/outcome job handling idempotent, expose run ID/state path in CLI, then end-to-end Windows execution and failure-recovery validation. No live trading.

## Handoff A-190
Checkpoint/resume wired into forecast orchestrator: phase checkpoints per freeze/outcome, cached completed non-failed jobs and retry of FAILED entries, identity/config fingerprint enforcement, CLI resume/run ID/state path. Tests authored, NOT EXECUTED. Next focus: static review for idempotency and state edge cases, end-to-end runtime on Windows, recovery tests at interruption points and durable report persistence. Local state only, no concurrency support, no live execution.

## Handoff A-191
Pipeline report now includes provenance manifest automatically hashing config, review files, template files, registry and outcome bars CSV (plus explicit provenance inputs). Helper records SHA256, size and missing status. A-190 escaped-newline defect in orchestrator cache function was repaired during static review. Tests not executed; next priority inspect full diffs, compile/test locally and add provenance/report persistence and recovery fault tests.

## A-192 Handoff
Provenance manifest verification now checks canonical hash and optionally current hashes for config/input files. Tests authored but unexecuted. Next: wire CLI manifest verifier, improve checkpoint atomic durability and run state locking, then verify resume semantics against interrupted ledger writes and local runtime.

## A-193 handoff
Checkpoint persistence strengthened with unique temporary snapshot, fsync and best-effort directory fsync. Still no concurrent-writer locking. Test authored but unexecuted. Next: add run-state locking, CLI provenance verification, recovery/fault injection and runtime validation.

## Handoff A-194
CLI per verificare provenance manifest: `miat verify-pipeline-provenance --manifest manifest.json`; controlla manifest hash e hashes attuali config/input, `--skip-files` solo self-integrity. Exit codes 0/2/1. Tests authored NOT EXECUTED. Prossimo: run-state lock cross-platform, idempotency ledger/checkpoint crash window, fault-injection e poi ri-convergere sul runtime market review da archivi MT5; non live.


## Handoff A-195
Run locking integrato nell'orchestrator: lock esclusivo locale per state file, fail-fast collisione, PID/timestamp diagnostico, stale lock manuale. Test authored non eseguiti. Prossimo audit: crash window outcome append vs checkpoint, fault injection e recovery; verificare lock cross-platform e spostare priorità su data/market intelligence capabilities.


## Handoff A-195
Aggiunto lock advisory cross-platform attorno alle singole mutazioni state create/resume/checkpoint. Timeout e test authored non eseguito. NON blocca concurrent pipeline job per tutta la durata run: next critical tasks run-level lease/ownership, dedup/idempotency outcome append in crash window, fault injection. Test runtime Windows ancora pendenti.


## Handoff A-196
Fault injection test simulates fsync failure before atomic replace and asserts previous state snapshot intact. Not executed; no kill/power-loss/Windows runtime validation. Next investigate concurrency run-level ownership and expand causal data/instrument workflow.


## Handoff A-197
Forecast pipeline resume fix: `SKIPPED_NOT_MATURE` outcomes non sono più cacheati come completed e possono essere rivalutati dopo maturazione; failures retryable. Test authored NOT EXECUTED, doc 130. Continuare con audit recovery/idempotency e integrare capability intelligence end-to-end, mantenendo execution disabilitata.


## Handoff A-198
Lifecycle report ora esclude outcome con `evaluated_at` successivo al cutoff `as_of`, proteggendo la vista storica da future outcome leakage. Test aggiunto (non eseguito); docs 131. Continuare audit causalità nei report analytics e persistenza report/recovery pipeline.


## Handoff A-199
Quality analytics ora cutoff-aware: filtrano outcome successivi ad `as_of` e orchestrator propaga cutoff. Test non eseguito; doc 132. Prossimo: crash consistency/report persistence, run state finalization/resume, pipeline reconciliation e ampliamento intelligence.


## Handoff — A-200
A-200 replaces run-lock marker files with a persistent cross-platform OS lock held around full orchestration. POSIX flock and Windows msvcrt are used; stale PID reclaim is removed from ownership semantics, lock file is never unlinked. Test cases authored but not executed. Local Windows runtime remains unverified. Next prioritize ledger replay/idempotency and reconciliation, with implementation/test work rather than handoff-document expansion.


## Current continuity — practical feature/scenario tranche
A-200 OS locking, quantitative features expansion and Scenario Engine are published. New features include next-observed-bar availability metadata and candle/range/volume descriptors; scenario builder validates evidence cutoff, trigger, invalidation, explicit expiry and competing hypotheses. Test code authored but not run. No Windows/runtime verification. Prioritize practical integrations next: market-state evidence assembly into scenario sets, reconciliation ledger, and risk/no-trade decision contract; avoid documentation-only work.


## Continuity — deterministic risk / no-trade primitives
Risk calculator and fail-closed no-trade gate now published, with regression test code and documentation. No test execution. These are foundations only; portfolio-level risk, broker contract metadata, account-currency conversion, spread calculations, scenario integration, threshold calibration and actual data adapters remain unfinished. Do not enable execution.


## Ledger reconciliation
A read-only reconciliation tool for forecast/outcome ledger files is published; integrity, normalization, outcome directory orphaning and absent outcome detection are included. Scope is limited to this ledger only; state/checkpoint/cache/manifest reconciliation remains. Tests written but not run.


## Stato aggiornato — 26 novembre 2026 (A-221/A-222)
- A-221 lifecycle controller: serializzazione inter-process sul controller state file e SHA-256 seal per checkpoint/resume; test di tampering scritto. Test non eseguiti.
- A-222 forecast orchestrator: report integrato con reconciliation Decision Memory↔Forecast Ledger; test del report aggiornato. Test non eseguiti.
- Commit runtime A-221: e50f73a9890128dee322141d04f6c1e69b62d9e0. A-222: 6cc69d7efa377c98c245c271d9fa18e098a1941b.
- Continuare direttamente sviluppo e integrazione runtime; il precedente handoff che prescriveva blocco runtime/gate è storico e non va interpretato come impedimento a continuare sulle aree già autorizzate. Il gate pre-adapter metodologico resta comunque non chiuso.
- Prossimo obiettivo: validare call-sites/contratti di pipeline, controlli maturità, stato/checkpoint, report e risk bridge; aumentare test deterministici e copertura, senza eseguirli finché l'utente non richiede verifica.


## Checkpoint operativo — A-223/A-224 (26 novembre 2026)
- A-223 risolto: pipeline forecast import e reconciliation wiring riparati; il report ora materializza la reconciliation prima di comporre l'output.
- A-224: resume lifecycle-controller verifica seal SHA-256 persisted prima di accettare state; tampering/malformed seal viene rifiutato.
- Commit: A-223 `5cf3fde175f8b6025fdcd3b7b6b15ff76e86fd41`; A-224 `b9c81c2ab8888009e58520047b8c8320d1afee77`; register `2fb395fbe4c4a1ced257587db39daf1f15f148a7`.
- NON eseguire/claim pytest, compileall o Windows runtime in assenza di ambiente verificato. Restano gate metodologici pre-adapter, causality tests, end-to-end data, risk bridge e broker execution (non autorizzata).


## A-225 — Lifecycle controller persisted job validation (26 November 2026)
- Resume now fail-closed validates persisted job records: allowed status set, non-empty unique forecast IDs, valid non-negative integer index (bool rejected).
- Regression tests cover duplicate IDs, unknown status, and boolean index. Tests have not been executed in this environment.
- Runtime commit: `3832b8645709ddbb974b2f45a847c4d8a6eb095d`; test commit: `74c06a00017bad3bb6e0f18e931c83591ff15dc6`; register commit `981fbdae02d2b1589f834c6d57c933d9f87af96`.
- Continue forward with substantive integration work, avoiding repetitive audits of this area unless new defects arise.


## A-226 — Pipeline checkpoint details validation
- Checkpoint payload `details` is validated before state mutation; only `None` maps to an empty object. Falsy malformed payloads are rejected instead of silently normalized.
- Added regression ensuring rejection leaves snapshot hash/checkpoints unchanged. Test not executed.
- Runtime commit `261500f62526b99617d0ebb78602a737b5e96751`; test commit `02f38342eb5e6eb4c0ba09b45e937bc4dc3603d7`; register `d38b361d8712ce536de9dc1969dc6249121cdbaa`.


## A-227 — Pipeline checkpoint state validation (26 novembre 2026)
- Checkpoint read validation strengthened: reject blank phase, missing/invalid timestamp, timezone-naive timestamp, and malformed details payload, even if snapshot integrity hash is recomputed.
- Added two regression tests. Not executed in this environment.
- Runtime `a2a912d294633098ab223752d43a2dbf228117e6`; tests `1c4d8973caa96015eb40dc05be04f03c9b416c37`.
- Continue prioritizing feature completion and runtime integration over documentation/audit loops; docs update records this batch only.


## A-228 — Outcome batch job isolation
- Per-job isolation broadened to unexpected parser/evaluator exceptions so one failing job no longer aborts the batch; subsequent jobs remain processable.
- Added RuntimeError regression. Test not executed.
- Runtime commit `475f7e7ebd996c8b511bbfa63df150987a0413a2`; tests `b23309a0507bdb4852820563fbb809c1a176fd57`.


## A-229/A-230 — Risk review integration
- Implemented portfolio count/symbol-volume gate against complete/fresh exposure snapshots and integrated candidate sizing into one review-only envelope.
- Fail closed on incomplete exposure or sizing; never authorizes execution. Test files authored, NOT RUN.
- Runtime/test commit pairs A-229 `9b50cdafef95b366c624e10e5e5e1dd7507281e8` / `2521796d7795dc3f4fba638c11856e5f913ab37d`; A-230 `7f5e8434ec43d00ddd7d4c1081f7727222115fc7` / `6f562811ad0c244f6a2ff6c5371785a8f658bf74`.
- Remaining portfolio limits and live broker validation explicitly not implemented.


## A-231 — Portfolio position data integrity
- Portfolio gate additionally requires existing positions to have declared stop-loss SET by default and validates position record completeness and positive Decimal volume.
- Regression tests and fixture update authored, not run. Runtime `5a080e6e9cb2c8f4d241a29d04f11bbea4ef44a9`; tests `40d6e23a80e1cad1c526bb36ed20341ebb07f433`; fixture `bfd0832874b2fdd31679e286fffeb700c86b97ff`.


## Handoff A-232
Portfolio exposure guard additional consistency protections: declared count mismatch, duplicate position tickets, malformed symbols and normalized symbol aggregation. Tests authored, not executed. Continue with meaningful Risk Engine integration (account-level limits, aggregate monetary risk only where validated position risk inputs exist, fail closed), then join the review/decision flow; execution remains disabled.


## Handoff A-233
Portfolio gate malformed-value hardening (nonfinite candidate/policy/position volumes and unhashable tickets) added. Tests authored, not run. Proceed toward wider integrated risk and decision review workflows; avoid execution claims.

## Handoff A-234/A-235
Review-only hash-linked JSON audit ledger introduced, with verified chain, idempotent append, timestamp validation and tamper detection; candidate risk pipeline supports optional audit persistence. Regression tests authored but not run. No live execution or authorization is enabled.

## Handoff A-236
Risk audit reader now validates record sequence types, review IDs, timestamps, envelopes and envelope hashes in addition to the hash chain; tests authored, not run.

## A-237 — Handoff (26 novembre 2026)
Static defect fixed: candidate risk pipeline audit append was unreachable due to an early return. Optional audit persistence now attaches audit_record before final return. Existing regression test targets it; tests not executed. Continue implementing connected review/risk workflows; local execution remains unverified and execution authority remains false.


## A-238 — Handoff runtime status guide
Added docs/50_STATO_OPERATIVO_RUNTIME.md and linked it from README. It explicitly separates implemented code, input/config-dependent capabilities, runtime-unverified status and non-operational autonomous/execution flows. Use this to orient the user; continue substantive integrated development and Windows validation preparation, not repetitive audits. Tests remain unexecuted here.


## A-239 — Market Review archive aggregation
Added `market_review_aggregate.py`, CLI command `market-review-aggregate`, and tests. Aggregates archived review classification/coverage/scenario state counts, chronologically selects latest, reports malformed records and optional limit/output. Descriptive only; no predictive inference. Tests authored, NOT EXECUTED. Continue connected integration work.


## A-240 — Portfolio guard aggregate volume cap
Added optional `max_total_open_volume` to portfolio exposure policy; reports existing and post-candidate aggregate volume and blocks over-limit or malformed cap. Existing policies remain compatible when omitted. Tests authored, NOT EXECUTED. Lot volume cap is not a substitute for monetary/correlation/margin risk.


## Handoff A-241
Portfolio guard aggiornata: validation-first aggregation; invalid Decimal volume (non-finite/<=0) blocca e invalida i rollup, evitando totali parziali. Regression test added, NOT EXECUTED. Next batch deve avanzare verso risk review inputs monetari/account snapshot contract oppure integrazione risk/no-trade; no repetitive audits and no execution enablement.


## Handoff A-242
Account-state margin guard added and optionally wired into candidate-risk review. Checks validated/fresh account snapshots, margin usage fraction/equity, free-margin floor, and optional margin-level floor. Fail-closed when configured. Test authored NOT EXECUTED. Next build next connected risk capability (daily-loss/session baseline or projected margin contract, with explicit provenance), not repetitive review; execution remains disabled.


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


## A-246/A-247 — Risk reference ledger e pipeline hookup (26 novembre 2026)
- Nuovo `risk_reference_store.py`: persistenza append-only integrity-linked baseline/HWM; daily baseline una volta per UTC account-date; HWM aumenta soltanto, verifica chronological consistency e tampering fail-closed.
- Pipeline opzionale `risk_reference_store_path` carica i reference quando configurati; `capture_daily_baseline_if_missing` è opt-in, per non fissare automaticamente una baseline su un primo snapshot potenzialmente inappropriato. Drawdown usa HWM persistente aggiornato con snapshot account corrente.
- Tests authored NOT EXECUTED. Runtime/local Windows non verificato.
- Commits: store 290e66816f2258bc3ff0b0a44fe92559176d38b; tests 4880b37a1e6fe209984a0936222562bfbc4a6bac; pipeline 353abd7deefc2ca0ea89b19d16e5f75cdebf3b05.
- Limiti: UTC rollover non broker session, no multiprocess lock, nessuna execution authorization.


## A-248 — Pipeline fail-closed defect repair
- Repaired malformed escaped-newline source in candidate risk pipeline.
- Reference-store integrity/read errors now force BLOCKED rather than merely being reported.
- Added corrupt-reference-ledger regression test (not executed).
- Commits: runtime 1cf6b681c3db8b6d8df3e4919c762f7eabf4ec44; test 07e2db03368c760eb28d9a4758e635aa8531bf3f.
- Runtime and Windows validation remain unverified; execution_authorized remains false.


## A-249 — Transaction cost review guard (26 novembre 2026)
- Nuovo `transaction_cost_risk_guard.py`: policy per spread massimo esplicito, quote quality/freshness fail-closed, spread non negativo e slippage allowance esplicita (non presentata come forecast).
- Integrato opzionalmente in `candidate_risk_pipeline.py`; quote snapshot/policy mancanti o invalidi bloccano quando guard configurato. Nessuna execution authorization.
- Test authored per breach spread, stale/partial quote e policy disabilitata; NOT EXECUTED.
- Commit guard `50b58494c056924eb2f6722695eec117d46ee735`; pipeline final repair/integration `f0299c8c0504ff8b3e979694f5a5308ae0974227`; test `fe4ca869896cfdf0667dacfbc323745a5e9faf10`.
- Limite: slippage allowance non viene calcolata da dati storici né applicata a fill; manca quote adapter runtime e test execution.


## A-250 — Correlation concentration review framework (26 novembre 2026)
- Added standalone deterministic Pearson correlation review for explicit per-symbol stop-risk amount and equal-length return observations. Absolute-correlation threshold flags both positive and negative correlated pairs and exposes pair combined stop risk.
- Fail-closed for missing/invalid data, mismatched lengths, insufficient sample and undefined correlation. No execution authorization.
- Tests authored, NOT EXECUTED. Runtime and point-in-time provenance of the return series remain unvalidated.
- Next: integrate via a typed point-in-time return-data contract and pipeline policy only after timestamp alignment, freshness, source lineage and observation window checks are implemented; then projected margin or circuit-breaker capability.


## A-251 — Correlation point-in-time contract and pipeline hookup
- Typed contract and optional candidate pipeline integration implemented. Validates provenance, freshness/quality, snapshot age, timezone-aware timestamps, strictly ordered/aligned series, and decision-time cutoff.
- Explicit correlation policy configured -> review blocks unless status is NO_HIGH_CORRELATION_PAIRS. This is a fail-closed review, not an execution control; input stop-risk values remain caller-supplied and externally validated.
- Regression tests authored (valid/aligned, future observations, timestamp mismatch, stale/partial) but NOT EXECUTED.
- Next: independent aggregate monetary-risk accounting, projected margin contract and circuit-breaker state machine; runtime verification still needed.


## A-252 — Circuit breaker review framework
- Standalone deterministic review state machine implemented: OPEN/CLOSED, explicit trigger reason codes, sticky OPEN state and explicit manual reset semantics. Fail-safe on invalid state. Tests authored NOT EXECUTED.
- Not wired to live execution (execution remains disabled); persistence, operator workflow and event source still pending.


## A-253 — Return-window freshness correction
- Correlation contract now checks recency of latest aligned return observation relative to decision time, preventing an envelope marked fresh from masking a stale return window. Regression test authored NOT EXECUTED.


## A-254 — Circuit breaker pipeline integration
- Pipeline now consumes explicit circuit-breaker event codes/state/reset inputs and emits breaker assessment; OPEN forces BLOCKED. Events are caller supplied, no automatic inference or persistent state management. Tests NOT EXECUTED.


## A-255 — Aggregate stop-defined monetary risk
- New aggregate stop-risk calculator and optional candidate pipeline integration. Explicit metadata map required; existing positions use stop distance/tick-loss value/volume; candidate uses sizing estimate. Metadata must be valid/fresh and tick value unit/currency match account currency.
- Fail-closed on incomplete position coverage, missing stops, invalid side, unverified conversion. FX conversion not implemented. Tests NOT EXECUTED; integration/runtime unverified.


## A-256 — Projected margin review
- Review-only module accepts broker-derived candidate margin requirement and explicit basis label, validates current account state, calculates projected used/free margin and margin-level estimate; configurable minimum free margin and margin-level thresholds.
- No broker margin calculator or MT5 runtime adapter; candidate requirement caller-supplied. Tests NOT EXECUTED.


## A-257 — Circuit-breaker state persistence
- Append-only JSONL persistence implemented with checksum, sequence, UTC stamp, reasons and manual reset reference; missing/corrupt state fail-safe OPEN. CLOSED entries require operator reference. Tests NOT EXECUTED.
- No locking across processes, fsync guarantee, event source or operator auth; recovery procedure and pipeline integration remain pending.


## A-258 — Pipeline source syntax repair
- Source review detected escaped newline tokens in pipeline function source after sequential updates; repaired line formatting. Read-back confirms actual line breaks in returned source, but compile/test execution unavailable and not claimed.


## A-259 — Existing position risk mark correction
- Existing-position stop-defined risk now uses current mark to stop distance, not open-entry to stop. Fixture/test updated; NOT EXECUTED. This still excludes gap risk, commissions, conversion and stop-fill uncertainty.


## A-260 — Pipeline reads persisted circuit-breaker state
- Optional ledger path now reads validated persisted state into breaker evaluation; missing/corrupt ledger forces fail-safe OPEN. No auto-write/reset; operator workflow remains external. Tests NOT EXECUTED.


## A-261 — Breaker integration correction
- Verified actual pipeline source and found persisted-state integration absent plus `circuit_breaker_store_state` referenced without initialization. Corrected read flow and added regression tests; NOT EXECUTED.


## A-262 — Ledger integrity strengthened
- Reader validates all append-only records, sequence, checksums, schema and timestamps. Any invalid historical entry fails safe OPEN. Tests NOT EXECUTED.


## A-263 — Integration insertion verified at source level
- Corrected patch placement after detecting the previous write did not alter actual function source. Persisted breaker read/state initialization now inserted in exact source block. Static verification only, tests NOT EXECUTED.


## A-264 — Unified risk review summary
- Output now contains `risk_review_summary` with per-component status, blocked-component list and configured optional controls. Tests NOT EXECUTED; runtime verified no.


## Handoff A-265
Unified reason-code normalization has been added to the risk review summary, retaining unknown codes as warning diagnostics and stable ordering. Continue expanding registry coverage and integration testing. Tests NOT EXECUTED; runtime validation unavailable; no live execution.

## Handoff A-266/A-268/A-269
Added three standalone risk foundations: configuration profile validation, currency exposure FX conversion with explicit provenance/freshness, and broker metadata contract validation. These are not yet integrated into the candidate-risk pipeline or fed by live broker/provider adapters. Tests authored, NOT EXECUTED. Continue wiring carefully and add integration tests; no live execution.

### Handoff A-270
Edge-case regression tests now cover inverse FX conversion and snapshot provenance, future/nonpositive FX rates, non-integral broker volume grid and incomplete broker identity. These tests remain unexecuted. The new FX and broker contract modules are still standalone and not wired into candidate-risk assessment.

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


## A-273 — 26 novembre 2026
Pipeline risk review rafforzata: FX exposure e snapshot devono essere forniti in coppia; input incompleti o eccezioni dei validator FX/Broker producono BLOCKED (fail-closed), reason codes registrati e test di integrazione aggiunto. Test non eseguiti. Continuare verso un contratto esplicito tra candidate risk review e decision-record handoff; live execution resta disabilitata.

## A-274 — Decision Memory Risk Review Bridge
Nuovo builder validated per trasformare Risk Review in record Decision Memory: blocchi determinano DEFER/BLOCKED; review PASS determina TRADE_CANDIDATE/ASSESSED, sempre con authorization NOT_REQUESTED e execution non effettuata. Payload review referenziato con SHA-256. Test aggiunti ma non eseguiti. Non persiste automaticamente: append-only storage resta caller responsibility.

## A-275 — Persisted Risk Review Decision Bridge
Aggiunta chiamata guarded che genera decision record, lo valida, persiste tramite storage append-only/immutability helper e rilegge il record per confermare persistenza. Test read-back authored, not executed. Il risk-review payload completo non è archiviato da questo helper: mantiene fingerprint/summary, il payload source deve essere archiviato dal caller.

## A-276 — Risk-review source payload retention
Decision Memory Risk Review bridge conserva ora il payload risk originale integralmente nel record immutabile, insieme a fingerprint/ref e summary, e il test controlla read-back. Test non eseguiti. In prossimi batch: verifica test/runtime, linkage causale Scenario/Forecast e integrazione orchestrator senza execution.


## A-277 — Fail-closed bridge classification
Bridge classification rafforzata: il PASS non è inferito dall'assenza di BLOCKED, richiede classificazione esplicita coerente, flags review-only e envelope VALID_REVIEW_ENVELOPE. Envelope invalido/assente -> DEFER/BLOCKED. Test authored, not executed; source read-back in verifica.


## A-278 — Forecast/scenario referential integrity
Decision Memory ora richiede exact-match tra forecast.scenario.scenario_id e decision.scenario_refs quando il forecast espone uno scenario ID. Regression test authored, not executed. Continuare a verificare coerenza tra scenari, forecasts e decision records e poi orchestration/replay integration.


## A-279 — Reconciliation integrity
Decision/Forecast reconciliation detects duplicate forecast references and scenario linkage mismatches; duplicate refs are reported rather than double-counted. Regression test added, not executed. Next: test deeper reconciliation invariants, strengthen aggregate report semantics and integration points.


## A-280 — Forecast maturity inventory
Reconciliation aggiunge inventory forecast lifecycle con as_of opzionale timezone-aware: awaiting maturity, matured without outcome, matured with outcome o outcome recorded. Count matured_unevaluated e test aggiunti; not executed. Non usa outcome successivi al cutoff né muta ledger.


## A-281 — Lifecycle aggregation
Reconciliation report ora include lifecycle_counts per i quattro stati e riutilizza outcome cache per forecast durante il report. Test aggregate authored; NOT EXECUTED.


## A-282 — Reconciliation cutoff semantics
Reconciliation as_of now filters decisions/forecast inventory, classifies future-issued forecasts NOT_YET_ISSUED, and only counts outcomes evaluated by cutoff. Test added; NOT EXECUTED. Keep further work on lifecycle/causal consistency and integrated evaluation.


## A-283 — Report aggregation
Reconciliation now exposes issue_counts by anomaly and instrument_summary (decision, linked and missing links) for operational triage. Tests added/read-back, NOT EXECUTED.


## A-284 — Decision Lifecycle Manager
Nuovo modulo `decision_lifecycle_manager.py`: store SQLite append-only per eventi lifecycle, projection versionata, DEFER/REVISE/CANCEL/CLOSE e hash-chain verificabile, strict timestamp e optimistic concurrency. Eventi separati dal Decision Memory immutable. Test authored, NOT EXECUTED; runtime locale non verificato.

## A-285/A-286 — Scenario Evolution & Forecast Evaluation
Added `scenario_evolution_tracker.py` and `forecast_evaluation_engine.py` with associated tests. Scenario events are append-only and hash-chained. Evaluation report enforces forecast issuance and outcome evaluated-at cutoff, keeps unresolved/no-outcome cohorts explicit and is descriptive only. Tests written but NOT EXECUTED; live execution disabled.

## Ripresa — A-287/A-291 (26 novembre 2026)
Sono stati pubblicati 5 nuovi moduli review-only e test associati: Decision/Risk Control; Operational Integrity Audit read-only; Decision Orchestration; Scenario/Forecast Consistency; Operational Readiness. Tutti dichiarano execution_authorized=false e live_trading_ready=false.

**Verifica obbligatoria successiva:** eseguire localmente pytest e audit statico, risolvere errori; controllare interfacce e integrazione orchestration con pipeline/CLI solo dopo test. Nessun test è dichiarato eseguito. Non attivare adapter gated, ordini, paper/live senza procedure previste.

Commit: decision_risk_control acea979; test 7e458d5; operational_integrity_audit 44e2bf6; test e21d1f5; orchestration 2e05b02; test 6c29e8a; consistency 425546c; test 647c9c6; readiness 8f4a29f; test 952c695.


## Follow-up integration work — Unified Review & Recovery Audit
Aggiunti Unified Intelligence Review Pipeline e Recovery Checkpoint Audit. Review pipeline compone consistency, gates e integrity e produce report hash immutabile, con JSON bundle entrypoint. Checkpoint audit legge e verifica state files senza riparare o riprendere. Test authored but not run. Successivo: execution locale, schema/test hardening e integrazione CLI/runtime esistente.


### Hardening follow-up
Unified review pipeline ora considera tutti i forecast references per decisione, tenta di risolvere lo scenario dal forecast rispetto agli scenario_refs dichiarati, e persistence report hash con created/idempotency corretti. Tests aggiornati; ancora da eseguire localmente.


### CLI & CI handoff
CLI review pipeline e checkpoint audit esposte via `miat unified-review` e `miat audit-recovery-checkpoints`. GitHub Actions workflow added for pytest/Ruff, awaiting actual run. Static hardening and tests for malformed decision timestamp, forecast/scenario link mismatch and valid checkpoint added. Local runtime tests still unverified.


## 2026-11-26 — Pipeline review hardening checkpoint
- Pipeline unificato reso fail-closed sul link scenario forecast: richiede link esplicito, scenario presente e scenario dichiarato dalla decisione. Non usa più scenario_refs[0] come fallback.
- Duplicate decision IDs bloccano; input operativi malformati vengono rifiutati.
- Test nuovi: forecast senza link scenario, decision IDs duplicati, scenario non dichiarato dalla decisione.
- Commit: pipeline b982b2749856c142f4d9dbfe789fb10a40efe351; test 56cafbe2310e98446281c0fdcd5aa8ddbbea947b.
- Test runtime non eseguiti. Live trading e submission ordini restano disabilitati.
- Prossimo passo obbligatorio: eseguire pytest e Ruff in ambiente locale, non dichiarare readiness senza evidenza runtime.


### Nuovo hardening — 26 novembre
- Un audit operativo vuoto non è più un PASS vacuo: stato UNKNOWN e review bloccata quando non sono forniti path/database/hash controllabili.
- Test modificati e aggiunti per questo comportamento. Commit c716df582ddcce7f935eba909d7022166c403c3f e 8d48d57eed8a4a526e60187ac661d58067b7819b.
- Non eseguire o dichiarare pytest verificato finché non eseguito nel runtime locale.


## 2026-11-26 — Continuazione lavoro in corso
- GitHub Actions CI workflow rimosso per rispettare policy test solo locale. Non eseguire test via GitHub.
- Fix statico sintassi del unified review pipeline pubblicato: f96e83a0571edddba5577197062d62446443bc08; non runtime verified.
- Runner locale `python -m market_intelligence.local_validation` creato: compileall, import smoke, CLI help, pytest, Ruff e report JSON locale. Commit d90e5a0d01d40ed9259b4cc5828f4690aeb71faa.
- Shadow validation gate e test creati (e50d1c3b8473afc02f4b2276a6931bb58ae5787e; test 25fb4cb23b614430d1441fda0308afca847b603c). Review gate non concede live.
- Recovery audit su input vuoto ora UNKNOWN, test aggiunto (07c38215da1432c92325fe3329be4cc5dc48902c; 040c3c5419380107091fde58a7de1e60dd165e4c).
- Non dichiarare tests passati: nessuna esecuzione.
- Prossimo passo: clone/checkout locale su Windows, eseguire il runner locale; risolvere failures, quindi integrare data pipeline/replay e shadow monitoring con prove reali e frozen cutoffs.


## Continuazione 26-11-2026 — CLI local-validation
- Registrato `miat local-validate`; runner parsing risolto per invocation standalone e subcommand.
- Commit CLI: 53bfba8611889193e045cdb634be43669b084f3c; runner cf3f1d8ecc898991a0beeb5df20aeacfea17ffa8; fix parse 5a12ba27157ba58ecd99bb63ae61d55069b023aa; test 4291f51a6105fed39d21c805e4524e5a58db5d69.
- Gate shadow validazione bounds: bd82470e25adc09d105ae1d1bf9c32f0bf46499a; boundary test 6ec6e93d82b62f5746b96a65d73394df683cf6f4.
- Nessuna verifica runtime effettuata.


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


## Stato operativo — 26 novembre 2026 (A-298)
Il bridge unificato e i workflow MT5/offline Parquet sono stati sottoposti a controllo statico dei contratti. Corrette incongruenze di API, wiring del review, cutoff UTC, path symbol-safe e controlli collisione snapshot. Documento: `docs/44_INTEGRATION_CONTRACT_AUDIT_A298.md`. Non dichiarare runtime funzionante: test non eseguiti, nessuna GitHub Actions/CI, nessuna verifica MT5 o backtest. Prossimo focus: consolidare un manifesto di lineage per collegare hash di input raw, context, scenario e report, poi un comando locale unico di review. Execution disabilitata.


## A-299 — Lineage checkpoint (26 novembre 2026)
Nuovo `artifact_lineage.py`: manifest canonicalizzato/hashato che lega ID artifact, ruoli, percorsi, hash dei file, schema, timestamp e parent IDs; verifica file e hash. Test scritti ma non eseguiti. Il manifest non è ancora emesso automaticamente dai workflow; prossima attività integrarlo nella review end-to-end. Documento `docs/45_ARTIFACT_LINEAGE_MANIFEST_A299.md`. Nessun test GitHub/local, CI, runtime o live trading.


## A-300 — Market thesis synthesis (26 novembre 2026)
Prima layer cognitiva deterministica aggiunta: `market_thesis_synthesis.py` sintetizza stati timeframe causali, bias, conflitti, evidenze, lacune e scenario refs. Test/documentazione aggiunti ma non eseguiti. Non è forecast probabilistico calibrato e non integra ancora macro/news/intermarket/positioning/metodologie. Documento `docs/46_MARKET_THESIS_SYNTHESIS_A300.md`. Prossimo: collegare input multi-domain/evidence graph e forecasting probabilistico senza vendere questa sintesi come previsione.


## A-301 — Ripresa operativa: spostare l'attenzione sul bot
A-301 implementa `hypothesis_reasoning.py`: compara ipotesi definite esplicitamente usando evidenze causalmente disponibili, separa supporto/contraddizione/lacune e mantiene i riferimenti ai nodi. Non produce probabilità né seleziona automaticamente una tesi. Test aggiunti, NON eseguiti.

**Priorità immediate (codice/integration):**
1. Collegare il reasoning alle review effettive, senza pipeline isolate.
2. Collegare macro/intermarket/positioning/news e metodologia a evidenza versionata e freshness.
3. Forecast quantitativi per horizon con target definiti e calibration/outcome scoring: niente probabilità arbitrarie.
4. Market outlook aggregato e report operativo leggibile, con alternative e invalidazione.
5. Shadow/paper loop, risk gate deterministico, metriche e recovery; execution live resta off.


## A-302/A-303 — Priorità sviluppo diretta
- Review ora può integrare reasoning ipotesi (optional param) in output/fingerprint.
- Forecast record builder collega scenario congelato al forecast ledger e richiede horizon/evaluation rule espliciti; test non eseguiti.
- Proseguire subito con un orchestratore locale che acquisisca offline snapshot, produca review/reasoning, forecast draft controllati e valutazione ledger; integrare lineage, evitare doc-only milestone; execution live OFF.


## A-302 — Market Outlook Engine
Creato outlook per orizzonti con evidenze per timeframe, condizioni di monitoraggio e invalidazione. Non inventa probabilità, target, entry o sizing; evidenza mancante = UNKNOWN. Test scritto non eseguito. Prossimo: rendere l'outlook parte del workflow operativo locale e collegare forecast/outcome.


## A-303 — Unified Cognition Workflow
Composizione review+thesis+outlook opzionale in singolo workflow read-only. Evitato deliberatamente passaggio di bundle scenario con schema non verificato alla thesis. Test non eseguiti; schema runtime ancora da validare. Prossimo: workflow locale end-to-end, output persistito e forecast ledger loop.


## A-302 — Ciclo offline componibile
Nuovo entry point `run_offline_intelligence_cycle`: contesto -> scenario candidate -> thesis -> outlook multi-horizon -> manifest lineage. Esempio di invocazione documentato in docs/48. Richiede partitions Parquet e validazione sulla macchina locale. Test scritto/non eseguito. Prossimo batch: integrazione forecast ledger con outcome evaluator e review packet; acquisizione multi-domain, reasoner configurabile, risk/shadow loop.


## Ripresa operativa — 26 novembre 2026, A-303
Il ciclo offline è stato riparato e ora compone context, scenari, thesis, outlook, lineage e, se presente un evidence graph compatibile, Hypothesis Reasoning. Il sorgente precedente aveva newline malformate; la riparazione è pubblicata. Consultare `docs/49_A303_OFFLINE_CYCLE_REPAIR_AND_REASONING_COMPOSITION.md`.

**Limiti:** naming collection per le ipotesi default non verificato sul graph reale; il ciclo resta offline/local Parquet. Nessun test/runtime eseguito. Non fermarsi alla documentazione: proseguire collegando outcome forecast, report operativi e domini di intelligence già esistenti al ciclo, correggendo incompatibilità prima di nuovi moduli isolati.


## A-304 — Outcome review
Aggiunto evaluator read-only del forecast ledger basato su barre Parquet chiuse e regola threshold congelata: `src/market_intelligence/forecast_outcome_evaluator.py`. Produce outcome candidate con evidence ref, ma non persiste automaticamente. Test aggiunti non eseguiti. Documento `docs/50_A304_FORECAST_OUTCOME_EVALUATOR.md`. Static/runtime validation non eseguita.


## Ripresa A-305 — outcome review aggregata
Implementato `src/market_intelligence/forecast_outcome_review.py`: legge esclusivamente outcome esplicitamente persistiti, aggrega metrica threshold con denominatore, gruppi e unresolved. Non calcola PnL né score/calibrazione. Doc 51 e test contrattuali presenti (non eseguiti). Commit source `99d38dbbbab1fe10c258174c1963383208aa61ee`. Prossimo: audit integrativo dei contratti data layout e collegamento read-only al packet/CLI, poi loop shadow e risk gate. Evitare test/runtime/backtest come richiesto.

## Ripresa 27 novembre 2026 — A313 Brain Foundation
A313 amplia il ciclo offline oltre OHLC: report Global Market Context, cross-domain relationship observations con provenance/freshness, coverage dei timeframe gerarchici e un request envelope pronto per un reasoner locale, senza invocarlo. Consultare docs/58. Test authored, non eseguiti. Prossima fase prioritaria: acquisizione e monitoraggio reali, orchestrazione runtime del modello locale, domini macro/Fed, equity/intermarket, options/GEX, e costruzione dei livelli con evidenza e invalidazione; non continuare a produrre soltanto bridge.

A313 follow-up static repair: newline separator artifacts in offline-cycle integration were corrected in commit 9950345ae6fe0a71008b7d29cb5a417b5c2a7a36; runtime/tests remain unverified.


## A314/A315 — Retrospective learning-context foundations (27 novembre 2026)
Sono presenti due primitive nuove: review descrittiva degli outcome raggruppabili per methodology/timeframe e validazione di review counterfactual di sessioni non operative/metodologie alternative. Temporal cutoff fail-closed; nessun risultato futuro, mutazione di regole o tuning automatico. Test authored ma non eseguiti. Doc: `docs/314_315_RETROSPECTIVE_SKILL_REVIEW.md`.
**Priorità integrazione:** alimentare queste primitive con forecast frozen evaluations e sessioni NO-TRADE/episodic memory chiuse, includere identificativi/evidence/lineage, e poi collegare al report quotidiano senza retroattivamente alterare forecast originali. NOT_TESTABLE quando dati o rule-card mancanti.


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


**Immediate priorities:** 1) static validation and tests on repaired offline-cycle source; 2) evidence registry beyond market-state graph nodes; 3) PDF knowledge extraction/grounded rule cards; 4) populated domain ingestion feeds; 5) local Ollama integration on PC with validated JSON; 6) daily forecast freeze/review and no-trade counterfactual persistence; 7) broad runtime audit before any trading authorization.


## 2026-11-27 — A319 Methodology Rule Card Library
- Implementata `methodology_rule_card_library.py`: immutable cards con source-document hash/location, definition, conditions, invalidation, limits, data requirements, tags e review status esplicito; hash integrity, fail-closed collision e retrieval deterministico per metodologia/tags.
- Test authored (non eseguiti), doc `docs/319_METHODODOLOGY_RULE_CARD_LIBRARY.md` (filename spelling as repository path).
- Commits: library a38311a9, hash repair 214e4237, tests fb3a5a9c, doc d395c859.
- Non è ancora ingestione OCR/PDF né semantic retrieval; 86-document ingestion pipeline e review workflow restano next work.


A319 next: build PDF/OCR provenance extraction pipeline, source-page chunk indexing and review queues; ingest cards from available corpus with document hashes; integrate retrieval into offline packet and local reasoner. Keep extracted text unreviewed until explicit review status and citations are grounded.


## Handoff A320
Priorità immediate: eseguire localmente compile/import/test runner, verificare firma e contract wiring A320; installare pypdf e indicare cartella corpus, processare tutti i PDF effettivamente disponibili; OCR per queue e review manuale grounded pagina; integrare forecast frozen/episodic no-trade e feed reali. A320 extraction/retrieval è authored ma NOT runtime verified.


## Handoff A321–A324
Verificare syntax/import/test localmente: recent modules include knowledge retrieval, immutable forecast snapshot, NO-TRADE ledger, deterministic trigger monitor. Fix scenario-monitor malformed dictionary syntax committed (05837258) but test still not run. Priority: run py_compile + pytest; inspect package signatures/cycle; integrate snapshot/episode/monitor into CLI and cycle with explicit input/output contracts; next develop source-data provider adapters and causal event registry.

## Handoff A325
A325 event registry is a local provenance primitive only: no calendar feed/provider wired. Validate test/runtime; then build provider adapters and event reaction study with causal windows, aligned market data and pre/post event frozen contexts; avoid claiming causal impact absent rigorous test.

## Ripresa — 27 novembre 2026: A326–A327
- A326 normalized observation contract: provenance/time fields, finite value/OHLC checks, deterministic identity, dedup, cutoff filtering.
- A327 descriptive macro-event windows: configurable intervals and return summaries, visibility cutoff, no causal inference.
- Tests written but NOT RUN; no feed integration or local runtime validation yet.
- Next: integrate observation contract into existing provider ingestion/Parquet review without disrupting CLI; build instrument/source registry mappings and macro-event outcome persistence; then comprehensive audit, reproducible local installation, smoke-test and paper/shadow gates.


## 2026-11-27 — Static syntax audit corrections
- Static inspection found and corrected a malformed dictionary expression in `scenario_trigger_monitor.py` and a broken newline literal in `_persist` within `offline_intelligence_cycle.py`.
- Corrections published to main. They have NOT been runtime-tested; this is a targeted source-level correction, not a full validation.


## 2026-11-27 — A328–A330 checkpoint
- Source capability registry, fail-closed data readiness gate and hash-stamped decision audit packet added with tests/docs (tests NOT RUN).
- Macro-event-study cutoff now filters both observed_at and available_at against cutoff; source readback confirms patch publication, but runtime validation remains pending.
- Next: provider/Parquet integration, portfolio-risk and data coverage diagnostics, then broad static audit and local validation plan.


## 2026-11-27 — A328–A332 checkpoint
- Freshness gate, decision packet validator, portfolio budget primitive, source checklist and conflict exposer committed.
- Tests authored only; NOT RUN. These are standalone primitives, not yet integrated end-to-end or operational risk controls.
- Prioritize wiring and test execution before declaring completeness. Preserve live execution disabled.


## 2026-11-27 — Handoff A333 gate hardening
- A333 hardening dei gate standalone: freshness gate non accetta threshold mancanti/invalidi (finite/non-negative required); portfolio risk gate respinge input non finiti/boolean, frazioni oltre 1 e mappings/exposures/limiti invalidi. Schema 0.1.1.
- Test aggiunti ma NON ESEGUITI; runtime e wiring end-to-end non verificati. Documentazione: docs/333_GATE_HARDENING_FRESHNESS_PORTFOLIO_RISK.md.
- Prossima priorità: audit statico e wiring del ciclo (offline intelligence, CLI, provider/parquet review, A328–A332 gates, scenario/forecast/risk/decision archive); test locali riproducibili. Non dichiarare readiness. Mantieni live/order flags false.


## A334 — Validator hardening
- Decision Packet Validator 0.1.1: timestamp ISO timezone-aware, scenario objects, risk gate passed, probabilità finite/bounded, execution/order/live flags vietati. Test ampliati ma NON eseguiti. Doc docs/334_DECISION_PACKET_VALIDATOR_HARDENING.md.
- Prossimo blocco: wiring verificato nel ciclo decisionale; integrazione gates e pipeline end-to-end, test runtime quando checkout locale disponibile. Nessuna autorizzazione live.


## A335 — Stato e priorità di completamento
- Audit statico indicativo: fondamenta significative, ma non sistema end-to-end; stima 25–35% verso paper/shadow-ready e 0% live-ready. Non metriche di test.
- Dashboard e gap: docs/335_REAL_COMPLETION_STATUS_AND_GAP_AUDIT.md.
- Next P0: checkout/runtime baseline e test eseguibili; poi wiring read-only di acquisition/review/context/freshness/evidence/scenarios/forecast/risk/validator/archive. Evitare micro-moduli standalone.


## A336 — Offline cycle gate wiring
- Nuova helper integrata in offline_intelligence_cycle per aggregate freshness, source-quality checklist, scenario availability, lineage, packet validation e blockers.
- Risk remains NOT_ASSESSED, gate fail-closed. Test helper authored ma NON eseguiti.
- File: docs/336_OFFLINE_CYCLE_GATE_WIRING.md. Next: checkout runtime/test baseline, fixture integration, risk snapshots/control wiring e end-to-end test.


## A337 — Hardening offline gates
- Complete M15/H1/H4/D1 coverage is now required; missing TF blocker added.
- Quality pass now requires provenance/timestamp/schema/coverage.
- Malformed scenario inputs fail closed; tests expanded (still not run).
- Docs: docs/337_OFFLINE_GATE_COVERAGE_HARDENING.md. Continue with runtime baseline, real fixture execution, and downstream integration; do not create further isolated gates.


## A338 — concrete runtime hardening
- Shadow cycle now rejects naive cutoff, invalid symbol/timeframes, duplicate timeframe requests and normalizes aware cutoff to UTC before data reads.
- Portfolio risk guard rejects malformed limits/equity and position structures fail-closed, prevents invalid values reaching numeric comparisons, and emits execution flags false.
- Added focused regression tests; not run in this environment.
- Continue with wider runtime pipeline contract verification, integration fixture execution and shadow-cycle wiring. No live execution.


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


## Handoff A350
Portfolio stress simulation was hardened (schema 0.2.0): empty/invalid inputs, malformed/nonfinite exposures/shocks and duplicate scenario IDs BLOCKED; coverage gaps INCOMPLETE; full coverage PASS. Regression tests authored but NOT RUN. Continue integration contract review and local smoke-tests when runtime access exists. Live/order flags remain false.


## Handoff A351
Outcome tracker ora considera eleggibili solo future candles completamente chiuse entro cutoff, usando timeframe duration; test authored ma non eseguiti. Continuare con audit causal/data integrity e wiring, poi validazione locale. Execution live remains disabled.


## Handoff A352 — Continuity roadmap vincolante (27 novembre 2026)
Prima di qualsiasi lavoro nella nuova chat leggere `docs/352_CONTINUITY_ROADMAP_INDICATORS_REPOSITORIES_PDF_LOCAL_AI.md`. Questo documento riunisce e preserva i pilastri spesso persi nella continuità:
- il wiring e il completamento end-to-end del sistema/shadow;
- i tre indicatori Trend Surfer Pro 8.6, AMD, Contrarian Level Strength PRO v20 FIX;
- le repository di riferimento da usare selettivamente come ricerca applicativa e benchmark;
- gli 86 PDF, ingestion/OCR page-aware e knowledge grounding, con AI locale (Qwen/DeepSeek/Ollama) supervisionata e senza autorità risk/execution.

**Non cambiare focus in un nuovo ciclo teorico:** integra queste priorità nel lavoro tecnico corrente, per tranche che producano codice, test e wiring. La roadmap ordina P0 runtime/wiring, P1 dati/gates, P2 adapter indicatori e parity, P3 corpus PDF, P4 AI locale, P5 replay/shadow, P6 repository benchmark, P7 installazione riproducibile. Ogni tranche deve aggiornare Registro e Handoff. Test non eseguiti vanno dichiarati esplicitamente. Nessun live trading/order submission.

Prompt di ripresa: "Riprendi dal repo `FrancescoRai/market-intelligence-adaptive-trading.`. Leggi roadmap docs/352, Registro, Handoff, status audit e file/test interessati. Mantieni tutti i pilastri strategici: end-to-end shadow system; integrazione evidence dei tre TradingView indicator (Trend Surfer Pro, AMD, Contrarian); benchmark delle repository di riferimento; ingestion/grounding degli 86 PDF e local AI. NON trasformare questo in una pausa teorica: continua la tranche concreta più prioritaria con codice, test e wiring, aggiorna Registro e Handoff, riporta commit e limiti verificati. Live execution disabilitata." 


## Handoff A353–A355 — concrete integration foundations
- Indicator contract A353 e research registry A354 sono scaffolds provider-neutral e fail-closed; leggere docs/353 e 354 prima di estendere. Il prossimo step è wiring di evidenze nel packet/graph, test fixtures reali osservabili e populazione/reference review senza bypass del gate pre-adapter.
- PDF A355 aggiunge audit contro 86 files sul manifest della pipeline già esistente; preparare workflow/CLI usage, inventory del corpus locale, OCR queue, review card e retrieval grounded. L'audit non equivale a corpus ingested/reviewed.
- Test remoti authored, NOT RUN. Continuare codice e integrazione, non altra pianificazione teorica. Live/order submission false.


## Handoff A356 — research registry populated as unreviewed inventory
`config/research_reference_registry.example.json` now inventories the research projects previously named. All entries are UNREVIEWED/licensing UNVERIFIED; unresolved URLs explicitly TO_BE_VERIFIED. No repository was adopted or code copied. Review these entries against concrete internal gaps only, preserving licensing and compatibility scrutiny.


## Handoff A357 — ripresa core runtime
Priorità immediata: proseguire wiring e verifiche sul runtime shadow end-to-end. A357 ora aggrega i gate per trigger scenario/lifecycle, forecast e Decision Memory read-back. Test regression authored, NOT RUN. Verificare staticamente il contratto di lifecycle e output forecast nei call-site, quindi proseguire con wiring della risk-review e packet completion/archive; non tornare alla tranche indicatori/repository finché core runtime workstream corrente non avanza. Nessuna order submission/live.


## Handoff A358
Il forecast engine è stato hardenizzato per selezione causale delle feature: sceglie la più recente eligible row al cutoff, non si fida dell'ordine di lista e ignora future/malformed timestamps. Test aggiunti ma NOT RUN. Continuare core: runtime packet e risk workflow integration, persistence e replay/backtest; no live.


## Handoff A358 — risk archive fail-closed
A358 corregge un difetto di stato nel workflow risk packet completion: errori di persistenza o verifica archivio dopo review positiva ora degradano esplicitamente a BLOCKED. Test regressione per entrambi i casi, authored ma NOT RUN. Commit source d70d5d15370f4a71e510af1c26a7f74bb5909d1f, tests 01c8e3d2dcb652afb801464e9668b3ebefe59056, Registro fe4eaf35ee46d70b4722bfac3de84d34121b5569. Riprendere sul core runtime/replay, cercare ulteriori failure-path e wiring disconnect; non spostare focus verso indicatori/repository.


## Handoff A359 — forecast outcome robustness
Timeframe non supportato nel forecast outcome tracker ora produce status UNSUPPORTED_TIMEFRAME senza eccezione. Regression test authored, NOT RUN. Commit source ae88b616a9bb8148dfef47a5003075ef36b22849, test 235e96f1099e620ba755254fd378e19f121e6dcf. Continuare runtime completion, outcome lifecycle e replay.


## Handoff A358 — invocazione runtime-shadow-cycle
Il ciclo runtime shadow ora ha un entrypoint CLI diretto: `miat runtime-shadow-cycle --symbol SYMBOL`, default timeframe M15,H1,H4,D1; supporta --as-of, --market-data-root e --output. Exit status distingue READY (0), review incompleta (2), invocation error (1). Test statico authored, NOT RUN. Prossimo: controllare package/entrypoint e diagnosi di readiness in esecuzione; procedere col wiring/operational diagnostics e con una suite locale riproducibile, senza ordini/live.


## Handoff — A360 repair tranche
HEAD `693c9f79dc71f1aa361d8316b79e03d9cb5e9d09`. Modificati `forecast_outcome_tracker.py`, `local_model_cli.py`, `macro_event_reaction_study.py`, `ollama_reasoner_adapter.py`, `research_reference_registry.py`. Sono state riparate sintassi chiaramente malformate e la validazione `limitations` (lista). Nessun compile/test è stato eseguito; non dichiarare baseline ripristinata. Continuare dal P0: compilazione globale, collection pytest, CLI help, altri errori audit; poi wiring runtime. No live execution.


## Handoff A361 — P0
HEAD `18a4cedd57cf4e7e4b65e84c4b9ce38db06eeb67`. Riparati `offline_intelligence_cycle.py`, `paper_trade_store.py`, `cli.py` per tre difetti sintattici evidenti. Non dichiarare compilazione/pytest passati: non eseguiti. Priorità: auditare gli altri 14 compile errors e collection errors, poi verificare `miat --help`, local-validate e runtime-shadow-cycle.


## Ripresa A362 — 27 novembre 2026

Nuovo modulo `multi_symbol_shadow_batch.py` per comporre cicli review-only per lista simboli, isolando errori e conservando hash/persistenza immutabile del report batch. Test deterministici aggiunti ma NON eseguiti. Prossimo passo concreto: wiring CLI multi-symbol, quindi compile/test baseline Windows e chiusura dei blocker reali. Non abilita ordini.


## A362 — CLI batch collegata
Comando `python -m market_intelligence runtime-shadow-batch --symbols XAUUSD,NAS100` (timeframes default M15,H1,H4,D1) ora orchestra review-only multi-symbol, salva report content-addressed e ritorna exit status 2 se uno o più cicli falliscono. Test CLI authored, NOT RUN.


A362 fix: `runtime-shadow-batch --output` è directory (non file); report salvato immutabilmente con filename hash e collision-check.


## A363
Nuovo `runtime-shadow-batch --preflight-only`: verifica disponibilità partizioni OHLC Parquet in `data/market_data/ohlc/<symbol>/<timeframe>/date=*/bars.parquet` (root effettivo dipendente dalle settings), senza avviare il ciclo. Modulo/test A363 staticamente scritti, test NOT RUN.


## A364
Wiring custom data root per batch: root OHLC contiene directory per simbolo, derivata nel preflight e ciclo; fix statico, test non eseguiti.


## A365
Preflight batch aggiornato per integrità filesystem: collisioni path, duplicati e partizioni vuote/non valide; status distinti missing/invalid; test staticamente aggiunti (non eseguiti).


## A365
Batch/preflight validation hardened: normalized duplicates, timeframe canonicalization and path-traversal rejection, callable runner validation; tests authored, execution unavailable.


## A366
Preflight batch mostra date span per timeframe (count, oldest/latest) e segnala naming partizioni anomalo. Test staticamente aggiunto, non eseguito.


## A367
Partizioni date validate come date ISO reali; date impossibili segnalate. Test aggiunto, non eseguito.


## A368
Preflight report schema 0.3.0 con status aggregato, contatori per classificazione e invalid-symbol count. Test authored, not run.


## A366
Runtime gate summary con telemetria advisory separata: scenario candidates, lifecycle, forecasts, decision memory. Nessuna autorizzazione operativa; test non eseguiti.


## A366
Scenario lifecycle engine aggiornato a 0.3.0 con deduplicazione barre, validazione close e semantics post-trigger; test aggiunti (non eseguiti).


## A367
Orchestrazione lifecycle bundle: scenario per scenario e timeframe, hash aggregato e non-esecuzione. Test non eseguiti.


## Handoff A368
A368 ha cablato evaluator lifecycle bundle nel runtime shadow cycle e packet/perception, con counters diagnostici. Timestamp invalidi vengono ignorati e conteggiati. Tests authored NOT RUN, runtime locale non verificato. Prossimo batch: audit e wiring runtime packet archive/replay e test fixture integrato; mantenere live/order false.


## Handoff A370
Forecast outcome tracker hardened to isolate invalid forward-bar timestamp records and report count. Test authored, NOT RUN. Continue auditing packet archive/runtime replay bridge and causal integrity, avoid claiming validation.


## Handoff A371
Completed follow-up telemetry: invalid timestamp skip count is visible even for successfully evaluated forecasts; assertion added. Not executed here.


## Handoff A372
Packet archive audit strengthened for identity/schema/cutoff fields and UTC-awareness, plus test coverage. NOT RUN. Next: replay/archive wiring and evaluation integrity review.


## Handoff A373
Validator contract repaired to accept supported audit packet builder shape and verify packet hash; new regression tests added, NOT RUN. Continue contract integration review.


## Handoff A374
Quantitative feature set expanded with trend/momentum/volatility measures (EMA distances, RSI, MACD, Bollinger width/%B, z-score); schema feature_version 0.3.0. Tests authored, UNRUN. Continue substantive implementation/integration, not audit-heavy.


## Handoff A375
Volume-aware features expanded: volume z-score, OBV and rolling VWAP 20 / relative price distance, with zero-volume behavior tested in authored tests (UNRUN).


---

# Handoff A411 — 28 November 2026

## Repository truth and current position
- Source of truth: `FrancescoRai/market-intelligence-adaptive-trading.`, branch `main`.
- The user referenced A387, but live `main` already contains A388–A410 (A410 is the repository-wide structural audit). This handoff supersedes the stale A375 handoff below.
- Latest milestone note: `docs/411_DECISION_RESEARCH_RUNTIME_AND_CAUSAL_SOURCE_INTEGRITY.md`.
- Read next: README, `docs/03_REGISTRO_AVANZAMENTO.md`, `docs/410_REPOSITORY_WIDE_ARCHITECTURE_AND_COMPLETION_AUDIT.md`, A411 note, and the canonical runtime modules named below.

## Work delivered in A411
- `decision_research_runtime.py` composes A396–A409 analytics (alternatives, duplicate detection, cross-timeframe consistency, stability, regime transitions, veto rollup, traceability, outcome feedback, revisions, abstention review, event overlaps, evidence degradation, research prioritization and feedback packet). Runtime calls it after admission/persistence gates and includes it in packet/local-agent perception. Strictly descriptive; it does not affect decisions or Risk Engine.
- `decision_memory.py` has an append-only decision revision ledger; replay conflicts preserve parent and record proposal hashes/delta as new revision. Hashes verify against real parent and proposal; revision write performs read-back. Strict JSON parser rejects duplicate object keys and NaN.
- New decision reference tuples require positive finite price plus timezone-aware `reference_bar_time` and `reference_available_at`, with `bar_time <= available_at <= information_cutoff <= decision_at`. Historical records lacking bar time remain readable without payload rewriting.
- `NO_TRADE`/abstention memory now uses the latest causal available bar when present, preserving price/timeframe/regime and reference timestamp.
- `conditional_scenario_candidates.py`, `market_evidence_engine.py`, and memory reference selection reject features where bar time follows source availability or availability follows cutoff. Swing observations require `pivot_time <= confirmed_at/available_at <= cutoff`; structure rejects naive timestamps and pivots after confirmation.
- Base OHLC quality/continuity validators now reject timezone-naive timestamps, not only runtime preflight.
- Event-risk rows expose interval boundaries; overlap detector retains upcoming overlapping windows, normalizes timezone offsets, and marks active overlaps. It remains reporting-only.
- Scenario duplicate fingerprint generation safely reports malformed/non-finite rows instead of crashing research telemetry.
- Forecast Outcome Tracker v0.2 requires the causal order `reference_bar_time <= source_available_at <= issued_at <= available_at <= cutoff`; its forward window begins only with bars opening at/after forecast `available_at`. A forecast horizon matures only when the next observed bar opens and thereby confirms the previous bar close. Pre-publication bars and duplicate OHLC timestamps are excluded, session gaps are handled without assumed fixed durations, and the saved rollup uses strict JSON parsing.
- Decision outcome attribution requires a cutoff-valid reference and information_cutoff no later than decision_at; duplicate bars are excluded. Structural primitives have explicit empty-input schemas.

## Important files
- `src/market_intelligence/runtime_shadow_cycle.py` — canonical cycle, packet schema `runtime-shadow-cycle/0.5.0`, A396–A409 composer call.
- `src/market_intelligence/decision_research_runtime.py` — research telemetry composition.
- `src/market_intelligence/decision_memory.py` and `runtime_decision_memory_bridge.py` — immutable decisions and revision history.
- `src/market_intelligence/conditional_scenario_candidates.py`, `market_evidence_engine.py`, `structure.py`, `quality.py` — causal source-time and structure.
- `src/market_intelligence/event_risk_window_engine.py`, `event_overlap_detector.py` — event calendar/overlap intervals.

## Mandatory constraints
- Do NOT execute pytest or test suites until the user performs the PC-validation phase.
- Do not claim compilation, test, Windows runtime, local Ollama, MT5, feed/provider, replay or sustained paper acceptance without actual execution evidence.
- Live trading, order submission and execution authorization remain disabled.
- Keep work implementation-first; do not generate another audit-only milestone or micro-module unless required to close an existing runtime contract.

## Next implementation program — start immediately
1. Review A411 source changes as a static code review; fix any integration/type/fixture mismatch without running tests.
2. Close the remaining end-to-end feedback lifecycle: outcome attribution for all decision types/horizons, immutable linkage, maturity and reconciliation; ensure no market move is described as P&L or missed profit.
3. Consolidate offline intelligence and canonical shadow context so macro/global domains, local research knowledge and provider snapshots enter one lineage-aware evidence packet.
4. Complete runtime recovery/replay/lease/ledger reconciliation and report final state consistently; ensure persistence/readback failures fail closed.
5. Improve source-registry/provider adapters and evidence provenance; do not invent feed data or provider freshness limits.
6. Build a single Windows PC-validation runbook (compile/import, CLI help, offline fixture cycle, tests, MT5 read-only, local Ollama, replay, sustained shadow/paper); wait for actual PC-run evidence before marking validation.

Do not ask the user to repeat known constraints. Continue coding from the live branch and update this handoff only after a substantive implementation tranche.


# Handoff A412 — 30 novembre 2026

A412 aggiunge `decision_feedback_cycle.py` e test statici non eseguiti. Funzione: consolidare record decisione/forecast/outcome tramite ID espliciti, cutoff visibility, verifica temporale emissione→decisione e emissione→outcome, stratificazione descrittiva per timeframe/orizzonte/label e hash canonico. Non interpreta le label come P&L, non modifica ranking, gate, risk, learning o execution.

## Ripresa immediata
- Continuare dal commit live A412, non rifare audit generale.
- Integrare il consolidatore con lettori archivio esistenti e packet shadow/research, evitando nuovi ledgers concorrenti; creare report diagnostico consumato e persistito dal flusso canonico solo dopo validazione statica dei contratti.
- Estendere riconciliazione decision/scenario/forecast/outcome a tutte le classificazioni di astensione e candidato e per più orizzonti; gestire IDs espliciti, forecast non maturi, outcome indeterminati e duplicati.
- Consolidare ciclo runtime/recovery/paper/report e data lineage in blocchi consistenti.
- Test e runtime non eseguire fino alla PC-validation. Live, order submission ed execution restano disabled.


# Handoff A413 — feedback ledger wiring

A413 aggiunge il bridge read-only `decision_ledger_feedback_bridge.py`, integrato nel `runtime_shadow_cycle.py`. Recupera forecast e outcome dall'immutabile ledger, filtra per instrument e cutoff, poi usa il compilatore A412 per linkage decisione/forecast/outcome tramite riferimenti espliciti. Il packet è presente sia nel runtime packet sia nella local-agent perception. Non abilita learning, risk adaptation, decision ranking, execution o trading.

## Next substantive blocks
- Hardening della bridge assembly: compatibilità con forme reali del ledger, read failures, record malformed, outcome duplicates e multi-horizon; no test execution.
- Unificare report di outcome attribution, forecast lifecycle, decision feedback e research telemetry in un consumatore quantitativo descrittivo, senza reinterpretare market condition come P&L.
- Portare paper simulation e cost-model state nel runtime shadow/replay, con persistence/recovery/idempotency e senza ordini.
- Continuare integrazione verticalmente; evitare audit generali. PC-validation resta l'unica fase in cui eseguire test/runtime.


# Handoff A414 — coverage metrics wired
A414 integra nel runtime shadow metriche strutturali di coverage/maturity per il feedback ledger (decision→forecast link, pending/blocked, outcome IDs e strata). Il packet `decision_feedback_coverage` è diagnostico e read-only. Non rappresenta forecast accuracy, calibration, edge o P&L.

## Continuazione
- Proseguire con consolidamento forecast lifecycle/outcome attribution/research e paper-state integration in flusso unico, rispettando point-in-time.
- Migliorare ledger bridge fail-safe e handling di records malformati/deduplicati senza test execution.
- No runtime/tests fino a PC-validation; no live trading.


# Handoff A415
A415 hardens temporal visibility: a market outcome must have observed_at and, when present, evaluated_at no later than cutoff to be visible. Added regression, not executed. Continue from live A415/A414/A413 and further consolidate research and paper state; no testing/runtime until PC-validation.


# Handoff A416
A416 aggiunge containment fail-closed per errori di compilazione del feedback bridge: `COMPILATION_BLOCKED` diagnostico con autorizzazioni false. Regressione scritta non eseguita. Continuare sviluppo verticalmente; tests/runtime rimangono vietati fino PC-validation.


# Handoff A417
Replay Lab integra il packet A417 `research_diagnostics`: cohort descriptive stratification esclusivamente sui tag espliciti, cost source counts e dataset provenance gap/hash. Nessuna inferenza dei tag mancanti; cohort aggregate non sono validazione/edge. Tests authored NOT RUN. Continuare sviluppo verticalmente su replay/paper reconciliation e causal split manifests; test/runtime vietati fino PC-validation; live/order false.


# Handoff A418
A418 aggiunge manifest cronologico esplicito per research splits con periodi ordinati/non sovrapposti, timezone-aware e embargo-gap opzionale; hash e status MANIFEST_ONLY. Non applica dati e non dichiara validazione. Test authored NOT RUN. Continuare con integration orchestration di manifests nel replay workflow e report lineage; PC-validation only for tests/runtime.


# Handoff A419
A419 wired optional split-manifest assignment into Replay Lab and corrected malformed escaped newline serialization in replay source. Each setup entry time must map to exactly one period; manifest packet retained. Scope still does not partition candle streams or assert OOS validity. Regression authored NOT RUN. Continue with broader paper/research workflow integration; PC-validation constraint remains.


# Handoff A420
A420 aggiunge auditor strutturale read-only del journal paper (trade/event reconciliation, status/close fields, unexpected events/orphan) e hash. Nessuna modifica journal o autorizzazione trading. Test authored NOT RUN. Continuare con reconciliation operational wiring, paper-state snapshots and idempotent event contract, without tests/runtime until PC phase.


# Handoff A421
A421 collega il paper-journal integrity diagnostic al packet canonico `runtime_shadow_cycle`: lettura del journal convenzionale `settings.data_dir/paper_trades.sqlite` solo se presente; in assenza status NOT_CONFIGURED. Report read-only e incluso nel packet hash. Regression authored NOT RUN. Continuare con state reconciliation/recovery e paper simulation lifecycle, in blocchi integrati; PC-validation resta l'unica fase per test/runtime. No live/order submission.


# Handoff A422
A422 aggiunge snapshot read-only dello stato paper (trade/event rows, conteggi OPEN/CLOSED, hash) e lo integra nel packet shadow runtime. No mutation/recovery repair, no live. Tests authored NOT RUN. Continuare con reconciliation causale e idempotenza event/state recovery, in blocchi operativi integrati.


## Handoff A423
A423 integra reconciliation paper-state nel runtime packet. Riprendere con lifecycle idempotency/recovery protocol e portfolio aggregation, senza repair automatica prima di un recovery policy controllato. Test/runtime NON eseguiti. PC validation deferred; live/order submission/execution false.


## Handoff A424
Paper portfolio summary A424 cablato al runtime packet. Proseguire con idempotent journal lifecycle/recovery policy controllata e portfolio risk aggregation distinta dal mero journal summary. Test/runtime non eseguiti. Live/order submission/execution false.


## Handoff A425
A425 sposta sviluppo su capacità quantitative: classifier regime incorporato negli evidence candidate; features 0.4.0 include DI/ADX, ATR%, multi-period return e Donchian channel causali (prior window shift). Continuare su quant/decision/risk capability, evitare proliferazione audit paper-state. Nessun test/runtime eseguito; validazione PC rinviata.


## Handoff A426
A426 collegato classifier quantitative regime al scenario ranking: adjustments regime-aware descrittivi e bounded. Continuare sviluppo core (scenario fusion, forecast quality, risk sizing deterministic), non periferiche. Test e runtime mai eseguiti in questa sessione.


## A427 — Quantitative Forecast Factor Fusion
- Forecast envelope outputs enriched with four-factor directional consensus, coverage and bounded score decomposition.
- Scenario ranking incorporates factor alignment bounded to +/-6 points, alongside existing transparent components.
- Regression contract `tests/test_a427_quantitative_factor_fusion_contract.py` added; not executed.
- No runtime, test, backtest or trading validation performed. Execution remains disabled.
- Commit sequence: forecast engine `5408049c7a74e8dce3c3410de78d6edfb7e605c`; ranking `b2bb491171280931f2b6f93059d8191c69263af8`; test `98daac490ac46aeb15ee4d3bfd78dd4806fe47d3`; technical doc `27d11f592709ca6bfed2edf18c082ff0fd7f76b9`.


## Handoff A428
A428 introdotto `opportunity_engine.py` assessment integrato a livello di contract over conditional scenario bundle: score descrittivo e bounded, component breakdown, source conflicts, coverage/classification, lifecycle blockers, cutoff checks, optional forecast/thesis/evidence/risk status, candidate shortlist per independent risk review. Probabilità ed expected return restano null. Test authored NOT RUN; no runtime/backtest. Proseguire con integrazione del packet Opportunity nel Decision/Shadow pipeline e con risk/portfolio gates in blocco funzionale consolidato, senza duplicare engine esistenti. No live/order submission.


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


## Handoff A432
A432 adds local append-only opportunity history persistence and cutoff projection, integrated into the canonical shadow cycle packet/perception. Stable opportunity identity across cutoffs; observation events preserve assessment hash, score/components, conflicts/blockers, trigger/invalidation and source refs. Repeated same-cutoff writes are idempotent; historical projections exclude future events. Tests authored NOT RUN. No runtime/backtest/MT5/order validation. Continue portfolio-aware selection and forecast calibration; do not execute tests before PC validation.


# Handoff A405 — 2 dicembre 2026

HEAD verificato: `b754edc3d7a459c2b4ddcb4a261bf7c17d40f545`.

## Capacità aggiunte in questa tranche
- Multi-Asset Intelligence: correlazione da rendimenti allineati espliciti, concentrazione stop-risk e opportunity shortlist; unknown correlation deferisce.
- Multi-instrument review ora integra opzionalmente il packet multi-asset e lo espone dalla CLI.
- Order Intent Event Store SQLite append-only: event hash chain, version check, snapshot integrity, as-of replay/reconciliation, review book.
- Integrated operational cycle legge il journal SQLite; batch multi-instrument passa anche i path dei journal per strumento.
- Decision-to-Order Intent coordinator: Decision Lifecycle + consistency bridge + persist DRAFT idempotente nel journal.
- CLI amministrativa ordini: init/transition/show/verify/reconcile/book.
- CLI registrate in pyproject: `miat-operational-review`, `miat-multi-review`, `miat-order-intents`.

## Commit verificati su main
- A394 `f7831dcfbab89d19a0699b4abcd8216bfa45e001`
- A395 `66ada331cb6f3d52b82fca2e59e23d40e8cdf74b`
- A396 `168c7adf30ef295a6a870bde194063605f1e1bfc`
- A397 `28426705ed8970381ff935b5f1b08c34ef9b7ab7`
- A398 `1d2940017808f380a868cf19614959caa7276eb4`
- A399 `d693811f18ea3d8a66908b259704ae2df91a6866`
- A400 `2a9f881e6b15e4681e17dc98702eb7aa63523faf`
- A401 `1bdcd6b22cf47e1cb70d13a05ea4e94d00e8a9d8`
- A402 `3b4c1dab3245230786c789a4d4ab619f59dc4bda`
- A403 `4bd50fcd40ff66ca8555b571df3aa3535148dee3`
- A404 `45510d8487921f433278513161015f9bb8288699`
- A405 `b754edc3d7a459c2b4ddcb4a261bf7c17d40f545`

## Limiti non negoziabili
- Tutti i test sono authored ma NOT RUN.
- Nessun runtime Windows, MT5, replay/backtest o feed esterno verificato.
- Correlation inputs sono espliciti e forniti dal chiamante; nessuna inferenza su dati mancanti.
- Order Intent è un ledger amministrativo: PAPER labels non sono fill verificati.
- Nessun broker submission, live execution o bypass del Risk Engine.

## Ripresa immediata
Non creare altri wrapper isolati. Proseguire integrando le nuove capability con il runtime shadow reale: derivare assessment e return observations dai packet canonici, conservare provenance/time alignment, alimentare portfolio risk con contract/currency normalized exposure e pending intents, e completare paper fill simulation/reconciliation. Prima di dichiarare il sistema oltre il 50% reale, definire acceptance gates per i dieci domini architetturali e verificarli su Windows con pytest e replay.


## Handoff A406 — Order Journal Identity Binding
HEAD corrente: `38c615750e16d54de3b8b0135565c72b482cc977`.
L'Order Intent Event Store ora verifica anche l'identità della riga DB contro snapshot ed event ID; una modifica isolata alla colonna intent_id rende la proiezione INVALID. Test aggiunto, NOT RUN.
Riprendere dal multi-asset integration, durable order-intent journal e Decision-to-Order coordinator. Priorità: wiring delle serie PIT direttamente dal runtime shadow; completamento portfolio exposure con currency/contract normalization e pending intent exposure; paper fill simulation/reconciliation controllata. Nessun test/runtime è stato eseguito: prima validazione richiesta su Windows con pytest e replay. No broker submission/live.


## Handoff A407 — Paper Entry Execution Simulation
HEAD aggiornato dopo pubblicazione A407. Nuovo motore paper_execution_engine.py collegato al journal ordini, con fill model OHLC deterministico, spread/slippage/commissioni, liquidità esplicita, partial fill e journal append-only hash-chained. CLI: miat-paper-execution.

Ripresa tecnica obbligatoria:
1. Collegare quantità residua e fill simulati a un position lifecycle, con stop/target protettivi, uscite parziali, gap, costi e PnL; mantenere ambiguità intrabar fail-closed.
2. Normalizzare esposizione per contratto, valuta base/quote, tick size/value, contract size e account currency; collegare pending intents e filled positions senza double count.
3. Integrare feed di liquidità realistici o calibrazione esplicita; non inferire fills dal solo tick_volume.
4. Validare journal recovery cross-store, collisioni idempotenti e replay con barre sovrapposte/non cronologiche.
5. Sul PC Windows: installazione editable, pytest completo, CLI end-to-end con fixture, replay storico e riconciliazione. Solo dopo si potrà misurare il completamento funzionale.

Limiti: la simulazione produce entry fills paper, non fill broker; PAPER_FILLED non prova esecuzione reale. Nessuna gestione di exit/posizioni è stata ancora collegata a questo motore. No MT5 order routing, no live trading, Risk Engine invariato e non aggirabile. Test authored NOT RUN.


## A408 — Stato portfolio exposure integrato
È presente il modulo portfolio_contract_exposure.py e il collegamento opzionale da multi_asset_intelligence fino a multi_instrument_operational_review. Il blocco JSON è multi_asset_inputs.portfolio_contract_inputs. Coperture richieste: open_positions_snapshot completo o open_positions_verified_absent; order_intent_store_path e paper_execution_journal_path quando esistono ordini paper, oppure pending_orders_verified_absent; broker_pending_orders_snapshot completo con orders_count oppure broker_pending_orders_verified_absent. Le specifiche, marks e FX devono avere source, snapshot_id e qualità/freschezza esplicite.

Test authored: 18 unit + 2 integrazione, NOT RUN. No claim di completamento >50% verificato. Il prossimo blocco è position lifecycle con exit ledger (partial close, SL/TP, PnL, recovery) e collegamento ai feed MT5 esclusivamente read-only.


### A407 follow-up — Recovery multi-bar e policy immutabile
Il retry cerca l'evento ORDER_ACCEPTED sull'intero journal dell'intent, preserva il timestamp effettivo di accettazione e non duplica l'evento su una barra successiva. Il simulatore blocca replay con eventi lifecycle futuri o policy costi cambiata a metà intent. La suite paper execution contiene 15 test authored NOT RUN.

## Handoff — checkpoint verificato 2 dicembre 2026

HEAD di partenza: `4c8117dbe28a74cb2b723e9c5d58befafa474c04` (`main`). Leggere `docs/MIATS_CAPABILITY_STATUS_2026-12-02.md` per la matrice delle capacità aggiornata.

Nel checkout locale è stata riparata sintassi corrotta in 11 file Python e corretto il replay causale. La verifica AST è pulita e 110 test mirati passano. La suite completa resta non verde: 1555 pass, 133 fail, 4 error su Windows/Python 3.11. Non dichiarare una percentuale di completamento finché i gate per capacità non sono ponderati e i fallimenti non sono classificati.

Follow-up stabilità: `CandidateStore` ora chiude SQLite; il run lock Windows non legge il byte già locked; è stato aggiunto l'handler CLI provenance mancante. I test candidate/lock/provenance/CLI passano (77). Stato suite dopo queste correzioni: 1577 pass, 111 fail, 4 error.

Prossima tranche tecnica: lifecycle paper end-to-end da ENTRY_FILL a posizione persistita, stop/target e chiusure parziali, exit journal append-only, PnL con FX esplicito e riconciliazione nell'exposure engine. Nessun routing broker o trading live. Risolvere inoltre i regressions emersi nella full suite prima di qualificare MIATS come verificato.

## Paper position lifecycle follow-up
Il paper engine ora ha uscite protettive `EXIT_FILL`, parziali e totali, PnL nativo con costi allocati, gap rules, defer intrabar ambiguo, recovery exit journal→Order Intent e reconciliation dei fill aperti nel portfolio exposure. Test mirati: 38 PASS; full suite 1582 PASS, 111 FAIL, 4 ERROR.

Ripresa: collegare realized PnL a paper performance/outcome analytics con contract spec/tick value espliciti e FX PIT; aggiungere test recovery exit e short-side/gap/partial coverage; eseguire suite completa e classificare i regressions già noti. Lo stop loss si dichiara solo con `metadata.protective_stop_price`; `stop_price` resta trigger ingresso. Nessun live/broker.
## Handoff aggiornato — 2 dicembre 2026 — paper outcomes + SQLite

Punto di ripresa: leggere `docs/MIATS_ACCEPTANCE_GATES.md` e `docs/MIATS_CAPABILITY_STATUS_2026-12-02.md`. Gate ponderati attuali: 43.95% provvisorio; il target 70% non è raggiunto e la suite globale è ancora rossa.

Tranche appena implementata: report as-of `miat-paper-execution performance`; lifecycle EXIT_FILL include ora cancellazione del residuo non eseguito dopo uscita totale di un fill parziale e recovery coerente; exposure si riconcilia a zero. Connessioni SQLite paper trade/order-intent/execution e audit vengono chiuse deterministicamente (fix rilevante per Windows). I valori di performance sono prezzo×quantità nativi e non cash PnL, R o evidenza di edge.

Verifiche: suite mirata paper 61 PASS, cost/runtime/audit 27 PASS; full suite 1613 PASS, 87 FAIL, 0 ERROR. Risolti 9 test legacy paper/runtime con connessioni SQLite che restavano aperte, 9 regressioni del cost model, 4 fixture su `Settings` frozen e 5 bug/errori di integrità nel ledger risk audit; la somma non corrisponde necessariamente al delta pieno della suite perché alcune correzioni aggiornano fixture e gruppi sovrapposti. Prima di aumentare i gate, classificare i restanti 87 regressions per contratto e correggere quelli reali. I PDF nelle chat ChatGPT del progetto TRADING non sono disponibili localmente tramite l'API di lettura chat: per ingestione reale servono file esportati/copiati nel repository o in una cartella locale accessibile. Lavorare nel frattempo su data/replay/risk e lasciare esplicito il limite del corpus.

Divieti invariati: niente broker routing o live trading. Non dichiarare 70% finché i gate e la release acceptance non lo giustificano.

## Handoff aggiornato — regressioni risolte (2 dicembre 2026)

Checkpoint dopo la tranche di fix: suite completa Windows/Python 3.11 **1700 PASS, 0 FAIL, 0 ERROR**; weighted gates **51,75%**. Consultare `docs/MIATS_ACCEPTANCE_GATES.md` e l'ultimo aggiornamento di `docs/MIATS_CAPABILITY_STATUS_2026-12-02.md`; i vecchi valori 43,95% e 1613/87/0 nelle note precedenti sono storici e superati.

Fix verificati: cutoff/contratti di forecast e decision review, riferimenti di memoria, lifecycle ranking/trigger, macro revision timestamps e dependency graph BLS; idempotenza delle observation opportunità; runtime candidate gate e replay episode contracts. I test ora riflettono le API versionate correnti e i limiti semantici, senza rilassare le guardie fail-closed.

Restano necessari: importare in locale gli 86 PDF allegati nelle chat del progetto ChatGPT TRADING; feed e smoke test MT5 read-only; replay storico walk-forward con dataset lineage; risk portfolio comprensivo di stop risk/margine/budget; PnL paper con contract/tick values e conversione FX PIT. Nessun broker routing o live trading.

## Handoff aggiornato — valorizzazione monetaria paper (2 dicembre 2026)

Gate ponderati: **51,75%**. La suite completa passa (**1703 PASS, 0 FAIL, 0 ERROR**; due pandas fixture FutureWarning).

Nuovo blocco: `miat-paper-execution performance --valuation-input-json <file>` aggiunge una valuation account-currency separata dal report nativo. Il JSON richiede valuta conto, spec per simbolo con moltiplicatore PnL/valuta/timestamp/source/ID e snapshots FX timestamped. La conversione avviene a ogni EXIT_FILL, supportando conversione diretta/inversa attraverso `currency_exposure_contract`. Se uno dei closed trade non è valutabile, gli aggregati monetari vengono omessi e la sezione restituisce BLOCKED. Non si presume alcun contratto dal nome dello strumento.

Test mirati 8 PASS, test CLI incluso. Restano da fare: source broker validation delle spec; commission currency separata; PnL monetario con real FX feed; denominatori R; aggancio agli outcomes di forecast/decision con reconciliation. Nessun feed live, broker routing o live trading.

Follow-up R: se è presente `metadata.protective_stop_price`, il report costruisce il rischio lordo al fill d'ingresso e converte il denominatore usando FX cutoff/freshness-valid al timestamp d'entry. Expectancy R separata per strumento/lato è disponibile solo se tutte le operazioni in quel gruppo hanno stop geometrico valido e conversione entry/exit. Altrimenti la PnL monetaria resta disponibile e le metriche R sono BLOCKED. Suite attuale 1704 PASS, 0 FAIL, 0 ERROR; paper performance 9 PASS. Lo score resta 51,75%.

## Handoff aggiornato — integrazione JSON del candidate risk gate (2 dicembre 2026)

Suite completa: **1708 PASS, 0 FAIL, 0 ERROR**; progress ponderato **51,75%**. L'utente ha indicato di proseguire senza importare per ora gli 86 PDF collegati alle chat del progetto ChatGPT TRADING.

La CLI `--candidate-risk-inputs-json` ora legge wrapper `runtime-candidate-risk-input/0.1.0` con path relativi al file JSON per un pacchetto snapshot hash-verificato e un controls file `miat-explicit-risk-controls/1.0.0`. Il loader ricostruisce oggetti tipizzati, verifica account scope/symbol/cutoff e mantiene blocked il gate se input non passano. I load failures compaiono nel runtime packet invece di terminare l'intero ciclo.

Limite intenzionale: non vengono accettati `optional_controls` finché i relativi typed loaders non esistono. Anche con snapshots validi, l'admission bridge richiede controlli account-state, daily loss, drawdown, transaction cost, aggregate stop-risk, projected margin, risk profile, circuit breaker e risk reference store; non allentare la fail-closed gate per alzare il progresso. Spec e esempio in `docs/RUNTIME_CANDIDATE_RISK_INPUT.md`.

## Handoff aggiornato — checkpoint MIATS 2 dicembre 2026

HEAD: `a9421665` su `main` prima del wiring indicator evidence; la tranche attuale è in corso. Gate ponderato documentato 51,75%; suite precedente 1730 PASS.

Tranche già pubblicate: `0eeb0a76` quantifica rischio degli ordini pendenti LIMIT e applica age/skew agli snapshot; `45e6f88d` preserva decision/scenario lineage e stop protettivo annidato nel paper R; `a9421665` introduce evidence object margin legato al candidato e aggiorna wrapper runtime a 0.2.0. Nessuna fonte broker è autenticata dal solo schema.

Tranche corrente completata: A353 wiring provider-neutral nel runtime shadow tramite `--indicator-evidence-json`, conservando output grezzo e rifiutati nel packet; duplicati per indicatore bloccati. Test mirati: 79 PASS nel gruppo; suite completa **1736 PASS, 0 FAIL, 0 ERROR**. Restano assenti export reali TradingView, perciò niente parity e nessun adapter proprietario. Prossimi workstream: P2 evidence/testing su export quando disponibili, poi P5 replay/shadow rappresentativo. PDF 86 non disponibili; utente autorizza a continuare senza. Niente broker routing/live.

Follow-on P5: manifest cronologico hash-verificato e legato al fingerprint dei setup/candele/metadata; ruoli TRAIN/TEST obbligatori; candele troncate al periodo della singola trade; metriche separate per ruolo. CLI `miat-replay-lab` aggiunta nel commit `7d426bc9`; esegue strict JSON end-to-end, non mescola metriche tra split e scrive report atomic/hash-verifiable. Suite full **1740 PASS**. Replay gate INTEGRATED, progress **54,15%**. Restano dati storici reali, costi source-backed e OOS review; nessun claim validazione. Live disabilitato.

## Handoff aggiornato — paper outcomes per decisione (2 dicembre 2026)

HEAD pubblicato: `9c34192d` su `main`. Runtime linka trade chiusi solo per `decision_id` e `scenario_id` esatti, valida hash del report/valuation, cutoff e strumento, e separa unità native, account currency e R. Riepiloghi per strumento tengono separate le valute e bloccano la media R incompleta. Input opzionale `--paper-valuation-input-json`; risultati sono read-only nel runtime packet persistito/advisory, nessun learning o mutazione di decisione.

Test mirati feedback: **62 PASS**; test PDF/retrieval: **9 PASS**; suite completa **1754 PASS, 0 FAIL, 0 ERROR**, due FutureWarning pandas. Totale corrente **54,40%**: Performance INTEGRATED al 55% perché journal immutable e outcome collegati e aggregati nel runtime; la mancanza di cicli rappresentativi blocca il livello TESTED. Restano source-verified specs/costi, dataset storici e PDF (utente ha autorizzato temporaneamente a procedere senza gli 86 PDF). Niente live.

## Handoff aggiornato — audit manifest PDF (2 dicembre 2026)

`miat pdf-corpus-audit --manifest <manifest.json> [--expected-documents 86] [--output <report.json>]` verifica digest, schema JSON, coverage e coerenza page-level. Commit `b65382e0`. Nessun PDF reale è stato elaborato; acceptance e score Knowledge restano PARTIAL.

## Handoff aggiornato — ingestione batch PDF offline (2 dicembre 2026)

`miat-ingest-pdf-corpus --directory <pdf-folder> --output <index-folder>` ora collega il corpus locale al manifest, ai chunks e alla OCR queue. `pypdf` è un extra installabile con `pip install -e '.[pdf]'`; non è presente in questo ambiente. Test CLI end-to-end usa un reader sintetico; nessun PDF reale importato. Commit `f2ddd946`; suite **1753 PASS**, score invariato **52,90%**.

`miat-search-pdf-corpus <query> --index <index-folder>` cerca direttamente i chunks di quella ingestion, ritornando SHA-256 e pagina e lasciando `review_status=UNREVIEWED`. Commit `b727bcce`; suite **1754 PASS**. Rimane bloccata la verifica di contenuto reale/OCR e revisione fonti.

## Audit scoring — gate Performance (2 dicembre 2026)

La persistenza outcome richiesta dal gate è soddisfatta dal paper execution event journal hash-chain (separato e immutabile rispetto alla Decision Memory); il runtime ricostruisce e riconcilia gli eventi, collega decision/scenario per ID esatti e produce analytics per strumento. Performance INTEGRATED; weighted total **54,40%**. Mancano paper runs source-backed rappresentativi per TESTED/OPERATIONAL.

## Handoff aggiornato — batch cross-asset runtime (2 dicembre 2026)

Pubblicato su `main`: `808c1748`.

`runtime-shadow-batch` ora allega al packet di ogni strumento le chiusure OHLC bounded e verificate al cutoff, poi allinea gli orari comuni per la review correlazioni. Entrano nel confronto solo candidati `TRADE_CANDIDATE` con candidate risk review `PASS_FOR_SHADOW_REVIEW`, assessment opportunità coerente, identità strumento e cutoff validi. `--cross-asset-timeframe` e `--min-correlation-observations` controllano la finestra; hash delle serie e batch sono verificati e il batch viene resealato. Se dati/candidati non bastano o i controlli falliscono, shortlist assente/deferred. È una review descrittiva, non portfolio admission, sizing o autorizzazione.

Focused bridge/batch: **8 PASS**. Full suite: **1760 PASS, 0 FAIL, 0 ERROR**, due pandas fixture FutureWarning. Score invariato **54,40%**: il gate Portfolio Risk continua PARTIAL perché exposure/margin/loss admission verificati e run rappresentativi restano incompleti. Nessun PDF reale elaborato; l'utente ha autorizzato di proseguire senza i PDF. Niente trading live.

## Handoff aggiornato — checkpoint e ripresa batch (2 dicembre 2026)

`runtime-shadow-batch --checkpoint <file>` salva progressi hash-verificati dopo ogni simbolo; `--resume` richiede cutoff esplicito e corrispondenza esatta di simboli/timeframe/cutoff, riusa i cicli completati e ritenta solo i falliti. Il test end-to-end CLI verifica che due cicli completati non vengano rilanciati al resume e che l'hash finale resti identico. Il CLI tiene il run lock persistente durante resume, cross-asset review e report immutabile. Runbook: `docs/MIATS_RUNTIME_OPERATIONS_RUNBOOK.md`. Focused batch/CLI/review: **15 PASS**; full suite **1764 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti. Score resta **54,40%**: runtime operations ancora PARTIAL per mancanza di scheduling e lifecycle incident/alert integrato. La ripetizione del singolo ciclo è possibile se il processo cade tra completamento ciclo e write del checkpoint.

## Handoff aggiornato — portfolio risk budget in runtime batch (2 dicembre 2026)

Pubblicato su `main`: `ff532b3a`.

Il budget portfolio ora riserva stop-risk in sequenza shortlist: un candidato approvato aumenta il rischio allocato prima di valutare il successivo. Snapshot/equity/rischio esistente/limite totale devono essere coerenti e freschi, con ID, scope e source espliciti. Nel batch, `proposed_risk` deve uguagliare esattamente `risk_review.sizing.estimated_loss_at_candidate`; `account_currency` e `portfolio_snapshot_id` sono confrontati con lo sizing runtime, così un JSON non può sottostimare la perdita proposta. Il contract-exposure gate opzionale include posizioni e ordini pending; se assente, l'output è REVIEW_ONLY.

CLI: `--portfolio-risk-input-json <file>`. Envelope e campi in `docs/RUNTIME_PORTFOLIO_RISK_REVIEW_INPUT.md`; support runbook aggiornato. Contract integration tests includono cumulative stop-risk, scope/snapshot mismatch, account exposure pass, invalid/duplicate JSON e stop-risk tampering. Focused group **29 PASS**; full Windows/Python 3.11 suite **1775 PASS, 0 FAIL, 0 ERROR**, due pandas fixture FutureWarning. Gate portfolio risk da PARTIAL a INTEGRATED; totale ponderato **58,00%**. Limiti rimasti: margin proiettata e daily-loss non sono ancora riservate attraverso l'intero paniere; le fonti caller-supplied non sono autenticate; manca un run source-backed rappresentativo. No live trading.

## Handoff aggiornato — aggregate projected margin in portfolio shortlist (2 dicembre 2026)

La pipeline risk candidate ora conserva la policy di margine usata nel review. Il runtime ricava i risultati dal packet candidato e rifiuta l'aggregazione se manca una prova per uno dei candidati selezionati, se l'ID snapshot non coincide, se il baseline per equity/margine libero/usato diverge, se l'aritmetica della stima non torna, o se policy, valuta, source o calculation basis non sono coerenti. La shortlist riserva progressivamente stop-risk e margine; un candidato respinto non consuma risorse per i successivi. L'esito e le ragioni del margine cumulativo sono inclusi nella riga e nella pipeline review.

Test mirati portfolio/runtime **31 PASS**; suite completa **1777 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti. Score resta **58,00%**: input broker non autenticati, daily-loss non aggregata tra proposte e run source-backed rappresentativo assente. Prossimi gate candidati: riserva cumulativa daily-loss, hardening del risk input/account snapshot e run replay rappresentativo con dati ammissibili. Nessun trading live. PDF esclusi per indicazione utente.

## Handoff aggiornato — daily-loss cumulativa nella shortlist (2 dicembre 2026)

La pipeline ora conserva e trasferisce anche la policy daily-loss del candidate risk packet. Il gate unisce solo review con stesso baseline snapshot UTC, current snapshot, sessione, account currency, equity e policy; controlla la perdita corrente con la stessa aritmetica del guard e aggiunge sequenzialmente lo stop-risk esatto del candidato al limite residuo (minimo tra limite percentuale e importo assoluto). Ogni candidato che eccede il limite viene bloccato e non riserva stop-risk, margine o budget daily-loss. `portfolio_daily_loss_consistency` espone l'esito aggregato.

Nuovi test coprono superamento cumulativo e baseline misti. Test mirati portfolio/runtime **33 PASS**; suite completa **1779 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti. Score invariato **58,00%**: la fonte dei dati non è autenticata e mancano run source-backed rappresentativi. No live trading. PDF ancora esclusi come richiesto.

## Handoff aggiornato — NO-TRADE review grounding (2 dicembre 2026)

Allineati `counterfactual_methodology_review` e `alternative_methodology_matrix` alla regola documentata: un outcome diverso da `NOT_TESTABLE` deve avere rule-card ID congelato, riferimenti evidenza univoci e osservazioni. Aggiunti test di rigetto per label `SUPPORTED` senza grounding e di accettazione per review chiusa grounded. Test mirati: **15 PASS**; full suite **1782 PASS, 0 FAIL, 0 ERROR**, due warning pandas fixture.

Limite esplicito: i riferimenti sono ancora caller-supplied e non autenticati; non è stata eseguita una review automatica derivata da OHLC, news o positioning. Non generare P&L controfattuale né modificare regole/strategy da questo journal. Punteggio resta **58,00%**; PDF esclusi per indicazione dell'utente; trading live disabilitato.

## Handoff aggiornato — Performance gate a TESTED (2 dicembre 2026)

Verificata una discrepanza nello scoring: la scala definisce `TESTED` come contract + negative-path test passati e `OPERATIONAL` come run rappresentativo source-backed. Il gate Performance era rimasto `INTEGRATED` solo per assenza del run rappresentativo, quindi non seguiva la scala pubblicata. Focused paper execution/performance/feedback: **41 PASS** (PIT valuation, FX/currency separation, R completeness, decision/scenario exact-link, hash, tampering, duplicate, cutoff). Full suite: **1782 PASS, 0 FAIL, 0 ERROR**, due pandas fixture warning. Performance passa da INTEGRATED a TESTED e il weighted score da 58% a **59,00%**. Nessuna evidenza di edge o readiness operativa: manca ancora un paper run source-backed rappresentativo e la calibrazione indipendente di costi/spec.

## Handoff aggiornato — runtime incident lifecycle (2 dicembre 2026)

`runtime-shadow-batch --incident-ledger <dir>` ora apre un incidente hash-chained per simbolo se un cycle runner fallisce, deduplica i retry dello stesso batch e registra RESOLVED dopo un successivo cycle completato. `runtime-incidents verify --ledger-dir <dir>` verifica catena e incidenti attivi. Portfolio risk vetoes non diventano incidenti operativi. Focused ops/CLI group **11 PASS**; full suite **1786 PASS, 0 FAIL, 0 ERROR**, due pandas warning. Il gate Operations resta PARTIAL, score resta **59,00%**: manca runner periodico/scheduler e delivery alert esterna, non installati sul computer. Nessun trading live.

## Handoff aggiornato — Risk e Replay TESTED (2 dicembre 2026)

Eseguito un gruppo mirato congiunto risk/replay: **102 PASS**. I test coprono cutoff e provenienza degli input, stop-risk candidato e portfolio, pending LIMIT, prenotazioni cumulative di margine e daily-loss, veto fail-closed, replay PIT, fingerprint dataset, integrazione costi, split cronologici, freshness preflight, report immutabili e confini dei report held-out. Per coerenza con la scala di accettazione, Risk e Replay passano da INTEGRATED a TESTED; weighted score **63,00%**.

Questa soglia non è OPERATIONAL: mancano autenticazione indipendente dell'input conto, handling supportato di pending non-LIMIT, costi calibrati col broker, dataset storico rappresentativo e review robustezza held-out. Full suite sul codice invariato: **1786 PASS, 0 FAIL, 0 ERROR**; la tranche aggiorna solo stato e documenti. PDF esclusi per richiesta dell'utente; trading live disabilitato.

## Handoff aggiornato — Knowledge ingestion/retrieval TESTED (2 dicembre 2026)

Il gruppo mirato PDF/knowledge passa **28 test**: registry, estrazione, OCR queue, manifest coverage/hash, indicizzazione per pagina, citazioni con hash sorgente e retrieval cutoff-aware. Un PDF sintetico è seguito end-to-end da estrazione a citazione; materiale non revisionato è marcato `UNREVIEWED`. Il gate Knowledge source ingestion/evidence grounding sale da PARTIAL a TESTED e il punteggio da **63,00% a 68,00%**.

I PDF reali dell'utente non sono disponibili in questo workspace e non sono stati processati. Questa tranche dimostra la pipeline, non la copertura/revisione dei contenuti né la qualità semantica delle citazioni; metodologia resta PARTIAL. Nessuna regola operativa è stata inferita. Full suite più recente sul codice invariato **1786 PASS, 0 FAIL, 0 ERROR**; test PDF mirati **28 PASS**; trading live disabilitato.

## Handoff aggiornato — periodic shadow scheduler e Operations TESTED (2 dicembre 2026)

Nuovi comandi: `runtime-scheduler run` avvia un supervisor periodico review-only; `runtime-scheduler verify` verifica il journal hash-chained e gli eventuali cicli lasciati pendenti. Il supervisor usa un processo Python separato per `runtime-shadow-batch`, checkpoint e report distinti per ciclo, lock globale, stesso cycle ID/cutoff dopo restart, alert locali persistenti e integrazione con il ledger incidenti. Il runbook include avvio, ciclo singolo, Ctrl+C e recovery. Nessun servizio/task Windows è stato installato e nessuna notifica esterna è configurata.

Focused operations: **20 PASS**. Full suite Windows/Python 3.11: **1791 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti nelle fixture. Operations passa a TESTED e il punteggio ponderato raggiunge **70,00%**. È completato il gate contrattuale, non OPERATIONAL: serve un run periodico rappresentativo con feed/broker e verifica di recovery; output resta review-only e ordini/live disabilitati.

## Handoff aggiornato — RSS/Atom news snapshots nel runtime (3 dicembre 2026)

`news-rss-ingest --feed-config-json <file> --output-dir <dir>` acquisisce feed RSS/Atom HTTPS configurati esplicitamente; snapshot per payload con hash, tempi publisher vs first-seen, cutoff e instrument scope. Il runtime legge `settings.data_dir/news_feeds` e include `news_evidence` nel packet e nel bundle AI locale solo se `available_at <= as_of`. I claim restano non verificati e devono essere confrontati con fonti primarie; nessun scraping social, sentiment o causalità automatica.

Focused news/perception/runtime group: **15 PASS**. Full suite: **1806 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti. `examples/official_news_feeds.json` definisce Fed Monetary Policy, BLS Latest Releases e BEA. Fetch live read-only di verifica: Fed 15 articoli e BEA 51; BLS HTTP 403 nell'ambiente. Verifiche non persistite e nessun fallback/aggiramento; il loader ora deduplica articoli immutati fra snapshot conservando il primo `available_at`, e config con chiavi JSON duplicate è bloccata. Runbook e `MIATS_NEWS_CONNECTOR.md` aggiornati. Nessun gate OPERATIONAL; live trading disabilitato.

## Handoff aggiornato — Options-chain P0/P1 nel runtime (3 dicembre 2026)

`options-snapshot-import --input-json <chain.json> --output-dir <data/options>` valida e archivia snapshot provider-supplied con provider/source/venue/product/settlement/multiplier, expiry, strike, CALL/PUT, OI/volume e quote time. Il runtime filtra per instrument e received-at cutoff, poi il bundle AI espone scadenze/concentrazioni e copertura Greeks. Classificazione P0 OI-only/P1 Greeks con model dichiarato; dealer side resta `UNKNOWN`, dealer gamma `NOT_OBSERVED`, GEX `NOT_COMPUTED`. Nessun gamma flip, hedging direction o trade signal inferito.

Test mirati options/perception/runtime **14 PASS**. Full suite **1811 PASS, 0 FAIL, 0 ERROR**, due warning pandas fixture. Guida `MIATS_OPTIONS_CHAIN_CONNECTOR.md`. Nessun feed provider/licenza/credenziale reale configurata; il gate complessivo resta 70% senza credito OPERATIONAL. Trading live resta disabilitato.

## Handoff aggiornato — hardening secondo adapter AI locale (3 dicembre 2026)

Il percorso `operational_review_cycle` è stato reso coerente col confine locale del ciclo shadow: solo HTTP loopback IPv4/IPv6 su `/api/generate`, proxy disattivati, redirect rifiutati, timeout numericamente valido, limite 8 MiB alla risposta e parsing JSON rigoroso senza chiavi duplicate o `NaN`/`Infinity`. La validazione rifiuta citazioni vuote/sconosciute anche quando il set di evidence ID è vuoto. Il modello resta advisory e non può scrivere decisioni o autorizzare ordini.

Focused adapter/output/operational review: **25 PASS**. Installato Ollama 0.40.19 tramite installer ufficiale con firma `Ollama Inc.` verificata; `qwen2.5:7b` scaricato (4,7 GB) e API loopback funzionante. Il ciclo reale `operational_review_cycle` con input sintetico restituisce `RESPONSE_RECEIVED` / `VALIDATED_REVIEW_ONLY`, espone 5 dati mancanti, una condizione NO-TRADE e zero citazioni non fornite; il ciclo resta `LIMITED` per assenza di dati mercato. La suite completa conclusiva è **1817 PASS, 0 FAIL, 0 ERROR**; due FutureWarning pandas nelle fixture.

Il corpus PDF reale e qualità semantica delle citazioni su fonti effettive restano da validare; score invariato a 70%. Prossimo: provare il ciclo con snapshot reali point-in-time non sensibili, quindi misurare latenza/stabilità su cicli ripetuti e migliorare il formato di report AI senza allentare il validator.

## Handoff aggiornato — Internet news → archivio PIT → Qwen locale (3 dicembre 2026)

`news-rss-ingest` è stato eseguito sui feed ufficiali in `examples/official_news_feeds.json`: snapshot locale Fed 15 articoli e BEA 51 articoli; BLS restituisce HTTP 403, ora visibile esplicitamente nel report e non aggirato. I file sono sotto `data/news_feeds` (ignored, non versionati). Il loader genera `NEWS-<story_id>` solo nella vista runtime, mantenendo inalterata l'integrità dei payload persistiti.

Un claim BEA reale, con `published_at` precedente a `available_at` (first-seen), è passato a Qwen locale: citazione esatta verificata, claim marcato non verificato, nessuna previsione di prezzo senza barre, `VALIDATED_REVIEW_ONLY`; tutte le autorizzazioni restano false. Un precedente ciclo più ampio con più news ha restituito una volta `RESPONSE_REJECTED` per campo mancante: il validator fail-closed è rimasto attivo e l'output non è stato accettato. Questo mostra variabilità di schema da misurare; non normalizzare né accettare automaticamente output incompleti.

Focused news/local AI **32 PASS**; full Windows/Python 3.11 **1818 PASS, 0 FAIL, 0 ERROR**, due warning pandas fixture. Avanzamento resta 70%: nessuna routine schedulata feed-backed o prova multi-ciclo; qualità macro/news e analisi di trasmissione non convalidate. Gli 86 PDF restano non accessibili.

## Handoff aggiornato — cycle AI deduplicato e news multi-evidence (3 dicembre 2026)

Risolto il conflitto che aveva fatto respingere un ciclo con più news: `systemwide_operational_brief` e `supervisory_brief` espongono ora la stessa lista di chiavi JSON del contratto validator (brief schema 0.2.0) e il modello riceve una singola copia della percezione invece di due brief annidati con output key diversi. L'adapter ha un solo schema-repair retry basato sui codici d'errore validator, senza riflettere il precedente testo del modello; ogni nuova risposta resta sottoposta al validator.

Nuovo run Qwen reale attraverso `operational_review_cycle` con tre articoli Fed/BEA: `RESPONSE_RECEIVED`, `VALIDATED_REVIEW_ONLY`, nessun retry; i tre `NEWS-…` sono citati esattamente, stato `INSUFFICIENT_DATA`, un gap di prezzo e una condizione NO-TRADE. Tutti i flag authorization/order/live restano false. Test mirati local AI/systemwide **25 PASS**; suite completa Windows/Python 3.11 **1821 PASS, 0 FAIL, 0 ERROR**, due FutureWarning fixture. Non è un'analisi di prezzo o una valutazione causale degli articoli. Prossimo: collegare il modello a un dataset OHLC locale reale e misurare qualità/latency ripetute. Score invariato 70%.

## Handoff aggiornato — diagnosi sicura connessione MT5 (3 dicembre 2026)

`mt5-check` ora restituisce solo stato read-only, codice e categoria tecnica. Non stampa broker, server, valuta o dati del conto. Il connettore mappa gli errori documentati da MetaQuotes senza conservare o mostrare il testo vendor: `-10005` = timeout IPC; `-6` = errore di autorizzazione, causa non specificata dal codice. `initialize` è limitato a 15 secondi. Prova locale read-only: prima inizializzazione `-10005`, retry `-6`; nessun account/posizione interrogato, nessuna barra scaricata. Il solo terminale avviato dal tentativo è stato chiuso dopo la diagnosi.

Test mirati MT5: **32 PASS** (più la regressione timeout introdotta dopo il test mirato; coperta anche dalla suite completa). Suite completa Windows/Python 3.11: **1828 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti nelle fixture. Stato feed MT5: non disponibile in questa sessione; verificare localmente sessione e configurazione del terminale e ripetere `python -m market_intelligence mt5-check`. Lasciare attiva la protezione che blocca l'autotrading via Python: MIATS non richiede trading Python. Non immettere password nel repository o nei log. Nessun credito di avanzamento aggiunto; score resta 70%. Vedi `MIATS_MT5_CONNECTION_DIAGNOSTICS.md`.

## Handoff aggiornato — citazione news vincolata al registro cutoff (3 dicembre 2026)

Tre cicli Qwen ripetuti su uno stesso packet news-only erano validi per schema, ma non citavano nessuna delle tre news effettivamente fornite. Il validator è stato esteso: se `news_evidence.items` contiene elementi point-in-time, `source_evidence` deve includere almeno un ID esatto appartenente a quel sottoinsieme; citare soltanto altre famiglie di evidence non basta. È concesso il solo schema-repair retry esistente; se fallisce, l'output è `RESPONSE_REJECTED`.

Test mirati local AI: **22 PASS**; suite completa Windows/Python 3.11: **1831 PASS, 0 FAIL, 0 ERROR**, due warning pandas fixture. Nuovo ciclo Qwen sul medesimo cutoff: `RESPONSE_RECEIVED` / `VALIDATED_REVIEW_ONLY`, zero retry, due news ID esatti su tre, tre dati mancanti, una condizione NO-TRADE; cycle status `BLOCKED` per assenza OHLC. Ordini/live sempre falsi. Il risultato migliora la citazione ma non dimostra accuratezza sostanziale o stabilità su campioni diversi.

Tentata l'acquisizione CPI col connettore ufficiale `sync-bls-release-calendar --source-verified`: la workstation ha ricevuto HTTP 403. Nessuno snapshot BLS è stato scritto; non effettuati workaround. La pagina pubblica e i termini BLS sono stati controllati separatamente, ma la route locale resta non accessibile. L'ICS è ancora fuori dal parser. Score invariato al **70%**; MT5 resta non collegato e gli 86 PDF reali non sono disponibili.

## Handoff aggiornato — import OHLC esterno e ciclo shadow sbloccato per review (3 dicembre 2026)

Nuovo comando `import-candles-csv` archivia export locali in `data/market_imports/<dataset-id>/`, senza fondere provider con l'archivio MT5. Richiede source ID/provider, timestamp candela-open espliciti e timezone se i tempi sono naive; rifiuta DST ambigui/non esistenti, OHLC invalidi, duplicate rows e volumi non finiti/negativi. Hash e lineage vengono persistiti; la candela finale è scartata. Volume è non utilizzabile di default; solo un'esplicita dichiarazione `TICK_VOLUME` alimenta le feature volume. La cartella output separata può essere passata a `runtime-shadow-runner-cli --market-data-root`. Guida: `MIATS_CSV_CANDLE_IMPORT.md`.

Una prova end-to-end con barre **sintetiche** è passata da import a runtime packet. Ha rivelato due bug runtime: previsione condizionale usata prima della costruzione e timestamp UTC equivalenti rifiutati dal journal opportunità. Fix e regressione aggiunti. Il packet ora ha hash, preflight M15 `PASS`, forecast condizionali, ma stato `BLOCKED` per eventi e input risk/portfolio mancanti; flag execution/order/live restano falsi. Questo non verifica feed reale né abilita una decisione.

Suite completa Windows/Python 3.11: **1848 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti. Score resta **70%** perché input sintetico e import route non sostituiscono verifica provider, dataset rappresentativo, risk evidence, corpus PDF e indicator export. MT5 e BLS feed restano non disponibili localmente.

## Handoff aggiornato — integrità dell'import verificata dal runtime (3 dicembre 2026)

Dopo aver visto il wiring completo è emerso che la root restituita dall'import aveva un livello `ohlc/<simbolo>` in più rispetto a ciò che il runtime shadow assumeva, e che il runtime non ricontrollava il fingerprint dopo l'import. Entrambi i gap sono chiusi: il runner ora accetta la root d'import, risolve il simbolo e verifica SHA-256 del raw CSV, manifest e dataset Parquet prima dell'uso. Un archivio alterato viene fermato prima dell'analisi. Packet di un archivio valido include `market_data_integrity=VERIFIED`; feed MT5 usa `NOT_APPLICABLE`.

Test mirati CSV/runtime **59 PASS**; suite completa Windows/Python 3.11 **1849 PASS, 0 FAIL, 0 ERROR**, due FutureWarning fixture. Test di alterazione Parquet verifica il fail-closed. Tutti i flag di esecuzione restano falsi. Il runbook è stato corretto sul percorso root. Score resta **70%**; prove ancora sintetiche e gate attuale resta dataset reale/rappresentativo, input event/risk/portfolio, MT5, BLS, PDF e output TradingView.

## Handoff aggiornato — feed RSS nel supervisor shadow periodico (3 dicembre 2026)

Nuovi flag opt-in del `runtime-scheduler run`: `--news-feed-config-json` e `--market-data-root`. Su ogni nuovo ciclo RSS/Atom viene acquisito prima della creazione del cutoff, quindi gli articoli hanno un first-seen effettivo non successivo ad `as_of` e possono contribuire nel medesimo ciclo. Il supervisor persiste nel journal hash-chained il digest della configurazione, feed IDs e digest raw, mai gli URL. Su recovery riusa il source context del record STARTED e il cutoff originale.

Se l'acquisizione è parziale/errore, il batch review-only viene comunque prodotto ma il ciclo ritorna `COMPLETED_WITH_FAILURES`, segnala `NEWS_INGESTION_INCOMPLETE` e registra quali feed/hash mancavano; un aggiornamento fallito non viene presentato come copertura completa. La root OHLC CSV può essere passata al batch schedulato. Runbook aggiornati in `MIATS_RUNTIME_OPERATIONS_RUNBOOK.md` e `MIATS_NEWS_CONNECTOR.md`.

Test mirati scheduler/news **15 PASS**; suite Windows/Python 3.11 **1852 PASS, 0 FAIL, 0 ERROR**, due warning pandas preesistenti nelle fixture. Non è stato lanciato un loop live/continuo o un task Windows. Score resta 70%; rimangono feed coverage, dataset reale, 86 PDF, TradingView exports e validazione paper multi-periodo.

## Handoff aggiornato — local reasoner disponibile nei batch periodici (3 dicembre 2026)

Il batch multi-simbolo ora inoltra il reasoner Ollama locale già presente nel ciclo singolo. `runtime-shadow-batch` e `runtime-scheduler run` accettano `--invoke-local-model --local-model <tag>` opzionali, con timeout/endpoint loopback configurabili. Verifica endpoint sul solo loopback; ogni risposta resta advisory e passa il validator citazioni/schema, senza poter cambiare decisione deterministica o risk gate. LLM chiamato sequenzialmente per strumento, fuori dal percorso tick.

Batch checkpoint include data root e local-reasoner configuration nella request identity; cambio modello/endpoint/timeout/root rende il resume incompatibile invece di riutilizzare report con setup diverso. Runbook operativo aggiornato. Test mirati batch/scheduler **23 PASS**; suite completa **1853 PASS, 0 FAIL, 0 ERROR**, due warning pandas fixture. Il flag è stato testato come wiring e non è stato eseguito un ciclo Ollama multi-strumento tramite il nuovo supervisor. Score invariato 70%.
