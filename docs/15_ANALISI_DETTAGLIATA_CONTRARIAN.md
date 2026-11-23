# 15 — Scomposizione tecnica Contrarian Level Strength PRO v20 FIX

Versione: 0.1 — prima tranche di analisi dettagliata  
Fonte: `Sistema Istituzionale di Trading Oro-Nasdaq.pdf`, pp. 17–21  
Sorgente dichiarato: Pine Script v5  
Stato: analisi statica del codice estratto; nessuna replica Pine↔Python e nessun test eseguito.

## 1. Identità e confini

Lo script contiene quattro sottosistemi distinti:
1. configurazione/profilazione dei livelli;
2. osservazione dell'avvicinamento e della reazione;
3. score/decisione contrarian;
4. stato simulato di trade, protezione, statistiche, dashboard e alert.

Non va trasferito come una strategia indivisibile. L'output primario per il Market Intelligence Engine deve essere un insieme di evidenze: livello attivo, distanza, direzione di arrivo, intensità, qualità, interazione, sweep/reclaim, proxy pressione OHLC-volume, divergenza e contesto trend/MTF.

## 2. Input e parametri effettivi

| Gruppo | Parametri | Default rilevanti | Effetto |
|---|---|---|---|
| Profili | `useAutoSymbol`, `sym1..sym4`, `pN_l1..l6`, `pN_w1..w6` | auto=true; livelli 0; pesi 1 | seleziona fino a 4 profili, ciascuno con 6 livelli e pesi |
| Arrivo | `lookback`, `atrLen`, `volLen` | 10, 14, 20 | misura movimento, ATR e volume relativo |
| Touch | `touchATR`, `preAlertATR`, `enablePre` | 0.15, 0.50, true | zona touch e preavviso |
| Forza | `entryMax`, `skipMin` | 45, 70 | soglie operative di intensità |
| Qualità | `touchLookback`, `maxTouches` | 50, 3 | conteggio dei test del livello |
| Compressione/estensione | `useCompression`, `useExtension`, `emaLen`, `maxExtension` | true, true, 50, 2 ATR | filtri di regime locale e distanza EMA |
| Sweep | `useSweep`, `sweepATR` | true, 0.05 | minimo superamento del livello |
| Pressione stimata | `ofLen`, `ofThreshold`, `ofClimaxMult`, `ofScoreWeight` | 20, 55%, 1.8, 10 | pressione OHLC-volume e climax |
| MACD divergence | `macdFast/Slow/Signal`, `macdPivotLen`, `macdDivWeight`, `macdOnlyNearLevel` | 12/26/9, 5, 8, true | divergenza tra pivot prezzo e MACD histogram |
| SuperTrend | `stAtrLen`, `stFactor`, `blockAgainstST` | 10, 3.0, false | contesto direzionale e blocco opzionale |
| MTF | `htf`, `htfFastLen`, `htfSlowLen` | 15m, 9, 21 | EMA fast/slow sul timeframe superiore |
| Piano trade | `exitEmaLen`, `stopATR`, `targetATR` | 21, 0.35, 1.00 | piano visuale di uscita/stop/target |
| Lifecycle trade | `oneTradePerLevel`, `tpATR`, `invalidateATR`, `showBE` | true, 0.50, 0.30, true | una operazione per livello, protezione e invalidazione |
| Preset | Manuale/Scalping/Intraday/Conservativo | Manuale | sovrascrive touch, prealert, entryMax, skipMin e TP ATR |

Valori preset ricavati dal codice:
- Scalping: touch 0.10 ATR, prealert 0.25 ATR, entryMax 45, skipMin 75, TP protection 0.30 ATR.
- Intraday: touch 0.15 ATR, prealert 0.40 ATR, entryMax 40, skipMin 70, TP protection 0.50 ATR.
- Conservativo: touch 0.20 ATR, prealert 0.60 ATR, entryMax 35, skipMin 65, TP protection 0.80 ATR.
- Manuale: usa gli input utente.

Attenzione: il preset non cambia solo la presentazione; modifica la semantica operativa del detector. Deve quindi essere registrato nel metadata dell'evidenza.

## 3. Profilazione e selezione livello

### 3.1 Matching simbolo

Lo script usa `syminfo.ticker` e `str.contains(ticker, symN)`. Se più profili corrispondono, vince il primo nell'ordine P1 → P4. Il matching per sottostringa può produrre collisioni (es. simboli con prefissi/suffissi comuni) e non identifica necessariamente univocamente broker/specifica contratto.

**Requisito MIE:** usare identificatori strumento canonici (provider, broker, symbol, contract, currency, tick size) e mapping esplicito; non replicare il matching permissivo senza una regola di compatibilità documentata.

### 3.2 Livelli

Seleziona il livello non nullo con minima distanza assoluta tra close e livello. Il relativo peso viene associato al livello attivo. In caso di parità, il primo livello controllato resta selezionato perché il confronto è strettamente `<`.

Il codice usa `nearestSafe = hasLevel ? nearest : close` per evitare valori nulli nei calcoli downstream. Se nessun livello è configurato, il livello sicuro diventa close, ma `hasLevel` resta falso.

Il livello successivo sopra/sotto è il più vicino tra i livelli configurati, selezionato in base alla posizione corrente del close.

**Gap:** non esiste una gerarchia semantica del livello (PDH/PDL, session high/low, swing, weekly/monthly, manuale, volume profile). Il peso è manuale e non una misura oggettiva di qualità.

## 4. Avvicinamento e intensità

- `distNow = abs(close - nearestSafe)`.
- `touch = hasLevel and distNow <= ATR * effTouchATR`.
- `arrivingUp = close > close[lookback]`; `arrivingDown = close < close[lookback]`.
- `approaching` richiede movimento verso il livello e close ancora dal lato precedente.
- `preTouch` richiede prealert abilitato, distanza entro soglia, non ancora touch e approaching vero.

La forza è:
- `move = abs(close - close[lookback])`;
- `speedScore = min((move / ATR) * 25, 100)`;
- `rangeScore = min(SMA(high-low, lookback) / ATR * 100, 100)`;
- `volumeScore = min(relativeVolume * 50, 100)`;
- `strength = round(min(speed*0.40 + range*0.30 + volume*0.30, 100))`, poi minimo 1.

**Interpretazione:** è una misura composita di intensità recente, non velocità fisica, pressione istituzionale o probabilità. I pesi 40/30/30 e le soglie sono scelte del sorgente.

**Rischi:** denominatore ATR non disponibile nelle prime barre; feed volume differenti; volume relativo e range dipendono dal timeframe; `strength` non normalizza la distribuzione per asset/regime. MIE deve conservare componenti raw e metadata, non solo il numero composito.

## 5. Proxy Order Flow stimato

Formula:
- `ofRange = max(high-low, mintick)`;
- `buyPressure = volume * ((close-low)/ofRange)`;
- `sellPressure = volume * ((high-close)/ofRange)`;
- `ofDelta = buyPressure-sellPressure`;
- `ofDeltaPct = ofDelta/volume*100` se volume > 0;
- direzione BUYER/SELLER se delta percentuale supera ±soglia;
- climax se volume / SMA(volume, ofLen) supera `ofClimaxMult`.

Assorbimento short: arrivo dal basso, high supera il livello, close torna sotto e delta stimato è positivo oltre soglia. Assorbimento long: arrivo dall'alto, low scende sotto, close torna sopra e delta stimato è negativo oltre soglia.

**Limite semantico fondamentale:** questa è allocazione sintetica del volume in base alla posizione della close nella candela. Non utilizza aggressor-side trade, bid/ask, footprint o order book. Il nome UI “Order Flow” è più forte della misura realmente disponibile.

**Requisito MIE:** denominare la feature `ohlc_volume_pressure_proxy`; registrare feed volume (tick/real/unknown), formula, timeframe e qualità. Non chiamarla delta istituzionale o assorbimento confermato. Il pattern è un'evidenza di candela, non prova di ordini passivi assorbenti.

## 6. Divergenza MACD

- Calcola MACD standard 12/26/9 e usa l'istogramma.
- Calcola pivot low/high separati su prezzo e istogramma con left/right pari a `macdPivotLen`.
- Per i pivot low confronta il nuovo pivot prezzo con il precedente (lower low) e il pivot histogram con il precedente (higher low): bullish divergence.
- Per i pivot high confronta higher high prezzo e lower high histogram: bearish divergence.
- Aggiorna i precedenti solo quando entrambi i pivot omologhi sono disponibili nella stessa barra di conferma.
- Se configurato, richiede distanza dal livello entro la soglia prealert ATR.
- Il peso divergenza è pieno se coerente con direzione di arrivo, altrimenti metà.

**Rischi/gap:**
- `ta.pivotlow/high` conferma dopo `macdPivotLen` barre a destra: l'evento è disponibile alla barra di conferma, non al timestamp del pivot.
- Pivot prezzo e pivot histogram sono rilevati separatamente e il codice li accoppia se entrambi risultano non-na sulla stessa barra; non confronta esplicitamente che abbiano lo stesso indice pivot originario. Possibile associazione non perfettamente sincronizzata.
- Non è una divergenza multi-swing complessa né una conferma di inversione.
- Va verificato il comportamento realtime e la stabilità dei pivot prima della replica.

## 7. Compressione, estensione e qualità del livello

Compressione:
- `rangeNow = SMA(high-low, 3)`;
- `rangePrev = SMA(high-low, lookback)`;
- compressione se `rangeNow < rangePrev`.

Estensione:
- EMA base configurabile;
- `extension = abs(close-EMA)/ATR`;
- overextended oltre `maxExtension` (default 2 ATR).

Qualità:
- scorre le ultime `touchLookback` barre;
- conta le barre per cui `abs(close[i]-nearestSafe) <= ATR * effTouchATR`;
- FRESCO se count ≤ 1; USATO se count ≤ maxTouches; DEBOLE altrimenti.

**Osservazioni:** la qualità usa la distanza del close, non wick/high-low e non cluster di interazioni distinte. Una permanenza di più candele nella zona può contare come molteplici test, mentre tocchi intrabar senza close vicino possono non contare. Il livello selezionato è ricalcolato dinamicamente: la storia del conteggio può quindi essere misurata rispetto al livello attivo di oggi, non necessariamente al livello che era attivo in ogni barra passata. Possibile distorsione storica.

## 8. Reazione, rottura, rifiuto, fake break e sweep

- `breakUp`: close corrente sopra il livello e close precedente ≤ livello.
- `breakDown`: close corrente sotto il livello e close precedente ≥ livello.
- `rejectUp`: high sopra livello e close sotto.
- `rejectDown`: low sotto livello e close sopra.
- `fakeUp`: `breakUp[1]` e close corrente sotto livello.
- `fakeDown`: `breakDown[1]` e close corrente sopra livello.
- `sweepShort`: high oltre livello + ATR*sweepATR e close sotto.
- `sweepLong`: low sotto livello - ATR*sweepATR e close sopra.

Priorità di classificazione `reaction`: assorbimento proxy → divergenza MACD → sweep → falsa rottura → rottura → rifiuto → touch → preavviso.

**Punto critico:** la priorità può nascondere eventi concomitanti: se sweep e divergence sono entrambi veri, la stringa reaction mostra solo divergenza, mentre i flag separati possono restare veri. Il MIE deve conservare tutti gli eventi simultanei e non usare un singolo enum esclusivo.

**Definizioni non equivalenti:** rejection e sweep hanno condizioni diverse; uno sweep qui è wick oltre soglia ATR con close di rientro nella stessa barra. Fake break è una rottura della barra precedente seguita da rientro nella barra attuale. Non generalizzare queste definizioni agli altri detector.

## 9. Contesto MTF, bias e filtri

- SuperTrend via `ta.supertrend(factor, atrLen)`; in Pine la direzione negativa è trattata come bullish e positiva come bearish.
- Filtro contro trend è opzionale e, nel default, `blockAgainstST=false`: SuperTrend informa score/UI ma non blocca il setup.
- MTF: EMA fast/slow tramite `request.security` su timeframe configurato (default 15m). Il codice non esplicita `lookahead`; default Pine è lookahead off, ma valore HTF in corso può cambiare intrabar in realtime. Per snapshot causali stabili usare barre HTF chiuse o registrare lo stato provvisorio separatamente.
- Bias è solo direzione di arrivo: arrivingUp → MEGLIO SHORT; arrivingDown → MEGLIO LONG. Non è trend macro o struttura di mercato.

## 10. Decisione proprietaria e dipendenze

Ordine gerarchico rawDecision:
1. ATTENDI (default) / NESSUN LIVELLO;
2. PREPARATI se preTouch;
3. OF SHORT/LONG;
4. SWEEP SHORT/LONG;
5. CERCA SHORT/LONG se reaction RIFIUTO, strength ≤ entryMax, compressione/estensione ok e livello non debole;
6. FALSO BREAK SHORT/LONG;
7. EVITA / LIVELLO SUCCESSIVO se rottura con strength ≥ skipMin;
8. TROPPA FORZA / SALTA se touch con strength ≥ skipMin;
9. LIVELLO DEBOLE se touch e qualità debole;
10. ATTENDI CONFERMA se touch non classificato sopra.

Le condizioni OF e sweep precedono il filtro strength, compression, extension e level quality. Pertanto un OF/sweep può generare decisione raw anche quando forza eccessiva, livello debole o estensione sarebbero altrimenti ostativi. Questa è una proprietà importante da conservare nella matrice e valutare, non correggere silenziosamente.

Il filtro SuperTrend è applicato dopo rawDecision. `blockAgainstST` può bloccare l'azione, ma non modifica le evidenze grezze.

## 11. Score denominato probabilità e percentuali long/short

Lo score 0–100 parte da 50 e somma:
- qualità forza: +25 se strength ≤ entryMax, -25 se strength ≥ skipMin, altrimenti +5;
- livello: +20 fresco, +8 usato, -20 debole;
- compressione: +12 se presente, -5 altrimenti;
- estensione: -15 se overextended, +10 altrimenti;
- sweep: +25;
- reazione: +15 rifiuto, +18 fake break, -20 rottura;
- peso livello: min((peso-1)*10, 15);
- SuperTrend: +8 a favore, -12 contro;
- order-flow score e MACD divergence score.

Il risultato è limitato 0–100 e mostrato come “probabilità”. Non è una stima probabilistica: non esiste un modello statistico calibrato, likelihood, campione di training o controllo per base rate/dipendenze.

Le percentuali LONG/SHORT partono entrambe da 50 e applicano incrementi/decrementi manuali in base a bias, sweep/assorbimento, fake break, rejection, SuperTrend, proxy OF, MACD divergence e qualità livello. Sono normalizzate a 100 ma non sono probabilità calibrate. Le evidenze non sono indipendenti e alcune sono correlate/duplicate.

**Decisione MIE:** non portare né il campo probability né longPct/shortPct come probabilità. Conservare solo componenti e pesi sorgente come feature legacy per confronto; ricostruire un modello predittivo distinto solo con outcome, calibrazione e validazione fuori campione.

## 12. Stato livello/trade e statistiche simulate

Stato persistente:
- `managedLevel`, `levelUsed`, `levelInvalid`, `activeTradeDir`, `tradeEntryPrice`, `protectedDone`.
- `stateKey` include ticker, timeframe, profilo e i sei livelli; cambio chiave può azzerare stato e statistiche (se configurato).
- Cambio del livello nearest azzera stato trade e invalidazione.
- invalidazione se close oltre il livello di almeno `effInvalidateATR * ATR`.
- `oneTradePerLevel` blocca una nuova operazione finché il livello risulta usato o invalidato.
- nuova operazione è registrata alla prima barra in cui rawShort/rawLong è vero e non era vero nella barra precedente.
- entry simulata = close della barra del segnale.
- target statistico = entry ± ATR*effTargetATR.
- protezione scatta quando profit move supera ATR corrente * effTpATR; il codice emette alert BE/protect ma non simula una vera modifica stop/uscita.
- win statistico se high/low raggiunge target; loss se livello invalidato e target non raggiunto nella stessa valutazione.

**Rischi da validare:**
1. Il livello nearest può cambiare durante l'avvicinamento e cambiare lo stato gestito; la semantica “una sola entrata per livello” è legata al livello attualmente selezionato.
2. Il target statistico è fisso all'ingresso, ma la soglia di protezione usa ATR corrente, quindi non è un livello fisso in R.
3. Se target e invalidazione sono entrambi toccati nella stessa barra, `statWinNow` ha priorità su `statLossNow`: possibile bias ottimistico intrabar senza dati di sequenza.
4. Le condizioni exit EMA/target generano alert ma non si vede una completa chiusura/reset di `activeTradeDir` nel blocco analizzato.
5. Le statistiche non includono spread, commissioni, slippage, fill, gap, esecuzione o sizing.
6. `statSignals`, win/loss e win rate non costituiscono backtest indipendente.
7. Il comportamento su cambio profilo/livello e reset richiede test specifici.

## 13. Alert, label e dashboard

Gli eventi sono edge-triggered per la maggior parte dei segnali (stato corrente e stato barra precedente). Il preTouch usa transizione falso→vero. Gli eventi protezione/BE e statistici sono legati ai rispettivi flag.

La dashboard e le label mostrano profilo, livello, bias, score chiamato probabilità, forza, decisione, motivo, livello successivo, SuperTrend, stato trade, rischio, direzione di arrivo, prealert, touch, reaction, sweep, proxy OF, divergenza, volume climax, qualità, compressione, estensione e MTF.

Sono output di presentazione e alert. Nel MIE devono essere sostituiti da eventi strutturati con ID, source, available_at, raw values, context, confidence/quality metadata, provenance e invalidation.

## 14. Mappatura proposta verso primitive condivise

| Evidenza sorgente | Primitive MIE candidate | Note |
|---|---|---|
| Livelli manuali/pesi | Level Registry | fonte MANUAL, owner, validità e peso separati |
| Distanza/approach/touch | Level Approach & Interaction | distanza normalizzata ATR/tick e direzione di arrivo |
| Intensità movimento/range/volume | Arrival Dynamics | mantenere i tre componenti separati |
| OHLC pressure proxy | Candle Pressure Proxy | non chiamare order flow reale |
| Climax volume | Relative Volume Event | feed-aware |
| MACD divergence | Momentum Divergence | pivot causalmente confermati |
| Compressione | Range Compression | distinta dal regime globale |
| EMA extension | Trend Extension | misurazione, non decisione |
| Touch count | Level Interaction Lifecycle | cluster di touch distinti, non semplici close consecutivi |
| Break/rejection/fake/sweep | Level Interaction Events | eventi simultanei e semantiche specifiche |
| SuperTrend/HTF EMA | Trend Context Evidence | contesto, non veto di default |
| Trade state | Trade Management Adapter separato | nessun ingresso/esecuzione nel Market State |

## 15. Tracciabilità e stato di completamento

Completato in questa tranche:
- inventario di input e preset;
- ricostruzione statica delle formule principali;
- mappatura di decisione, score, stato trade, alert e dashboard;
- individuazione di dipendenze, possibili bias e gap semantici;
- proposta di primitive condivise.

Ancora da completare:
- verifica integrale del codice originale direttamente da una sorgente Pine testuale canonica, se disponibile;
- verifica della semantica Pine di tutte le funzioni built-in e dei valori na/realtime;
- mappatura completa di ogni singola variabile e dipendenza, inclusi tutti i campi dashboard;
- confronto numerico Pine/Python su dataset identico;
- test causali per pivot, MTF, reset, livello nearest, target/invalidazione nella stessa barra;
- definizione dell'event contract e adapter solo dopo confronto con AMD e TrendSurfer.

Nessun codice runtime è stato modificato. Nessun test, backtest, CI o Actions è stato eseguito.
