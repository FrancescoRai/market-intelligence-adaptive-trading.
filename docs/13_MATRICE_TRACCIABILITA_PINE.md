# 13 — Matrice di tracciabilità dei tre Pine Script

Versione: 0.2 — matrice estesa e confronto cross-source in prima stesura  
Data: 2026-11-23  
Stato: **PARZIALE — analisi statica dettagliata per famiglie e prima crosswalk delle sei aree; non equivale a call graph esaustivo, parity numerica o validazione realtime**  
Fonte primaria: `Sistema Istituzionale di Trading Oro-Nasdaq.pdf`, 67 pagine, Libreria ChatGPT  
SHA-256 della copia materializzata per l'analisi: `0ffb602f8f2ff4434ee50e0b8e1803008e3965028ba8dc963fcdc4408ad40cdc`

---

## Checkpoint di aggiornamento — 23 novembre 2026

La matrice iniziale è stata estesa con:
- analisi dettagliate Contrarian (docs/15) e TrendSurfer (docs/16, TS-G01…TS-G131; inventario nomi dei 268 input);
- ricostruzione AMD in §4.3–4.7 e rilievi AMD-G01…G14;
- confronto cross-source delle sei famiglie in §5.35–5.40;
- review complessiva e gate pre-adapter in §5.41, con rinvio a docs/17 §32.

Le etichette di stato nelle tabelle di inventario iniziali descrivono la fase in cui furono create e non certificano il completamento attuale. La matrice resta PARZIALE finché non saranno completati call graph/dipendenze residue, verifica delle fonti Pine canoniche, test causali/replay e risoluzione dei limiti realtime. Non autorizza ancora adapter o modifiche runtime.

---

## 1. Scopo e regole di lettura

Questo documento avvia la tracciabilità dei tre script sorgente. Serve a impedire che una traduzione Python riduca il comportamento originale a pochi indicatori o che lo stesso calcolo venga implementato più volte.

Regole:

1. Il Pine Script è la fonte primaria per stabilire cosa fa l'indicatore; il Blueprint definisce invece come riutilizzare le sue evidenze nel sistema.
2. Ogni logica deve essere classificata come misura, detector, filtro, stato, gestione trade, statistica o presentazione.
3. Una formula presente nel Pine non diventa automaticamente una regola approvata del Market Intelligence Engine.
4. I nomi BUY/SELL e gli score dell'indicatore non sono una decisione del sistema né una probabilità calibrata.
5. Ogni comportamento che dipende da barra corrente, pivot confermato, `request.security`, sessione o stato persistente deve essere verificato per causalità e repaint prima della replica.
6. Non si rimuove una logica perché sembra accessoria: si documenta prima la sua funzione e poi si decide se appartiene al Market State, all'Opportunity Assessment, al Trade Management o soltanto alla UI.
7. La matrice resta PARZIALE finché tutte le espressioni, dipendenze, input, reset e transizioni dei tre script non sono state tracciate.

## 2. Identificazione dei sorgenti

| Script | Versione dichiarata nel sorgente | Posizione nella fonte PDF | Estensione del blocco estratto* | Stato |
|---|---|---:|---:|---|
| Contrarian Level Strength PRO v20 FIX | Pine v5 | pp. 17–21 | 388 righe di testo estratto | Inventario iniziale |
| Accumulazione Manipolazione Distribuzione (AMD) | Pine v6, AMD v1.0 nella dashboard | pp. 35–38 | 266 righe di testo estratto | Inventario iniziale |
| TrendSurfer Pro 8.6 | Pine v6; dashboard riporta anche v.8.67 | pp. 38–57 | 1.546 righe di testo estratto | Inventario iniziale |

*Le righe sono quelle prodotte dall'estrazione testuale del PDF, non il conteggio delle righe originali nell'editor TradingView. La versione TrendSurfer va chiarita: titolo 8.6 e dashboard 8.67 non coincidono. La fonte contiene anche descrizioni/release notes MagoForce, ma in questo documento non vengono confuse con un quarto Pine Script completo.

## 3. Contrarian Level Strength PRO v20 FIX

### 3.1 Famiglie di logica individuate

| ID | Famiglia sorgente | Elementi presenti nel codice | Destinazione candidata | Stato analisi |
|---|---|---|---|---|
| CLS-01 | Configurazione e profili | preset Manuale/Scalping/Intraday/Conservativo; profili simbolo; fino a 6 livelli e relativi pesi per ciascuno di 4 profili | Configuration / Level Registry | Da scomporre |
| CLS-02 | Selezione livello | profilo attivo, livelli configurati, livello più vicino, peso, livello successivo sopra/sotto | Level Registry / Level Context | Da scomporre |
| CLS-03 | Avvicinamento | distanza in ATR, direzione di arrivo su lookback, pre-alert e touch | Level Approach Detector | Da scomporre |
| CLS-04 | Forza di arrivo | movimento assoluto/ATR, range medio/ATR, volume relativo; score composto 40/30/30 | Arrival Dynamics Measurement | Da scomporre |
| CLS-05 | Order flow stimato | pressione buy/sell stimata dalla posizione della close nel range OHLC; delta percentuale, climax e assorbimento presso il livello | Candle Pressure Proxy / Reaction Evidence | Da scomporre |
| CLS-06 | Divergenza MACD | MACD, pivot prezzo e istogramma, confronto pivot precedenti, filtro di prossimità al livello | Momentum Divergence Detector + Swing Primitive | Da scomporre |
| CLS-07 | Filtri di contesto | compressione, estensione da EMA in ATR, SuperTrend, EMA HTF/EMA lenta | Regime / Trend Context | Da scomporre |
| CLS-08 | Qualità del livello | conteggio tocchi nel lookback e classificazione FRESCO/USATO/DEBOLE | Level Interaction Lifecycle | Da scomporre |
| CLS-09 | Reazione e sweep | classificazione test/rifiuto/rottura; sweep long/short e condizioni di rientro | Sweep / Rejection / Acceptance Detectors | Da scomporre |
| CLS-10 | Bias e decisione proprietaria | bias MEGLIO LONG/SHORT, decisione raw, filtri e blocchi | Non trasferire come decisione; scomporre in evidenze | Da scomporre |
| CLS-11 | Score probabilistico | score qualità, score long/short e campo denominato probabilità | Research-only finché non ricostruito e calibrato | Rischio noto |
| CLS-12 | Gestione livello/trade | livello usato/invalidato, direzione trade attiva, prezzo entrata, protezione, stop/target/EMA uscita | Trade Management Evidence, non MIE entry | Da scomporre |
| CLS-13 | Statistiche e UI | win/loss, win rate, dashboard, label, plot, alertcondition | UI/Research reporting; separare dal motore | Da scomporre |

### 3.2 Osservazioni tecniche già verificabili

- Il cosiddetto Order Flow è esplicitamente stimato: buy/sell pressure deriva dal volume totale e dalla posizione della close nel range della candela. Non è bid/ask delta né order flow centralizzato.
- La forza di arrivo è un composito deterministico di movimento, range e volume relativo. I pesi 40/30/30 e le soglie preset sono parametri sorgente, non pesi validati.
- La qualità del livello è basata sul numero di tocchi nel lookback. La semantica dei tocchi, il trattamento dei tocchi multipli ravvicinati e il lifecycle del livello richiedono verifica puntuale.
- Il codice espone un valore chiamato probabilità e percentuali LONG/SHORT: non vanno esposti nel sistema come probabilità statistiche finché formula, normalizzazione e calibrazione non sono state verificate.
- La divergenza MACD dipende da pivot prezzo e MACD: la disponibilità deve essere ritardata fino alla conferma del pivot, non attribuita retroattivamente alla barra pivot.
- I livelli sono forniti tramite profili manuali/automatici nel sorgente. Non sono equivalenti ai livelli strutturali, sessionali o di liquidità già costruiti nel MIE.

## 4. AMD — Accumulazione Manipolazione Distribuzione

### 4.1 Famiglie di logica individuate

| ID | Famiglia sorgente | Elementi presenti nel codice | Destinazione candidata | Stato analisi |
|---|---|---|---|---|
| AMD-01 | Parametri fase | lunghezza range, ampiezza massima in ATR, finestra di ricerca manipolazione, soglia minima FVG/ATR | AMD Adapter configuration | Da scomporre |
| AMD-02 | Finestre temporali | timezone UTC/offset, tre filtri orari/sessioni | Session Context condiviso | Da scomporre |
| AMD-03 | Range di accumulazione | range high/low e confronto con ATR; stato di accumulazione | Compression / Range Primitive + AMD state | Da scomporre |
| AMD-04 | Manipolazione | superamento di uno degli estremi del range, flag direzionali ed estremo della manipolazione | Liquidity Sweep / AMD transition | Da scomporre |
| AMD-05 | FVG | gap a tre candele, soglia minima proporzionale ad ATR, direzione | FVG Primitive condivisa + parametri AMD | Da scomporre |
| AMD-06 | Sequenza e finestra | ricerca di manipolazione e FVG entro manLook dalla fase di accumulazione | AMD State Machine | Da scomporre |
| AMD-07 | Entry mode | ingresso alla formazione FVG oppure setup pendente fino al retest | Opportunity lifecycle sperimentale, non ordine | Da scomporre |
| AMD-08 | Lifecycle FVG | zone estese, mitigazione configurabile per wick/close/touch, rimozione/visualizzazione | FVG Zone Lifecycle condiviso | Da scomporre |
| AMD-09 | Filtro EMA | EMA Master e autorizzazione long sopra / short sotto | Trend Context filter | Da scomporre |
| AMD-10 | Trade state | trade attivi e setup pendenti in array; gestione sovrapposizione/piramidazione | Trade Management separato | Da scomporre |
| AMD-11 | SL/TP/BE/trailing | ATR stop, RR, break-even, trailing, high-water mark e sessione | Risk/Trade Management research-only | Da scomporre |
| AMD-12 | Statistiche | trade per sessione, win rate, punti/R, best session, contatori | Research reporting | Da scomporre |
| AMD-13 | Presentazione | box, label, tabella, alert | UI / alert adapter | Da scomporre |

### 4.2 Osservazioni tecniche già verificabili

- Il sorgente AMD non è soltanto un detector di fase: include un sistema operativo completo di pending setup, trade attivi, piramidazione e gestione SL/TP/BE/trailing.
- La sequenza deve essere ricostruita in modo causale: il range candidato deve essere noto prima della rottura; la manipolazione non può essere confermata usando informazioni future; FVG e retest hanno timestamp di disponibilità distinti.
- Il sorgente permette ingresso alla formazione o al retest FVG. Le due modalità devono restare varianti sperimentali distinte.
- La mitigazione FVG può dipendere da wick, close o touch: il detector FVG già presente nel repository non implementa ancora l'intero lifecycle AMD.
- La logica di gestione trade non deve essere incorporata nella state machine descrittiva AMD né diventare autorizzazione all'esecuzione.

## 5. TrendSurfer Pro 8.6

### 5.1 Famiglie di logica individuate

| ID | Famiglia sorgente | Elementi presenti nel codice | Destinazione candidata | Stato analisi |
|---|---|---|---|---|
| TS-01 | Timezone e finestre | UTC/offset e tre filtri temporali | Session Context condiviso | Da scomporre |
| TS-02 | Volatilità | ATR configurabile, volatility score, ATR mode e filtri di range | Volatility Measurements / Regime | Da scomporre |
| TS-03 | Liquidità | liquidity sweep, livelli PD, session levels e filtri sweep | Liquidity / Sweep lifecycle | Da scomporre |
| TS-04 | BPR | rilevamento imbalance/FVG sovrapposti, BPR corrente e MTF/HTF BPR, ingresso/uscita zona | BPR Primitive + BPR lifecycle | Da scomporre |
| TS-05 | Volume | filtri volume, volume strength 1–10, volume up/down e relativi alert | Volume Measurements, con limiti feed | Da scomporre |
| TS-06 | Filtri trend | EMA multiple, EMA750, VWAP, Butterworth 2/3 poli, VIDYA e SuperTrend | Trend/Regime Context | Da scomporre |
| TS-07 | K-Candle / Boost | pattern candlestick/engulfing e filtri di conferma | Candle Pattern Primitive | Da scomporre |
| TS-08 | Order Block | rilevamento OB, creazione zone bullish/bearish, overlap e rejection | OB Detector + Zone Lifecycle | Da scomporre |
| TS-09 | Master Trend | segnali compositi, filtri VWAP/EMA/Butterworth/volume/sweep/BPR/MT candle/SuperTrend | TrendSurfer Adapter; non copiare il voto composito | Da scomporre |
| TS-10 | Rejection | reazioni su Butterworth, VIDYA, VWAP, session external/midline, EMA750 e Master Trend | Rejection Primitive + Context Adapter | Da scomporre |
| TS-11 | Session engine | Tokyo/London/New York, high/low, midline, finestre, estensioni, overlap barra-sessione | Session Engine condiviso | Da scomporre |
| TS-12 | Sweep trade manager | trade aperti, stop/target, partial close, BE, trailing, uscita e gestione di più trade | Trade Management separato | Da scomporre |
| TS-13 | TP anomaly | segnali TP e anomalie/condizioni di uscita | Management Evidence / Research | Da scomporre |
| TS-14 | Statistiche | statistiche per sessione, win/loss, R, parziali, streak e best hour | Research reporting | Da scomporre |
| TS-15 | Dashboard/alert/plot | Master Trend Table, last signal, tabelle, plotshape, linee, box, alert | UI / alert adapter | Da scomporre |

### 5.2 Funzioni Pine esplicite individuate

Il sorgente contiene, tra le altre, queste funzioni da tracciare singolarmente:

- Tempo/sessioni: `getTimezoneString`, `isInTimeRange`, `sessionOverlapsBar`, `sessionBarHL`, `sessionMinutesLeft`, `maxNa`, `minNa`.
- Filtri e contesto: `passesVolScoreFilter`, `passesSweepMasterFilter`, `passesBPRMasterFilter`, `passesMTCandleMasterFilter`, `passesSTMasterFilter`, `passesAllMasterFilters`.
- Filtri matematici: `get2PoleBF`, `get3PoleBF`, `vsPassesATRMode`, `vsPassesEMADirection`, `vsPassesVolumeFilter`.
- BPR: `bprImbalanceDetection`, `getBPRFvg`, `processBPRDetection`, `processHTFBPRDetection`, `extendHTFBPRBoxes`.
- Order Block e reazioni: `is_overlapping`, `createBullOB`, `checkOBRejections`, `checkMTLineFirstTouch`, `checkSuperTrendFlip`, `checkTPAnomalyLineSignals`.
- Segnali e gestione: `bull`, `bear`, `swOpenTrade`, `tpEventSignal`, `countInSessionTrades`, `checkFirstCandleSignals`.
- Presentazione/statistiche: `cleanC`, `manageLabelArray`, `vsManageLabelArray`, `drawSweepStatsTable`, `drawMasterTrendTable`, `mtBestHour`, `sw_bestSession`, `tgWrap`.

L'elenco è un indice iniziale estratto staticamente: firma, chiamanti, input, output e dipendenze di ogni funzione devono ancora essere verificati nel contesto completo.

### 5.3 Osservazioni tecniche già verificabili

- TrendSurfer non è soltanto un indicatore direzionale. Contiene più famiglie di detector e filtri (BPR, OB, sweep, session rejection, volume, K-Candle) e una consistente gestione di trade/statistiche.
- Il Master Trend è un filtro composito che riutilizza molte delle stesse famiglie di evidenze. Non va copiato come un singolo segnale né contato come prova indipendente rispetto ai detector che lo compongono.
- Le misure di volume del sorgente devono essere confrontate con la disponibilità effettiva dei dati MT5. Tick volume CFD non è volume centralizzato; VWAP/volume strength richiedono una semantica esplicita del feed.
- Le funzioni Butterworth, VIDYA e SuperTrend devono essere replicate matematicamente e confrontate su serie identiche prima di essere considerate equivalenti alle primitive Python.
- Le sessioni e i filtri orari hanno configurazioni specifiche del sorgente: non assumere che coincidano con i calendari broker-aware già presenti nel repository.
- Le statistiche di win rate e best hour sono statistiche interne dell'indicatore, non validazione out-of-sample e non evidenza di edge.

## 6. Primitive condivise candidate

La tabella identifica possibili riusi. Non autorizza ancora a implementare tutti i moduli: ogni riga deve essere confrontata con le formule originali, le definizioni già presenti e i contratti del Market State.

| Primitive / dominio | Sorgenti che la usano | Presenza attuale nel repository | Decisione provvisoria |
|---|---|---|---|
| OHLC, range, body, wick | CLS, AMD, TS | Data Foundation / features | Riutilizzare dati canonici; ampliare misure senza duplicare |
| ATR / true range | CLS, AMD, TS | features.py | Confrontare SMA ATR attuale con ATR Wilder/RMA di Pine; non dichiarare equivalenza |
| EMA / SMA | CLS, AMD, TS | Parzialmente presente nei moduli/indicatori sorgente | Una primitive parametrica; periodi e semantica per adapter |
| Swing / pivot confermato | CLS MACD divergence, TS structure/OB/sweep | features.py, structure.py | Riutilizzare timestamp causale; controllare differenze pivot Pine |
| Livelli e touch | CLS, TS, AMD range | liquidity.py, sessions.py, Market State | Separare livello, interazione e lifecycle |
| Sweep / breach / reclaim | CLS, AMD, TS | Liquidity candidate parziale | Un evento canonico parametrizzato; preservare definizioni specifiche |
| Rejection / acceptance | CLS, TS | Non ancora primitive completa | Costruire dopo matrice formule e test causali |
| FVG e mitigazione | AMD, TS BPR | fvg.py (FVG base) | Riutilizzare FVG base; lifecycle e soglie adapter-specific |
| BPR | TS | Non ancora presente come modulo canonico | Definizione esatta da estrarre prima dell'implementazione |
| Order Block | TS; riferimenti nel contesto generale | Non ancora presente come detector canonico | Definire formula, origine, invalidazione e mitigazione dalla fonte |
| Compression / expansion | CLS, AMD, TS | regime.py, features.py | Confrontare formule e non duplicare regime heuristics |
| VWAP / volume relativo / pressione | CLS, TS | Feed con tick_volume; implementazione da verificare | Separare proxy OHLC, tick volume e volume reale |
| SuperTrend | CLS, TS | Non ancora primitive canonica | Un calcolo solo; parametri separati |
| Butterworth / VIDYA | TS | Non presenti | Implementare solo dopo confronto formula-per-formula |
| MACD / divergence | CLS | Non presente come primitive canonica | Riutilizzare swing causali e introdurre momentum feature |
| Sessioni / timezone | AMD, TS | sessions.py | Un motore condiviso, mantenendo finestre originali configurabili |
| Stato trade / BE / trailing / partial | CLS, AMD, TS | Risk/Trade Management non completo | Separare completamente dalla Market Intelligence |

## 7. Discrepanze e rischi da risolvere prima degli adapter

1. **ATR:** il modulo attuale calcola una media mobile semplice del True Range; Pine `ta.atr` usa la propria semantica di smoothing. La traduzione non può riutilizzare il nome ATR dando per scontata l'equivalenza.
2. **Volume:** CLS costruisce un delta stimato da OHLC; TrendSurfer usa volume/tick-volume per più filtri e misure. Non sono misure intercambiabili.
3. **FVG:** il modulo Python corrente rileva il gap a tre candele e la sua disponibilità alla barra successiva; AMD aggiunge soglia ATR, retest, mitigazione e stato delle zone.
4. **Pivot:** la divergenza MACD CLS e altri detector TrendSurfer dipendono da pivot che diventano noti dopo barre successive. Il timestamp del pivot non è il timestamp di disponibilità.
5. **Sweep:** i tre sorgenti possono usare definizioni e soglie differenti. Una primitive condivisa dovrà esporre parametri e provenance; non appiattire tutte le varianti in una definizione arbitraria.
6. **Master Trend:** è una composizione di condizioni già presenti in altri moduli. Contarlo anche come nuova evidenza produrrebbe doppio conteggio.
7. **Probability/score:** tutti gli score e win rate originali restano metriche proprietarie non validate; non diventano probabilità o ranking quantitativi del MIE.
8. **Trade management:** stop, target, BE, trailing, partial close e piramidazione vanno estratti e documentati, ma non entrano nel motore descrittivo del mercato né autorizzano ordini.
9. **Versioning:** TrendSurfer ha titolo 8.6 e dashboard v.8.67; va mantenuta la discrepanza come metadato finché non è chiarita dalla fonte.
10. **Causalità intrabar:** alert `once_per_bar`, `once_per_bar_close`, stati persistenti e calcoli realtime devono essere mappati separatamente. La prima replica storica userà solo eventi disponibili point-in-time.

## 8. Mappatura ai moduli già presenti

| Modulo repository | Ruolo esistente verificato staticamente | Collegamento sorgenti | Gap residuo |
|---|---|---|---|
| `features.py` | true range, ATR SMA, volatilità realizzata, range/body e swing con conferma | CLS pivot; AMD ATR; TS ATR/volatilità | ATR Pine-compatible, EMA/SMA, wick, momentum e altre misure |
| `structure.py` | swing labels HH/HL/LH/LL/EQH/EQL e break causali | CLS MACD pivots; TS struttura e OB | Confronto definizioni e detector sorgente |
| `regime.py` | regime euristico via directional efficiency e ATR ratio | CLS compression; AMD range; TS volatility score | Evitare duplicati; aggiungere solo misure distinte supportate |
| `liquidity.py` | previous period levels e pool da swing | CLS livelli; AMD manipulation; TS sweep/session liquidity | Lifecycle test/sweep/break/reclaim e provenienza |
| `sessions.py` | high/low sessionali con timezone e disponibilità | AMD e TS finestre/session engine | Allineare session overlap, intrabar e finestre originali |
| `fvg.py` | FVG a tre candele point-in-time | AMD FVG; TS BPR input | Soglia ATR, mitigazione, retest, BPR |
| `ipda.py` | classificazione IRL/ERL rispetto a dealing range | Contesto e liquidità | Non è un detector sweep/rejection |
| `market_state.py` / `multi_timeframe.py` | snapshot e contesto MTF | destinazione degli output adapter | Contratto eventi uniforme e integrazione lifecycle |
| `methodology.py` / KME | ontologia cross-methodology e stati di conoscenza | tracciabilità fonti/metodologie | Evidenze con pagine/hash e rule cards complete |

## 9. Prossima tranche obbligatoria

La prossima tranche completa la matrice senza scrivere ancora gli adapter:

1. Contrarian: tracciare ogni input, blocco di calcolo, stato, decisione, score, alert e piano trade; documentare espressioni esatte e dipendenze.
2. AMD: formalizzare transizioni accumulazione → manipolazione → FVG → pending/retest e tutti i rami long/short; ricostruire il lifecycle di FVG e trade.
3. TrendSurfer: scomporre ogni funzione esplicita, detector, filtro master, session engine, sweep trade manager e statistiche; mappare i chiamanti e le dipendenze.
4. Per ciascun blocco compilare: sorgente/pagina, input, output, formula, stato, dipendenze, available_at, repaint/look-ahead, primitive condivisa, adapter, test e limiti.
5. Solo dopo la matrice completa definire il contratto comune evento e il piano di integrazione nel Market State.

## 10. Cosa NON è stato fatto

- Non è stata completata la scomposizione funzione per funzione.
- Non è stata verificata equivalenza matematica Pine ↔ Python.
- Non sono stati implementati i tre adapter.
- Non sono stati modificati i moduli runtime in questa tranche.
- Non sono stati eseguiti test, CI, Actions, backtest o runtime.
- Non è stata dichiarata alcuna efficacia economica o probabilità calibrata.
- Non sono stati importati o studiati integralmente gli 86 PDF nel runtime locale.

La presente matrice è un inventario tracciabile iniziale, non un audit conclusivo né un'autorizzazione a procedere con implementazioni isolate.


## Approfondimento disponibile — Contrarian

La prima scomposizione tecnica dettagliata del Contrarian è stata avviata in `docs/15_ANALISI_DETTAGLIATA_CONTRARIAN.md`. Include formule, parametri/preset, selezione livelli, proxy OHLC-volume, divergenze MACD, filtri, reaction/sweep, decision tree, score, lifecycle simulato, alert, rischi causali e primitive candidate. Stato ancora parziale: serve verifica numerica Pine↔Python e completamento di tutte le dipendenze prima dell'adapter.


### 4.3 Scomposizione AMD — logica, sequenza e stato (prima tranche dettagliata)

Fonte: sorgente Pine v6 estratto da pp. 35–38 del PDF. La descrizione seguente ricostruisce il comportamento osservabile del codice, non certifica la validità della teoria AMD né l'equivalenza con il runtime Python.

#### Parametri e semantica

| Parametro | Default | Ruolo effettivo |
|---|---:|---|
| `accLen` | 10 (min 5) | Numero di barre per highest(high)/lowest(low) del range candidato |
| `accWidth` | 2.0 ATR | Soglia massima: (highest high − lowest low) ≤ ATR × accWidth |
| `manLook` | 10 | Ultima barra ammessa per cercare manipolazione/FVG dopo accEndBar |
| `fvgThreshold` | 0.1 ATR | Ampiezza minima del gap a tre candele |
| `atrLen` | 14 | ATR Pine `ta.atr`; da confrontare con ATR Python corrente |
| `atrMult` | 2.0 | Distanza iniziale SL = ATR corrente × moltiplicatore |
| `rrr` | 3.0 | TP = distanza SL × RRR |
| `entryMode` | Al tocco del FVG | Variante alternativa: ingresso alla formazione oppure al retest |
| `overlapTrades` / `maxPyramid` | false / 10 | Consente trade sovrapposti; limite controllato sul numero di trade attivi |
| `enableEmaMaster` / `emaMasterLen` | true / 750 | Long soltanto sopra EMA750 e short soltanto sotto |
| `beRatioRR` | 1.0R | Spostamento SL visuale a breakeven dopo raggiungimento soglia |
| `trailStartRR` / `trailStepAtrMult` | 1.5R / 0.25 ATR | Attivazione e passo trailing |

I tre filtri orari hanno default 06:00–14:00, 14:00–22:00 e 22:00–06:00; tutti sono attivi di default. Il fuso è configurato con UTC offset fisso (default UTC+2), non con una zona IANA dotata di regole DST. Le sessioni sovrapposte sono etichettate in priorità TF1, poi TF2, poi TF3.

#### Sequenza esatta ricostruita

1. Calcola ATR con `ta.atr(atrLen)`.
2. Calcola highest(high, accLen), lowest(low, accLen) e range assoluto.
3. Marca `isAccumulating` quando il range è ≤ ATR × accWidth e la barra ricade in almeno una sessione abilitata.
4. Su ogni barra che soddisfa la condizione, aggiorna accHigh/accLow e sovrascrive accStartBar/accEndBar con la finestra rolling corrente; resetta i flag di manipolazione e l'estremo.
5. Fuori dalla condizione di accumulazione, entro `accEndBar + manLook` e in sessione, cerca prima un superamento dell'estremo alto o basso. Il primo lato che si verifica blocca l'altro; manipExtremum segue il massimo/minimo successivo.
6. Caso bearish: dopo manipolazione sopra accHigh, calcola gap = low[2] − high. Richiede gap > ATR × fvgThreshold e close < accHigh. Inoltre richiede capacità di apertura e close < EMA Master, se il filtro è attivo.
7. Caso bullish: dopo manipolazione sotto accLow, calcola gap = low − high[2]. Richiede gap > ATR × fvgThreshold e close > accLow. Inoltre richiede capacità di apertura e close > EMA Master, se il filtro è attivo.
8. Se il setup è valido, produce box/label/alert. In modalità immediata apre il trade simulato al close della barra di formazione; in modalità retest crea un PendingSetup con i due bordi FVG.
9. Quando un pending setup viene toccato da una barra successiva, lo rimuove dall'array e, se il gate e l'EMA lo consentono, simula l'ingresso sul bordo vicino al prezzo di ritorno (bull: p.top; bear: p.bottom).

La logica non verifica un pattern completo di accumulazione-distribuzione nel senso discrezionale di Wyckoff: implementa una specifica euristica di compressione ATR → sweep di un bordo → FVG nella direzione opposta con close rientrato rispetto al range.

#### FVG: relazione con la primitive esistente

La primitive `src/market_intelligence/fvg.py` rileva già gap bullish/bearish a tre candele e assegna disponibilità al successivo bar open, evitando look-ahead sul close della terza candela. AMD aggiunge:
- filtro di ampiezza ATR;
- requisito close rispetto al bordo del range di accumulazione;
- associazione causale con una manipolazione precedente;
- stato di zona, estensione e mitigazione configurabile;
- pending setup e retest con prezzo d'ingresso sul bordo.

Non creare un secondo detector FVG. Estendere la primitive con parametri/provenance e separare il detector dal lifecycle della zona e dal retest.

La mitigazione sorgente è: bullish wick quando low < bordo inferiore; bullish close quando close < bordo inferiore; bearish wick quando high > bordo superiore; bearish close quando close > bordo superiore; touch quando il range della candela interseca la zona. Quindi wick/close rappresentano attraversamento oltre il bordo opposto, mentre touch è il primo overlap. Sono semantiche differenti e vanno preservate esplicitamente.

#### Stato, gestione trade e statistiche

Il trade simulato inizializza SL a 2 ATR dall'entry e TP a 3R. BE è attivato al raggiungimento di 1R; trailing si attiva a 1.5R e segue il massimo/minimo favorevole con distanza 0.25 ATR (ATR corrente). Le uscite vengono valutate con OHLC: se SL e TP risultano entrambi toccati nella stessa barra, il codice assume SL prima. Il codice aggiorna P&L e statistiche per sessione, streak e risultati.

Queste funzioni non devono essere copiate nell'AMD detector né considerate backtest validato. Mancano modello affidabile di fill intrabar, spread, commissioni, slippage, gap, liquidità, dimensionamento e confronto su dati indipendenti. Inoltre le soglie BE/trailing dipendono dall'ATR corrente, che può cambiare dopo l'ingresso.

### 4.4 Gap, ambiguità e possibili difetti da verificare

| ID | Osservazione dal sorgente | Rischio / conseguenza | Requisito per il MIE |
|---|---|---|---|
| AMD-G01 | `fvgZones = array.new<FvgZone>()` è dichiarato senza `var`, mentre `activeTrades` e `pendingSetups` sono `var array` | In Pine una variabile non `var` viene re-inizializzata a ogni esecuzione di barra; il tracking FVG può quindi non persistere tra barre. Verificare il comportamento nel sorgente originale/TradingView prima di assumere lifecycle funzionante | La zona FVG deve avere storage persistente esplicito e testato |
| AMD-G02 | `accStartBar` e `accEndBar` vengono aggiornati su ogni barra che soddisfa il range rolling | Il box/range rappresenta l'ultima finestra qualificante, non necessariamente l'intero periodo laterale; ogni nuova barra qualificante resetta i flag manipolazione | Definire in modo esplicito inizio/fine e criterio di consolidamento; non attribuire semantica Wyckoff non codificata |
| AMD-G03 | Il filtro UTC usa offset numerico fisso | DST e cambi stagionali possono spostare le finestre; offset predefinito UTC+2 non è sempre corretto per Italia | Riutilizzare session engine IANA già presente, mantenendo configurabili le finestre originali |
| AMD-G04 | `PendingSetup` non contiene creation time, expiry, invalidation o stato di consumo distinto | Un retest può essere accettato molto tempo dopo il segnale, anche dopo che il contesto è cambiato; pending non scadono esplicitamente | Pending con created_at, expires_at, invalidation, status e motivo di chiusura |
| AMD-G05 | Al touch il pending viene rimosso prima di verificare gate capacità/EMA | Se EMA blocca o il trade manager non ha capacità, il setup viene perso senza esito esplicito | Registrare RETESTED_BUT_BLOCKED e motivo, oppure mantenere pending secondo policy definita |
| AMD-G06 | `canOpenNew` con piramidazione verifica activeTrades ma non somma pendingSetups | Può accumulare più pending rispetto a maxPyramid e poi scartarli quando vengono toccati | Limite centralizzato su esposizioni + pending riservati, senza conteggi incoerenti |
| AMD-G07 | Pending touch è un semplice overlap OHLC e l'entry è fissata al bordo FVG | In una barra che attraversa l'intera zona non è noto l'ordine intrabar; prezzo teorico al bordo può non essere eseguibile | Timestamp disponibile, path ambiguity e fill assumption espliciti; nessun fill inventato |
| AMD-G08 | BE/trailing si attivano e si aggiornano usando high/low della stessa barra prima del controllo SL/TP | In una candela che attraversa trigger e stop, la sequenza intrabar non è ricostruibile; può produrre esiti dipendenti dall'ordine delle istruzioni | Separare trigger osservabile a close/next bar da simulazione intrabar; dichiarare worst/best/unknown path |
| AMD-G09 | Il trailing usa ATR corrente per distanza, non ATR congelato all'entry | Il rischio protetto varia nel tempo e può allargarsi/restringersi | Registrare ATR_at_entry e trailing volatility input separati |
| AMD-G10 | Offset, session overlap e statistiche attribuiscono ogni barra alla prima sessione abilitata | Le sessioni sovrapposte possono essere classificate in modo arbitrario; i risultati per sessione non sono necessariamente comparabili | Session tags multi-label o priorità dichiarata e configurazione DST-aware |
| AMD-G11 | Statistica `totWins` incrementa anche quando il risultato è BE, poi `pureWins` sottrae i BE solo in una visualizzazione | Il win rate totale può includere pareggi come vittorie, rendendo il numero ambiguo | Separare wins, losses, breakeven e trade count; definire metriche e denominatori |
| AMD-G12 | L'EMA Master è 750 barre e il suo filtro è applicato al close della barra di segnale/touch | Dipendenza molto diversa per timeframe; non è una conferma universale di trend | Trattare come filtro adapter-specific, documentare timeframe e warm-up |

Questi sono rilievi statici. AMD-G01 è un sospetto concreto derivato dalla dichiarazione Pine senza `var`, ma va confermato su TradingView con una verifica mirata; gli altri punti descrivono il comportamento del codice e i limiti di simulazione, non necessariamente errori di compilazione.

### 4.5 Mapping AMD → primitive e gap repository

| Componente AMD | Primitive/contratto esistente | Gap residuo / decisione |
|---|---|---|
| ATR | `features.py` true range e ATR rolling SMA | Pine `ta.atr` richiede RMA/Wilder; mantenere più varianti con metadata finché non verificate |
| Range compressione | `regime.py`, `features.py` | Il regime attuale è euristica efficiency/ATR ratio, non equivale al range AMD rolling-high-low ≤ ATR×2 |
| Sweep/manipulation | `liquidity.py` pool lifecycle TESTED/SWEPT/BROKEN | Riutilizzare evento breach/reclaim ma conservare tipo sorgente, range anchor e soglia; la logica AMD non è identica al pool sweep |
| FVG | `fvg.py` | Riutilizzare detector; aggiungere soglia ATR/contesto e availability metadata; lifecycle/retest separati |
| Sessioni | `sessions.py` IANA timezone e DST | Preferibile al fixed UTC offset; tradurre sessioni in configurazione senza hardcoding |
| EMA Master | nessuna primitive canonica EMA in feature pipeline documentata | Aggiungere EMA parametrica solo nel piano condiviso dopo audit TrendSurfer/CLS, evitando doppioni |
| Pending/retest | nessun lifecycle canonico già indicato | Definire schema eventi SETUP_CREATED, RETESTED, EXPIRED, INVALIDATED, BLOCKED, CONSUMED |
| Trade/BE/trailing | Risk/Trade Management non implementato come motore completo | Separare dal detector; nessun ordine e nessuna validazione performance |

### 4.6 Stato di questa tranche

Analisi statica AMD avviata e dettagliata per parametri, sessioni, compressione rolling, manipolazione, FVG, retest, mitigazione, EMA, gestione trade e statistiche. Non è ancora una replica completa funzione-per-funzione: resta da verificare il comportamento Pine della persistenza FVG, la semantica intrabar e il confronto numerico. Nessun adapter o modifica runtime autorizzata.

### 4.7 AMD — verifica causale approfondita e rilievi aggiuntivi

La rilettura del blocco Pine completo (in particolare dichiarazioni di stato, rilevamento FVG, gestione pending e trade) consente di precisare alcuni rilievi precedenti.

#### AMD-G01 — persistenza dell'array FVG: difetto concreto nel sorgente

La dichiarazione è `array<FvgZone> fvgZones = array.new<FvgZone>()`, senza `var`. Nello stesso blocco `activeTrades` e `pendingSetups` sono invece dichiarati con `var array`. In Pine, una variabile senza `var` viene inizializzata nuovamente a ogni esecuzione di barra. Di conseguenza l'array delle zone FVG non conserva l'elenco delle zone tra barre successive: il ciclo che dovrebbe estendere e mitigare le zone vede normalmente un array vuoto all'inizio della barra successiva. Le box disegnate restano oggetti grafici, ma il loro lifecycle non è più governato dall'array persistente. Questo compromette la funzione dichiarata di estensione/mitigazione e rende inefficaci le opzioni di visualizzazione delle zone mitigate nel modo atteso.

Classificazione aggiornata: **difetto statico ad alta confidenza**, da confermare comunque con un test minimo su TradingView prima di proporre una correzione del sorgente originale. Non replicare questo comportamento nel MIE.

#### AMD-G13 — ordine temporale FVG/manipolazione non vincolato

Il codice rileva il gap bearish con `low[2] - high` e quello bullish con `low - high[2]`, mentre la condizione di manipolazione viene valutata sulla barra corrente. Non esiste una condizione che imponga che la prima candela del pattern FVG (barra `bar_index - 2`) sia successiva alla barra in cui è stata osservata la manipolazione.

Il FVG può quindi essere confermato dopo lo sweep ma includere una o due candele antecedenti allo sweep; in alcuni casi sweep e conferma FVG possono avvenire sulla stessa barra. Il timestamp di conferma del gap è successivo, ma la sequenza delle evidenze sottostanti non è necessariamente accumulazione → manipolazione → nuova espansione.

**Requisito MIE:** conservare i timestamp di tutte e tre le candele FVG e quello dello sweep. Per un pattern sequenziale stretto imporre e verificare esplicitamente `fvg_first_candle_time > manipulation_available_at` (o una regola alternativa formalmente scelta). Se si vuole consentire un gap iniziato prima dello sweep, classificarlo come variante distinta, non come la stessa sequenza AMD.

#### AMD-G14 — gestione intrabar: priorità worst-case applicata solo a TP/SL

Il commento sorgente dichiara che se TP e SL vengono toccati nella stessa candela viene assunto lo SL per primo. Tuttavia BE e trailing sono aggiornati prima del controllo finale `slHit/tpHit`, usando high/low della medesima candela. In una barra che attraversa sia il trigger BE/trailing sia il nuovo stop, il codice può prima spostare lo stop e poi considerare colpito il nuovo livello, senza conoscere l'ordine intrabar. La regola conservativa TP-vs-SL non risolve questa ambiguità di sequenza.

**Requisito MIE:** non aggiornare retroattivamente lo stop e testarlo sulla stessa barra senza un modello intrabar. Usare dati granulari, una convenzione next-bar esplicita o etichettare l'esito come ambiguo/non determinabile.

#### AMD-G15 — limite di piramidazione non rispetta la semantica dichiarata

Il tooltip di `maxPyramid` descrive il numero massimo di operazioni **aperte + in attesa**. Quando `overlapTrades=true`, il gate effettivo è però `array.size(activeTrades) < maxPyramid`, che non somma `pendingSetups`. Poiché più pending possono essere aggiunti mentre il numero di trade aperti resta sotto soglia, i setup pendenti possono superare il limite dichiarato. Al momento del retest, il controllo usa di nuovo solo il numero di trade attivi.

**Requisito MIE:** capacità esplicita e atomica su posizioni attive + setup pendenti riservati, con regole di rilascio/consumo e log degli eventuali rifiuti.

#### AMD-G16 — breakeven conteggiato come vittoria nelle statistiche

Nel ramo `isBE` il codice incrementa sia `totWins` sia `totBEs`; il denominatore `totTrades` include poi tutti gli esiti. Di conseguenza `totWins / totTrades` e le metriche per sessione che incrementano `tfN_w` per il BE includono i pareggi tra le vittorie. Il dato mostrato come win rate non è quindi il tasso di trade con profitto positivo. La visualizzazione `pureWins` può correggere una presentazione specifica, ma non modifica tutti i contatori e i ranking.

**Requisito MIE:** esiti mutuamente esclusivi WIN, LOSS, BREAKEVEN, AMBIGUOUS e metriche con denominatore dichiarato; non riutilizzare il win rate proprietario.

#### AMD-G17 — offset UTC e classificazione sessione

`getTimezoneString()` restituisce `UTC±N` quando il filtro UTC è attivo e stringa vuota altrimenti. L'offset numerico resta fisso; il commento dell'input stesso avverte che l'Italia alterna UTC+1 e UTC+2. Inoltre `curSession` assegna una sola etichetta con priorità TF1 → TF2 → TF3 in caso di sovrapposizione. Le statistiche per sessione non rappresentano quindi necessariamente sessioni indipendenti o multi-label.

**Requisito MIE:** configurazione IANA con DST, definizione esplicita dei confini e possibilità di tag multipli o priorità dichiarata. Non dedurre la sessione da un offset fisso.

#### AMD-G18 — prezzo di ingresso e disponibilità del setup non coincidono nelle due modalità

Alla formazione l'ingresso simulato usa il `close` della barra che conferma il pattern. In modalità retest il pending memorizza solo direzione e bordi FVG; quando una barra futura interseca la zona, l'ingresso è assegnato al bordo più vicino alla direzione (bull: `top`, bear: `bottom`), anche se l'OHLC della barra non consente di dimostrare che quel prezzo sia stato effettivamente negoziabile nell'ordine ipotizzato. Il pending non conserva timestamp di creazione, timeframe sorgente, ATR al segnale, barra di sweep o motivazione di invalidazione.

**Requisito MIE:** separare setup observation, retest observation e fill simulation; memorizzare provenance completa e non attribuire un fill al bordo senza modello intrabar.

#### Sintesi della verifica

AMD-G01, G13, G14, G15, G16, G17 e G18 sono rilievi prioritari per la futura replica. G01 riguarda il lifecycle delle zone; G13 la validità della sequenza; G14/G18 l'affidabilità della simulazione; G15/G16 la coerenza di capacità e metriche; G17 la corretta attribuzione temporale. L'AMD può restare una metodologia candidata, ma il suo output non va trattato come prova indipendente o segnale operativo finché queste semantiche non sono rese esplicite.




### 5.4 TrendSurfer — prima tranche di analisi dettagliata

È stato creato `docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md` con la prima scomposizione di filtri globali, MT Candles, Volatility Score, ATR Mode, Butterworth, VIDYA/volume, sweep, BPR, OB, Master Trend, sessioni e mapping ai moduli repository.

Rilievi iniziali da verificare/completare:
- MT Candles Master Filter richiede una pila simultanea EMA4/5, RSI, EMA21, SMA50, EMA55, EMA89, EMA750: fortemente correlata al Master Trend e non evidenza indipendente.
- Volatility Score misura ATR relativo alla sua media, non direzione né probabilità; il periodo di calibrazione cambia a scatti con il timeframe.
- ATR Mode applica un limite unilaterale (bull: close ≤ upperBand; bear: close ≥ lowerBand), non un test simmetrico dentro il canale.
- Volume direzionale VIDYA classifica volume per candela positiva/negativa; Volume Strength è volume/SMA(volume) × 5; nessuno dei due è aggressor-side order flow.
- BPR pairing usa sovrapposizioni geometriche c1–c4 senza controllo esplicito del tipo FVG precedente; verificare se same-direction pairing è intenzionale.
- BPR HTF usa request.security senza un contratto esplicito di barra HTF chiusa/lookahead; richiede audit storico/realtime.
- OB deriva da z-score di variazione close e seleziona una candela estrema nel lookback; non è definizione universale di order block.
- Sweep pivot deve diventare disponibile soltanto dopo le barre di conferma; Master Trend combina molte condizioni già conteggiate altrove.

Stato: prima tranche statica, non audit completo. Nessun adapter e nessuna modifica runtime.


### 5.5 TrendSurfer — seconda tranche: Sweep, BPR, sessioni, TP e Trade Manager

L'analisi dettagliata è estesa in `docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md`, sezioni 12–18. Rilievi consolidati:

| ID | Blocco | Evidenza sorgente | Requisito per MIE |
|---|---|---|---|
| TS-G01 | Sweep variants | Sweep 1: wick oltre swing e close reclaim sulla stessa barra. Sweep 2: close precedente oltre swing e close corrente di rientro entro `sweepLookback_TS`. | Due eventi distinti, con timestamp, livello e variante |
| TS-G02 | Pivot | Pivot high/low con left/right `swingLenSweep_TS`; indice retrodatato di right bars. | `pivot_time` separato da `available_at` |
| TS-G03 | Sweep Master | `lastSweepBar` aggiornato solo dopo sweep che supera tutti i filtri; master filter apre una finestra di barre. | Evento grezzo, evento qualificato e contesto temporaneo distinti |
| TS-G04 | BPR pairing | Geometria c1–c4 senza controllo esplicito `oldfd.Type != bpr_fd.Type`, nonostante tooltip descriva FVG bullish + bearish. | Chiarire semantica; non replicare implicitamente la contraddizione |
| TS-G05 | BPR pairing | Loop può associare un nuovo FVG a più vecchie zone; nessuna regola esplicita di partner unico/deduplica. | Provenance dei due FVG e policy partner/deduplica |
| TS-G06 | HTF BPR | `request.security(..., getBPRFvg())`; processa al cambio open HTF, senza contratto esplicito di barra chiusa/lookahead nel blocco estratto. | Verifica TradingView storico/realtime; available_at HTF esplicito |
| TS-G07 | Sessioni | Default Tokyo/London/NY 15 minuti; UTC±N fixed offset o `syminfo.timezone`. | IANA/DST e finestre strumento-specifiche |
| TS-G08 | External rejection | Prima close oltre high/low sessionale, poi body interamente fuori e wick che ritesta il bordo, entro estensione. | Stato break→retest→rejection con timestamp e scadenza |
| TS-G09 | Midline rejection | Body interamente da un lato, wick raggiunge midline; scansione dal range più recente e primo match. | Attribuzione session range deterministica e provenance |
| TS-G10 | TP consensus | `minTPConfirmations=5`; componenti oscillatori/trend/price action correlate. | Famiglie indipendenti e dipendenze, non semplice conteggio |
| TS-G11 | Anomalous TP | TP bull sotto EMA750 / bear sopra; può bypassare MT Candle filter; line rejection e first touch sono eventi separati. | Separare TP normale, anomalia, rejection e touch |
| TS-G12 | Trade Manager | Partial fixed RR o per TP; BE/trailing attivi dalla barra successiva; gestione OHLC e priorità prudenziale SL se TP+SL stessa barra. | Position/fill simulation separata, costi e casi AMBIGUOUS |
| TS-G13 | Session lines | Estensione definita in barre, durata dipendente dal timeframe. | Scadenza basata su tempo o semantica esplicita in barre |
| TS-G14 | TP event exit | Conta TP normali post-entry per modalità 1°–5°; anomalous TP separati. | Conteggio eventi post-entry e tipo evento espliciti |

**Nota di coerenza:** la verifica della seconda tranche ha raffinato la prima descrizione del Trade Manager. Il codice contiene un commento esplicito secondo cui BE e trailing diventano efficaci dalla candela successiva; non descrivere quindi il caso come aggiornamento stop e fill immediato sulla stessa barra. Resta comunque impossibile ricostruire il percorso intrabar dai soli OHLC.

Questi rilievi sono audit statico del sorgente estratto. Non attestano test TradingView, equivalenza Python, assenza/presenza definitiva di repaint in ogni timeframe o edge statistico.


### 5.6 TrendSurfer — Order Block: rilievi TS-G15…TS-G22

| ID | Rilievo | Dettaglio verificato | Contratto richiesto |
|---|---|---|---|
| TS-G15 | Base candle | Tooltip: ultima candela opposta; codice: estremo low bullish/high bearish nel lookback, senza filtro colore. | Conservare algoritmo effettivo e scostamento dalla descrizione |
| TS-G16 | Causalità grafica | Box left edge retrodatato alla base candle, birth_bar sulla barra impulso. | origin_time distinto da available_at |
| TS-G17 | Overlap | prevent_overlap confronta solo zone attive della stessa direzione. | Policy overlap same/opposite esplicita |
| TS-G18 | Lifecycle | Touch non mitiga; invalidazione su close oltre bordo esterno o age > max_age. | Stati touch/mitigation/invalidation/expiry separati |
| TS-G19 | Rejection | Wick estremo deve rimanere dentro la zona; close-to-extreme > altezza×soglia, non wick-only. | Specificare geometria e attraversamento completo |
| TS-G20 | Timing | checkOBRejections non richiede barstate.isconfirmed; alert once_per_bar_close. | Timestamp intrabar vs confirmed event distinti |
| TS-G21 | Provenance | Più zone possono qualificare una barra; output bool aggregato non restituisce zone ID. | Eventi per zona prima dell'aggregazione |
| TS-G22 | Numerica | zscore divide per std_change senza fallback esplicito se deviazione standard nulla. | Gestire warmup/zero variance/NaN in modo deterministico |

L'algoritmo completo, parametri e formule sono riportati nelle sezioni 19–20 di docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md. Non si tratta di una validazione del concetto istituzionale di Order Block: è la descrizione del comportamento del codice sorgente.


### 5.7 TrendSurfer — K-Candle, PD levels, filter masks e alert (TS-G23…TS-G28)

| ID | Rilievo | Implicazione per la replica |
|---|---|---|
| TS-G23 | TP: 8 componenti possibili, 5 attive default; quorum 5 | Il quorum predefinito richiede tutte le componenti attive; non è 5 evidenze indipendenti. |
| TS-G24 | TP1/TP2 sono contatori consecutivi per direzione, non target in R | Separare label sequence da target/exit price. |
| TS-G25 | K-Candle engulfing confronta body open/close e aggiunge EMA; non engulfing wick completo | Preservare definizione esatta e livelli golden come artefatti grafici derivati. |
| TS-G26 | PDH/PDL/PDC da barra D precedente con lookahead_on e indice [1]; touch alert once_per_bar | Conservare provenienza giorno precedente e distinguere touch intrabar da close event. |
| TS-G27 | Ogni detector applica una combinazione differente dei master filters | Conservare filter mask per evento; non attribuire un gate uniforme a tutto l'indicatore. |
| TS-G28 | alertcondition e alert() coesistono; frequenze once_per_bar e once_per_bar_close | Event identity, deduplica e stato provisional/confirmed sono obbligatori nell'adapter. |

Dettaglio formule e contratti in docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md sezioni 21–22. L'audit resta statico; non sono stati creati adapter né testati gli alert su TradingView.


### 5.8 TrendSurfer — entry-mode router e session LTF (TS-G29…TS-G34)

| ID | Rilievo | Implicazione per MIE |
|---|---|---|
| TS-G29 | Entry mode selezionabile tra numerosi detector, ciascuno con filtri differenti | Salvare entry mode, trigger provenance e filter mask; non assumere gate uniforme. |
| TS-G30 | Entry long da tpBearAnomaly e short da tpBullAnomaly | Separare direzione del marker TP dalla direzione della proposta contrarian. |
| TS-G31 | First Stochastic Candle usa K>52/K<48 come transizione; First MT Candle usa cambio stato tabella | Distinguere eventi di transizione da segnali completi. |
| TS-G32 | MT Line First Touch non richiede close confirmation e usa prezzo linea come entry teorica | Evento intrabar e fill simulation separati. |
| TS-G33 | Session engine usa request.security_lower_tf 1m sopra M1 fino a H1; fallback al range chart se LTF non disponibile | Tracciare copertura LTF e fallback usato per ogni session range. |
| TS-G34 | La barra appartiene alla finestra per sovrapposizione temporale, non solo bar open | Replica sessionale deve rispettare l'intersezione temporale e la granularità intrabar. |

Dettagli in docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md sezioni 23–24. Nessun adapter o test TradingView creato/eseguito.


### 5.9 TrendSurfer — configurazione predefinita e distinzione dei gate (TS-G35…TS-G38)

| ID | Rilievo | Dettaglio | Implicazione MIE |
|---|---|---|---|
| TS-G35 | Session filter ≠ session range | Tre time filter sono attivi 06–14, 14–22, 22–06 con UTC+1 fisso; le session ranges Tokyo/London/NY sono finestre distinte di 15 minuti. | Separare time eligibility, session range e timezone/DST. |
| TS-G36 | Display ≠ master filter | BPR è visualizzato, HTF BPR attivo, ma BPR Master Filter globale è disattivo. Sweep detector e filtro EMA interno sono attivi, Sweep Master Filter globale è disattivo. | Tracciare separatamente detector/display/filter/entry mode. |
| TS-G37 | TP quorum default | Cinque componenti TP sono abilitate e minTPConfirmations=5; il quorum richiede tutte le cinque di default (RSI, Stochastic, SuperTrend, CCI, Price Action). | Il consenso è correlato e configurabile; non interpretarlo come 5 prove indipendenti. |
| TS-G38 | Trade Manager defaults | Entry mode Master Trend; RR fisso; SL Percent 0.1%; RR 3; BE/trailing/partial/overlap disattivati; display trade disattivato. | Default sorgente non validato, simulazione non operativa; registrare config snapshot e modalità. |

Parametri e interpretazione dettagliata in docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md sezione 25. I valori sono default del codice, non raccomandazioni né configurazioni validate.


### 5.10 TrendSurfer — PD levels, triangle signals e Volume Strength (TS-G39…TS-G43)

| ID | Rilievo | Dettaglio | Implicazione MIE |
|---|---|---|---|
| TS-G39 | PD alert timing | Tooltip dice bar close ma alert usa once_per_bar; il touch OHLC può scattare intrabar. | Distinguere touch provisional e close-confirmed. |
| TS-G40 | Daily boundary | PDH/PDL/PDC derivano da daily precedente del provider/simbolo con lookahead_on e indice [1]. | Salvare timezone/session boundary e provider; non assumere UTC/broker MT5. |
| TS-G41 | Volume systems distinti | Triangle volumeScaled e Volume Strength hanno input e filtri separati. | Non unificare i due score/threshold. |
| TS-G42 | Volume direction proxy | Volume Strength attribuisce contesto via EMA, non aggressor-side classification. | Nessuna etichetta order flow o istituzionale. |
| TS-G43 | Triangle composite | IIR/Butterworth color transition + EMA/Stochastic range + candle direction + volume >5 + master filters. | Conservare componenti, dipendenze e filter mask; evitare doppio conteggio. |

Dettagli in docs/16 sezioni 26–27. Audit statico; nessuna verifica TradingView o feed equivalence.


### 5.11 TrendSurfer — alert, notifiche e storico eventi (TS-G44…TS-G48)

| ID | Rilievo | Dettaglio | Implicazione MIE |
|---|---|---|---|
| TS-G44 | Delivery duplicata | Molte famiglie sono esposte sia via alertcondition sia via alert(); l'utente può creare entrambi. | Event identity unica e deduplica indipendente dai canali. |
| TS-G45 | Frequenze diverse | Coesistono once_per_bar e once_per_bar_close; PD touch è intrabar, gran parte dei segnali è close. | Stato provisional/confirmed e available_at per evento. |
| TS-G46 | Gate non uniforme | Time filter e master filter sono applicati in punti differenti tra detector, alert e Trade Manager. | Filter mask e call-site per ogni tipo evento. |
| TS-G47 | Last Signal incompleto | Tabella aggiornata su barra confermata e solo per Master Trend, TP e triangoli osservati. | Non usare UI come event ledger completo. |
| TS-G48 | Alert Trade Manager | Entry/partial/exit sono notifiche di simulazione, con frequenze dipendenti dal ramo e prezzi teorici. | Separare alert, opportunity e fill/execution. |

Dettagli e catalogo famiglie in docs/16 sezioni 28–29. Volume Strength, come la maggior parte dei segnali, usa once_per_bar_close; il caso PD touch resta once_per_bar nonostante il tooltip bar-close.


### 5.12 TrendSurfer — inventario input (TS-G49…TS-G50)

| ID | Rilievo | Evidenza | Implicazione MIE |
|---|---|---|---|
| TS-G49 | Input surface ampia | Estratte 268 dichiarazioni input univoche: 123 bool, 58 color, 44 int, 20 float, 15 string, 6 session, 2 timeframe. | Inventario completo per gruppi; ogni input deve essere legato a default, range/enum e call site. |
| TS-G50 | Input display e calcolo mescolati | 58 input color e molti show/enable sono UI, ma alcuni toggle influenzano detector/lifecycle; non basta il nome per classificarli. | Classificazione per effetto: calculation/state/display/alert e dipendenze. |

Ripartizione per gruppi e range d'indice in docs/16 sezione 30. I parametri hardcoded sono fuori dal conteggio e richiedono un inventario separato.


### 5.13 TrendSurfer — Telegram webhook wrapper (TS-G51…TS-G53)

| ID | Rilievo | Dettaglio | Implicazione MIE |
|---|---|---|---|
| TS-G51 | Delivery esterna | tgWrap genera testo/JSON per alert; Pine non chiama direttamente Telegram. La consegna dipende da webhook TradingView configurato dall'utente. | Evento e delivery provider separati. |
| TS-G52 | Segreti | tgChatId è input di destinazione; il bot token deve restare soltanto nel webhook URL protetto, non in Pine o messaggi. | Secret store e nessuna credenziale nel repository/log. |
| TS-G53 | JSON escaping limitato | Wrapper sostituisce backslash e doppi apici ma non è serializer JSON completo. | Usare serializer standard per adapter MIE. |

Dettagli in docs/16 sezioni 31–32. Nessun webhook o canale Telegram è stato configurato o attivato.


### 5.14 TrendSurfer — Trade Manager entry/risk gate (TS-G54…TS-G57)

| ID | Rilievo | Dettaglio | Implicazione MIE |
|---|---|---|---|
| TS-G54 | showSweepRR gate | Il ramo Trade Manager apre/gestisce trade simulati solo se showSweepRR=true; non è soltanto un toggle visuale. Default false. | Separare enable simulation da display in un contratto nuovo. |
| TS-G55 | Entry price | Close per la maggior parte dei trigger; prezzo linea teorico per First Touch. | Trigger observation distinto da fill simulation. |
| TS-G56 | SL units | Percent/Pips/Wick Buffer; pipSize dipende da syminfo.mintick e tipo forex/non-forex. | Specifiche strumento/feed/broker, niente conversione universale. |
| TS-G57 | Swing target | Swing Mode usa previous swing high/low se valido, altrimenti fallback RR. | Salvare swing source, origin_time e available_at. |

Dettagli in docs/16 sezioni 33–34. Default non validati e simulazione non eseguibile.


### 5.15 TrendSurfer — parametri hardcoded (TS-G58…TS-G61)

| ID | Rilievo | Formula/valore sorgente | Implicazione MIE |
|---|---|---|---|
| TS-G58 | ATR Mode | EMA(True Range, 750) intorno a EMA750, non ATR14. | Istanza feature separata e formula esplicita. |
| TS-G59 | VIDYA bands | ATR(200), band_distance=0.0: upper/lower coincidono con VIDYA. | Non replicare come bande con ampiezza positiva. |
| TS-G60 | Stochastic | K-Candle 10/3; TP Stochastic 14/3/3. | Feature distinte, non riuso nominale. |
| TS-G61 | Istanze trend/volatility | Master Trend EMA4/5/21/SMA50/EMA55/EMA89/EMA750, TP SuperTrend 3×ATR10, Master SuperTrend input separato, EMA25/125. | Contratti/ID distinti; deduplica solo dopo confronto formula/uso. |

Dettagli in docs/16 sezioni 35–36. I parametri hardcoded vanno trattati separatamente dai 268 input utente.


### 5.16 TrendSurfer — BPR pairing e lifecycle (TS-G62…TS-G66)

| ID | Rilievo | Evidenza sorgente | Contratto MIE |
|---|---|---|---|
| TS-G62 | Pairing same-direction possibile | processBPRDetection verifica overlap geometrico ma non `Type` opposto, nonostante tooltip bull+bear FVG. | Specifica esplicita della semantica BPR; non replicare il comportamento senza decisione documentata. |
| TS-G63 | Multi-pair e riuso FVG | Il loop può creare più BPR per un nuovo FVG e riutilizza FVG sorgente fino a mitigazione. | Source FVG IDs, dipendenze e deduplica. |
| TS-G64 | EMA display ≠ validità | BPR nascosta dal filtro EMA resta attiva e può qualificare BPR Master Filter. | Separare visibility da eligibility. |
| TS-G65 | Nessuna expiry FVG candidate | FVG candidati rimossi per mitigazione, senza age timeout; bprCount limita box BPR, non pool candidati. | Lifecycle e retention espliciti e limitati. |
| TS-G66 | HTF provisional | request.security senza lookahead esplicito; HTF realtime può cambiare fino a close. | Stato provisional/confirmed e available_at HTF. |

Dettagli in docs/16 sezioni 37–38. Il pairing same-direction è uno scostamento dal tooltip; richiede una decisione semantica prima della replica.


### 5.17 TrendSurfer — Sweep inputs e Trade Manager coupling (TS-G67…TS-G71)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G67 | Due pattern distinti | Sweep same-bar high/low breach + close reclaim; delayed re-entry usa close precedente fuori livello e close corrente dentro, senza wick breach corrente obbligatorio. | Event type distinti e parametri separati. |
| TS-G68 | Pivot availability | Pivot origine `bar_index - swingLen`, ma disponibile solo dopo N barre a destra. | origin_time distinto da available_at. |
| TS-G69 | Master filter qualified-only | lastSweepBar aggiornata solo se sweep finale supera filtri locali/globali. | Definire sweep qualificato rispetto a configurazione/filtro snapshot. |
| TS-G70 | Filtri locali indipendenti | EMA750/VIDYA/VWAP sweep hanno toggle locali, non equivalenti ai master filter globali. | Salvare local filter mask e global filter mask. |
| TS-G71 | Swing target/fallback mismatch | Swing TP usa previous pivot; se non valido TP fallback RR, ma tpBar può restare sul pivot precedente e disegnare linea fuorviante. | Target provenance e fallback_reason; non associare pivot scartato. |

Dettagli in docs/16 sezioni 39–40. Nessuna modifica al runtime o al Trade Manager.


### 5.18 TrendSurfer — Trade Manager input map e timing (TS-G72…TS-G74)

| ID | Rilievo | Dettaglio | Implicazione MIE |
|---|---|---|---|
| TS-G72 | Entry alert intrabar | Entry non ha gate close globale; swOpenTrade alert once_per_bar. | Candidate intrabar e confermata distinte; alert già inviato non revocabile. |
| TS-G73 | R milestone intrabar | Trade Update usa high/low e once_per_bar; segnala excursion, non close/fill. | Evento touch R distinto da close/execuzione. |
| TS-G74 | Input con effetti diversi | showSweepRR abilita simulazione; enableBE/trailing/partial cambiano stato; show* per lo più display. | Classificare ogni input per effetto e call site. |

Mappa input/default e dettagli in docs/16 sezioni 41–42. Gli alert Trade Manager non sono ordini o conferme broker.


### 5.19 TrendSurfer — TP formulas and consumers (TS-G75…TS-G78)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G75 | TP quorum hardcoded | 5 moduli attivi, 3 off, quorum 5; tutte le 5 attive richieste. | Component mask e quorum espliciti, nessuna probabilità. |
| TS-G76 | Filter mask specifica | TP applica time/VWAP/MT Candle con eccezioni anomalous; non tutti i master filters globali. | Filter mask per detector e non ereditata implicitamente. |
| TS-G77 | Bull precedence | `tpBearSignal` richiede `not tpBullSignal`; dual quorum risolto a favore bull. | Precedenza direzionale esplicita e testabile. |
| TS-G78 | Normal/anomalous consumer split | Classificazione rispetto a EMA750; anomalous TP alimenta entry contrarian incrociata, exit event conta TP normali soltanto. | Evento TP canonico separato da consumer entry/exit. |

Dettagli formule e mapping in docs/16 sezioni 43–44.


### 5.20 TrendSurfer — Session Engine e rejection (TS-G79…TS-G82)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G79 | Toggle sessione è data gate | updateSessionLive chiamata solo se showTokyo/London/NewYork true; toggle disattivo impedisce la creazione dei livelli. | Separare compute_enabled da display_enabled. |
| TS-G80 | External rejection break-retest | Richiede close oltre session high/low, flag persistente, poi wick retest con corpo interamente oltre il bordo. | Break event e retest event collegati per ID. |
| TS-G81 | Midline rejection indipendente | Wick attraversa midline e corpo resta da un lato; non richiede breakout precedente. | Detector distinto da external rejection. |
| TS-G82 | Primo match soltanto | Loop dal livello più recente e break al primo match; bool aggregato non espone line/session ID. | Eventi per livello prima dell'aggregazione. |

Dettagli in docs/16 sezioni 45–46.


### 5.21 TrendSurfer — timezone tooltip mismatch (TS-G83)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G83 | Session timezone tooltip mismatch | Tooltip sessioni dice auto asset timezone; getTimezoneString usa UTC+1 fisso per default (useUTC=true), senza DST; syminfo.timezone solo se useUTC=false. | Timezone IANA, DST e cutoff espliciti; non copiare offset fisso. |



### 5.22 TrendSurfer — Master Trend, Butterworth, VIDYA e KCandle (TS-G84…TS-G92)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G84 | Master Trend state/trigger/UI distinti | Stato tabellare EMA/RSI, trigger crossover EMA4/5 con gate aggiuntivi, Current Trend sintetico. | Esportare feature e trigger separati, non contare tabella come conferma. |
| TS-G85 | MT rejection filter mask ridotta | MT Line Rejection non eredita Volatility/Sweep/BPR/MT Candle Master. | Filter mask per detector e per call site. |
| TS-G86 | MT first touch intrabar | Intersezione OHLC, senza close confirmation; overlap consente ritocchi ripetuti. | Touch provisional distinto da rejection confirmed. |
| TS-G87 | Best MT Hour semplificato | Entry close, TP/SL = range candela, RR1:1, stessa barra ambigua = loss, senza costi. | Solo diagnostica, non performance validata. |
| TS-G88 | BF rejection wick/body | Wick tocca BF, corpo interamente oltre, filtri dedicati; toggle detector separato dal BF master/display. | Detector e master filter distinti. |
| TS-G89 | VIDYA Buy/Sell Volume proxy | Volume di candele verdi/rosse accumulato tra flip VIDYA, non aggressor flow. | Feature `candle_direction_volume_proxy`. |
| TS-G90 | VIDYA value vs plotted value | Rejection usa vidya_value anche quando vidya_plot_value è na sul flip; display toggle indipendente. | Stato calcolato separato da rendering. |
| TS-G91 | KCandle body engulfing | Corpo inglobante senza requisito di superare high/low precedenti; overlay non sono segnali separati. | Pattern geometry esplicita e provenance unica. |
| TS-G92 | KCandle barcolor filter mask | isOrangeFiltered non include Volatility Score né MT Candle Master. | Non riutilizzare mask di un altro detector. |

Dettagli in docs/16 sezioni 47–50.


### 5.23 TrendSurfer — KCandle alert coupling e VIDYA volume state (TS-G93…TS-G96)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G93 | KCandle Lines gates alerts | Segnale alert richiede showKCandleLines oltre ai filtri time/VWAP/MT/ST/ATR. | Separare detector_enabled da overlay_enabled. |
| TS-G94 | Golden Area nested | showGoldenArea è valutato dentro ramo showKCandleLines. | Configurazione overlay indipendente. |
| TS-G95 | VIDYA volume warmup | accumulatori iniziano na e si azzerano al primo trend flip; prima sono non disponibili. | Stato warmup/missing distinto da zero. |
| TS-G96 | Delta volume nonstandard | (up candle volume − down candle volume) / media dei due accumuli; non aggressor delta. | Denominare candle-direction volume imbalance proxy. |

Dettagli in docs/16 sezioni 51–52.


### 5.24 TrendSurfer — Order Block detector (TS-G97…TS-G104)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G97 | Z-score zero variance | price_change z-score non espone fallback per std_change zero/na. | Feature unavailable, mai impulso automatico. |
| TS-G98 | Base candle tooltip mismatch | Selezione min low/max high nel lookback, non ultima candela opposta. | Documentare selection rule effettiva. |
| TS-G99 | Wick zone e availability | Zona intero high-low; box retrodatata, disponibile solo al breakout/impulso corrente. | origin_time e available_at separati. |
| TS-G100 | Side visibility gates creation | show_bullish_ob/show_bearish_ob controllano anche la creazione. | compute/display toggle distinti. |
| TS-G101 | Same-side overlap only | Overlap check considera solo zone attive della stessa direzione. | Overlap policy esplicita e cross-side ammesso. |
| TS-G102 | Creation/rejection filter masks differ | Creazione non applica Volatility Score e MT Candle Master; rejection li applica. | Filter mask per fase. |
| TS-G103 | Rejection endpoint inside zone | Bull low / bear high deve restare dentro la zona; wick oltre il bordo non qualifica. | Geometry e touch semantics precise. |
| TS-G104 | No institutional proof | Z-score close impulse + breakout close + wick-extreme base candle. | Naming neutrale, evidenza price-action. |

Dettagli in docs/16 sezioni 53–54.

### 5.25 TrendSurfer — Master Filters e dashboard (TS-G105…TS-G110)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G105 | Default filter mask | EMA750 e MT Candles ON; VWAP/BF/BPR/Sweep/ST/VolScore/ATR Mode OFF. | Snapshot config per analisi e detector. |
| TS-G106 | Volatility Score adattivo | ATR14 vs SMA ATR con periodo che cambia per timeframe; score relativo. | Feature con formula/periodo effettivo, non probabilità. |
| TS-G107 | Global filters call-site scoped | passesAllMasterFilters è consumer-specific; ogni detector ha maschera propria. | Filter mask esplicita per event type/call site. |
| TS-G108 | SuperTrend permissive su na | Se linea ST non disponibile, filtro passa. | Stato unknown non deve diventare pass implicito nel MIE. |
| TS-G109 | Clean/Mobile presentation | Clean nasconde plot ma mantiene calcoli; Mobile riduce dashboard. | UI mode separati dal compute enable. |
| TS-G110 | Master Trend toggles distinti | showMasterTrend, rejection, table e line extension governano fasi differenti. | Detector, state, rendering e expiry distinti. |

Dettagli in docs/16 sezioni 55–56.


### 5.26 TrendSurfer — filter mask cross-call-site (TS-G111…TS-G114)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G111 | Mask varia per consumer | Detector, alert e Trade Manager possono usare filtri diversi sullo stesso tipo di evento. | Mask versionata per consumer/call-site. |
| TS-G112 | SuperTrend flip esclude ST Master | Flip detector usa gli altri filtri, non il filtro sulla propria linea ST. | Non applicare gate circolari; evento sorgente e filtri esterni distinti. |
| TS-G113 | Filtri locali non equivalgono ai Master | BF/VIDYA/Session/Sweep hanno geometrie e mask selettive; alcuni omettono VWAP o BF master. | Feature level e filter gates distinti. |
| TS-G114 | Display/signal paths divergono | Toggle grafici (es. KCandle Lines, OB sides) possono governare calcolo/alert/creazione. | Separare compute_enabled, detector_enabled, display_enabled e alert_enabled. |

Matrice completa dei call-site in docs/16 sezione 57; requisiti architetturali in docs/17 sezioni 17–18.

### 5.27 TrendSurfer — BPR In/Out ed Entry Router (TS-G115…TS-G117)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G115 | BPR In/Out close transition | Confronto close precedente/corrente, con time/BPR EMA/MT Candle/ST. | Evento tipizzato con close evidence, zone ID e timestamp. |
| TS-G116 | BPR Out event vs entry eligibility | Il Trade Manager applica un secondo gate master più ampio, che può bloccare l'entry dopo un Out valido. | Separare event_valid da entry_eligible e registrare il gate che fallisce. |
| TS-G117 | Entry Router filter inheritance | Ogni modalità seleziona una filter mask specifica; non tutte chiamano passesAllMasterFilters. | Filter mask versionata per adapter/call-site e provenance delle dipendenze. |

Dettagli in docs/16 sezioni 59–61; requisiti adapter in docs/17 sezione 14.2.

### 5.28 TrendSurfer — Telegram wrapper scope (TS-G118)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G118 | Telegram wrapper limitato al Trade Manager | tgWrap/tgJsonSW sono usati per entry e lifecycle del Trade Manager; gli alert indicator-level restano messaggi diretti. | Event generation, formatter e delivery provider separati; non presumere che Telegram JSON copra tutti gli alert. |

Dettagli in docs/16 sezione 62; il catalogo generale e il rischio di duplicazione restano in sezioni 28–32.

### 5.29 TrendSurfer — Triangle Signals e Volume Strength (TS-G119…TS-G124)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G119 | Triangle hard EMA750 gate | Il detector richiede close oltre EMA750 anche se EMA750 Master è disattivato. | Detector-local gate distinto dal master toggle. |
| TS-G120 | Triangle volume threshold always on | volumeScaled > 5 resta obbligatorio anche con volume filter configurabile OFF. | Gate hardcoded separato dalla configurazione filtro. |
| TS-G121 | IIR vs Butterworth | Colore triangolo da IIR custom sei stadi; BF è un gate separato. | Feature registry distinto e niente doppio conteggio. |
| TS-G122 | Volume Strength UI gates alerts | showVolStrengthLabels e vsHideOnSignalBars influenzano vsShowThisBar e quindi gli alert. | Compute/render/alert indipendenti. |
| TS-G123 | Volume Strength direction proxy | Direzione da close>=open, con filtro EMA locale; non aggressor-side. | Candle-direction proxy, feed semantics e EMA context espliciti. |
| TS-G124 | Volume invalid-data fallback absent | Volume/SMA non disponibile senza fallback esplicito. | Stato unknown/unavailable, mai zero sintetico. |

Dettagli in docs/16 sezioni 64–65.

### 5.30 TrendSurfer — Time Filters, VWAP break, EMA750 rejection e TP visuals (TS-G125…TS-G130)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G125 | Time filters union/all-off | Tre session windows sono OR; tutti OFF restituisce true. | Time policy esplicita, finestre sovrapponibili e stato disabled distinto. |
| TS-G126 | Background priority differs | Background 1→2→3, segnali OR; rendering non equivale al gate. | Separare eligibility e rendering. |
| TS-G127 | VWAP break color only | Open/close cross colora barra, senza entry/alert autonomo; può essere nascosto da overlay prioritari. | Bar annotation non promossa a detector event. |
| TS-G128 | EMA750 rejection toggle gates detector | showEMA750Rejection abilita detector, R, alert e entry mode. | Detector enable separato da display. |
| TS-G129 | EMA750 rejection mask omits VWAP | La mask usa time/EMA/BF/BPR/Sweep/VolScore/MT/ST/ATR, non VWAP. | Filter mask per detector. |
| TS-G130 | Anomalous TP line extension gates entry window | tpAnomalyLineExtension governa anche validità di rejection/first-touch entry. | Durata evento distinta da rendering linea. |

Dettagli in docs/16 sezioni 66–68.

### 5.31 TrendSurfer — Alerts Settings e frequenza delivery (TS-G131)

| ID | Rilievo | Evidenza | Contratto MIE |
|---|---|---|---|
| TS-G131 | alertcondition frequency configured externally | alertcondition() non definisce frequenza Pine; UI TradingView sceglie la frequenza. alert() ha frequenza esplicita nel codice. | Event timing e delivery frequency sono proprietà separate. |

La mappa dei 27 toggle Alerts Settings e i call-site è in docs/16 sezione 69.

### 5.32 Copertura inventario input TrendSurfer

L'indice completo dei 268 input univoci, raggruppati per gruppo sorgente e collegati alle sezioni di audit/call-site principali, è in docs/16 sezione 71. La somma dei gruppi è 268; ogni nome è elencato una volta. L'indice è una tracciabilità statica delle dichiarazioni PDF, non una verifica di compilazione Pine o comportamento realtime.

### 5.33 Cross-source audit gate

La crosswalk estesa delle primitive condivise e delle semantiche non equivalenti dei tre Pine è in docs/17 sezioni 22–24. Il principio vincolante è raw event unico → interpretazioni metodologiche collegate, non somma di segnali duplicati. La sezione 24 definisce il gate minimo per completare la revisione prima di qualsiasi adapter/runtime.

### 5.34 Decisioni cross-source — reuse vs adapter

La decisione per ogni famiglia (primitive riutilizzabile, state machine adapter-specifica o output legacy da non importare) è formalizzata in docs/17 sezione 25. Il criterio è l'equivalenza di formula, unità, causalità, available_at, dati richiesti, missingness e lifecycle; il solo nome comune non basta.

### 5.35 Cross-source Liquidity & Sweep — confronto e decisione

| Sorgente | Riferimento | Pattern sorgente | Availability | Filtri/stato distintivi |
|---|---|---|---|---|
| TrendSurfer | Ultimo pivot swing high/low confermato (left/right, default 5) | Same-bar wick breach + close reclaim; oppure delayed close re-entry entro lookback (default 1) | Pivot available solo dopo right bars; sweep disponibile dopo qualificazione | Time, EMA750 locale ON, VIDYA/VWAP locali OFF, VolScore, BPR, ATR Mode, MT e ST; Sweep Master usa solo sweep già qualificato |
| AMD | Bordo high/low di range rolling di accumulazione | Prima escursione wick oltre un bordo, first-side lock; poi FVG ATR e close rientrata rispetto al range | Range rolling disponibile quando qualificato; manipulation al primo breach; FVG disponibile alla conferma del pattern | Sessioni e manLook; EMA750 ON; non richiede same-bar close reclaim. FVG può includere candele anteriori alla manipulation |
| Contrarian | Livello manuale/profilato nearest al close | Wick oltre level ± 0.05 ATR e close reclaim sulla stessa barra | Livello disponibile da config; nearest può cambiare e va congelato per evento | Soglia ATR e profilo; decision tree raw sweep precede alcuni filtri strength/quality; SuperTrend è blocco opzionale successivo |

Decisione: condividere la misurazione causale di interazione OHLC-reference, non una definizione unica di sweep. Primitive candidate: level_touch, wick_penetration, close_through, same_bar_reclaim, delayed_close_reentry, range_boundary_excursion e range_reentry_close. Le qualificazioni methodology-specific restano distinte. Sweep Master TrendSurfer è contesto derivato, non un secondo evento.

Dettagli, payload e decisioni aperte in docs/17 sezione 26. Nessun runtime modificato.

### 5.36 Cross-source FVG & BPR — confronto e decisione

| Sorgente | Definizione FVG | Qualificazione | Lifecycle/consumer |
|---|---|---|---|
| Primitive Python esistente | Gap 3-bar: third.low > first.high (bull) / third.high < first.low (bear) | Nessun middle-close filter o soglia ATR; disponibile all'open della barra dopo la terza | Detector geometrico soltanto; niente mitigazione, pairing o retest |
| AMD | Stessa geometria gap 3-bar | Gap > ATR × 0.1 default; manipulation su bordo accumulation già attivata; close rientrata rispetto al range; EMA Master opzionale | Wick/close/touch mitigation; immediate o pending retest; pending separato da FVG |
| TrendSurfer BPR | Gap 3-bar più middle close: bull close[1] > high[2], bear close[1] < low[2] | Il FVG è candidato a pairing; BPR deriva da relazioni geometriche c1–c4 con FVG precedenti | Pairing può accettare same-direction, multi-pair e riuso source FVG; mitigation BPR separata; HTF provisional |
| Contrarian | Nessun detector FVG/BPR sorgente | Non attribuire FVG al CLS; può essere contesto MIE indipendente | Nessun lifecycle FVG nel sorgente |

Decisione: una geometria base FVG condivisa con predicate versionati (fvg_geometry_3bar, trendsurfer_bpr_source_fvg, amd_atr_context_fvg). BPR è un composite che referenzia source_fvg_ids, non un secondo FVG. Separare FVG zone, BPR zone e AMD pending retest. Il detector Python attuale resta conservativo su available_at (open barra successiva alla terza); i sorgenti Pine possono essere provisional intrabar. Non alterare la causalità per imitare alert anticipati.

AMD-G01: array FVG senza var è un difetto statico ad alta confidenza ma non ancora verificato su TradingView; non replicare. Dettagli e decisioni in docs/17 sezione 27.

### 5.37 Cross-source Levels, Ranges e Order Blocks

| Sorgente/Modulo | Oggetto | Origine e selezione | Lifecycle e availability |
|---|---|---|---|
| Contrarian | Point levels manuali profilati (4×6) con pesi | Matching ticker per substring, primo profilo; nearest non nullo per distanza close, tie first | Config snapshot; nearest può cambiare. Touch/quality conteggiati sul close e legati al nearest corrente |
| AMD | Accumulation range | Highest/lowest rolling su accLen; ampiezza <= ATR×accWidth in sessione; bounds aggiornati finché il range resta qualificato | Range candidate aggiornato; primo breach high/low blocca il lato opposto; può essere consumato dopo FVG |
| TrendSurfer | PDH/PDL/PDC | OHLC della barra D precedente tramite security e [1] | Livelli del periodo chiuso, utilizzabili nel periodo successivo; touch alert OHLC/once_per_bar |
| TrendSurfer | Session high/low/midline | Session Engine, finestre e timezone sorgente | Toggle show session è anche data gate; external rejection break-close → wick retest/body hold; midline rejection indipendente |
| TrendSurfer | Swing levels/pools | Pivot left/right confermato; cluster equal highs/lows in primitive Python | Origin pivot distinto da available_at; pool disponibile all'ultima conferma membro |
| TrendSurfer | OB zone | Impulso Z-score + breakout close; base selezionata lowest low/highest high nel lookback; intera wick range | Disponibile alla barra impulso, non alla base candle; invalidazione close-through o age > max; overlap same-side |
| Repository | Previous period levels | DAY/WEEK/MONTH high/low | Disponibili al primo bar del periodo successivo |
| Repository | Swing liquidity pools | Cluster di pivot confermati entro tolleranza tick/ATR | available_at ultima conferma; lifecycle point-level ACTIVE/TESTED/SWEPT/BROKEN |

Decisione: Reference Registry tipizzato (PointLevel, RangeReference, ZoneReference) con detector/lifecycle specifici. liquidity.py e sessions.py sono primitive riutilizzabili, ma non un Registry completo. Non trattare OB, BPR/FVG, accumulation range e point level come lo stesso oggetto. Dettagli e decisioni aperte in docs/17 sezione 28.

### 5.38 Cross-source Trend & Momentum

| Sorgente | Contesto/trend | Momentum/trigger | Decisione di integrazione |
|---|---|---|---|
| TrendSurfer | MT table (EMA4/5, RSI14, close vs EMA21/SMA50/EMA55/EMA89/EMA750); Current Trend; EMA stack | Crossover EMA4/5 + RSI + gate Stochastic/EMA89/KCandle; BF IIR; VIDYA custom; KCandle body engulfing; first Stochastic transition | Feature base riutilizzabili solo a parità di formula/periodo/source/TF; composite state e trigger restano TS-specific. MT/table/trigger non sono conferme separate |
| Contrarian | SuperTrend ATR10 factor3, MTF EMA9/21 su 15m; arrival direction separata | MACD 12/26/9 histogram divergence su pivot 5 left/right | SuperTrend default è contesto/score, blockAgainstST OFF; pivot divergence available_at dopo right bars; bias arrival non è trend macro |
| AMD | EMA750 Master direzionale, default ON | Nessun motore momentum autonomo; EMA è gate di setup FVG | Non creare un adapter trend AMD; registrare EMA gate nella qualificazione AMD |
| Repository | Directional efficiency, ATR ratio, swing/structure breaks; OHLC/TR/ATR SMA | Nessun engine EMA/RSI/Stochastic/MACD/SuperTrend/VIDYA/BF canonico ancora documentato | Feature Registry da specificare; ATR Pine RMA vs ATR SMA non equivalenti |

Decisione: niente trend score universale e niente somma di voti. Separare primitive, context state, trigger event, filter assessment e methodology interpretation. Correlation groups per componenti MT condivisi, EMA750 gate, SuperTrend e momentum/pivot. Dettagli e gate in docs/17 sezione 29.

### 5.39 Cross-source Rejection & Acceptance

| Sorgente | Pattern | Geometria/prerequisito | Cosa NON significa |
|---|---|---|---|
| Contrarian | Rejection point level | High oltre livello e close sotto; oppure low sotto e close sopra | Nessuna soglia wick minima; distinto da sweep ATR |
| Contrarian | Sweep | Stessa wick breach + close reclaim, con superamento minimo 0.05 ATR | Non è fake break multi-bar |
| Contrarian | Fake break | Close precedente oltre livello, close corrente rientra | Non richiede wick breach corrente |
| AMD | Manipulation + FVG | Primo wick oltre accumulation boundary; FVG ATR successivo e close rispetto al range | Non richiede reclaim same-bar; non è rejection autonoma |
| AMD | FVG retest | OHLC overlap zona pending; prezzo simulato al bordo vicino | Non è candle rejection e non è fill osservato |
| TrendSurfer | MT/BF/VIDYA/EMA750 rejection | Wick touch/cross + body hold o geometria EMA specifica; filter mask per detector | Non è first touch generico e non condivide una mask universale |
| TrendSurfer | OB rejection | Wick endpoint dentro zona + candle color + close-to-extreme threshold | Non richiede close fuori zona; full traverse può non qualificare |
| TrendSurfer | Session external rejection | Close break, poi wick retest/hold con body oltre bordo | Pattern sequenziale, non singolo wick rejection |
| TrendSurfer | Session midline rejection | Wick attraversa midline, body resta da un lato; nessun break precedente richiesto | Non equivale a external rejection |
| TrendSurfer | First touch / BPR In-Out | Intersezione OHLC linea / transizione close-to-close BPR | Touch e transizione zona non sono rejection |

Decisione: primitive geometriche atomiche e pattern methodology-specific. Acceptance non coincide con una singola close oltre il livello; richiede una regola MIE esplicita di persistenza/retest/hold. Dettagli e payload in docs/17 sezione 30.

### 5.40 Cross-source Volatility, Sessions e Volume

| Sorgente/Repository | Volatilità | Session/timezone | Volume |
|---|---|---|---|
| Contrarian | Pine ATR14 per touch/sweep/strength/extension; normalizzazioni ATR | Nessun time/session gate operativo identificato nel detector; MTF 15m | relVol su SMA20; OHLC pressure proxy; fallback relVol=1 e delta=0 quando volume non valido nel sorgente |
| AMD | Pine ta.atr(14) per accumulation width, FVG threshold, SL e trailing | 06–14 / 14–22 / 22–06; offset UTC fisso +2; OR eligibility, tag priorità TF1→2→3 | Nessun volume gate nella sequenza AMD principale |
| TrendSurfer | ATR14/SMA ATR adattiva per Volatility Score; EMA(TrueRange,750) per ATR Mode; ATR200 VIDYA | Time filters 06–14/14–22/22–06 con UTC+1 fisso; session windows 15m Tokyo/London/NY; IANA solo se useUTC=false | Triangle volume SMA20×5 hard gate; Volume Strength SMA configurabile; VIDYA candle-direction volume accumulato |
| Repository | ATR SMA TR in features.py/regime.py; non Pine RMA | sessions.py richiede IANA/DST e definizioni esplicite | Nessuna volume feature canonica/feed-aware ancora presente |

Decisione: ATR Feature Registry con smoothing/periodi distinti; Session Engine IANA con profili legacy versionati; Volume Feature Registry con volume_type (exchange/broker/tick/unknown), missingness e formula. Non equiparare score di volatilità, ATR normalizzato e regime; non chiamare order flow le proxy OHLC/candle-direction. Dettagli in docs/17 sezione 31.

### 5.41 Review complessiva e gate pre-adapter

La review trasversale delle sei famiglie, i limiti sorgente, le contraddizioni aperte, la lista dei test causali da scrivere e il gate di approvazione sono in docs/17 sezione 32. Stato: prima review documentale completata; gate NON CHIUSO. Non implementare adapter/runtime finché non sono soddisfatti i criteri della sezione 32.4.

### 5.42 Piano test causali cross-source

I casi deterministici per FVG/BPR, sweep, reference registry/OB, trend/momentum, rejection/acceptance, volatilità/sessioni/volume e event graph sono specificati in docs/18. Il piano è scritto ma i test non sono implementati né eseguiti. La review e il gate pre-adapter restano aperti.
