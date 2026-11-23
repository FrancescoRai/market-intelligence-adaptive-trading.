# 37 — Audit repository: documentazione ↔ runtime ↔ test

Data: 2026-11-23  
Stato: **AUDIT IN CORSO — tranche 1, inventario statico**  
Branch esaminato: `main`  
Tree SHA esaminato: `6bc23b63aef5134ad1efb7a9d63d6cbcecea97be`

## 1. Scopo e metodo

Questo documento registra il confronto iniziale tra struttura reale della repository, moduli Python, test presenti e vincoli documentali. Non è una certificazione funzionale né un audit completo di ogni requisito.

Metodo applicato:
- lettura dell'albero GitHub del branch `main`;
- lettura statica dei 17 moduli in `src/market_intelligence/`;
- lettura statica dei 13 file di test presenti;
- confronto mirato con README, docs/11, docs/14, docs/17, docs/18, docs/25, docs/31, docs/33 e Registro/Handoff;
- nessun import, test, replay, backtest, CI/Actions o accesso al terminale broker.

## 2. Inventario runtime rilevato

Sono presenti 17 moduli Python applicativi:

| Modulo | Responsabilità osservabile | Stato rispetto alla visione |
|---|---|---|
| `cli.py` | CLI status, MT5 check, sync OHLC, analyze features, analyze MTF | Orchestrazione locale iniziale; non è orchestratore end-to-end |
| `settings.py` | Percorsi e configurazione runtime | Fondazione |
| `mt5_adapter.py` | Connessione MT5 e download barre chiuse | Adapter dati read-only, non adapter metodologico |
| `quality.py` | Validazione OHLC/provenance minima | Fondazione |
| `storage.py` | SQLite: strumenti, sync, cursori, snapshot Market State | Storage operativo iniziale; non Evidence Registry |
| `features.py` | Feature quantitative OHLC | Primitive quantitative limitate |
| `structure.py` | Swing e structure breaks | Primitive causali iniziali |
| `liquidity.py` | Previous-period levels, swing pools e stati | Primitive/reference parziali; non Reference Registry completo |
| `sessions.py` | Session levels timezone-aware | Primitive sessionali |
| `regime.py` | Regime euristico | Label provvisorie, non regime calibrato |
| `market_state.py` | Snapshot versionato | Stato iniziale, direction/session UNKNOWN |
| `multi_timeframe.py` | Contesto MTF point-in-time | Contesto descrittivo, non Scenario Engine |
| `fvg.py` | Geometria FVG base | Isolato dalla CLI e dal Market State |
| `ipda.py` | Classificazione IRL/ERL rispetto a dealing range esplicito | Isolato dalla pipeline |
| `methodology.py` | Ontologia e contratti di metodologia | Seed UNMAPPED; non Router adattivo |
| `knowledge.py` | Record documentali/evidenze minimi | Non Knowledge Acquisition/Retrieval completo |
| `pdf_registry.py` | Hash e metadati PDF | Non ingestione, OCR, estrazione o review semantica |

## 3. Inventario test rilevato

Sono presenti 13 file e 61 funzioni `test_*` (conteggio statico dei nomi, non esecuzione):

- `test_features.py`: 4
- `test_fvg.py`: 6
- `test_ipda.py`: 3
- `test_liquidity.py`: 4
- `test_liquidity_states.py`: 6
- `test_market_state.py`: 3
- `test_methodology.py`: 4
- `test_multi_timeframe.py`: 4
- `test_pdf_registry.py`: 3
- `test_quality.py`: 12
- `test_regime.py`: 2
- `test_sessions.py`: 7
- `test_structure.py`: 3

La mappatura normativa resta quella di docs/18 §12: i test coprono solo una parte dei 97 casi descritti. La presenza di test non significa che siano stati eseguiti o che la logica sia validata su Pine/replay.

## 4. Disallineamenti e rilievi statici da approfondire

### A-001 — Import mancante potenziale nella CLI

In `cli.py`, il ramo `--sessions-config` usa `Path(args.sessions_config)`, ma nel modulo non risulta un import di `Path`. Il problema è circoscritto al percorso di esecuzione dell'opzione; non è stato eseguito per rispettare il divieto di test/import. Classificazione: **POTENZIALE DIFETTO STATICO, da confermare in una correzione mirata**.

### A-002 — Livelli sessionali non inclusi nello snapshot Market State

La CLI costruisce `all_reference_levels` concatenando previous-period levels e session levels, ma il valore non viene consumato successivamente. `build_market_state()` riceve `previous_levels`, mentre session levels sono scritti separatamente. Occorre decidere in base al contratto se lo snapshot deve includere entrambi, preservando tipo e provenienza, oppure se la separazione è intenzionale. Classificazione: **DISALLINEAMENTO DI FLUSSO DA RISOLVERE**.

### A-003 — FVG e IPDA non integrati

`fvg.py` e `ipda.py` sono presenti e hanno test dedicati, ma non risultano invocati dai comandi CLI né incorporati nel Market State. Il loro stato è primitive candidate isolate, non funzionalità end-to-end.

### A-004 — Market State deliberatamente incompleto

Lo snapshot conserva regime euristico, OHLC, feature, swing, struttura e livelli/liquidity. Direction e session restano UNKNOWN; interpretations e scenarios sono liste vuote. Non è quindi lo Scenario Intelligence richiesto dai documenti 11, 14 e 17.

### A-005 — Storage non equivale a Evidence Registry

SQLite contiene strumenti, sync runs/cursors e snapshot Market State. Non è ancora presente il modello condiviso richiesto per evidence atomiche, epistemic class, source registry, event identity, parent/dependency graph, supersedes/corrects, correlation group, lifecycle, immutable configuration snapshot e PIT dependency closure.

### A-006 — Knowledge/PDF registry è solo una base

I moduli esistenti non realizzano il flusso docs/31: acquisizione controllata, estrazione per pagina, OCR/figure, review umana, knowledge records versionati, retrieval ibrido, graph e collegamento alle evidenze operative. Il censimento degli 86 PDF non equivale ad assimilazione.

### A-007 — Assenza dei motori macro/intermarket/news/forecast

Nell'albero runtime attuale non risultano moduli dedicati a macro release/event calendar, geopolitica/news con revisioni, intermarket snapshots, positioning/COT/options, historical analogs, scenario engine, forecast ledger, research/calibration, briefing/alerts o adaptive methodology router. Sono requisiti documentali, non componenti implementati.

### A-008 — Risk ed execution engine non presenti nel runtime

La specifica richiede Risk Engine deterministico, indipendente dall'AI, con default no-trade e kill switch. Nell'albero runtime esaminato non risultano moduli risk, sizing, order/execution o portfolio exposure. L'assenza è coerente con il perimetro read-only iniziale; non va colmata introducendo trading live prematuramente.

## 5. Gate metodologico: nessun adapter Pine autorizzato

Docs/17 §32.4 dichiara il gate pre-adapter NON CHIUSO e vieta modifiche runtime/adapter fino alla review complessiva. Docs/18 §12 conferma copertura test parziale e non eseguita.

Di conseguenza non si implementano ora:
- adapter TrendSurfer, AMD o Contrarian;
- BPR pairing/lifecycle;
- sweep qualification specifiche dei tre Pine;
- order block/rejection/acceptance metodologici;
- trend/momentum parity (EMA/RSI/Stochastic/MACD/SuperTrend/VIDYA/Butterworth);
- volume/ATR registry metodologici.

La priorità è completare audit, chiudere decisioni e definire contratti condivisi prima di autorizzare questi moduli.

## 6. Backlog di audit e realizzazione — ordine proposto, subordinato ai gate

1. **Audit qualità Data Foundation**: MT5, OHLC quality, timestamp/availability, gap recovery, storage atomico, cursor, simbolo/broker/session metadata.
2. **Audit pipeline MIE esistente**: features, swings, structure, liquidity, sessions, regime, Market State e MTF; ricostruire dipendenze e flussi reali.
3. **Risoluzione A-001/A-002**: solo dopo conferma del contesto e aggiornamento dei test deterministici; nessuna esecuzione test in questa fase.
4. **Contratti canonici**: Source Registry, Evidence Registry, event identity, epistemic class, provenance, dependency/correlation graph, PIT closure e lifecycle.
5. **Market Reference Registry**: livelli, zone, range, VWAP/Profile e riferimenti istituzionali con feed, venue, sessione, unità e available_at.
6. **Knowledge Acquisition**: Source Registry e pipeline di ingestione/review del corpus.
7. **Macro/news/geopolitical/intermarket/positioning**: specifiche e capability data-first; nessuna inferenza senza feed disponibile.
8. **Scenario Engine e Forecast Ledger**: solo dopo Evidence Registry e snapshot point-in-time affidabili.
9. **Review complessiva docs/13–17 e gate pre-adapter**.
10. **Adapter metodologici e integrazione** solo dopo approvazione formale del gate.

## 7. Regole di qualità per ogni modifica futura

Ogni cambiamento deve:
- risolvere un requisito o un difetto tracciato, non aggiungere codice per volume;
- indicare input, output, unità, timezone, source/feed, origin_time, observed_at e available_at ove applicabili;
- distinguere OBSERVED, SOURCE_CLAIM, DERIVED, ESTIMATED, INFERRED, HYPOTHESIS, NARRATIVE e UNKNOWN;
- preservare lineage, dipendenze e correlation groups; evitare double counting;
- gestire missing/stale/ambiguous come stati espliciti, mai come valori inventati;
- essere deterministico dove richiesto e indipendente dall'AI per risk/safety-critical;
- avere test deterministici scritti e mappati, ma non eseguiti finché resta il vincolo;
- aggiornare README, Registro e Handoff quando cambia lo stato reale;
- non dichiarare validazione empirica, parity Pine, edge o prontezza live senza prove.

## 8. Limiti di questa tranche

- Audit statico dell'albero runtime e dei test, non review completa riga-per-riga di tutti i moduli e documenti.
- Non sono stati eseguiti import, test, lint, replay, backtest, GitHub Actions/CI o operazioni MT5.
- Nessuna modifica ai moduli runtime.
- Gate pre-adapter docs/17 §32.4: **NON CHIUSO**.
- Stato complessivo: **AUDIT IN CORSO**.


## 9. Data Foundation — seconda lettura statica (A-009…A-016)

Questa sezione deriva dalla lettura completa di `settings.py`, `storage.py`, `mt5_adapter.py`, `quality.py` e `cli.py`. I rilievi sono statici e richiedono una correzione progettata con test deterministici; non sono stati eseguiti.

### A-009 — Normalizzazione MT5 nasconde anomalie prima del quality gate

`MT5Adapter.fetch_rates()` ordina le barre e applica `drop_duplicates(subset=["time"])` prima che `validate_ohlc()` possa vederle. Il contratto di qualità dichiara che duplicati e ordine non valido devono essere rifiutati, non corretti silenziosamente. La normalizzazione può quindi cancellare evidenza di feed anomalo.  
**Azione richiesta:** preservare il batch grezzo/diagnostico, validare duplicati e ordinamento prima di qualsiasi canonicalizzazione; se il broker restituisce dati non ordinati, registrare l'anomalia e applicare una policy esplicita/versionata, non nasconderla.

### A-010 — Recupero incrementale può essere troncato senza bloccare il cursore

L'adapter limita la richiesta a `MAX_INCREMENTAL_BARS` e restituisce `cursor_lag_may_be_truncated`; la CLI non usa però questo flag come blocco e può avanzare il sync cursor al timestamp più recente ricevuto. Se la finestra richiesta supera il limite/coverage, il cursore può saltare un intervallo non recuperato.  
**Azione richiesta:** il cursore deve avanzare solo dopo prova di continuità/completezza secondo calendario e policy del timeframe; un recupero troncato deve restare FAILED/PARTIAL e richiedere backfill.

### A-011 — Timeframe W1/MN1 senza durata incrementale esplicita

`TIMEFRAME_SECONDS` non include W1 e MN1; per questi timeframe `incremental` resta false e il percorso usa il numero fisso di barre richieste. È un comportamento diverso dai timeframe intraday e non è esplicitato come policy nel contratto di sync.  
**Azione richiesta:** definire un cursor/backfill calendar-aware per timeframe settimanali/mensili; non approssimare il mese con un numero fisso di secondi.

### A-012 — Il controllo qualità non verifica valori numerici finiti

`validate_ohlc()` converte i campi numerici e controlla NaN/relazioni OHLC/volume negativo, ma non rifiuta esplicitamente +inf/-inf. Valori non finiti possono contaminare feature e snapshot pur superando il controllo di missing/non-numeric.  
**Azione richiesta:** imporre `isfinite` su OHLC e volume e aggiungere casi deterministici per NaN, +inf e -inf; preservare warning separati da errori.

### A-013 — Snapshot Market State: timestamp di generazione e as_of

La CLI passa `as_of=utc_now()` all'analisi storica, quindi lo snapshot può essere generato al tempo corrente anche quando l'ultima barra disponibile è molto più vecchia. Questo è legittimo solo se `as_of` significa "tempo della valutazione"; deve restare distinto da ultimo dato osservato e da data freshness. Il payload attuale espone latest OHLC time ma non un campo canonico esplicito di data age/staleness.  
**Azione richiesta:** formalizzare `evaluation_as_of`, `latest_observation_at`, `data_age` e stato STALE/UNKNOWN; non trattare un dato vecchio come stato corrente.

### A-014 — Identità strumento con server NULL in SQLite

La tabella `instruments` dichiara UNIQUE(broker, server, symbol), ma SQLite consente più righe con NULL nei campi di una chiave UNIQUE. Se `server` è NULL, l'upsert non garantisce unicità logica del record strumento.  
**Azione richiesta:** definire chiave canonica non-null o indice univoco con normalizzazione esplicita; introdurre migrazione versionata senza distruggere dati esistenti.

### A-015 — Schema migrations non è ancora un sistema di migrazione

`initialize()` esegue `CREATE TABLE IF NOT EXISTS` e inserisce sempre versioni 1 e 2 in `schema_migrations`. Non c'è dispatch di migrazioni ordinate né controllo di schema corrente; un database preesistente non viene aggiornato da nuove definizioni di tabella.  
**Azione richiesta:** migrazioni numerate, atomiche e forward-only, con verifica schema version e test su DB vuoto e DB precedente; non cambiare schema senza backup/migrazione.

### A-016 — Scrittura Parquet, sync run e cursore non formano un'unica unità recuperabile

`save_parquet()` sostituisce atomicamente ogni singola partizione, ma la CLI registra sync run e avanza il cursore in operazioni successive. Un crash tra scrittura dati, registrazione e cursore può lasciare stati divergenti. Il batch multi-partizione non è atomico nel suo complesso.  
**Azione richiesta:** progettare un protocollo recoverable (manifest/staging + commit marker oppure journal di ingestione), idempotente e capace di riprendere dopo crash. Non dichiarare consistenza end-to-end basandosi sull'atomicità del singolo file.

### A-017 — Account login incluso nell'output CLI

`MT5Adapter.account_context()` include il campo `login` e `cmd_mt5_check()` stampa l'intero contesto. Non è una password, ma è un identificativo account e non serve alla verifica funzionale di connessione.  
**Azione richiesta:** minimizzare/redigere identificativi personali/account dagli output, log e report persistenti; mantenere soltanto i metadati tecnici necessari (broker/server/account type se non identificanti).

### A-018 — Errore di sincronizzazione registra zero barre anche dopo fetch parziale

Nel blocco `except` della CLI la sync run FAILED viene registrata con `received_bars=0`, anche se l'errore può avvenire dopo il fetch e dopo una scrittura Parquet parziale. Il record non distingue fetch fallito, quality rejected, persistence partial o cursor update failed.  
**Azione richiesta:** usare fasi/stati di ingestione e contatori reali; registrare il punto di fallimento e l'esito della persistenza senza dichiarare il batch vuoto.

### A-019 — Gap candidate è diagnostica incompleta, non calendario di mercato

`gap_candidates()` ignora in blocco il passaggio da venerdì a lunedì (e a martedì), ma non consulta sessioni, festività, maintenance break o calendario specifico broker/strumento. La funzione lo dichiara nel nome di classificazione, ma la regola weekday può sia nascondere gap reali sia classificare male chiusure legittime.  
**Azione richiesta:** mantenerla come anomalia temporale preliminare; introdurre un calendar service esplicito per classificare gap attesi/inattesi, senza inferire chiusure dal solo weekday.

### A-020 — Stato read-only MT5 da definire con precisione

La raccolta OHLC non invia ordini, ma `instrument_info()` può chiamare `symbol_select()`, che modifica la selezione/visibilità del simbolo nel terminale. È un'azione locale non finanziaria, ma il termine "read-only" va definito come "nessuna modifica account/ordini" oppure il comportamento va reso opzionale e documentato. Inoltre `account_context()` non fallisce esplicitamente quando terminal/account info sono assenti.  
**Azione richiesta:** contratto di capability e side-effect del terminale; distinguere check terminale, selezione simbolo e accesso dati.

## 10. Priorità di remediation Data Foundation

| Priorità | Rilievi | Motivo |
|---|---|---|
| P0 | A-009, A-010, A-012, A-014, A-015, A-016 | Integrità dati, perdita silenziosa, continuità, schema e crash recovery |
| P1 | A-001, A-002, A-013, A-018, A-019 | Correttezza dei flussi, freschezza, audit trail e calendario |
| P2 | A-011, A-017, A-020 | Completezza timeframe, minimizzazione dati e chiarezza dei side-effect |

Nessuna remediation è stata applicata in questa tranche. Prima di modificare il runtime si deve preparare una modifica per singolo rischio, con contratto e test deterministici aggiornati; i test restano non eseguiti finché il vincolo operativo è attivo.
