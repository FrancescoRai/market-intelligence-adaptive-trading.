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

Sono presenti 13 file e 63 funzioni `test_*` (conteggio statico dei nomi, non esecuzione):

- `test_features.py`: 4
- `test_fvg.py`: 6
- `test_ipda.py`: 3
- `test_liquidity.py`: 4
- `test_liquidity_states.py`: 6
- `test_market_state.py`: 5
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

**Remediation statica — 24 novembre 2026:** rimosso il campo `login` da `MT5Adapter.account_context()`. Poiché `cmd_mt5_check()` stampa quel contesto, l'output CLI non espone più l'identificativo account. Aggiunto un test deterministico che verifica l'assenza del campo anche quando l'oggetto MT5 sottostante lo fornisce. Test scritto ma NON ESEGUITO; nessuna connessione MT5 o CLI eseguita. A-017 resta da verificare sugli altri log/report e sugli output eventualmente prodotti da versioni precedenti.

### A-018 — Errore di sincronizzazione registra zero barre anche dopo fetch parziale

Nel blocco `except` della CLI la sync run FAILED viene registrata con `received_bars=0`, anche se l'errore può avvenire dopo il fetch e dopo una scrittura Parquet parziale. Il record non distingue fetch fallito, quality rejected, persistence partial o cursor update failed.  
**Azione richiesta:** usare fasi/stati di ingestione e contatori reali; registrare il punto di fallimento e l'esito della persistenza senza dichiarare il batch vuoto.

**Stato remediation (23 novembre 2026): CORRETTO STATICAMENTE.** Vedere la sezione "Remediation A-018" più avanti: la CLI conserva fase e metadati osservati, e registra l'esito finale dopo l'operazione sul cursore. A-016 resta aperto per atomicità/recovery multi-risorsa. Test aggiunti ma non eseguiti.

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


## 11. Pipeline MIE — terza lettura statica (A-021…A-029)

File esaminati integralmente: `features.py`, `structure.py`, `liquidity.py`, `sessions.py`, `regime.py`, `market_state.py`, `multi_timeframe.py`. I rilievi seguenti sono statici.

### A-021 — Market State può includere OHLC successivo ad as_of

In `build_market_state()` il dataframe delle barre viene ordinato e `latest = data.iloc[-1]` viene selezionato prima di filtrare le barre a `as_of`. Le feature vengono invece filtrate a `time <= as_of`. Se il chiamante fornisce barre successive all'as_of, il campo `observations.latest_ohlc` può quindi contenere informazione futura rispetto allo snapshot.  
**Priorità P0 — rischio lookahead.** Filtrare prima le barre osservabili e applicare la stessa regola temporale a tutte le sezioni; se non esiste una barra disponibile, restituire stato insufficiente.

### A-022 — Sort silenzioso nelle primitive MIE

`features.py`, `structure.py`, `liquidity.py`, `sessions.py`, `regime.py` e `multi_timeframe.py` ordinano i timestamp prima dell'elaborazione. Alcuni moduli rifiutano duplicati, ma nessuno preserva sempre l'evidenza di input out-of-order. Questo può nascondere una violazione del data contract a monte.  
**Priorità P1.** Stabilire un unico contratto: validare e segnalare l'ordine all'ingresso; eventuale sorting deve essere esplicito e tracciato, non una correzione invisibile.

### A-023 — Mancano controlli uniformi su finitezza e coerenza OHLC

Features e regime controllano NaN e alcune relazioni OHLC, ma non applicano in modo uniforme `isfinite`, prezzi positivi dove richiesti e validazione di high/low/open/close. `liquidity.py` e `sessions.py` controllano solo parte dei campi usati. Il quality gate CLI è più completo ma, come A-009, viene preceduto da normalizzazioni.  
**Priorità P0/P1.** Centralizzare il contratto di validazione e impedire che funzioni chiamate direttamente accettino input meno rigorosi.

### A-024 — Realized volatility e ATR non hanno formula registry

`features.py` implementa ATR come rolling arithmetic mean del True Range e realized volatility come deviazione standard rolling dei log returns. I nomi/parametri non descrivono pienamente seed, annualizzazione, ddof, warm-up, input source e formula version. Il contratto docs/17 richiede di non confondere ATR RMA/SMA e varianti TrendSurfer.  
**Priorità P1.** Rendere espliciti formula_id/version, smoothing, warmup, timeframe, price source, unità e convenzioni statistiche prima di riutilizzare queste colonne come primitive condivise.

### A-025 — Pivot swing e structure break hanno semantica limitata

Gli swing usano confronti stretti `>`/`<`: plateau/equal highs-lows non generano pivot con una policy di tie-break dichiarata. `structure.py` conserva solo l'ultimo swing attivo per lato e consuma il livello al primo break. Non rappresenta ancora pool/zone multipli, internal/external structure, reclaim, failed break, acceptance o varianti metodologiche.  
**Priorità P1.** Non ampliare ora con etichette ICT/Wyckoff/SMC; prima definire pivot identity, equal-price policy, reference lifecycle e primitive/event distinctions.

### A-026 — Liquidity pool clustering dipende dall'ordine e dal centro mobile

`build_swing_liquidity_levels()` assegna ogni pivot al primo cluster il cui centro medio rientra nella tolleranza massima; il centro cambia con l'aggiunta di membri e non c'è una policy canonica per cluster concorrenti, merge/split o stabilità dell'identità. Inoltre non verifica esplicitamente che ogni swing fosse già disponibile rispetto alle barre fornite per il calcolo ATR di tolleranza.  
**Priorità P1.** Specificare clustering deterministico, point-in-time tolerance snapshot, tie-break, cluster lifecycle e identity versionata prima di trattare pool come Reference Registry.

### A-027 — Session Engine non valida tutti i casi limite del contratto

`build_session_levels()` richiede timezone/start/end e gestisce finestre overnight e DST tramite `zoneinfo`; tuttavia start=end non viene rifiutato esplicitamente, e non verifica batch misti per timeframe/source. La disponibilità è il primo bar open osservato dopo l'end; questo presuppone che la serie contenga quel bar e non descrive ritardi/missing feed.  
**Priorità P1.** Definire session config schema, intervalli vuoti, DST ambiguous/nonexistent policy, mixed-feed rejection e status quando manca la prima osservazione post-end.

### A-028 — Regime label è euristica e non completamente parametrizzata/versionata

`classify_market_regime()` usa una media rolling TR con finestra `min(14, len(data))`, una mediana rolling baseline e soglie configurabili; non espone però periodo/smoothing ATR come parametro né formula metadata dettagliata. Non produce direzione, contesto sessionale o stato di transizione probabilistico. La documentazione correttamente lo dichiara heuristic/non-calibrated.  
**Priorità P1.** Conservare l'etichetta come descrittiva; esplicitare tutte le formule e impedire che venga trattata come classificatore validato o segnale.

### A-029 — MTF non ha freshness/staleness contract effettivo

`build_multi_timeframe_context()` dichiara che dati stale non vengono inferiti, ma ogni timeframe con una barra precedente disponibile viene marcato AVAILABLE senza soglia di età o confronto con il calendario/sessione. Inoltre i frame vengono ordinati e non validano OHLC finiti/coerenti; l'ultimo structure event può determinare la direzione anche se molto vecchio.  
**Priorità P0/P1.** Definire freshness per timeframe e calendario, stati STALE/INSUFFICIENT_DATA, qualità OHLC e staleness separata per struttura; non presentare un vecchio dato come contesto MTF attuale.

## 12. Pipeline MIE — priorità di remediation

| Priorità | Rilievi | Motivazione |
|---|---|---|
| P0 | A-021, A-029 | Protezione point-in-time/lookahead e freschezza MTF |
| P1 | A-022, A-023, A-024 | Data contract uniforme e formule quantitative tracciabili |
| P1 | A-025, A-026, A-027, A-028 | Semantica delle primitive, lifecycle e limiti del regime |

Questi rilievi non autorizzano adapter metodologici. Le correzioni P0 alle primitive già presenti possono essere considerate soltanto dopo aver definito il contratto e i test deterministici specifici, mantenendo il divieto di esecuzione dei test.

## 10. Audit test coverage e Knowledge/Methodology (quarta tranche statica)

### 10.1 Mappatura docs/18 §12
La tabella normativa di docs/18 §12 è stata riletta insieme ai test effettivi. I test elencati coprono esplicitamente soltanto:
- FVG-001…004, FVG-009…010 e parte di FVG-012;
- SWP-001 in forma parziale;
- REF-001…004 in forma parziale;
- VSV-004…007, con le limitazioni già annotate in docs/18.

Gli altri casi restano non implementati o bloccati: FVG-005…008/011, BPR-001…010, SWP-002…015, REF-005…015, TRM-001…012, RJA-001…012, VSV-001…003/008…014 ed EVT-001…007.

La copertura è parziale e concentrata sulle primitive iniziali. I 61 test_* individuati nell'inventario non sono 61 casi del piano coperti: diversi test sono trasversali alla Data Foundation e non corrispondono a un Test ID docs/18. Nessuna suite è stata eseguita.

### 10.2 Copertura causale P0/P1: limiti rilevati
- Il test Market State verifica il filtro degli eventi futuri, ma la fixture non dimostra che la barra OHLC selezionata sia l'ultima barra disponibile a as_of; non chiude A-021.
- I test features verificano conferma pivot, warm-up, duplicati e un caso OHLC invalido; non costituiscono copertura generale di finitezza, ordinamento e formula metadata.
- I test quality verificano duplicati, high<low, volume negativo e alcune condizioni sync; non coprono esplicitamente +inf/-inf, cursore bloccato su batch troncato, atomicità multi-partizione/recovery o chiave UNIQUE con server NULL.
- I test MTF esistenti non dimostrano una policy completa di freshness/staleness per ogni timeframe e tipo di evento; A-029 resta aperto.
- Nessun test di questa tranche è stato eseguito.

### 10.3 Audit statico methodology.py
Il modulo contiene un catalogo seed multi-dominio e tre dataclass: ConceptDefinition, MethodologyRule, MethodologyAssessment. È coerente con la funzione di tassonomia iniziale prevista da docs/05 e docs/19, ma non realizza il Methodology Engine.

Rilievi:
- KnowledgeState e Applicability sono Literal di typing, ma non vengono validati a runtime contro un insieme canonico;
- ConceptDefinition.validate() controlla identità e presenza di evidence IDs per stati diversi da UNMAPPED, ma non verifica l'esistenza delle evidenze, la versione della fonte o il localizzatore;
- MethodologyRule.validate() richiede almeno un evidence ID, ma non verifica prerequisiti/condizioni non vuoti, riferimenti reali, source/version, controevidenza o coerenza tra status e prove;
- MethodologyAssessment.validate() controlla i campi identificativi, supporto per APPLICABLE e missing inputs per INSUFFICIENT_DATA; non impone completezza di as_of timezone-aware, provenance, evidence references, conflitti o stato empirico;
- catalog_summary() serializza i seed, ma non è un router, un knowledge graph o un motore di applicabilità.

Classificazione: BASE CONTRATTUALE PARZIALE. Nessuna regola metodologica deve essere promossa a operativa sulla base di questo modulo.

### 10.4 Audit statico knowledge.py
Il modulo definisce DocumentRecord, KnowledgeEvidence e un riepilogo stati. È una base di schema, non il KME descritto da docs/05 e docs/31.

Gap osservabili:
- DocumentRecord non contiene autore/ente, edizione/versione della fonte, acquisition/review status separati, locator preciso, licenza, market scope, relazioni versione/duplicato o responsabile;
- VERIFIED richiede hash, metodo/versione, timestamp e coverage=1, ma non garantisce che la coverage derivi da tutte le pagine né che tabelle/figure/OCR siano state revisionate;
- KnowledgeEvidence non richiede hash/versione del documento, sezione, source locator, estrattore/reviewer, stato di review, prerequisiti, eccezioni o controevidenze;
- validate() non verifica campi identitari obbligatori, esistenza del documento/concept, page_end entro page_count o coerenza delle relazioni;
- verified è un booleano troppo debole rispetto agli stati di review e alla distinzione tra estrazione e verifica semantica;
- document_status_summary() genera generated_at in tempo reale, quindi lo stesso input non produce un output byte-identico; non è un contratto PIT deterministico se usato come artefatto versionato.

Classificazione: CONTRATTI INIZIALI INSUFFICIENTI PER KME. Manca ingestion orchestrata, segmentazione, retrieval, graph, review workflow e collegamento all'Evidence Registry.

### 10.5 Audit statico pdf_registry.py
Il modulo esegue hash SHA-256 streaming, estrae testo pagina per pagina tramite pypdf, marca pagine senza testo come OCR_REQUIRED e scrive JSON tramite file temporaneo + replace.

Limiti e rischi:
- sha256_file() non valida chunk_size > 0;
- il file viene hashato due volte durante inspect_pdf(), con costo I/O evitabile e possibilità teorica che il file cambi tra le due letture;
- source_id può essere fornito dall'esterno senza controllo collisioni o legame obbligatorio con hash/versione;
- source_path assoluto lega il record alla macchina locale e può esporre dettagli del filesystem; serve locator canonico relativo/astratto e policy privacy;
- nessun controllo di integrità tra hash iniziale e lettura PDF; nessun handling esplicito di PDF cifrati, corrotti, pagine non estraibili o warning di estrazione;
- una pagina con testo estratto ma contenuto visivo significativo viene marcata TEXT_EXTRACTED: non esiste stato VISUAL_REVIEW_REQUIRED;
- nessuna OCR, estrazione coordinate/layout, tabelle/figure, segmentazione semantica, deduplica corpus o review umana;
- scrittura temporanea non usa un nome univoco per concorrenza né flush/fsync; replace protegge il rename ma non costituisce da solo durabilità crash-safe;
- il test PDF corrente verifica solo hash stabile, file mancante e suffisso non-PDF; non verifica PDF valido, copertura pagine, OCR_REQUIRED, corruzione/cifratura, concorrenza o crash recovery.

Classificazione: PDF TEXT INSPECTION UTILITY, non Source Registry persistente né pipeline di ingestion docs/05/31/33.

### 10.6 Allineamento documentale
- docs/05 richiede KME unico, source registry, ingestion, extraction, segmentation, graph, methodology cards, case study library, retrieval, specialist briefing e feedback/review. Runtime copre soltanto contratti minimi e ispezione PDF locale.
- docs/19 impone ampiezza metodologica e separazione tra osservazioni, primitive, pattern, interpretazioni, contesto, scenari e risk. Il seed in methodology.py è utile ma incompleto rispetto al catalogo; non è evidenza di applicabilità.
- docs/31 richiede fonti versionate, localizzatori, hash, coverage page-level, review semantica e controevidenze. I record runtime non preservano ancora tutti questi campi.
- docs/33 distingue acquisition, integrity, extraction, review e lifecycle; pdf_registry.py comprime parte dello stato in un solo status e non implementa il Source Registry canonico.
- La tassonomia non deve privilegiare FVG/IPDA/ICT: Price Action, Wyckoff, CRT, S/R, VWAP/Profile, macro, intermarket, positioning e risk devono restare coperti dalla stessa infrastruttura, con definizioni source-specific.

### 10.7 Nuovi rilievi
- A-030 — Knowledge evidence non verificabile end-to-end (P1): mancano vincoli su source hash/version, locator, page bounds e riferimenti reali.
- A-031 — Stato VERIFIED semanticamente sovra-ampio (P1): coverage testuale completa non prova review visuale/semantica né completezza delle pagine.
- A-032 — PDF registry non robusto come ingestione concorrente/durabile (P1): doppio hashing, source_id non governato, temp file fisso e assenza fsync/recovery.
- A-033 — Methodology contracts non chiudono la tracciabilità (P1): evidence IDs non risolti e campi PIT/provenance/contrary evidence non sufficientemente vincolati.
- A-034 — Copertura piano test limitata (P0/P1): docs/18 §12 elenca molti gruppi senza test; i test esistenti non chiudono A-021/A-029 né i rischi P0 della Data Foundation.

### 10.8 Prossimo ordine di lavoro
1. Completare la matrice di tutti i 97 Test ID con stato e collegamento puntuale ai test, distinguendo test di primitive da parity Pine.
2. Verificare i contratti Evidence/Source Registry rispetto a docs/05/31/33 prima di progettare schema runtime.
3. Priorità remediation: A-021 point-in-time Market State e A-029 freshness MTF; poi P0 Data Foundation A-009/A-010/A-012/A-014/A-015/A-016. Ogni patch resta singola, con test scritto ma non eseguito.
4. Non iniziare adapter metodologici: docs/17 §32.4 resta NON CHIUSO.

Stato: audit statico esteso, non completo; nessuna modifica runtime, nessun test eseguito.

## 11. Matrice completa dei 97 casi docs/18

La matrice puntuale è stata pubblicata in docs/18 §12.1, con un record per ciascun ID. Esito statico: **7 COPERTO, 9 PARZIALE, 81 ASSENTE / GATE**. Questi conteggi indicano soltanto corrispondenza dei test scritti con le fixture/aspettative del piano; nessun test è stato eseguito.

I test coperti sono FVG-001…004, FVG-010, VSV-006 e VSV-007. I parziali sono FVG-009, FVG-012, SWP-001, REF-001…004 e VSV-004…005. Gli altri 81 ID non hanno un test dedicato corrispondente nel runtime corrente o dipendono da componenti/adapter non implementati e/o bloccati.

Nota di metodo: i test trasversali Data Foundation/MIE (quality, Market State, MTF, structure, regime, methodology, IPDA e PDF registry) restano rilevanti ma non aumentano il conteggio dei 97 se non verificano il caso specifico. La matrice non sostituisce l'audit dei rischi A-001…A-034.


## 12. Remediation A-021 — Market State point-in-time (23 novembre 2026)

**Stato: PATCH APPLICATA SU MAIN — TEST SCRITTI, NON ESEGUITI.**

File modificati:
- `src/market_intelligence/market_state.py`
- `tests/test_market_state.py`

Contratto applicato:
- il timestamp MT5 identifica il bar open;
- `available_at` della barra è il successivo bar open;
- `latest_ohlc` può selezionare soltanto barre con `available_at <= as_of`;
- feature e regime sono allineati alla barra OHLC selezionata;
- se nessuna barra chiusa è provatamente disponibile, lo snapshot espone `observations.status=INSUFFICIENT_DATA`, `latest_ohlc=null`, regime UNKNOWN e una motivazione in `missing_information`;
- `as_of` omesso usa l'ultimo open osservato come cutoff, che prova la chiusura della barra precedente, non dell'ultima barra.

La patch ha anche ripristinato le righe contenenti sequenze letterali `\\n` nel solo `market_state.py`, che rendevano malformata la sintassi del file. Non è stata estesa ad altri moduli.

Test aggiunti:
- selezione della sola barra la cui chiusura è provata dal successivo open;
- allineamento delle feature alla barra selezionata;
- stato INSUFFICIENT_DATA quando nessuna barra è chiusa/disponibile.

**Limiti residui:** sorting silenzioso e duplicati delle barre restano A-022 / contratto input separato; semantica temporale di eventi diversi dalle barre non è stata riscritta in questa patch. L'anomalia di sequenze letterali `\\n` è stata osservata anche in `cli.py` e resta da auditare/correggere separatamente; non è stata modificata.

Commit runtime: `3e1352d812e35ccaff02d940b8c1e0765b72a9d0`.
Commit test: `71aca7b671b9f7686c61b3556d5430dd96c1602a`.

Nessun test, import, lint, replay, backtest, CI/Actions o MT5 è stato eseguito. Docs/17 §32.4 resta NON CHIUSO; nessun adapter metodologico implementato.


## Remediation A-035 — integrità sintattica della CLI (23 novembre 2026)

### Evidenza
La rilettura di `src/market_intelligence/cli.py` su `main` ha rilevato 21 sequenze letterali `\\n` incorporate in righe di codice, tra import multilinea, assegnazioni, argomenti di chiamata, dizionari e definizione degli argomenti argparse. Queste sequenze non erano separatori di riga: compromettevano la struttura sintattica del modulo.

### Correzione circoscritta
- Ripristinati i 21 separatori come newline reali in `src/market_intelligence/cli.py`.
- Aggiunto `tests/test_cli.py`, con un controllo statico che applica `ast.parse` al sorgente CLI senza importare il modulo né inizializzare servizi.
- Nessun altro comportamento CLI è stato modificato in questa tranche.

### Stato di verifica
- Contenuto aggiornato e commit GitHub registrati.
- Il test è stato scritto ma **NON eseguito**; nessun import, lint, test suite o CI/Actions avviato.
- La correzione non equivale a validazione runtime.

### Rilievi ancora aperti nella CLI
- A-001: import `Path` mancante nel ramo `--sessions-config`.
- A-002: `all_reference_levels` concatena livelli precedenti e sessionali ma non viene passato allo snapshot; la pipeline continua a usare soltanto `previous_levels`.
- A-010/A-018: gestione del cursor e contatori di sync failure da riesaminare nel flusso CLI insieme ai contratti MT5/storage.
- La normalizzazione `sort_values(...).drop_duplicates(...)` in `cmd_analyze_features` può nascondere anomalie di ordine/duplicati prima della validazione: collegata ad A-022/A-023, non corretta qui.

### Inventario test
L'inventario statico passa da 13 a 14 file test e da 63 a 64 funzioni `test_*` per nome. Il nuovo test copre soltanto la parsabilità del sorgente CLI, non il comportamento dei comandi.

### Prossimo passo
Proseguire con A-001 come correzione separata solo dopo aver completato la lettura del flusso CLI e dei contratti di configurazione; mantenere distinti A-002 e i rischi di sync/cursor. Nessun test deve essere eseguito finché resta attivo il vincolo operativo.


## Remediation A-001 — import Path per session configuration (23 novembre 2026)

La CLI usa `Path(args.sessions_config)` quando è fornito `--sessions-config`, ma il simbolo non era importato nel modulo. Aggiunto `from pathlib import Path` in `src/market_intelligence/cli.py`.

Aggiunto in `tests/test_cli.py` un controllo AST che verifica la presenza dell'import da `pathlib`. Il test è scritto ma **NON eseguito**. La correzione elimina il NameError staticamente individuato, ma non dimostra il corretto parsing/uso di ogni schema JSON di sessione.

Commit runtime: `8c1617ad7f3503e193c00572196d5f8fc5b3a444`. Commit test: `f1be9af309599b4df0758755a59870dd4fd1be43`.

A-002 resta aperto: `all_reference_levels` è calcolato ma non consumato. Nessun test/import/lint/CI/Actions eseguito.


## Remediation A-002 — Reference Levels nello snapshot Market State (23 novembre 2026)

### Contratto e compatibilità
La CLI calcolava `all_reference_levels = concat(previous_levels, session_levels)` ma passava allo snapshot soltanto `previous_levels`. La separazione dei file Parquet resta invariata; la composizione è esposta nello snapshot tramite un nuovo campo `reference_levels`, che conserva i campi specifici di ciascuna famiglia (es. `reference_period` per livelli precedenti, `session_name/timezone/session_date` per livelli sessionali) oltre ai campi comuni `level_id`, `level_type`, `price`, `available_at`, `source_timeframe`, `source`.

- `liquidity_levels` è mantenuto per compatibilità e continua a contenere i livelli già passati dal chiamante.
- `reference_levels` è il nuovo insieme aggregato e viene filtrato point-in-time su `available_at <= as_of`.
- La CLI passa ora `all_reference_levels` a `build_market_state()`.
- La versione dello snapshot è stata incrementata da `0.1.0` a `0.2.0` per rendere esplicita l'estensione del contratto.
- I file Parquet separati e la tabella SQLite restano invariati: SQLite conserva il payload JSON completo, quindi il nuovo campo è persistito senza migrazione SQL.

### Test aggiunto
In `tests/test_market_state.py` aggiunto un caso deterministico con un livello previous-period, un session level disponibile entro `as_of` e un session level futuro. Le aspettative verificano:
1. schema `0.2.0`;
2. conservazione del vecchio campo `liquidity_levels`;
3. presenza dei due livelli noti in `reference_levels`;
4. esclusione del livello futuro;
5. mantenimento dei metadati specifici di origine.

Test scritto ma **NON eseguito**. Non sono stati eseguiti test/import/lint/CI/Actions né replay/backtest/MT5.

### Stato
A-002 è corretto a livello di flusso e contratto del payload. Resta necessaria la verifica statica di eventuali consumer esterni del JSON; nessuna migrazione SQL è richiesta dallo schema SQLite attuale, che archivia il payload integralmente come JSON.


### Inventario statico aggiornato dopo A-002 — 23 novembre 2026

- Test file: 14.
- Funzioni nominate `test_*`: 65 (conteggio statico, non eseguito).
- Il conteggio include il test A-035 CLI syntax, il controllo A-001 sull'import `Path` e il nuovo test A-002 per i reference levels aggregati/PIT.
- Market State schema: `0.2.0`; il payload introduce `reference_levels`, mentre `liquidity_levels` resta disponibile.


## Remediation A-010 — blocco cursore su fetch incrementale potenzialmente troncato (23 novembre 2026)

### Evidenza statica
`MT5Adapter.fetch_rates()` imposta `cursor_lag_may_be_truncated=True` quando il numero di barre richiesto raggiunge `MAX_INCREMENTAL_BARS`. Prima della correzione, `cmd_sync()` ignorava il flag e avanzava sempre il cursore all'ultima barra restituita. Un batch potenzialmente incompleto poteva quindi rendere irrecuperabili le barre non ancora scaricate.

### Correzione
- Introdotto `_cursor_advance_allowed(fetch_meta)` in `cli.py`, con comportamento fail-closed sul flag di possibile troncamento.
- Le barre ricevute e accettate dal quality gate vengono comunque persistite in Parquet.
- La sync run viene registrata con stato `PARTIAL_CURSOR_HELD` e motivazione esplicita quando il fetch raggiunge il cap.
- In tale condizione il cursore non viene avanzato; l'output espone il cursore precedente e il comando restituisce codice 2 per distinguere la sincronizzazione incompleta da SUCCESS.
- Se il flag è falso o assente, il comportamento precedente di avanzamento resta invariato.

### Test e limiti
- Aggiunti due test deterministici per la decisione di avanzamento del cursore in `tests/test_cli.py`.
- Test scritti ma **NON eseguiti**; nessun import, lint, test suite, CI/Actions o MT5 avviato.
- La guardia dipende dalla correttezza del metadato prodotto dall'adapter. Non prova che tutti i casi di history gap siano rilevati: il calendario broker e la completezza effettiva del feed restano problemi separati.
- A-018 resta aperto: il ramo eccezioni registra ancora `received_bars=0` e non conserva la fase/quantità effettiva se il fallimento avviene dopo fetch o persistenza parziale.
- La persistenza Parquet e il cursore non sono ancora una transazione atomica/recoverable (A-016).

Commit runtime: `eb8c6af79dab39a2b2d8f686ef2c3c831e58bddc`. Commit test: `e247baa13fa4cb000510b24aacf8526a070ccae1`.

### Inventario statico
14 file test; 67 funzioni `test_*` per nome. Conteggio statico, nessuna suite eseguita.

## Remediation A-018 — accounting delle sync failure (23 novembre 2026)

### Evidenza e correzione statica
- cmd_sync() mantiene la fase più avanzata confermata: STARTED, FETCHED, VALIDATED, PERSISTED, CURSOR_ADVANCED o CURSOR_HELD.
- Il record FAILED conserva numero di barre effettivamente ricevute, primo/ultimo timestamp e percorsi Parquet restituiti dalla persistenza, quando disponibili.
- Il campo error include fase e tipo/messaggio dell'eccezione; i fallimenti precedenti al fetch restano correttamente a zero barre.
- La registrazione SUCCESS / PARTIAL_CURSOR_HELD è stata spostata dopo l'operazione sul cursore. Un errore durante l'avanzamento non lascia più un precedente record SUCCESS seguito da FAILED.
- sync_recorded evita una seconda registrazione di failure se il record finale è già stato scritto e un errore successivo si verifica nella sola emissione dell'output CLI.

### Limiti espliciti
- Questa correzione migliora l'audit trail, non rende atomici Parquet, cursore e data_sync_runs: A-016 resta aperto. Se il cursore è già avanzato e la successiva scrittura del record fallisce, la failure riporta phase=CURSOR_ADVANCED; il recupero transazionale resta da progettare in A-016.
- save_parquet() restituisce i percorsi solo al completamento: un errore interno durante una scrittura multi-partizione può lasciare artefatti parziali non enumerati nel record. Anche questo resta nel perimetro A-016.
- Nessun test/import/lint/CI/Actions/MT5/replay/backtest eseguito.

Test deterministici aggiunti in tests/test_cli.py per failure prima del fetch e dopo persistenza; scritti ma NON eseguiti.

Commit runtime A-018: 734f9271d05ebb1790d42c37233a201d3be49e8a (successivamente corretto l'inizializzazione delle variabili di fase nel commit 4e236cb161b1052abe60ad0a837325338a3918fe).
Commit test: 0800c0030f01641edf450bd6abf5f7c90ee5f161.

Inventario statico aggiornato: 14 file test, 69 funzioni test_* per nome. Conteggio statico; nessuna suite eseguita.


## A-016 — protocollo di recuperabilità: audit e decisione architetturale (23 novembre 2026)

### Evidenza runtime verificata su main
- `save_parquet()` fonde e sostituisce atomicamente ciascun `date=YYYY-MM-DD/bars.parquet`, ma il batch che interessa più date non è atomico. Un errore nel loop può lasciare alcune partizioni pubblicate e altre non aggiornate.
- I file temporanei usano il nome fisso `bars.parquet.tmp`: non sono isolati per run e non esiste un inventario persistente degli artefatti temporanei.
- `cmd_sync()` pubblica le partizioni, aggiorna l'instrument registry, avanza il cursore (se consentito) e registra infine il sync run. Sono transazioni/operazioni distinte.
- `data_sync_runs` non ha un run ID, un protocol state o una relazione esplicita con le partizioni scritte.
- `analyze-features` legge direttamente tutte le partizioni Parquet disponibili; non verifica l'esistenza di ingestioni incomplete.
- Il merge per timestamp rende il retry di parte delle scritture ragionevolmente idempotente, ma non rende il batch atomicamente visibile né dimostra che il contenuto letto appartenga a una sync completata.

### Failure windows
1. Crash durante il loop Parquet: un sottoinsieme delle partizioni può essere già stato sostituito; il cursore resta precedente.
2. Crash dopo tutte le partizioni e prima del cursore: i dati sono visibili ma la sync non è registrata come completata.
3. Crash dopo l'avanzamento del cursore e prima di `record_sync()`: il cursore può superare l'ultimo run registrato.
4. Errore di `record_sync()` dopo l'avanzamento: A-018 registra il tentativo FAILED con fase `CURSOR_ADVANCED`, ma non ripristina né riconcilia il cursore.
5. File temporaneo residuo: non esiste oggi un identificatore run-specifico per attribuirlo o decidere in sicurezza se eliminarlo.

### Decisione di progettazione — non ancora implementata
A-016 richiede un protocollo journaled, idempotente e fail-closed. Prima di modificare il runtime vanno fissati questi invarianti:
- ogni ingestione ha un `run_id` stabile e un record persistente creato **prima** della prima pubblicazione dati;
- il record descrive richiesta, cursore iniziale, finestra richiesta, partizioni attese, hash/identità dei file staged, fase e cursore candidato;
- i file staged sono univoci per run e non diventano input dei reader;
- il passaggio alla visibilità dei dati deve essere governato da un commit marker/manifest atomico oppure da un meccanismo equivalente che i reader rispettino;
- cursore e stato terminale del run devono essere aggiornati nella stessa transazione SQLite, solo dopo la prova che tutte le partizioni richieste siano pubblicate;
- un recovery manager deve riconciliare ogni run non terminale prima che sync successive o analisi leggano il dataset;
- retry e recovery devono essere idempotenti; nessun cursore può avanzare sulla sola base dell'ultimo timestamp ricevuto;
- errori, staging residuo, partizioni mancanti/hash discordanti e recovery non determinabile producono stato esplicito e bloccano la lettura/avanzamento, non SUCCESS.

### Dipendenze e cautela
- A-015 (migrazioni SQLite reali) è prerequisito per introdurre in sicurezza run journal, vincoli e schema versionato. Non aggiungere tabelle con `CREATE TABLE IF NOT EXISTS` fuori da una migrazione applicata.
- L'attuale layout `date=*/bars.parquet` viene letto direttamente da più funzioni: un manifest/version pointer richiede di aggiornare tutti i reader, non soltanto `cmd_sync()`.
- Non è ancora selezionata la strategia finale tra manifest atomico e journal con recovery/roll-forward; va scelta dopo aver mappato tutti i reader e le garanzie filesystem supportate su Windows.
- L'atomicità di `os.replace()` sul singolo file non va descritta come durabilità crash-safe: servono flush/fsync, gestione directory e comportamento esplicito per filesystem/Windows.

**Stato A-016: APERTO — audit e invarianti definiti; nessuna remediation runtime.** Non dichiarare ancora atomicità, consistenza end-to-end o recovery operativo.

### Vincoli della tranche
Nessun test/import/lint/CI/Actions/MT5/replay/backtest eseguito. Nessuna modifica runtime. Docs/17 §32.4 resta NON CHIUSO.


## A-015 — audit del sistema di migrazioni SQLite (23 novembre 2026)

### Evidenza runtime verificata su main
- `SQLiteStore.initialize()` esegue `connection.executescript(SCHEMA)`; lo schema contiene `CREATE TABLE IF NOT EXISTS` per le tabelle correnti e gli indici.
- Lo stesso script esegue incondizionatamente `INSERT OR IGNORE INTO schema_migrations(version) VALUES (1)` e `(2)`.
- Non esiste un registry di funzioni/script di migrazione numerati, né un dispatch basato sulla versione corrente, né un controllo di versione futura/non supportata.
- `CREATE TABLE IF NOT EXISTS` non aggiunge colonne o vincoli mancanti a tabelle già esistenti. L'inizializzazione può quindi terminare senza portare un DB legacy allo schema atteso.
- La presenza delle righe 1 e 2 in `schema_migrations` non prova che due migrazioni siano state applicate: nel codice attuale sono marcatori inseriti dallo schema bootstrap, non esecuzioni di trasformazioni.
- I test storage correnti verificano inizializzazione su database temporanei nuovi, persistenza cursore e snapshot; non costruiscono fixture di database legacy e non verificano rollback, migrazioni fallite, versione futura o schema incompatibile.

### Rischi concreti
1. **Falsa attestazione versione:** il DB registra 1 e 2 senza un corrispondente script applicato.
2. **Schema drift silenzioso:** tabelle preesistenti con colonne mancanti restano invariate, mentre il runtime assume lo schema corrente.
3. **Bootstrap non atomico come protocollo di migrazione:** non esiste una sequenza versionata con precondizioni, postcondizioni e rollback transazionale verificabile.
4. **Versione sconosciuta/futura:** non viene bloccato l'avvio se il DB dichiara una versione superiore a quella supportata.
5. **A-016 dipendente:** introdurre ingestion journal/run ID richiederà schema nuovo; farlo prima di una migrazione affidabile aumenterebbe il rischio di corruzione o falsa compatibilità.

### Decisione di progettazione — baseline prima della migrazione
Non assegnare ora significato retroattivo alle righe 1 e 2. La prima tranche A-015 deve distinguere:
- DB nuovo/vuoto: bootstrap controllato allo schema baseline;
- DB esistente con tabelle correnti ma senza storia attendibile: riconoscimento strutturale rigoroso e adozione baseline solo se tutte le precondizioni sono soddisfatte;
- DB parziale/incompatibile: errore esplicito, nessuna riparazione automatica distruttiva;
- DB con versione futura o record migrazione sconosciuti: fail-closed.

Prima di implementare serve inventario esatto delle tabelle/colonne/indici/constraint attesi e confronto con gli schemi storici effettivamente distribuiti. Il repository non consente di conoscere lo stato dei database locali degli utenti: nessuna supposizione sulla loro struttura o backup.

### Contratto minimo per il migration runner
- Migrazioni numerate, immutabili e forward-only; ogni numero identifica una trasformazione reale.
- Esecuzione ordinata dalla versione DB alla versione applicativa; ogni migrazione ha precondizioni e postcondizioni strutturali verificabili.
- Ogni migrazione e il relativo aggiornamento della versione devono appartenere alla stessa transazione SQLite, ove supportato dall'operazione.
- In caso di errore: rollback, versione precedente preservata, errore propagato; mai marcare una migrazione come applicata prima del completamento.
- Rilevare schema_migrations malformata, versioni duplicate/impossibili, versione futura, tabelle/colonne inattese o mancanti.
- Non usare `CREATE TABLE IF NOT EXISTS` come sostituto dell'upgrade di tabelle esistenti.
- Il bootstrap di un DB nuovo deve seguire lo stesso registro di migrazioni del DB aggiornato, così i due percorsi convergono sul medesimo schema.
- Test deterministici da scrivere: DB vuoto → latest; DB legacy supportato → latest e dati preservati; migrazione fallita → rollback/versione invariata; versione futura → blocco; schema legacy ambiguo → blocco; rerun → idempotenza senza riapplicare trasformazioni.

**Stato A-015: AUDIT COMPLETATO, REMEDIATION NON ANCORA IMPLEMENTATA.** Il baseline legacy non è ancora autorizzato finché non sono ricostruiti gli schemi storici e le precondizioni. A-015 resta prerequisito bloccante per A-016.

### Vincoli
Nessun test/import/lint/CI/Actions/MT5/replay/backtest eseguito. Nessuna modifica runtime o schema DB. Docs/17 §32.4 resta NON CHIUSO.


## A-015 — ricostruzione storica dello schema SQLite (24 novembre 2026)

**Stato: RICOSTRUZIONE DELLA STORIA GIT COMPLETATA PER LE REVISIONI DISPONIBILI; baseline legacy identificato a livello di repository; nessuna migrazione runtime implementata.**

### Metodo ed evidenze Git

È stato interrogato il log Git limitato a `src/market_intelligence/storage.py` e confrontato il contenuto del file nelle cinque revisioni che lo hanno modificato. La storia disponibile nel branch `main` restituisce:

| Commit | Data UTC | Modifica schema osservata | Interpretazione |
|---|---|---|---|
| `663b1f6ce5ac733169e0b2b51105c3ae2d77464c` | 23-11-2026 07:19:44 | Prima introduzione di `schema_migrations`, `instruments`, `data_sync_runs` e `idx_sync_symbol_time`; inserimento marker 1 | Prima forma strutturale osservabile (S1); marker 1 inserito dal bootstrap, non da un runner |
| `fa18ada75bc65796fb4e5feac64d88ad2644ad8a` | 23-11-2026 07:31:46 | Aggiunta `sync_cursors` con PK composta; inserimento marker 2; aggiunti metodi cursor | Evoluzione strutturale S2; il codice non esegue una migrazione numerata, ma crea la tabella con `CREATE TABLE IF NOT EXISTS` e inserisce il marker |
| `e4dac53299afb76c8215e2c0544f7776ecba10fe` | 23-11-2026 07:32:05 | Correzione dei valori passati a `record_instrument()`; nessuna modifica DDL | Nessuna nuova versione schema |
| `567196114652f2361aa0b0beefac39115981e9f7` | 23-11-2026 07:46:22 | Aggiunta `market_state_snapshots` e relativo indice; i marker restano 1 e 2 | Evoluzione strutturale S2+MS non versionata: non esiste evidenza Git di un marker 3 |
| `06ee02d9ba9726fe30fc87890627ad591b4ebe39` | 23-11-2026 07:46:56 | Correzione di una sequenza letterale `\\n` nel dizionario di `counts()`; nessuna modifica DDL | Solo correzione di formattazione/sintassi |

Non risultano altre revisioni Git di `storage.py` nel log interrogato. Questa conclusione riguarda la storia disponibile nella repository, non eventuali database modificati manualmente o copie locali non presenti nel repository.

### Forme strutturali ricostruite

**S1 — schema iniziale (commit 663b1f6):**
- `schema_migrations(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT ...)`;
- `instruments`: `id` PK; `broker` NOT NULL; `server` nullable; `symbol` NOT NULL; campi descrittivi/contrattuali nullable; `observed_at` NOT NULL; vincolo UNIQUE `(broker, server, symbol)`;
- `data_sync_runs`: `id` PK; source/symbol/timeframe/requested_bars/received_bars/status/started_at NOT NULL; timestamp, output_path, error e completed_at nullable;
- indice `idx_sync_symbol_time(symbol, timeframe, started_at)`;
- marker 1 inserito incondizionatamente dallo script schema.

**S2 — aggiunta cursori (commit fa18ada):**
- tutte le strutture S1;
- `sync_cursors(source, symbol, timeframe, last_closed_bar_time, updated_at)`, tutti NOT NULL, PK composta `(source, symbol, timeframe)`;
- marker 2 aggiunto allo script, ancora senza un migration runner o un dispatch di trasformazioni.

**S2+MS — aggiunta snapshot (commit 5671961):**
- tutte le strutture S2;
- `market_state_snapshots(snapshot_id TEXT PRIMARY KEY, instrument TEXT NOT NULL, as_of TEXT NOT NULL, schema_version TEXT NOT NULL, payload_json TEXT NOT NULL, created_at TEXT NOT NULL)`;
- indice `idx_market_state_instrument_time(instrument, as_of)`;
- nessun incremento del marker oltre 2 e nessuna migrazione numerata registrata per questa aggiunta.

### Conseguenza: i marker storici non sono una prova sufficiente

I valori 1 e 2 descrivono l'intenzione storica degli script di bootstrap, ma non attestano che una trasformazione sia stata applicata a ogni database. Le revisioni S1/S2/S2+MS dimostrano l'evoluzione del DDL nel repository; non dimostrano lo stato di ciascun database locale. In particolare:
- un DB S1 può avere soltanto marker 1;
- un DB S2 può avere marker 1 e 2;
- un DB S2+MS può avere ancora marker 1 e 2, perché la tabella snapshot è stata aggiunta senza marker 3;
- un DB con marker e struttura non coerenti, oggetti parziali, colonne/indici inattesi o vincoli diversi non può essere promosso sulla sola base del numero di versione.

La tabella `instruments` conserva inoltre il vincolo storico UNIQUE con `server` nullable. La semantica SQLite per valori NULL non garantisce unicità delle righe quando `server IS NULL`; questo resta il rilievo A-014 separato e non va corretto incidentalmente durante la baseline A-015.

### Matrice preliminare di riconoscimento

| Stato osservato | Trattamento candidato del migration runner | Motivazione |
|---|---|---|
| DB vuoto, senza oggetti applicativi | Bootstrap attraverso il registro numerato fino allo schema latest | Percorso nuovo e legacy devono convergere |
| S1 esatto con marker coerente | Riconoscere la baseline S1 e applicare in ordine le trasformazioni successive | DDL dimostrato dal commit iniziale |
| S2 esatto con marker coerente | Riconoscere S2 e applicare le trasformazioni successive | DDL cursori dimostrato dal commit fa18ada |
| S2+MS esatto con marker 1/2 | Riconoscere l'estensione snapshot non versionata solo tramite fingerprint strutturale completo; adottare la baseline corrispondente senza fingere che un marker 3 fosse storicamente scritto | DDL snapshot dimostrato dal commit 5671961 |
| Marker e DDL discordanti, schema parziale/ambiguo, indici o constraint non attesi | Fail closed, nessuna riparazione automatica | La storia Git non autorizza a inferire o ricostruire dati mancanti |
| Versione dichiarata futura o record di migrazione sconosciuti | Fail closed | Evitare downgrade o interpretazioni non supportate |

La matrice è preliminare: prima del codice occorre fissare fingerprint esatti tramite `PRAGMA table_info`, `PRAGMA index_list`, `PRAGMA index_info`, `PRAGMA foreign_key_list` e lettura dei DDL in `sqlite_master`, includendo vincoli UNIQUE e PK. Le verifiche dovranno distinguere gli indici espliciti dagli autoindici dei vincoli.

### Decisioni e limiti

1. Non attribuire retroattivamente una migrazione 3 al commit 5671961: storicamente non è stata registrata.
2. Il futuro schema registry potrà introdurre una versione 3 canonica per l'aggiunta di `market_state_snapshots`, ma dovrà prevedere un percorso di adozione legacy S2+MS verificato strutturalmente, distinto dall'esecuzione della trasformazione su S2.
3. Il bootstrap di un DB vuoto dovrà eseguire lo stesso registro numerato del percorso upgrade, senza un secondo DDL parallelo.
4. Nessuna migrazione deve usare `CREATE TABLE IF NOT EXISTS` come prova di upgrade; precondizioni e postcondizioni vanno verificate esplicitamente.
5. La correzione A-014 (unicità con server NULL) è fuori da questa tranche: va pianificata come trasformazione separata, con politica di deduplicazione e conservazione dati approvata.
6. Non è stata eseguita alcuna query su database locali dell'utente e non si presume che esistano o che siano in uno specifico stato.

**Prossimo passo A-015:** completare la specifica del fingerprint strutturale atteso per S1, S2 e S2+MS; verificare i consumer del database e i test storage esistenti; quindi definire le migrazioni canoniche e i casi di adozione legacy prima di modificare `storage.py`.

**Vincoli rispettati:** nessun test, import, lint, backtest, replay, GitHub Actions/CI, MT5 o ordine eseguito. Nessuna modifica runtime o schema database. Docs/17 §32.4 resta NON CHIUSO.


## A-015 — fingerprint strutturale e consumer SQLite (24 novembre 2026)

**Stato: SPECIFICA DEL FINGERPRINT COMPLETATA SU DDL E REVISIONI GIT; consumer runtime/test mappati staticamente; migration runner NON implementato.**

### 1. Contratto di fingerprint

Il riconoscimento legacy non deve basarsi soltanto su `schema_migrations.version`. Deve confrontare, con interrogazioni read-only:
- insieme esatto delle tabelle applicative;
- colonne ordinate di ogni tabella tramite `PRAGMA table_info`: nome, tipo dichiarato, not-null, default e posizione PK;
- vincoli UNIQUE/PK attraverso `PRAGMA index_list` e `PRAGMA index_info`, distinguendo gli indici espliciti dagli autoindici;
- indici espliciti e rispettivi ordinamenti/colonne;
- foreign key tramite `PRAGMA foreign_key_list`;
- oggetti applicativi inattesi in `sqlite_master` (view, trigger, tabelle o indici non previsti);
- righe e sequenza di `schema_migrations`.

Le verifiche devono essere eseguite prima di qualsiasi DDL o scrittura. L'attivazione di `PRAGMA foreign_keys=ON` è una configurazione di connessione, non una trasformazione dello schema.

### 2. Fingerprint atteso — oggetti comuni

**schema_migrations**
- `version INTEGER PRIMARY KEY`;
- `applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))`;
- nessuna FK; nessun indice esplicito.

**instruments**
- colonne, nell'ordine: `id INTEGER PRIMARY KEY`; `broker TEXT NOT NULL`; `server TEXT NULL`; `symbol TEXT NOT NULL`; `description TEXT NULL`; `currency_base TEXT NULL`; `currency_profit TEXT NULL`; `currency_margin TEXT NULL`; `contract_size REAL NULL`; `tick_size REAL NULL`; `tick_value REAL NULL`; `volume_min REAL NULL`; `volume_max REAL NULL`; `volume_step REAL NULL`; `digits INTEGER NULL`; `trade_mode INTEGER NULL`; `observed_at TEXT NOT NULL`.
- vincolo UNIQUE ordinato `(broker, server, symbol)`, rilevato come autoindice unique; nessuna FK.

**data_sync_runs**
- colonne, nell'ordine: `id INTEGER PRIMARY KEY`; `source TEXT NOT NULL`; `symbol TEXT NOT NULL`; `timeframe TEXT NOT NULL`; `requested_bars INTEGER NOT NULL`; `received_bars INTEGER NOT NULL`; `first_timestamp TEXT NULL`; `last_timestamp TEXT NULL`; `output_path TEXT NULL`; `status TEXT NOT NULL`; `error TEXT NULL`; `started_at TEXT NOT NULL`; `completed_at TEXT NULL`.
- indice esplicito non-unique `idx_sync_symbol_time(symbol, timeframe, started_at)`; nessuna FK.

### 3. Fingerprint per versione strutturale

**S1 — marker [1]**
- oggetti applicativi: `schema_migrations`, `instruments`, `data_sync_runs`;
- indici espliciti: solo `idx_sync_symbol_time`;
- nessuna `sync_cursors`, nessuna `market_state_snapshots`;
- marker ammessi: esattamente `[1]`.

**S2 — marker [1, 2]**
- tutte le strutture S1;
- `sync_cursors`, colonne ordinate: `source TEXT NOT NULL`, `symbol TEXT NOT NULL`, `timeframe TEXT NOT NULL`, `last_closed_bar_time TEXT NOT NULL`, `updated_at TEXT NOT NULL`;
- PK ordinata `(source, symbol, timeframe)`, autoindice PK;
- marker ammessi: esattamente `[1, 2]`.

**S2+MS — marker storici [1, 2]**
- tutte le strutture S2;
- `market_state_snapshots`, colonne ordinate: `snapshot_id TEXT PRIMARY KEY`, `instrument TEXT NOT NULL`, `as_of TEXT NOT NULL`, `schema_version TEXT NOT NULL`, `payload_json TEXT NOT NULL`, `created_at TEXT NOT NULL`;
- indice esplicito non-unique `idx_market_state_instrument_time(instrument, as_of)`;
- marker storici ammessi: esattamente `[1, 2]`; non esiste prova storica di marker 3.

Nota SQLite: per colonne `INTEGER PRIMARY KEY`, `PRAGMA table_info.notnull` può riportare 0 anche se la chiave non ammette NULL; il fingerprint deve confrontare la PK e non inferire il vincolo dal solo campo notnull. Per PK non INTEGER e UNIQUE, confrontare anche gli autoindici e l'ordine delle colonne.

### 4. Classificazione e transizioni ammesse

| Fingerprint | Marker | Classificazione | Azione consentita |
|---|---|---|---|
| Nessun oggetto applicativo | assenti | EMPTY | Bootstrap esclusivamente tramite migration registry |
| S1 esatto | [1] | LEGACY_S1 | Applicare v2 e v3 in transazioni ordinate |
| S2 esatto | [1,2] | LEGACY_S2 | Applicare v3 |
| S2+MS esatto | [1,2] | LEGACY_S2_MS_UNVERSIONED | Adozione v3: registrare il marker soltanto dopo fingerprint completo; non ricreare la tabella |
| Oggetti parziali, colonne/indici/constraint diversi, marker non consecutivi o discordanti | qualsiasi altro | AMBIGUOUS | Fail closed, nessuna modifica |
| Versione > latest supportata o versione non riconosciuta | futura/sconosciuta | FUTURE_OR_UNKNOWN | Fail closed |

Il migration runner dovrà trattare v3 in modo idempotente e distinguere due casi verificati: creare `market_state_snapshots` se il fingerprint è S2; adottare la struttura già esistente se il fingerprint è S2+MS. Non deve mai usare `CREATE TABLE IF NOT EXISTS` come prova di migrazione.

### 5. Consumer e compatibilità applicativa

La scansione statica dei file Python presenti individua questi consumer diretti di `SQLiteStore`/schema:
- `src/market_intelligence/cli.py`: `initialize()` in `status`, `sync-candles` e `analyze-features`; scrittura strumenti, sync run, cursori e Market State; lettura cursore e conteggi.
- `tests/test_market_state.py`: inizializzazione storage e ciclo `record_market_state` / `counts` / `latest_market_state`.
- `tests/test_quality.py`: inizializzazione storage e persistenza/monotonicità del sync cursor.
- gli altri test Python presenti non mostrano riferimenti diretti alle tabelle SQLite o a `SQLiteStore` nella scansione testuale effettuata.

Non risultano altri moduli runtime che aprano direttamente il database o eseguano SQL sulle tabelle applicative; il consumer di produzione è centralizzato nella CLI tramite `SQLiteStore`. La scansione è statica e non equivale a una prova dinamica di assenza di accessi indiretti.

### 6. Compatibilità e preservazione dati

- Nessuna migrazione deve ricreare o svuotare `instruments`, `data_sync_runs`, `sync_cursors` o `market_state_snapshots`.
- Le trasformazioni v2/v3 aggiungono soltanto le strutture mancanti e il marker di versione nella stessa transazione.
- L'adozione legacy S2+MS deve preservare byte e righe di snapshot: solo dopo fingerprint esatto si registra la versione canonica 3.
- Le righe storiche `schema_migrations` non vengono riscritte né reinterpretate; la riga 3, se adottata, è una registrazione attuale dell'adozione riconosciuta, non una dichiarazione che il commit storico l'avesse scritta.
- A-014 resta separato: il vincolo UNIQUE su `(broker, server, symbol)` non garantisce unicità con `server IS NULL`. Non modificare né deduplicare `instruments` nell'ambito di A-015 senza policy dedicata.

### 7. Criteri di accettazione prima della modifica runtime

1. Fingerprint read-only esatto per EMPTY, S1, S2 e S2+MS.
2. Rifiuto di marker/DDL discordanti, schema parziale, oggetti inattesi e versioni future.
3. Bootstrap EMPTY tramite lo stesso registry usato dagli upgrade.
4. Migrazioni forward-only e transazionali; rollback integrale se una precondizione/postcondizione fallisce.
5. Conservazione verificata di tutte le righe esistenti nei quattro insiemi dati.
6. Rerun idempotente senza alterazioni.
7. Test deterministici scritti per ciascuna classe e per failure injection; nessuna esecuzione senza autorizzazione.
8. Nessun cambiamento ai consumer CLI oltre alla chiamata al migration runner, se necessaria.

**Prossimo passo:** implementare in `storage.py` il riconoscitore strutturale read-only e il migration registry, mantenendo API e consumer esistenti. Scrivere i test di fingerprint/migrazione senza eseguirli. A-016 resta bloccato fino alla chiusura verificata di A-015.


## A-015 — primo migration runner runtime e test (24 novembre 2026)

**Stato: IMPLEMENTAZIONE INIZIALE PRESENTE SU MAIN; test deterministici SCRITTI ma NON ESEGUITI; validazione runtime NON ESEGUITA; A-015 NON ANCORA CHIUSO.**

### Modifiche runtime

`src/market_intelligence/storage.py` ora contiene:
- registry forward-only v1/v2/v3;
- bootstrap di database vuoto attraverso lo stesso registry;
- classificazione read-only dei fingerprint S1, S2, S2+MS e current;
- controllo marker/struttura e rifiuto di schemi ambigui/futuri;
- transazione `BEGIN IMMEDIATE` che comprende DDL, marker e postcondizioni;
- rollback integrale in caso di eccezione;
- adozione S2+MS: v3 registra l'adozione dopo il fingerprint, senza ricreare la tabella snapshot;
- API `SQLiteStore` esistenti mantenute.

La versione canonica latest è ora 3. Il marker 3 per S2+MS è una registrazione di adozione eseguita dal nuovo runner, non un marker attribuito retroattivamente ai commit storici.

### Test scritti

Nuovo file `tests/test_storage_migrations.py`:
- bootstrap EMPTY;
- upgrade S1;
- upgrade S2;
- adozione S2+MS e conservazione snapshot;
- idempotenza;
- schema parziale/ambiguo;
- versione futura;
- marker/struttura discordanti;
- indice inatteso;
- rollback di DDL e marker dopo failure injection.

I test non sono stati eseguiti, in conformità al vincolo dell'utente. Non dichiarare il migration runner validato o funzionante fino a quando l'utente non autorizza i test e questi non passano.

### Verifiche statiche e limiti residui

- API pubbliche e query esistenti di `SQLiteStore` sono state mantenute.
- I consumer diretti identificati restano CLI, `test_market_state.py` e `test_quality.py`; il nuovo file aggiunge la copertura migration.
- Il fingerprint confronta colonne, tipi, nullability, default, PK, indici/constraint, foreign key e oggetti applicativi.
- Nessun DB locale utente è stato aperto o modificato.
- Nessun test, import, lint, CI/Actions, replay, backtest o operazione MT5 è stato eseguito.

**Review statica ancora necessaria prima della chiusura A-015:** verificare la compatibilità effettiva delle PRAGMA SQLite sull'ambiente target e l'esatto fingerprint contro fixture legacy rappresentative; valutare ulteriori failure injection nelle fasi v1/v3 e marker negativi/mismatch; duplicati e valori testuali non sono rappresentabili nel fingerprint conforme INTEGER PRIMARY KEY. Il test su schema futuro copre il marker 4 su struttura S2+MS, non ogni possibile schema futuro.

A-016 resta bloccato fino a validazione autorizzata e chiusura A-015. A-014 resta separato. Docs/17 §32.4 resta NON CHIUSO.


### Nota di review statica — marker e oggetti SQLite

La query di inventario degli oggetti applicativi usa ora il prefisso interno SQLite letterale (`GLOB 'sqlite_*'`) invece del pattern `LIKE`, il cui underscore sarebbe un wildcard. È stato aggiunto il test per marker negativo.

Con la fingerprint attesa, `schema_migrations.version` è `INTEGER PRIMARY KEY`: valori duplicati e valori testuali non sono rappresentabili in una tabella conforme; una tabella con tipo/PK differente viene rifiutata dal fingerprint. Il caso negativo è invece rappresentabile e deve fallire per discordanza marker/struttura. Non dichiarare coperti test di marker duplicati o testuali.

Questa è una review statica del codice sorgente e dei test scritti; non sostituisce l'esecuzione autorizzata né la verifica sull'ambiente SQLite target.


### Estensione del fingerprint strutturale

Il riconoscitore ora usa anche:
- `PRAGMA table_list` per rifiutare tabelle non-rowid o STRICT rispetto alla baseline storica;
- `PRAGMA index_xinfo` per confrontare ordine asc/desc e collation delle colonne chiave, oltre a nome, unicità, origine e partial flag;
- filtro degli oggetti interni tramite prefisso GLOB letterale.

Aggiunto test deterministico scritto per collation inattesa su un indice esistente. Anche questo test NON è stato eseguito. La baseline attesa resta quella ricostruita dai DDL storici; la compatibilità effettiva con la versione SQLite dell'ambiente target deve essere confermata soltanto dopo autorizzazione ai test.


### Review statica successiva — normalizzazione DEFAULT e limite CHECK (24 novembre 2026)

La review ha individuato e corretto un difetto nella normalizzazione dei default SQL: la versione precedente rimuoveva ogni whitespace, anche dentro le stringhe letterali, rischiando di considerare equivalenti default semanticamente diversi (per esempio `'a b'` e `'ab'`). `_normalize_default()` ora elimina il whitespace solo fuori dai literal SQL, gestisce quote SQL raddoppiate e rimuove parentesi esterne soltanto quando racchiudono l'intera espressione. Aggiunto test deterministico per preservare gli spazi nei literal e distinguere i due default. **Test scritto, non eseguito.**

**Limite residuo rilevato:** le PRAGMA attuali (table_info, table_list, index_list/index_xinfo, foreign_key_list) non espongono i vincoli `CHECK` di tabella. Un database con colonne e indici identici ma con un CHECK aggiuntivo potrebbe quindi superare il fingerprint corrente. Non dichiarare il fingerprint completo rispetto a tutti i constraint. Prima della chiusura A-015 occorre aggiungere un confronto sicuro delle definizioni DDL in `sqlite_master` (o una verifica equivalente che rilevi CHECK e altri constraint non rappresentati dalle PRAGMA), con fixture negativa deterministica. Non eseguire test senza autorizzazione esplicita.

Commit runtime normalizzazione: `10953c03af57a2e2defd2248e17a9958fae1dfd9`.
Commit test: `0a706ec891c3bb6327fd843496b577ad39244e76`.

Stato A-015: implementazione iniziale presente; review statica in corso; non validato e non chiuso. A-016 resta bloccato. Docs/17 §32.4 resta NON CHIUSO.


### Remediation mirata — rilevamento CHECK nel fingerprint (24 novembre 2026)

Il fingerprint ora ispeziona anche il DDL delle tabelle in `sqlite_master` con uno scanner lessicale che ignora stringhe quotate, identificatori quotati e commenti SQL; un token `CHECK` non quotato seguito da parentesi viene rifiutato. Aggiunta fixture negativa: ricrea `instruments` con colonne e indici compatibili ma con un CHECK aggiuntivo, e richiede fail-closed senza mutazioni. Test scritto, NON eseguito.

Commit runtime: `56ea12d51caea54f19e6ea016a809d0fe247363b`.
Commit test: `9baa68f0807774537d002d526c09c50212871b41`.

**Limite residuo:** questo controllo chiude il caso CHECK individuato, ma non equivale ancora a un confronto canonico integrale del DDL. Varianti di constraint o clausole di colonna non esposte dalle PRAGMA e diverse da CHECK devono ancora essere valutate. Non dichiarare A-015 chiuso finché il perimetro dei constraint legacy non è coperto e i test non sono eseguiti con autorizzazione.


### Review scanner CHECK — gestione commenti SQL (24 novembre 2026)

Rilevato e corretto un difetto nel salto dei commenti `--`: il codice cercava la sequenza letterale backslash+n invece del carattere newline. Ora il commento termina alla nuova riga effettiva. Aggiunti due test deterministici scritti: (1) parola CHECK dentro commento e literal non deve produrre falso positivo; (2) CHECK reale deve essere rilevato. Test NON eseguiti.

Commit runtime: `066247c4fa437f38b180fa78c7d84ed1d7934068`.
Commit test: `77031182d34b911608b8035785a597c8c1ae9cc6`.

Il controllo resta un rilevatore mirato dei CHECK, non una canonicalizzazione integrale del DDL. A-015 resta aperto e non validato.


### Estensione A-015 — confronto canonico del DDL (24 novembre 2026)

Il fingerprint non si limita più alle PRAGMA e al rilevamento mirato di CHECK: ora tokenizza e confronta il DDL memorizzato in `sqlite_master` con le definizioni attese per ciascuna tabella legacy e per gli indici espliciti. La tokenizzazione ignora differenze di spaziatura/commenti e normalizza gli identificatori non quotati; conserva invece il contenuto e il case dei token quotati, inclusi i literal, così da non collassare valori SQL distinti.

Questo controllo rileva anche differenze non esposte da `table_info`, ad esempio una collation aggiunta a una colonna non indicizzata, e clausole DDL inattese. Le PRAGMA restano come controlli strutturali indipendenti (colonne, PK, indici, ordinamento/collation, foreign key, table flags); il confronto DDL ne completa la verifica, non le sostituisce.

Test deterministici aggiunti:
- rifiuto di una collation `NOCASE` introdotta su una colonna non indicizzata;
- distinzione tra literal SQL con case diverso;
- normalizzazione del case degli identificatori non quotati;
- conservazione del case dei token quotati.

Test NON eseguiti. La canonicalizzazione è intenzionalmente conservativa: differenze di quoting non equivalenti potrebbero produrre un rifiuto fail-closed, mai un'adozione permissiva.

Commit runtime DDL compare: `3303a73e6eb1df436bc285a9e4bf4f3e4118e634`; correzione case literal: `468c79ed2fe0cbd0e912ba0d506a695ba22e8da9`; hardening token quotati: `4707c3537f03bd5f571c37a71b79008f57a60756`.
Commit test: `fbf54348bbf6c2662fa993ca4eb32540d1e35cf5`; test case literal: `066764c93bb7e59154e7f945b4ecb5384875f8bb`; test token quotati: `94f8779eecfd8464dc37bb939171cf6f9d04c044`.

A-015 resta NON VALIDATO: serve esecuzione autorizzata dei test, inclusa compatibilità delle PRAGMA sulla versione SQLite target. A-016 resta bloccato.


### Review A-015 — rollback v3 e consolidamento DDL (24 novembre 2026)

La review dei test ha trovato un riferimento a un helper non definito nel test della collation su colonna non indicizzata. Corretto il test affinché invochi direttamente `_fingerprint_matches(connection, 1)` e verifichi il rifiuto del fingerprint.

Aggiunti test deterministici di failure injection dopo l'esecuzione completa della migrazione v3, per entrambi i percorsi:
- S2: creazione di `market_state_snapshots`, indice e marker 3; l'eccezione deve annullare DDL e marker.
- S2+MS: adozione della tabella snapshot esistente e inserimento marker 3; l'eccezione deve annullare il marker preservando tabella e righe preesistenti.

Semplificazione: rimosso lo scanner lessicale CHECK separato. Il confronto canonico dell'intero DDL tabella ora intercetta CHECK e tutte le altre differenze DDL rispetto alla baseline attesa; mantenere due scanner distinti avrebbe duplicato la logica e aumentato la superficie di errore. Il test negativo con CHECK aggiuntivo resta come fixture di regressione sul fingerprint completo.

Test scritti, NON eseguiti. Nessuna validazione runtime dichiarata.
Commit test: `6974c344f13fbefedca1cfc11452215026a5bd7e`, `dbb050ce9251422e24f3bfee8b7fb4ab43173669`.
Commit runtime: `b1b16c4f240f6446b94ea4dc37304249a4996edd`.

A-015 resta aperto fino all'esecuzione autorizzata e al superamento della suite.


## Nuova linea bot — Risk Engine position sizing (24 novembre 2026)

Per evitare che la roadmap resti assorbita dalla sola remediation infrastrutturale, è stata avviata una linea di progettazione del bot su un componente deterministico indipendente dagli adapter metodologici: il calcolo della dimensione candidata della posizione.

Nuovo documento: `docs/38_RISK_ENGINE_POSITION_SIZING_CONTRACT.md`.

Perimetro deliberatamente ristretto:
- definisce input account/instrument/proposal e policy esplicita approvata dall'operatore;
- specifica la perdita per lotto usando tick size e tick value avverso nella valuta conto, più un cost buffer esplicito;
- prescrive aritmetica decimale, volume grid broker e arrotondamento esclusivamente per difetto;
- distingue `SIZED_CANDIDATE` da qualsiasi approvazione finale;
- blocca dati UNKNOWN/STALE, conversioni implicite e tick value non verificato;
- elenca test deterministici e dipendenze da chiarire prima del runtime.

Gap emerso: il campo storico `tick_value` in storage non è ancora dimostrato equivalente a `loss_tick_value_account_currency_per_lot`; prima dell'implementazione va verificata la semantica del dato MT5/broker e la valuta. Il position sizing non copre ancora margine, esposizione, drawdown, perdita giornaliera o correlazioni: questi restano nel Risk Gate completo.

Stato: specifica iniziale pubblicata; nessun runtime/test modificato o eseguito; nessuna operatività autorizzata. La specifica non chiude A-015/A-016 né il gate metodologico docs/17 §32.4.


### Risk Engine — capability gap verificato staticamente (24 novembre 2026)

La lettura di `mt5_adapter.py` e `storage.py` conferma che il runtime persiste `trade_tick_size` e `trade_tick_value` generico, ma non un valore loss-side esplicito; `account_context()` non fornisce equity, balance o margine disponibile. Non è presente uno snapshot account/posizioni versionato per il Risk Engine. Dettaglio e contratto: docs/38 §8.

Il prossimo task indipendente è definire il data contract read-only per account, specifiche di rischio strumento e posizioni aperte. Non calcolare size su campi generici non verificati e non collegare il lavoro a ordini o operatività.


## 2026-11-24 — Risk Engine: contratto input snapshots

Creato `docs/39_RISK_INPUT_SNAPSHOTS_CONTRACT.md` per definire:
- AccountSnapshot (equity, balance, margini, valuta);
- InstrumentRiskSnapshot (tick size, tick value raw/loss/profit, valute, contract size, volume grid);
- OpenPositionExposureSnapshot (query status, coverage, posizioni e stop espliciti).

Il contratto formalizza differenze critiche: query fallita vs nessuna posizione, stop assente vs rischio zero, raw broker field vs valore normalizzato, snapshot fresco vs stale e identità temporale/account coerente. Le funzioni MT5 citate sono candidate di mapping, non capability runtime già implementate o verificate sul terminale.

Nessun codice runtime/test modificato o eseguito. Prossimo passo: definire persistenza append-only e adapter read-only, dopo review del data contract e senza invocare MT5 in questa tranche.



### A-036 — mapping MT5 contract size errato nel persistence layer (24 novembre 2026)

**Evidenza statica:** `MT5Adapter.instrument_info()` restituisce il campo MT5 `trade_contract_size` (MetaQuotes `symbol_info()`), mentre `SQLiteStore.record_instrument()` leggeva `contract_size`. Il valore veniva quindi persistito come NULL anche quando il broker lo forniva.

**Correzione:** il mapping ora legge `trade_contract_size` e lo salva nella colonna SQLite stabile `contract_size`. Aggiunto `tests/test_storage_instruments.py` per verificare il dato persistito. Test scritto, NON eseguito.

**Impatto:** specifiche contrattuali incomplete nello storage; rilevante per il Risk Engine e per la corretta interpretazione dello strumento. Nessuna migrazione schema necessaria: la colonna esiste già.

**Limiti:** il fix non risolve la mancanza di persistenza per tick value loss/profit separati, né la valuta/unità del tick value. Questi dati sono gestiti dal nuovo contratto snapshot docs/39. A-015 resta non validato; nessun test è stato eseguito.


### Risk snapshots — primo bridge runtime read-only (24 novembre 2026)

- Creato `src/market_intelligence/risk_snapshots.py`: dataclass frozen e normalizzatori puri per account, specifiche strumento e posizioni.
- Aggiunto `MT5Adapter.read_risk_snapshots()`: richiede connessione già aperta, legge account_info/positions_get/symbol_info e acquisisce le specifiche di ogni simbolo presente nelle posizioni oltre a quello richiesto. Non seleziona simboli, non invia ordini e non modifica posizioni.
- I valori tick loss/profit restano separati dal tick value generico; currency/unit richiedono metadati verificati per simbolo. Freshness resta UNKNOWN finché non esiste una policy di valutazione; quindi nessun output è automaticamente pronto per sizing.
- Test scritti: `tests/test_risk_snapshots.py`, `tests/test_mt5_risk_snapshots.py`; NON ESEGUITI.

Il bridge non persiste ancora gli snapshot: A-015 non è validato e il protocollo append-only dovrà essere progettato separatamente. Non chiamare MT5 o eseguire il metodo senza autorizzazione esplicita.


### Risk snapshots — persistenza append-only specificata (24 novembre 2026)

Creato `docs/40_RISK_SNAPSHOT_PERSISTENCE_CONTRACT.md`. La specifica separa i record snapshot immutabili dal capture group che li collega; definisce hash canonici, ID stabili, retry idempotenti, collision handling, transazione atomica, membership, protezione UPDATE/DELETE, query point-in-time e retention/privacy.

Decisioni rilevanti:
- una capture può essere COMPLETE/PARTIAL/FAILED e conserva gli stati reali senza trasformare errori in valori zero;
- gli snapshot mantengono i propri observed_at: la capture non presume atomicità degli endpoint MT5;
- stesso ID + stesso hash è idempotente; stesso ID + hash diverso è conflitto con rollback, mai overwrite;
- i payload raw completi non sono conservati per default; minimizzazione e pseudonimizzazione sono obbligatorie;
- la futura scrittura del gruppo è una singola transazione SQLite, con trigger append-only e query read-only.

**Non implementato:** nessuna tabella, migrazione v4, trigger o API storage aggiunti. A-015 resta non validato e blocca qualsiasi modifica schema. Nessun test/import/lint/CI o accesso MT5 eseguito.


### Risk Engine — primo componente runtime di position sizing (24 novembre 2026)

Creato `src/market_intelligence/risk_engine.py`: calcolo puro e deterministico della size candidata da AccountSnapshot, InstrumentRiskSnapshot, RiskPolicy e TradeProposal. Usa Decimal; richiede snapshot VALID/FRESH e identità coerente; verifica tick loss-side, valuta/unità, cost buffer esplicito e volume grid; arrotonda sempre per difetto e non supera il massimo valido.

Test scritti in `tests/test_risk_engine.py` per i casi principali. NON ESEGUITI. Nessun import, lint o CI/Actions.

**Limiti espliciti:** non legge OpenPositionExposureSnapshot, non valuta margine, pending orders, rischio aggregato, drawdown, perdita giornaliera, correlazioni, spread o stato operativo; non è Risk Gate completo e non restituisce APPROVED. Il consumer deve bloccare ogni uso decisionale finché i controlli esterni non siano disponibili. Nessuna connessione MT5, persistenza o execution.


### Risk Gate — contratto di ammissione portfolio (24 novembre 2026)

Creato `docs/41_RISK_GATE_PORTFOLIO_ADMISSION_CONTRACT.md`. Il contratto separa candidate sizing, portfolio Risk Gate ed Execution Engine. Definisce stati ELIGIBLE_FOR_EXECUTION_REVIEW/BLOCKED/INSUFFICIENT_DATA/HUMAN_REVIEW_REQUIRED, input snapshot, risk policy versionata, aggregazione rischio stop-based, pending orders, margine post-trade, daily loss/drawdown e lineage auditabile.

Gap runtime confermati: PendingOrderExposureSnapshot assente; margin estimator post-trade verificato assente; daily risk ledger/high-water mark assente; OpenPosition non contiene commission/residual cost; freshness adapter resta UNKNOWN; persistenza non implementata e A-015 non validato. Pertanto oggi il Gate non può legittimamente emettere ELIGIBLE_FOR_EXECUTION_REVIEW.

**Nessun runtime Risk Gate creato:** docs/17 §32.4 vieta nuove modifiche runtime/adapter prima della chiusura documentale complessiva; gate NON CHIUSO. Nessun test/import/lint/CI o accesso MT5 eseguito.


### Pending Order Exposure — contratto dati (24 novembre 2026)

Creato `docs/42_PENDING_ORDER_EXPOSURE_SNAPSHOT_CONTRACT.md`. Specifica envelope, query status/coverage, volume residuo, stati partial fill, tipi di ordine, stop/trigger, relazioni OCO/bracket, rischio potenziale, riconciliazione con posizioni e skew temporale. Le relazioni OCO non vengono dedotte da magic/comment e non consentono compensazioni se la semantica broker non è verificata.

**Non implementato:** nessun PendingOrderExposureSnapshot, nessuna query MT5, nessuna persistenza o test. Docs/17 §32.4 resta NON CHIUSO; nessuna modifica runtime/adapter autorizzata.


### Margin Estimation — contratto architetturale (24 novembre 2026)

Creato `docs/43_MARGIN_ESTIMATION_CONTRACT.md`. Specifica input account/strumento/proposta, gerarchia delle fonti di stima, valute e conversioni FX point-in-time, distinzione initial/maintenance/used/free/hedged/pending margin, netting/hedging, scenari baseline/post-trade/pending fill, freshness/skew e risultati fail-closed.

**Gap runtime confermato:** nessun margin estimator; semantica e formule broker-specifiche non verificate; nessuna chiamata `order_calc_margin` o altra API MT5 eseguita. Il Risk Gate non può ancora calcolare il margine post-trade. Docs/17 §32.4 resta NON CHIUSO e vieta modifiche runtime/adapter.


### Daily Risk Ledger — contratto architetturale (24 novembre 2026)

Creato `docs/44_DAILY_RISK_LEDGER_CONTRACT.md`. Definisce eventi append-only e point-in-time per deal/P&L, commissioni, swap, fee, depositi/prelievi/credit, rettifiche, trading-day calendar IANA/DST, daily loss, equity HWM, drawdown e riconciliazione broker. Distingue event_time da available_at e impedisce correzioni retroattive degli snapshot già emessi.

**Gap runtime confermato:** nessun Daily Risk Ledger, nessuna formula daily loss approvata, nessun HWM riconciliato e nessuna trading-day policy verificata sul broker target. Docs/40 resta specifica non implementata; A-015 non validato. Risk Gate non può emettere ELIGIBLE_FOR_EXECUTION_REVIEW. Docs/17 §32.4 resta NON CHIUSO.



### MIE pipeline — integrazione FVG causale (24 novembre 2026)

- `src/market_intelligence/cli.py` ora invoca la primitive condivisa `detect_fair_value_gaps` durante `analyze-features`, aggiunge timeframe/source espliciti e persiste `fvg_events.parquet`.
- `market_state.py` include `fair_value_gaps` filtrando gli eventi per `available_at <= as_of`; schema Market State aggiornato a `0.3.0`.
- I test coprono filtro point-in-time e wiring CLI; sono stati aggiunti ma NON eseguiti.
- Il rilevamento resta geometrico a tre candele. Non qualifica una fase AMD, non costruisce BPR, non dichiara mitigazione e non genera setup/ordini.
- Chiarimento docs/17 §32.4: il gate continua a bloccare gli adapter metodologici; non blocca primitive comuni source-agnostic e loro integrazione nella pipeline generale.


### MIE pipeline — FVG interaction lifecycle (24 novembre 2026)

- Aggiunta `track_fvg_interactions` in `fvg.py`: emette una sola prima occorrenza per FVG di ZONE_INTERACTION, MIDPOINT_REACHED, FAR_EDGE_REACHED e CLOSE_BEYOND_FAR_EDGE.
- Le interazioni considerano solo barre chiuse: `event_time` è l'open della barra osservata e `available_at` è l'open della barra successiva. L'ultima barra senza successiva non genera eventi confermati.
- CLI persiste `fvg_interactions.parquet`; Market State espone `fvg_interactions` con filtro point-in-time. Schema aggiornato a `0.4.0`.
- Le etichette sono osservazioni geometriche, non stati semantici MITIGATED/INVALIDATED, non AMD/BPR e non segnali.
- Test unitari e wiring aggiunti, NON ESEGUITI. Review statica: input OHLC finiti, FVG ID univoci, direzione/boundaries/midpoint validati.


### MIE runtime — Evidence Graph Engine prima tranche (24 novembre 2026)

- Aggiunto `evidence_graph.py`: `build_evidence_graph` costruisce nodi point-in-time con identità deterministiche, provenance, detector version ed epistemic class.
- Fonti integrate: swing points, structure events, fair value gaps, FVG interactions, liquidity pools.
- Relazioni: FVG interaction → FVG tramite ID esplicito; structure event → swing tramite pivot timestamp esplicito, soltanto quando univoco.
- Nessuna relazione support/contrary, probabilità, confluenza o link basato sulla sola prossimità.
- CLI `analyze-features` genera il grafo e lo include nel Market State; entrambi usano lo stesso cutoff `analysis_as_of`. Market State schema `0.5.0`.
- Test aggiunti in `tests/test_evidence_graph.py` e aggiornati i test Market State/CLI. Non eseguiti.
- Stato: codice presente, integrazione presente, validazione runtime NON eseguita. Nessun MT5/ordine/replay/backtest/CI.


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


## 2026-11-24 — Scenario Engine multi-timeframe integration

### Capacità runtime aggiunta
- Evidence Graph schema aggiornato a 0.2.0. I grafi unificati espongono source_coverage_by_timeframe oltre alla copertura aggregata, conservando la distinzione tra sorgente assente e sorgente presente senza eventi.
- merge_evidence_graphs() rifiuta nodi non-oggetto e mismatch di instrument/timeframe rispetto al grafo di origine; conserva i cutoff e scarta nodi non disponibili ad as_of.
- Contesto multi-timeframe versionato 0.2.0; Scenario Engine schema output 0.2.0: supporta definizioni timeframe=MULTI con timeframes espliciti, condizioni trigger/invalidation vincolate a un timeframe e required_sources come coppie source_collection/timeframe.
- Le condizioni sono congiuntive; una invalidazione esplicita prevale. Timeframe o sorgenti richieste mancanti producono INSUFFICIENT_DATA. Le evidenze di un timeframe non possono soddisfare condizioni di un altro.
- CLI analyze-mtf accetta --scenarios-config, integra gli scenari nel multi_timeframe_context.json (schema 0.2.0) e riporta stati/numero scenari. Il loader supporta scenario-config/0.1.0 e 0.2.0.
- Nessun voto cross-timeframe, score, probabilità, confluence automatica o autorizzazione operativa.

### File runtime e test
- Runtime: src/market_intelligence/evidence_graph.py, scenario_engine.py, cli.py, market_state.py.
- Test scritti/aggiornati: tests/test_evidence_graph.py, test_scenario_engine.py, test_cli.py, test_market_state.py, test_evidence_bundle.py.
- Nuovi casi: copertura per timeframe, identità nodo coerente, scenario MTF attivo solo con tutte le condizioni, isolamento dei timeframe, timeframe/sorgente mancante, timeframe esplicito obbligatorio, normalizzazione senza mutare la configurazione, loader config 0.2.0.

### Verifica e limiti
- File riletti dopo ogni scrittura GitHub; SHA dei blob risultanti verificati.
- Test, import, lint, replay, backtest, CI/Actions e runtime NON ESEGUITI.
- Nessuna connessione MT5, nessun ordine, nessuna modifica a Risk Engine o schema SQLite.
- Il gate docs/17 §32.4 resta NON CHIUSO; questa tranche è source-agnostic e dichiarativa, senza adapter metodologici.
- I test MTF sono aggiuntivi e non aumentano la copertura dei 97 Test ID Pine di docs/18.

### Riconciliazione A-015
Il migration runner SQLite v1/v2/v3 è presente in storage.py e i test dedicati sono scritti. Le sezioni storiche precedenti di questo audit descrivono correttamente lo stato al momento della loro stesura; la remediation successiva è registrata in docs/03 e docs/04. A-015 resta NON CHIUSO: test non eseguiti e compatibilità delle PRAGMA SQLite sull'ambiente target non verificata. A-016 resta bloccato fino alla chiusura autorizzata di A-015.


## A-037 — MacroObservation contract and Treasury daily rates adapter

- **Stato:** IMPLEMENTED_NOT_VALIDATED.
- **Priorità:** P1 per il primo dataset macro/financial; non chiude GAP-I01/I02.
- **Evidenza runtime:** src/market_intelligence/macro_data.py (macro-observation/0.1.0); src/market_intelligence/treasury_rates.py; comando sync-treasury-rates in cli.py.
- **Fonte:** U.S. Treasury Daily Treasury Interest Rate XML Feed. Source Registry ID SRC-TREASURY-DAILY-RATES-XML-2026-A, ancora DISCOVERED.
- **Capacità:** acquisizione nominal/real per anno; parsing XML Atom/OData; valori Decimal e unità percentuali annue; mapping nominale include BC_1_5MONTH introdotto nel 2025; conserva Atom entry/feed updated come raw metadata senza promuoverli a publication timestamp; raw XML + snapshot JSON con hash; missing values per serie; scrittura atomica dei singoli file.
- **Temporal integrity:** observation_date distinto da retrieved_at/available_at/published_at. Il feed non viene trattato come fonte di publication timestamp storico o vintage. available_at è FIRST_OBSERVED_BY_SYSTEM; published_at resta null. Nessuna ricostruzione PIT precedente alla prima acquisizione.
- **Acquisition gate:** sync-treasury-rates è BLOCKED per default; --source-verified richiede conferma manuale di endpoint, field mapping, termini/licenza e copertura. La flag non promuove il Source Registry.
- **Non implementato:** calendario eventi, consenso, actual/revisions, release timestamp verificati, FRED/BLS/BEA adapter, causal model, macro-to-scenario evidence integration, Forecast Ledger. Le sole feature Treasury 2s10s/breakeven proxy sono registrate in A-038.
- **Test:** tests/test_macro_data.py, tests/test_treasury_rates.py e wiring statico in tests/test_cli.py. Scritti ma NON ESEGUITI.
- **Accettazione residua:** verificare il feed live e i nomi dei campi su risposta ufficiale; verificare licenza/termini del feed specifico; confrontare un campione con i valori ufficiali visualizzati; verificare coverage, null/missing e comportamento su correzioni; solo dopo promuovere Source Registry oltre DISCOVERED.
- **Vincoli:** nessun test/import/lint/CI/backtest eseguito; nessuna connessione MT5 o ordine. Nessun valore macro dichiarato acquisito durante questa sessione.


## A-038 — Treasury curve point-in-time feature engine

- **Stato:** IMPLEMENTED_NOT_VALIDATED.
- **Priorità:** P1, primo feature layer macro; non equivale a Macro State o Intermarket Intelligence completa.
- **Evidenza runtime:** src/market_intelligence/macro_features.py; load_treasury_snapshots() in treasury_rates.py; comando analyze-macro in cli.py.
- **Input gate:** snapshot JSON con schema atteso; raw XML presente e SHA-256 coerente; source ID/URL e observation identity verificati; first-seen availability non successiva al cutoff.
- **Feature:** US_TREASURY_2S10S_SLOPE_BP (nominal 10Y − 2Y); US_TREASURY_10Y_BREAKEVEN_PROXY_BP (nominal 10Y − real 10Y). Stessa observation_date obbligatoria; nessuna interpolazione/forward-fill.
- **Output:** macro_context.json con as_of, feature version, dependency group, observation IDs, available_at, missing inputs e limitazioni.
- **Interpretazione vietata:** il breakeven è un proxy, non expected inflation pura; nessuna correlazione/causalità, macro regime o bias XAUUSD/Nasdaq viene inferito.
- **Test:** tests/test_macro_features.py, test_treasury_rates.py (loader/hash) e test_cli.py. Scritti ma NON ESEGUITI.
- **Accettazione residua:** endpoint e campi XML live, licenza/termini, confronto dei valori, copertura e correzioni non verificati. Source Registry resta DISCOVERED; nessun dato acquisito durante la sessione.
- **Vincoli:** nessun import/test/lint/CI/backtest/MT5/ordine eseguito.



## A-039 — Macro features non erano collegate a un Evidence Graph

**Rilievo iniziale:** `analyze-macro` calcolava slope 2s10s e breakeven proxy in un JSON separato, ma il runtime non rappresentava come nodi distinti le osservazioni Treasury e i calcoli derivati, né conservava nel contesto macro un grafo di dipendenze esplicite. La sola presenza di `derived_from_observation_ids` dentro le feature non rendeva consultabile il lineage come struttura.

**Remediation statica — 24 novembre 2026:**
- aggiunto `src/market_intelligence/macro_evidence_graph.py`;
- `macro_features.py` espone in `source_observations` gli input point-in-time selezionati;
- `analyze-macro` inserisce `evidence_graph` nel `macro_context.json` e riporta i conteggi;
- aggiunti `tests/test_macro_evidence_graph.py` e verifica statica del wiring CLI; `tests/README.md` aggiornato.

Il grafo separa `OBSERVATION` da `CALCULATION` e usa archi `DERIVED_FROM` esclusivamente su observation ID espliciti. Verifica cutoff, ricalcolo dell'observation identity dai campi sorgente, identità duplicate, availability_basis coerente con temporal_integrity_status, timestamp pubblicazione quando dichiarato, dipendenze presenti e string-typed, stessa observation date, source_ids coerenti con le fonti effettive e disponibilità della feature non anteriore agli input. Scope `US_MACRO_DAILY` separato: non è ancora integrato nel grafo intraday/MTF e non produce direzione, causalità o scenari.

**Stato:** CORRETTO STATICAMENTE; test aggiunti ma NON ESEGUITI. Nessun import, lint, CI/Actions, download live, replay, backtest, MT5 o ordine. Source Registry Treasury resta `DISCOVERED`.


## A-040 — Mancavano actual CPI/employment observations nel Macro Evidence Graph

**Rilievo:** la prima tranche macro comprendeva curve Treasury ma nessun adapter per dati ufficiali CPI/occupazione. Il contesto non poteva ancora rappresentare osservazioni macro mensili oltre ai rendimenti.

**Remediation statica — 24 novembre 2026:**
- aggiunto `src/market_intelligence/bls_data.py` con BLS Public Data API v1 e allowlist `CUSR0000SA0` / `CES0000000001`;
- parser mensile con footnotes, valori Decimal, M13 annual average esplicitamente escluso e validazione range/duplicati;
- raw JSON + snapshot normalizzati con SHA-256, controllo identità, loader point-in-time e deduplica dei record invariati tra snapshot; revisioni con valore diverso restano osservazioni first-seen separate;
- CLI `sync-bls-series` con gate `--source-verified`; `analyze-macro` carica gli snapshot BLS locali e li inserisce nel Macro Evidence Graph;
- test in `tests/test_bls_data.py` e wiring CLI in `tests/test_cli.py`.

**Limiti espliciti:** API v1 non restituisce release timestamp, vintage history o metadata completi; BLS documenta un giorno di lag tra pubblicazione e disponibilità API, 25 query/giorno, 25 serie/query e 10 anni/query. Il timestamp usato è first-seen retrieval; non esistono ancora feature CPI/NFP, consensus, surprise o release calendar. Il consenso non è inventato. Source Registry `SRC-BLS-PUBLIC-DATA-API-V1-2026-A` resta DISCOVERED.

**Stato:** CORRETTO STATICAMENTE; test scritti ma NON ESEGUITI. Nessuna acquisizione live, import, lint, CI/Actions, replay, backtest, MT5 o ordine.


## A-041 — Actual BLS observations non producevano ancora feature macro point-in-time

**Rilievo:** dopo A-040 il sistema acquisiva CPI e total nonfarm come osservazioni, ma non calcolava variazioni mensili/annuali né preservava in modo univoco le versioni first-seen quando una serie veniva revisionata e successivamente ritornava a un valore già visto.

**Remediation statica — 24 novembre 2026:**
- aggiunto `src/market_intelligence/bls_features.py` con CPI SA m/m %, CPI SA y/y % e total nonfarm level change m/m in migliaia;
- selezione per cutoff e revisione più recente disponibile, senza interpolazione; conflitti con stesso available_at bloccano il calcolo;
- introdotto `observation_version_id` distinto da observation_id stabile del contenuto; grafo e feature collegano la specifica versione usata;
- `analyze-macro` integra le feature BLS nel grafo macro e mantiene status/latest/missing inputs separati;
- test in `tests/test_bls_features.py` e aggiornamenti CLI; NON ESEGUITI.

Le feature non sono consensus surprise, non ricostruiscono l'ora ufficiale di release e non producono bias. CPI è basato sulla serie SA selezionata; payroll è differenza di livelli, non una dichiarazione di NFP headline surprise. API v1 continua a usare first-seen retrieval e Source Registry resta DISCOVERED.

**Stato al 24 novembre 2026:** CORRETTO STATICAMENTE; test scritti ma NON ESEGUITI. Nessun download live, import, lint, CI/Actions, replay, backtest, MT5 o ordine.

**Verifica runtime — 3 dicembre 2026:** suite completa corrente eseguita; fetch CPI effettivo con `sync-bls-release-calendar --source-verified` rifiutato dal trasporto della workstation con HTTP 403. Nessuno snapshot locale; nessun tentativo di aggirare il blocco. Il source registry resta conservativo, ICS non è implementato e BEA schedule non è coperto. Sono state corrette solo le descrizioni storiche che potevano sembrare una verifica runtime mai eseguita.


## A-042 — Treasury snapshot archive metadata poteva esporre snapshot successivi ad as_of

**Rilievo:** analyze-macro filtrava le osservazioni Treasury durante il calcolo delle feature, ma load_treasury_snapshots() caricava e conteggiava tutti gli snapshot archiviati. In un replay storico, il source_archive poteva quindi riportare snapshot_count/observation_record_count di acquisizioni successive al cutoff, pur senza usare i relativi valori nelle feature.

**Remediation statica — 24 novembre 2026:**
- load_treasury_snapshots() accetta ora as_of opzionale, valida timezone e filtra sia i record restituiti sia i conteggi/metadata degli snapshot noti al cutoff;
- analyze-macro passa as_of al loader Treasury, come già faceva per BLS;
- aggiunto test per snapshot acquisito dopo il cutoff, che deve produrre zero record e zero snapshot nel source archive;
- test CLI statico per verificare il passaggio del cutoff.

Gli snapshot futuri vengono comunque letti e verificati come file, ma non entrano nell'output storico né nei conteggi/nomi/hash esposti dal loader. Test aggiunti ma NON ESEGUITI.

**Stato:** CORRETTO STATICAMENTE; nessun import/test/lint/CI/Actions/replay/backtest eseguito.


## A-043 — Raw hash verificato ma normalizzazione non riconciliata con il payload originale

**Rilievo:** i loader Treasury/BLS verificavano l'hash dei payload raw e l'identità dei record normalizzati, ma non rieseguivano il parser sul payload raw per dimostrare che i valori normalizzati fossero esattamente quelli derivati dalla fonte. Un record locale alterato con observation ID ricalcolato poteva superare i soli controlli di identità.

**Remediation statica — 24 novembre 2026:**
- load_treasury_snapshots() rianalizza XML raw con year/curve/retrieved_at dello snapshot e confronta metadata e lista normalizzata completa;
- load_bls_snapshots() rianalizza JSON raw con range/serie/retrieved_at e confronta metadata e record normalizzati completi, inclusi observation_id e observation_version_id;
- aggiunti test che alterano value/raw_value e ricalcolano gli ID locali lasciando invariato il payload raw: entrambi i loader devono rifiutare la discrepanza.

**Stato:** CORRETTO STATICAMENTE; test scritti ma NON ESEGUITI. La verifica dimostra coerenza raw→normalized, non autenticità crittografica della fonte né correttezza semantica dei dati pubblicati.


## A-044 — Mancava un calendario macro point-in-time collegato al macro context

**Rilievo:** il Source Registry identificava le pagine BLS CPI/Employment Situation e il calendario BEA, ma il runtime non disponeva di eventi macro programmati, né di revisioni schedule storiche. Senza questi eventi il sistema non poteva esporre il rischio temporale di release all'analisi macro.

**Remediation statica — 24 novembre 2026:**
- aggiunto `src/market_intelligence/economic_calendar.py` per le pagine BLS CPI ed Employment Situation allowlisted;
- parsing HTML con reference period, data e ora; validazione dell'orario 08:30 ET e conversione `America/New_York`→UTC con DST;
- snapshot raw HTML + JSON normalizzato SHA-256, raw-to-normalized reconciliation, cutoff as-of e versioni schedule first-seen;
- deduplica degli snapshot invariati e preservazione delle revisioni/reversioni;
- aggiunto comando `sync-bls-release-calendar` con gate `--source-verified`;
- `analyze-macro` include release calendar snapshot e prossimi eventi conosciuti al cutoff;
- test in `tests/test_economic_calendar.py` e wiring CLI in `tests/test_cli.py`.

**Limiti:** il calendario non prova la pubblicazione effettiva; actual_published_at resta null. Sono supportate solo le pagine BLS CPI/Employment Situation. BLS ICS non è stato usato perché non verificabile nel parser web; BEA schedule non è ancora implementato; consenso non disponibile. Source Registry resta DISCOVERED.

**Stato:** CORRETTO STATICAMENTE; test scritti ma NON ESEGUITI. Nessun download live, import, lint, CI/Actions, replay, backtest, MT5 o ordine.


**Ulteriore hardening A-044:** il loader distingue la storia delle versioni dal set corrente pubblicato nell'ultima snapshot nota per ogni pagina. `analyze-macro` costruisce le prossime release soltanto dal set corrente, evitando che un evento scomparso dalla pagina continui a essere mostrato come imminente. L'assenza non viene etichettata come cancellazione; serve evidenza esplicita.


## A-045 — Parsing calendario BLS dipendente dalla locale e database timezone non garantito su Windows

**Rilievo:** `datetime.strptime` con nomi mese inglesi dipende dalla locale del processo; su workstation con locale italiana può non riconoscere `November`/`Nov.`. Inoltre `zoneinfo` su Windows richiede un database IANA disponibile, non garantito nell'installazione Python standard.

**Remediation statica — 24 novembre 2026:**
- parser mesi inglesi sostituito con mapping esplicito e parsing numerico di data/ora, indipendente dalla locale di sistema;
- aggiunta dipendenza `tzdata>=2024.1` per fornire il database IANA anche su Windows;
- test aggiunto per mese `September` e data `Sept.` senza mutare la locale globale.

**Stato:** CORRETTO STATICAMENTE; test NON ESEGUITI. Nessun import o installazione dipendenze eseguita.


**Ulteriore hardening snapshot A-044:** il loader riconcilia anche i nomi raw/snapshot con retrieval timestamp e SHA-256 e rifiuta ordinamenti ambigui (due snapshot della stessa pagina con identico retrieval timestamp). Questo rende deterministico il calcolo dell'ultima schedule nota.



## A-046 — Prima slice file-based Forecast & No-Trade Ledger

Gap: Scenario Engine produce valutazioni dichiarative ma non esisteva un registro runtime immutabile per conservare lo scenario ex ante e confrontarlo con l'outcome senza riscrivere la previsione.

Implementazione statica — 24 novembre 2026:
- aggiunto src/market_intelligence/forecast_ledger.py;
- record FORECAST e NO_TRADE con strumento/timeframe, emissione, cutoff informativo, orizzonte, versione modello, scenario o motivazione, riferimenti alle evidenze e timestamp di disponibilità;
- validazione point-in-time delle evidenze rispetto al cutoff;
- outcome separati dal forecast, collegati da forecast_id e rifiutati prima della fine dell'orizzonte;
- storage file-based JSON immutabile con scrittura esclusiva, retry idempotente per contenuto identico e SHA-256 del payload;
- aggiunti test contrattuali tests/test_forecast_ledger.py.

Confini e rischi: nessuna modifica schema SQLite, nessuna dipendenza da A-015/A-016; il file-based store è una prima persistenza e non ha ancora recovery manager o integrazione CLI/Scenario Engine. Un crash durante la scrittura può lasciare un record incompleto: il loader fallisce chiuso rilevando JSON/hash non validi. Nessuna probabilità o metrica di edge viene prodotta. Non è causal replay o calibrazione.

Stato: codice e test scritti; test NON ESEGUITI. Nessun import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment. Gate metodologico docs/17 §32.4 resta NON CHIUSO.



## A-047 — Market History Context multi-orizzonte

Gap: il runtime archiviava lo storico OHLC e calcolava feature sull'intera serie, ma analyze-mtf esponeva principalmente l'ultimo stato per timeframe. Mancava un riepilogo esplicito del contesto storico precedente al cutoff.

Implementazione statica:
- aggiunto src/market_intelligence/market_history.py;
- aggregazione per timeframe di barre chiuse in periodi daily/weekly/monthly;
- filtro point-in-time con available_at = apertura della barra successiva e cutoff as_of;
- OHLC aggregato, bar_count, range, return, ultimo regime e volatility_ratio se disponibili;
- integrazione in cmd_analyze_mtf con --history-days e --history-timezone;
- test contrattuali tests/test_market_history.py e verifica statica del wiring CLI in tests/test_cli.py.

Limiti: periodi di calendario, non sessioni broker; non implementa analoghi storici, etichette Wyckoff/AMD, session calendar, corporate/options/news/macro historical vintages o decision replay. Dipende dalla presenza dello storico OHLC/features locale. Test NON ESEGUITI. Nessun import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment.


## A-048 — Scenario-to-Forecast Ledger integration

Gap: il runtime calcolava scenari MTF ma non li congelava nel registro immutabile, né conservava le definizioni esatte delle condizioni valutate.

Implementazione statica:
- scenario_engine.py conserva trigger/invalidation definitions, required sources ed evaluation rule predefinita;
- forecast_integration.py crea un record per scenario: ACTIVE → FORECAST condizionale; gli altri stati noti → NO_TRADE;
- analyze-mtf --record-forecast-ledger abilita la persistenza solo su richiesta, richiede config e evaluation per scenario, rifiuta cutoff storico esplicito;
- i record conservano evidence IDs/available_at, hash del grafo e del Market History Context, cutoff, emissione e orizzonte;
- prevalidazione dell'intero batch prima delle scritture; persistenza immutabile per record, senza atomicità multi-file.

Limiti: non è un order signal; ACTIVE è solo match delle condizioni dichiarate. L'evaluation rule è congelata ma non interpretata. Outcome evaluator, replay causale e calibrazione mancanti. Test scritti ma NON ESEGUITI. Nessun comando CLI/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.


## A-049 — Deterministic closed-bar outcome evaluator

Gap: il Forecast Ledger congelava l'evaluation rule ma non disponeva di un consumer che la applicasse a dati successivi senza look-ahead.

Implementazione statica:
- forecast_ledger.py valida evaluation schema forecast-evaluation/0.1.0 e gli operatori ammessi;
- outcome_evaluator.py valuta la regola closed_bar_threshold usando close e disponibilità dimostrata dall'apertura della barra successiva;
- la selezione è limitata a available_at <= horizon_end; evaluated_at deve essere successivo o uguale alla fine dell'orizzonte;
- CONDITION_MET/CONDITION_NOT_MET indicano solo l'esito del confronto; assenza di barra eleggibile → INDETERMINATE;
- CLI evaluate-forecast legge il solo archivio Parquet locale e registra un outcome immutabile separato;
- test contrattuali aggiunti per cutoff, esclusione del futuro, indeterminate e timestamp naive.

Non è P&L o performance evaluator: nessuna simulazione di entrata/uscita, stop, target, costi, spread, slippage, funding o edge. profitability_assessment=NOT_EVALUATED. Test NON ESEGUITI; nessun comando CLI/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment.


## A-050 — Causal Scenario Replay

Gap: lo Scenario Engine era valutabile su un cutoff singolo, ma mancava una ricostruzione ripetibile della sequenza degli stati nel tempo.

Implementazione statica:
- replay.py genera cutoffs dalle disponibilità delle barre chiuse nel clock timeframe;
- ad ogni cutoff ricostruisce il contesto MTF, unisce i grafi archiviati filtrando available_at, e rivaluta le configurazioni scenario;
- report include status per scenario, alignment, timeframe disponibili, evidence IDs, hash dei grafi, hash di tutti gli input e replay_id deterministico;
- write_replay_report è immutabile/idempotente;
- CLI replay-scenarios legge esclusivamente archivi locali e non effettua fetch o connessioni MT5;
- tests/test_replay.py e test CLI aggiunti.

Limiti: scenario replay, non P&L/backtest/edge; dipende dalla correttezza e completezza delle timestamp semantics degli archivi; nessuna ricostruzione vintage di fonti non archiviate. Test NON ESEGUITI; nessun comando CLI/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.


## A-051 — Forecast Quality Report

Gap: i record forecast e gli outcome erano consultabili singolarmente ma non esisteva una sintesi ripetibile della qualità delle regole congelate.

Implementazione statica:
- forecast_analytics.py aggrega record e outcome;
- separa FORECAST e NO_TRADE e raggruppa per scenario/evaluation fingerprint;
- calcola conteggi e observed_condition_match_fraction soltanto sui risultati determinati CONDITION_MET/CONDITION_NOT_MET;
- esclude INDETERMINATE dal denominatore e lo espone separatamente;
- usa l'outcome più recente per forecast, conservando il conteggio delle versioni;
- CLI forecast-report, output console o JSON opzionale.

Limiti: frequenza storica descrittiva, non probabilità predittiva; nessuna inferenza sulla bontà economica del no-trade; nessuna metrica di performance o P&L. Test NON ESEGUITI. Nessun comando CLI/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment.


## A-052 — Candidate Risk Engine: policy validity and account scope

Rilievo: docs/38 richiedeva policy con validità temporale, ma il runtime RiskPolicy conteneva soltanto ID/version/risk_fraction. Una size poteva quindi essere calcolata senza dimostrare che la policy fosse valida all'istante della proposta o destinata allo stesso account.

Remediation statica:
- RiskPolicy estesa con account_scope, valid_from, valid_until e approval_reference;
- TradeProposal estesa con proposed_at;
- policy validity window timezone-aware e semiaperta [valid_from, valid_until);
- scope mismatch o policy fuori finestra → REJECTED;
- timestamp/window non validi o approval reference assente → INSUFFICIENT_DATA;
- PositionSizingResult conserva scope, finestra e approval reference;
- test aggiunti per scadenza, not-yet-valid, scope, approval reference e timestamp invalidi.

Limiti: approval_reference è audit metadata, non prova crittografica; TTL/max skew non sono implementati; il modulo resta candidate sizing, non Risk Gate. Nessun open/pending exposure, margin estimator, daily risk ledger, drawdown o portfolio aggregation. Test NON ESEGUITI.

## A-053 — Causal replay non includeva il dominio macro point-in-time

**Rischio:** il replay storico dello Scenario Engine ricostruiva le evidenze tecniche, ma non rendeva disponibile nello stesso cutoff il contesto macro archiviato. L'uso di un solo `macro_context.json` corrente avrebbe introdotto leakage temporale.

**Modifica:**
- `replay.py` ricostruisce per ogni cutoff un Macro Evidence Graph indipendente usando i record Treasury/BLS e le feature ricalcolate con `as_of=cutoff`.
- Le osservazioni BLS vengono incluse solo se il first-seen `available_at` è <= cutoff; Treasury usa la medesima selezione point-in-time del relativo feature engine.
- Il report conserva un riepilogo con hash, node IDs, coverage e latest feature dependencies; i grafi macro e tecnici restano distinti.
- CLI carica solo snapshot locali e include gli archivi nel digest degli input.
- Test scritti per il caso vuoto e per l'ingresso di una osservazione BLS al primo cutoff eleggibile; NON ESEGUITI.

**Stato:** implementazione statica presente; non verificata a runtime. Nessun test/import/lint/CLI/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.

**Limiti:** solo Treasury/BLS; first-seen availability e non publication time; nessuna ricostruzione vintage mancante; release calendar, consensus/surprise, news, geopolitical, options/flow e corporate events non inclusi. Nessuna interpretazione direzionale o causalità macro.

## A-054 — Replay privo di una rappresentazione episodica dei cambi di stato e dei disaccordi

**Rischio:** il replay conservava snapshot isolati e conteggi di stato, ma non un oggetto episodico interrogabile che collegasse sequenza temporale, contesto, dati disponibili, analisi e disaccordi. Un semplice status ACTIVE non deve diventare una decisione o un trade.

**Modifica:**
- Ogni cutoff conserva i due Evidence Bundles direzionali, con supporting/contrary/neutral/unclassified e metadati delle evidenze.
- `build_replay_episodes` raggruppa gli stati contigui per scenario e genera episodi deterministici legati al replay sorgente.
- L'episodio conserva contesto, dati disponibili, analisi trigger/invalidation, scenario, disaccordi, cutoff e dipendenze macro.
- Decisione, outcome e review restano esplicitamente assenti/non valutati. Il record è `PARTIAL_REPLAY_EPISODE`, non HIME completo.
- L'intervallo dei cutoff è distinto dal valid time degli eventi; non vengono inventati transaction timestamps.

**Stato:** codice e test scritti; test NON ESEGUITI. Nessuna verifica runtime. Restano fuori Forecast/Decision/Trade Memory completa, no-trade sessions indipendenti, outcome/P&L, review, relational queries e Historical Case Library.

## A-055 — Replay non includeva le versioni point-in-time degli eventi macro schedulati

**Rischio:** una schedule revisionata dopo il cutoff poteva contaminare la ricostruzione storica se veniva letta soltanto la schedule corrente. Inoltre scheduled_at non deve essere confuso con actual_published_at.

**Modifica:**
- Il replay riceve versioni BLS CPI/Employment Situation dal loader locale raw-to-normalized.
- A ogni cutoff seleziona lo snapshot completo più recente per release type con retrieved_at <= cutoff; in questo modo sono rappresentate anche le rimozioni di eventi, non soltanto le revisioni.
- Il report conserva schedule events/upcoming, timezone, available_at, event/version IDs e hash in un dominio separato dal macro observation graph.
- Episodic Memory conserva versioni di schedule osservate durante l'episodio e hash/event IDs ai cutoff iniziale/finale.
- actual_published_at resta null e actual_release_verified false: nessuna inferenza da scheduled_at.

**Stato:** codice e test scritti, NON ESEGUITI. Nessuna verifica runtime. Perimetro limitato a CPI/Employment Situation; detector actual publication, consensus/surprise, BEA/PCE/FOMC e altri eventi restano mancanti.

## A-056 — Gli episodi replay non erano recuperabili tramite filtri relazionali

**Rischio:** gli episodi erano incorporati nei report ma non esisteva un punto di accesso locale per recuperare casi per strumento, scenario, stato, ipotesi e intervallo temporale. La ricerca semantica non deve essere introdotta prima di una base relazionale verificabile.

**Modifica:**
- Nuovo `episodic_memory.py` con filtri esatti su report locali `data/replays`.
- CLI `search-replay-memory` con strumento obbligatorio e filtri scenario/status/hypothesis/time/limit.
- Verifica replay_id dal digest dei parametri e collegamento episodio → replay sorgente.
- Nessun embedding, vector store o similarity ranking.

**Limite di integrità:** il digest verifica i parametri del replay, non autentica il contenuto del file report. Il risultato lo dichiara esplicitamente. La ricerca restituisce solo `PARTIAL_REPLAY_EPISODE`; decisioni, outcome e review non vengono inventati.

Test scritti ma NON ESEGUITI. Nessun comando CLI/import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment eseguito.

## Checkpoint successivo — 24 novembre 2026

Il branch `main` è stato confrontato dal checkpoint `53af94536cab274fbaeaca26aa4170049ca8a10e` fino a `dba96f2903d37777661d4fcb2a07f28563f97089`: 74 commit ahead. Le tranche A-053–A-056 aggiungono macro point-in-time al replay, BLS schedule snapshots completi, episodi parziali e retrieval relazionale esatto.

Questo checkpoint è una review statica di contenuti GitHub, non una validazione runtime. I test sono authored ma NON ESEGUITI; nessun import, lint, CLI, replay, backtest, CI/Actions, MT5, ordine o deployment.
## Checkpoint statico aggiornato — 24 novembre 2026

HEAD esaminato: `ca93b68485ae440d0cddadbd8599c3d647726289`. Confronto da `53af94536cab274fbaeaca26aa4170049ca8a10e`: 79 commit fino al codice/test HEAD; successivamente sono stati aggiunti commit documentali di checkpoint. Verificare HEAD corrente prima di riprendere.

La tranche include A-053–A-056 e ulteriori correzioni statiche: digest contenuti macro/schedule nel replay_id, ricostruzione da snapshot BLS completi (incluse rimozioni), compattazione dei riepiloghi per cutoff e retrieval locale esatto. Questo non certifica il runtime. Test authored ma NON ESEGUITI; nessun import/lint/CLI/replay/backtest/CI/Actions/MT5/ordine/deployment.

## A-057 — Mancanza di Decision Memory e sessioni No-Trade esplicite

**Rischio:** gli scenari e i forecast non documentavano in modo autonomo la decisione presa, il suo autore, la motivazione, la valutazione del rischio, lo stato di autorizzazione e la chiusura delle sessioni senza operazioni. L'assenza di ordini o dati non dimostra una decisione NO_TRADE né zero esecuzioni.

**Modifica:**
- Nuovo `decision_memory.py`, record append-only `decision-record/0.1.0` e `no-trade-session/0.1.0`.
- Valid/transaction time separati; forecast refs verificati contro il Forecast Ledger con vincoli di strumento e temporalità.
- Distinzione tra decisione NO_TRADE, dichiarazione di sessione senza operazioni e verifica delle esecuzioni.
- `NOT_VERIFIED` non è zero; `RECONCILED_ZERO` richiede evidenze; `USER_ATTESTED_ZERO` richiede identità attestante.
- CLI per registrare decisioni e chiusure sessione da JSON locale. Nessuna azione broker o ordine.

**Stato:** codice e test scritti; test NON ESEGUITI. Nessun import/lint/CLI/runtime/CI/MT5/ordine/deployment eseguito. Restano mancanti Trade Memory, trade events, riconciliazione automatica, Review Engine e Historical Case Library completa.

**Hardening A-057:** lo stato `APPROVED_EXTERNALLY` richiede approval_reference, scope e un riferimento a evidenza inclusa nel set disponibile al cutoff della decisione. L'osservazione non concede autorizzazione operativa; il record dichiara `execution_status=NOT_PERFORMED_BY_DECISION_MEMORY`.

**Estensione A-057:** Decision Memory e No-Trade Sessions sono ora recuperabili con query relazionali esatte (`search-decision-memory`, `search-no-trade-sessions`); il filtro sullo stato di verifica mantiene distinta una dichiarazione non verificata da una riconciliazione a zero. Nessun vector ranking.

**Estensione A-057:** `search-replay-memory` arricchisce la vista di ogni episodio con Decision Memory tramite join esatto su source_replay_id, scenario_id, strumento e intervallo decision_at. Le No-Trade Sessions si collegano tramite decision_ids e sovrapposizione degli intervalli. È linkage query-time; i replay immutabili non sono modificati e l'assenza di match non viene interpretata come assenza di decisioni.

**Estensione A-057:** il collegamento query-time segue anche `decision.forecast_refs` fino a Forecast Ledger e Outcome Ledger. La catena episodio → decisione → forecast → outcome usa riferimenti espliciti, non somiglianze. Gli outcome di condizione non sono trattati come P&L o edge.

**Limite integrità:** il digest SHA-256 rileva mismatch rispetto al payload salvato ma non è una firma digitale. Non autentica identità dell'attore, approvazione esterna, evidenze o riconciliazione broker.
## Checkpoint A-057 — 24 novembre 2026

HEAD codice/test esaminato: `bc9ae7c341a2be1337256d32383cbd7ec1d7e38f`, 71 commit ahead dal precedente checkpoint `d92f52d9d503456ac3c45f0667dd13136340476e`.

Review statica: Decision Memory e No-Trade Sessions sono append-only; le query episodio collegano tramite ID esatti decisioni, forecast, outcome e sessioni. SHA-256 non è firma digitale; approvazioni, evidenze e attestazioni non sono autenticate indipendentemente. Test authored ma NON ESEGUITI.


## A-058 — Macro release verification, consensus and surprise not yet implemented

**Evidence:** `economic_calendar.py` parses BLS CPI and Employment Situation schedules and deliberately sets `actual_published_at=null` / `actual_release_verified=false`. `analyze-macro` exposes upcoming schedule events but does not verify the actual release page. `bls_data.py` observations use first-seen API retrieval because the BLS API has a documented availability lag and does not provide original publication/vintage timestamps. No consensus provider is selected; no event-matched consensus or surprise engine exists.

**Impact:** the system can identify scheduled events and official observations, but cannot yet prove when a specific release page was published, preserve pre-release market expectations or compute a comparable actual-minus-consensus surprise. A schedule status or elapsed schedule time must not be treated as publication proof.

**Priority:** P1 — blocks reliable event-driven macro intelligence and point-in-time surprise analysis; does not block unrelated technical MIE development.

**Required work:**
1. Implement a publisher-neutral release-verification record with separate scheduled_at, publisher_declared_release_at, first_seen_at, available_at and nullable actual_published_at.
2. Add allowlisted BLS actual-release verification (CPI and Employment Situation first).
3. Add BEA release schedule and article verification for GDP stages and Personal Income/Outlays; preserve publisher-declared embargo statements.
4. Model FOMC statements, implementation notes, press conferences, SEP and minutes as separate event/document types.
5. Define consensus observations with exact metric, unit, reference period, aggregation type, provider, source-family count, update time, available_at and cutoff verification.
6. Implement Decimal surprise calculation with strict comparability and separate prior revisions; no automatic market direction.
7. Evaluate provider candidates and terms before selecting or enabling a live adapter.

**Contract:** `docs/45_MACRO_RELEASE_VERIFICATION_CONSENSUS_SURPRISE_CONTRACT.md`.

**Current status after the subsequent runtime tranche:** publisher-page verification is now implemented as a first, limited slice in `release_verification.py`, wired into `verify-macro-release` and the Macro Evidence Graph. This supersedes the earlier “runtime NOT STARTED” statement above. Consensus observation persistence, provider selection, Decimal surprise calculation, BEA schedule ingestion and FOMC event/document verification remain NOT IMPLEMENTED. No provider account/API key/subscription or live acquisition. Tests are authored but NOT EXECUTED.

## A-059 — Static defects in the first macro release verifier

**Scope reviewed:** `src/market_intelligence/release_verification.py`, `src/market_intelligence/cli.py`, `src/market_intelligence/macro_evidence_graph.py`, `tests/test_release_verification.py` and `tests/test_cli.py`.

**Findings and static remediation:**
1. Regex patterns contained doubled backslashes in raw strings. Time parsing, BLS/BEA embargo parsing and publisher-statement recognition were therefore not expressed as intended. Corrected to valid regex escapes.
2. `fetch_release_page()` validated the final URL only after `urlopen()`, which may follow redirects before returning. Added a publisher-scoped redirect handler that rejects an out-of-allowlist target before following it.
3. `cmd_verify_macro_release()` captured `observed_at` before the request. Moved the timestamp capture to after successful page acquisition so first_seen_at does not precede the system's successful observation.
4. Added authored test cases for publisher statement absence, foreign redirect rejection and CLI timestamp ordering. The existing no-embargo fixture now includes an explicit publisher release statement; elapsed schedule time alone is not accepted as publication evidence.

**Commits:**
- Code: `2124c2372285a862a4edf3be7687756aa1c80da2`.
- Release verifier tests: `4df5573ec4129bc23b1409a0af6134afadebd3bd`.
- CLI timestamp: `db490143fd81346edaa73d0fb77003ceaeab2811`.
- CLI assertion: `d6b6d7259052d27b1324aa3adb8bf85ac0c685bd`.

**Residual gaps:**
- Runtime envelope v0.2 now includes `event_version_id`, `event_version_source_id`, `event_version_link_status` and `publisher_statement_kind`. BLS linkage is resolved against an exact local calendar version; BEA remains explicitly unverified until its schedule adapter exists.
- `actual_published_at` remains null by design; only first-seen availability is recorded.
- Publisher parsing has not been validated against live BLS/BEA pages in this environment.
- The source registry remains subject to manual source, terms, semantics and coverage review.

**Verification status:** static source and test review only. Tests NOT EXECUTED; no import, lint, CLI, network acquisition, replay, backtest, CI/Actions, MT5, order or deployment performed.



## A-060 — Macro release event-version linkage and publisher statement classification

**Status:** implemented statically in runtime; tests authored, not executed.

Files:
- `src/market_intelligence/release_verification.py`
- `src/market_intelligence/cli.py`
- `src/market_intelligence/macro_evidence_graph.py`
- `tests/test_release_verification.py`
- `tests/test_macro_evidence_graph.py`

Changes:
1. Release verification schema advanced to `macro-release-verification/0.2.0`, adding `event_version_id`, `event_version_source_id`, `event_version_link_status` and `publisher_statement_kind`.
2. BLS CLI verification resolves the exact version from local BLS schedule snapshots and checks event ID, release code, reference period and source identity. A conflicting supplied scheduled time is rejected.
3. BEA accepts an explicit external event-version reference but marks it `EXTERNAL_REFERENCE_UNVERIFIED`; no BEA calendar adapter exists yet.
4. Missing calendar identity produces a deterministic `derived-unlinked:` ID with status `UNLINKED`, never a false verified link.
5. Macro Evidence Graph exposes the event-version and statement classification. Legacy v0.1 records remain readable and are explicitly marked `LEGACY_UNLINKED` / `LEGACY_UNCLASSIFIED`.
6. Added deterministic tests for publisher statement classification and exact calendar-version preservation.

Static review only. No tests, imports, lint, CLI, live fetch, replay, backtest, CI/Actions, MT5, orders or deployment executed.


## A-061 — Provider-neutral consensus ledger and macro graph integration

**Status:** implementation and deterministic tests authored; no tests executed and no provider activated.

Files: `src/market_intelligence/consensus_ledger.py`, `src/market_intelligence/cli.py`, `src/market_intelligence/macro_evidence_graph.py`, `tests/test_consensus_ledger.py`, `tests/test_macro_evidence_graph.py`, `tests/test_cli.py`.

- Added immutable `macro-consensus-observation/0.1.0` snapshots with Decimal value normalization and strict event/metric/unit/reference-period/seasonal-adjustment/rate-basis/release-stage identity.
- Preserved provider, source family, source edition, aggregation method, optional source-family count, provider update time, first_seen/available times and source payload hash basis.
- Local ingestion assigns first_seen_at and available_at; they must match. Caller-supplied cutoff flags and availability timestamps are rejected. `cutoff_verified` is derived at load time for explicit `as_of`.
- Historical availability without proof is explicitly ineligible. BLS event versions are checked against the local schedule archive; external references remain unverified.
- Added `record-consensus-observation --input ... --source-verified`; this is local-file ingestion only and performs no provider fetch.
- `analyze-macro` loads consensus snapshots and passes them into Macro Evidence Graph v0.3.
- Graph now contains schedule-version and consensus-observation nodes, plus exact-version edges `EXPECTATION_FOR_EVENT_VERSION` and `VERIFIES_EVENT_VERSION` when linkage is verified.
- Graph independently validates cutoff and pre-release eligibility metadata; it does not infer directional bias.
- Next dependency: Official Macro Actual Observation Ledger/extraction adapter. Decimal surprise must wait for strict actual/consensus comparability; prior revision delta stays separate.

Static review only. No tests/imports/lint/CLI/replay/backtest/network/CI/Actions/MT5/orders/deployment executed.


### A-061 provenance note

The consensus ledger requires `source_reference`. Current CLI hashes canonical normalized input fields (`source_payload_hash_basis=NORMALIZED_INPUT_FIELDS`), not raw provider HTTP bytes. Provider-updated timestamps are source-declared only; first_seen_at is assigned locally. `source_family_count` is optional and distinct from provider count. No provider raw-response adapter is active.


### A-061 static hardening follow-up

- Il valore consensus è ora obbligatoriamente una stringa decimale; float binari rifiutati.
- Il grafo ricalcola autonomamente il point-in-time status e richiede che la versione calendario collegata fosse già disponibile al first_seen del record release/consensus. Vietato il linkage retroattivo a snapshot calendario osservati successivamente.
- Test aggiunti: calendario successivo al first_seen (`d235f96`), input float (`e756893`). Hardening code: Decimal string (`b7da34f`, `75b6027`), causal linkage (`aaa2902`). NON ESEGUITI.


## A-062 — Official Macro Actual Observation Ledger

**Status:** implementation and deterministic tests authored; no tests executed; no automatic extraction parser/provider activated.

Files: `src/market_intelligence/macro_actual_ledger.py`, `src/market_intelligence/cli.py`, `src/market_intelligence/macro_evidence_graph.py`, `tests/test_macro_actual_ledger.py`, `tests/test_macro_evidence_graph.py`, `tests/test_cli.py`.

- Added immutable schema `macro-actual-observation/0.1.0` with Decimal-string values, metric semantics, reference period, publisher/source identity, raw official release evidence hash and extraction method/version.
- `record-macro-actual --input ... --source-verified` accepts only reviewed manual transcription linked to a public `VERIFIED_PUBLISHED` v0.2 release verification with explicit non-unlinked event version.
- Publisher/source URL/raw evidence hash are derived from and checked against the stored release verification; callers cannot forge these fields.
- `first_seen_at`/`available_at` are assigned by the ledger at local ingestion. No backdating to publisher release time.
- `INITIAL` and `REVISION_n` are separate immutable records. Revisions must chain to the immediately previous record and preserve metric/unit/reference-period semantics. A later release event can publish a revision for an earlier reference period; release event/version and raw evidence may therefore change across the chain.
- `analyze-macro` loads actual records at cutoff. Macro Evidence Graph v0.3 adds actual nodes and `EXTRACTED_FROM_VERIFIED_RELEASE` / `REVISES` edges.
- No surprise calculation, metric crosswalk, automatic HTML table extraction or trading interpretation yet.
- Tests authored: ledger, revision chain, provenance, cutoff, graph linkage, CLI gating. NOT EXECUTED.

Next: build publisher-specific extraction adapters with explicit table/row/column semantics and source-location evidence; then an actual↔consensus metric crosswalk; only after strict comparability implement Decimal surprise and prior revision delta separately.


### A-062 period semantics refinement

Actual schema v0.1 now requires both `reference_period` (measured data period) and `publisher_release_reference_period` (period declared by the page that published the value). CLI derives the publisher period from the verified release record. This permits a later release event to publish a revision to an earlier measured period without conflating the two. Revision chain identity is metric/reference-period based; source release event/version and raw evidence may change.


### A-063 — Exact publisher HTML table inspection/extraction primitive

**Status:** code and deterministic synthetic tests authored; NOT EXECUTED. No live HTML/parser run and no production metric selector pack activated.

Files: `src/market_intelligence/macro_release_tables.py`, `src/market_intelligence/macro_actual_ledger.py`, `src/market_intelligence/macro_evidence_graph.py`, `src/market_intelligence/cli.py`, `tests/test_macro_release_tables.py`, updated actual-ledger/graph/CLI tests.

- Added `inspect-macro-release-tables --verification-id`: local, read-only inventory of tables from an immutable public verified release page, including ordinal, fingerprint, caption, dimensions and preview rows.
- Added `extract-macro-actual --input ... --source-verified`: exact cell extraction using table fingerprint, row/column coordinates and exact expected labels.
- Parser expands basic `rowspan`/`colspan`; changed fingerprint, label mismatch, nested tables, missing cells and unsupported/non-numeric values fail closed.
- Decimal-compatible numeric cell parser preserves `$`/`%` affixes as metadata; no conversion or fuzzy match.
- Actual ledger and graph preserve/recheck table fingerprint, coordinates, labels, raw cell text and normalized value.
- Production selectors/mappings for BLS CPI, BLS Employment Situation and BEA PCE are NOT yet configured. BLS Employment Summary Table B is a separate page and requires supplementary-evidence linking. The current CLI extracts only from the primary captured release page.
- Synthetic tests authored, NOT EXECUTED. No real publisher HTML was run through the parser.

Official format references reviewed: BLS CPI Table A (`https://www.bls.gov/news.release/CPI.htm`), BLS Employment Situation Summary Table B (`https://www.bls.gov/news.release/empsit.b.htm`), BEA Personal Income and Outlays (`https://www.bea.gov/news/2026/personal-income-and-outlays-september-2026`).


### A-063 next dependency

The exact-cell parser currently consumes the primary captured release page. Implement supplementary official release evidence linked to the parent release verification/event version for separate BLS Employment tables. Then inspect real locally captured CPI/BEA pages and create versioned selector packs. Do not invent coordinates or fingerprints; archive HTML fixtures and test before building actual↔consensus crosswalk or surprise.



## A-064 — Supplementary Official Release Evidence

**Status:** implementation authored in runtime and deterministic tests authored; NOT EXECUTED.

Files:
- `src/market_intelligence/macro_supplementary_evidence.py`
- `src/market_intelligence/cli.py`
- `src/market_intelligence/macro_evidence_graph.py`
- `tests/test_macro_supplementary_evidence.py`
- `tests/test_macro_evidence_graph.py`

Changes:
1. Added immutable `macro-supplementary-release-evidence/0.1.0` records for separately published official pages/tables linked to an already verified parent release.
2. The record binds exact parent verification ID, event ID, event-version ID, publisher/source ID, source URL, page role, reviewed visible-page markers, raw HTML SHA-256, byte count and locally assigned first-seen availability.
3. The source URL must use the same publisher allowlist and a separate page path; the parent must be public `VERIFIED_PUBLISHED` with explicit non-unlinked event-version identity.
4. `record-macro-supplementary-evidence --input ... --source-verified` archives a locally supplied HTML file. It performs no network fetch.
5. `inspect-macro-release-tables` can inspect a supplementary page by exact `--supplementary-evidence-id`; the existing primary-page path remains unchanged.
6. `analyze-macro` loads supplementary records at the requested cutoff. The graph emits `MACRO_SUPPLEMENTARY_RELEASE_EVIDENCE` and an exact `SUPPLEMENTARY_EVIDENCE_FOR_RELEASE` edge to the parent release node.
7. The supplementary record is not a second release verification and does not independently establish publisher publication time. The manual source-review gate remains explicit.
8. `extract-macro-actual` still consumes only the primary release page. Supplementary actual extraction and its dual provenance checks are the next required tranche.

Tests authored for record round-trip/hash, unlinked parent, foreign URL, missing markers, parent mismatch, raw-page tampering and graph parent linkage. NOT EXECUTED. No imports, lint, CLI, network, replay, backtest, CI/Actions, MT5, orders or deployment executed.
Implementation commit: `be79cdd7681a9c1ecad101d4e10c4a49c19bff51` on `main`. Tests remain authored-only and were not executed.



## A-065 — Exact-cell extraction from supplementary release pages

**Status:** implementation and deterministic tests authored; NOT EXECUTED. No real publisher page processed.

Files: `macro_actual_ledger.py`, `cli.py`, `macro_evidence_graph.py`, `tests/test_macro_actual_ledger.py`, `tests/test_macro_evidence_graph.py`.

- `extract-macro-actual` accepts optional `supplementary_evidence_id` and loads the archived raw HTML through the parent release verification. The exact-cell parser is unchanged and uses the supplementary page's own fingerprint/coordinates.
- Actual `source_reference` and `source_evidence_sha256` now bind to the page actually parsed; parent release ID/event version/publisher release period remain separate provenance dimensions.
- Actual schema advanced to `macro-actual-observation/0.2.0`, with v0.1.0 backward read compatibility. Supplementary provenance is restricted to v0.2.0 exact-cell records.
- Macro Evidence Graph advanced to `macro-evidence-graph/0.5.0`; it verifies the supplementary node and emits both parent-release and supplementary-page extraction edges. Summary exposes supplementary-page actual count.
- Added tests for supplementary ledger schema, graph dual lineage and supplementary hash mismatch. NOT EXECUTED.
- No provider fetch, live publisher acquisition, selector pack, surprise calculation or trading interpretation.
Implementation commit A-065: `721557cee16caf62c2071054bc50252ac081c81d` on `main`. Static review only; tests NOT EXECUTED.
