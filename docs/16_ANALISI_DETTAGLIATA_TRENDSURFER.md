# 16 — Analisi dettagliata TrendSurfer Pro 8.6 — prima tranche

Versione: 0.1 — audit statico iniziale per sottosistemi  
Fonte: `Sistema Istituzionale di Trading Oro-Nasdaq.pdf`, pp. 38–57  
Sorgente dichiarato: Pine Script v6  
Stato: **PARZIALE — prima tranche; non è una replica completa funzione-per-funzione**  
Nota versione: titolo indicatore 8.6; dashboard sorgente riporta anche v.8.67. La discrepanza resta nei metadati.

## 1. Scopo e confini

TrendSurfer è il sorgente più esteso dei tre. Non è un singolo trend detector: contiene filtri compositi, misure di volatilità/volume, sweep, BPR, Order Block, rejection, session engine, segnali Master Trend, Take Profit signals, simulazione trade, statistiche, dashboard e alert.

L'audit separa:
- primitive quantitative riutilizzabili;
- detector e lifecycle di zone/eventi;
- filtri contestuali;
- combinazioni proprietarie (Master Trend);
- trade manager e statistiche;
- UI/alert.

Nessuna etichetta BUY/SELL, score o win rate proprietario diventa automaticamente una decisione del MIE.

## 2. Architettura dei filtri globali

Input principali, default rilevanti:
- VWAP Master Filter: disattivato.
- EMA750 Master Filter: attivo.
- Butterworth Master Filter: disattivato.
- BPR Master Filter: disattivato.
- MT Candles Master Filter: attivo.
- Liquidity Sweep Master Filter: disattivato, finestra 5 barre.
- SuperTrend Master Filter: disattivato.
- Volatility Score Filter: disattivato, soglia 40.
- ATR Mode: disattivato, moltiplicatore 5 intorno a EMA750.
- Time filters: tre finestre configurabili; default e fuso vanno trattati separatamente.

Le funzioni `passesVolScoreFilter`, `passesSweepMasterFilter`, `passesBPRMasterFilter`, `passesMTCandleMasterFilter`, `passesSTMasterFilter` e `passesAllMasterFilters` ricorrono in molti segnali. Questo crea dipendenze e correlazioni: non contare ogni segnale filtrato come nuova conferma indipendente.

### 2.1 MT Candles Master Filter

`mtTableAllBull` richiede contemporaneamente:
- EMA4 > EMA5;
- RSI(14) > 50;
- close > EMA21, SMA50, EMA55, EMA89 e EMA750.

La variante bearish richiede tutte le condizioni inverse. `passesMTCandleMasterFilter` lascia passare il segnale solo se l'intera pila è coerente con la direzione richiesta, quando il filtro è attivo.

Questa non è una semplice classificazione del colore candela: è un filtro multi-media e momentum molto correlato con il Master Trend e con gli altri filtri direzionali. Se viene contato insieme a EMA750, EMA21/50/55/89 e Master Trend, si produce doppio/triplo conteggio della stessa famiglia di evidenze.

### 2.2 Volatility Score

Formula sorgente:
1. `atrVol = ta.atr(atrVolPeriod)`, default 14.
2. Calcola una lunghezza di media ATR adattata al timeframe con una tabella di moltiplicatori/divisori.
3. `atrVolMA = ta.sma(atrVol, max(2, adaptedPeriod))`.
4. `atrVolDev = (atrVol / atrVolMA - 1) × 100 × sensitivity`, default sensitivity 2.
5. `atrVolScore = clamp(round(50 + atrVolDev), 1, 100)`.

Il punteggio è una misura euristica di volatilità relativa rispetto alla sua media, non una probabilità e non una direzione. La trasformazione adattiva del periodo presenta discontinuità tra fasce di timeframe (ad esempio i rami ≤1h, ≤4h e oltre 4h); va riprodotta solo dopo aver definito il contratto e verificato i valori ai confini.

### 2.3 ATR Mode

Il canale è centrato su EMA750:
- `smootherATR = EMA(TrueRange, 750)`;
- `upperBand = EMA750 + multiplier × smootherATR`;
- `lowerBand = EMA750 - multiplier × smootherATR`.

Il filtro bullish richiede soltanto `close <= upperBand`; quello bearish soltanto `close >= lowerBand`. Non è un controllo simmetrico che imponga al prezzo di essere dentro entrambe le bande. Il nome "ATR channel" non deve portare a implementare un semplice test `lower <= close <= upper` senza verificare la logica effettiva.

## 3. Trend, volatilità e volume

### 3.1 EMA, VWAP e SuperTrend

Il sorgente calcola EMA25, EMA125, EMA750, EMA89 per tabella, EMA21/55, EMA4/5 e altre medie specifiche. VWAP è `ta.vwap(hl2)`. Il SuperTrend master usa `ta.supertrend(factor=2, atrLen=10)`; il filtro lascia passare i segnali se disattivato o se la linea non è ancora disponibile.

Sono tutte misure contestuali candidate, non voti indipendenti. EMA750 è usata in numerose condizioni e il filtro MT Candles la ripete.

### 3.2 Butterworth

Sono implementate ricorrenze IIR a 2 o 3 poli, con stato precedente `bf[1..3]`, coefficienti esponenziali/trigonometrici e combinazioni dei prezzi correnti e precedenti. Il periodo sorgente è 20 e il numero di poli seleziona una delle due funzioni.

Non sostituire Butterworth con EMA o SMA: occorre una primitive matematica separata e un confronto su serie identiche, inclusi warm-up, inizializzazione `nz` e aggiornamento realtime.

### 3.3 VIDYA e volume direzionale

La funzione VIDYA usa:
- momentum `change(src)`;
- somme rolling di momentum positivo e negativo;
- valore assoluto del CMO normalizzato;
- alpha base `2/(length+1)` moltiplicato per il CMO;
- smoothing finale SMA(15).

Il regime VIDYA cambia quando il close incrocia bande costruite con ATR(200) e distanza configurata. Le somme `up_trend_volume` e `down_trend_volume` si azzerano ai cambi di regime e accumulano volume delle candele positive/negative. La differenza risultante è volume classificato per segno della candela, non aggressor-side buy/sell, bid/ask delta o flusso ordini centralizzato.

La "Volume Strength 1–10" è invece un altro calcolo: volume / SMA(volume, periodo), moltiplicato per 5, arrotondato e limitato tra 1 e 10, con filtri EMA/time/market. Non confondere i due sistemi.

## 4. Liquidity Sweep

I pivot sweep sono creati con `ta.pivothigh/ta.pivotlow` usando `swingLenSweep_TS` a sinistra e a destra. Quando il pivot diventa disponibile, il codice salva prezzo e indice della barra pivot; mantiene ultimo e precedente swing high/low.

- Bear sweep: high supera l'ultimo swing high e close rientra sotto.
- Bull sweep: low scende sotto l'ultimo swing low e close rientra sopra.

La condizione è una wick breach + close reclaim sul livello swing memorizzato. Il pivot è conoscibile soltanto dopo le barre di destra: il suo `bar_index - swingLen` identifica la barra pivot, non la disponibilità dell'informazione. Il MIE deve assegnare `available_at` alla barra di conferma.

Il Master Sweep Filter non valuta la qualità del livello: richiede soltanto che `lastSweepBar` sia valorizzato e che il segnale arrivi entro X barre. Il timestamp dell'ultimo sweep viene aggiornato dai segnali sweep qualificati; la semantica del filtro dipende quindi anche dai filtri attivi sul detector sweep.

## 5. BPR — Balanced Price Range

### 5.1 FVG di base e pairing

`getBPRFvg()` crea FVG bullish quando `low > high[2]` e `close[1] > high[2]`; bearish quando `high < low[2]` e `close[1] < low[2]`. Restituisce tipo, estremi, tempi e valori OHLC correnti/precedenti.

Il processo BPR confronta la nuova zona FVG con FVG precedenti e usa quattro casi geometrici di inclusione/sovrapposizione (c1–c4) per calcolare l'intersezione. La nuova BPR assume il tipo/direzione del FVG più recente. Nel blocco di pairing non compare un controllo esplicito che richieda `oldfd.Type != bpr_fd.Type`: il codice sembra quindi poter formare BPR anche dall'intersezione di due FVG della stessa direzione, non soltanto da FVG opposti. Questo comportamento va chiarito come scelta intenzionale o difetto rispetto alla definizione desiderata; non correggerlo implicitamente nella replica.

### 5.2 Lifecycle e mitigazione

Le BPR vengono conservate in array persistenti; il box ha una parte grigia dalla nascita del primo FVG alla conferma BPR e una parte colorata dalla conferma in avanti. La mitigazione usa wick o close e una percentuale di profondità:
- bullish: low/close scende sotto `max(zone) - width × mitigationPct`;
- bearish: high/close sale sopra `min(zone) + width × mitigationPct`.

Quando mitigata, la zona viene rimossa dall'array attivo; la grafica può essere congelata o cancellata. Le FVG sorgenti vengono inoltre rimosse dal pool di pairing quando superano la stessa soglia di mitigazione.

Il BPR Master Filter richiede che il range della candela corrente intersechi una BPR attiva e, opzionalmente, che il close sia dalla parte EMA richiesta dalla direzione del FVG. Non richiede di per sé che la candela chiuda dentro la BPR. Questa distinzione va conservata.

### 5.3 Multi-timeframe BPR

Il sorgente usa `request.security` per calcolare BPR su timeframe configurabile. Non esplicita `lookahead` né un contratto di barra HTF chiusa per tutti i dati restituiti. L'uso di OHLC della candela HTF in formazione può produrre differenze tra aggiornamento realtime e storico; la condizione che rileva il cambio di `htf_bpr_open_` deve essere verificata nel contesto LTF/HTF.

Prima di usare BPR HTF nel Market State è obbligatorio stabilire:
- quando la candela HTF è effettivamente chiusa;
- quando FVG e BPR diventano conoscibili;
- se il valore osservato intrabar cambia prima della chiusura;
- se lo storico e il realtime producono gli stessi eventi;
- quale timestamp usare per `available_at`.

## 6. Order Block e rejection

Il detector OB parte da `price_change = close - close[1]`, z-score rispetto a SMA e deviazione standard su `zscore_length). Un impulso bullish richiede z-score sopra soglia, candela positiva e close sopra il massimo dei close precedenti nel lookback; il bearish è speculare. Filtri time, VWAP, EMA750, Butterworth, sweep, BPR e SuperTrend possono bloccare la creazione.

La zona bullish viene costruita cercando nel lookback la candela con il minimo low (memorizza high/low e indice di quella candela); la bearish cerca il massimo high. Questo è l'algoritmo specifico del sorgente, non una definizione universale di Order Block.

Il lifecycle disattiva la zona se il close la attraversa oltre il bordo opposto o se supera `max_age_ob`. La rejection bullish richiede che il low cada dentro la zona (`low <= top` e `low >= bottom`), candela positiva e recupero dal low superiore a una frazione dell'altezza; bearish speculare con high dentro la zona. Un wick che attraversa completamente il bordo opposto può non soddisfare il test di touch, anche se ha intersecato la zona.

Le funzioni `createBullOB`, `createBearOB` e `checkOBRejections` vanno scomposte ulteriormente con parametri e chiamanti; non assumere che la logica OB sia causalmente equivalente a un detector generico già noto.

## 7. Master Trend: composizione e doppio conteggio

Il Master Trend bullish richiede:
- crossover EMA4 sopra EMA5;
- RSI(14) > 50;
- close sopra EMA21, SMA50, EMA55, EMA89 e EMA750;
- close entro il limite superiore ATR Mode se attivo;
- almeno una condizione di candela Master: Stochastic K > 52, breakout EMA89 filtrato temporalmente oppure K-Candle bullish;
- time filter, VWAP, EMA750, Butterworth, Volatility Score, Sweep, BPR, MT Candles e SuperTrend master filters.

La versione bearish è speculare. Questo segnale è una composizione di molti elementi già calcolati altrove. Non deve essere contato come una conferma indipendente in aggiunta a ogni suo componente.

La Master Trend Line viene disegnata al prezzo open della candela segnale e mantenuta per un numero configurabile di barre. Le rejection richiedono wick oltre la linea e open/close dalla parte corretta, più filtri EMA/Butterworth/SuperTrend/ATR. Il first-touch è invece un evento distinto: basta che il range OHLC intersechi la linea e che la direzione sia coerente con EMA750/filtri.

Le statistiche Best MT Hour simulano un trade RR 1:1 usando il range della candela segnale come TP e SL. Se entrambi vengono toccati nella stessa candela, il codice registra una perdita. Non è un backtest né una misura affidabile di edge orario.

## 8. Timezone e sessioni — prima verifica

Il fuso è `UTC±N` con offset fisso quando `useUTC=true`; altrimenti usa `syminfo.timezone`. L'offset non applica automaticamente DST. Le sessioni Tokyo/Londra/New York sono finestre di 15 minuti configurabili (default 02:00–02:15, 08:00–08:15, 14:00–14:15 nel timezone selezionato), non intere sessioni di mercato.

Il motore sessionale mantiene livelli high/low/mid e linee, oltre a external/midline rejection. Va confrontato con `sessions.py`, che richiede timezone IANA e pubblica livelli soltanto dopo la chiusura della finestra. Le definizioni originali non vanno sostituite con orari standard assunti.

## 9. Funzioni esplicite — indice della prima tranche

- Tempo/configurazione: `getTimezoneString`, `isInTimeRange`, `htfTFLabel`.
- Filtri: `passesVolScoreFilter`, `passesSweepMasterFilter`, `passesBPRMasterFilter`, `passesMTCandleMasterFilter`, `passesSTMasterFilter`, `passesAllMasterFilters`.
- Filtri matematici: `get2PoleBF`, `get3PoleBF`, `vidya_calc`.
- BPR: `bprImbalanceDetection`, `getBPRFvg`, `processBPRDetection`, `processHTFBPRDetection`, `extendHTFBPRBoxes`.
- OB: `is_overlapping`, `createBullOB`, `createBearOB`, `checkOBRejections`.
- Linee e segnali: `checkMTLineFirstTouch`, `checkTPAnomalyLineSignals`, `checkSuperTrendFlip`, `checkTPAnomalyLineSignals`.
- UI/gestione: `cleanC`, `swTxtSize`, `tgWrap`, `drawMasterTrendTable`, `drawSweepStatsTable`, `manageLabelArray`, `vsManageLabelArray` e funzioni di trade manager.

Questo indice non è esaustivo. La prossima tranche deve ricostruire tutte le dipendenze, gli input specifici, il lifecycle delle sessioni, i TP signal, il trade manager (partial/BE/trailing) e gli alert.

## 10. Gap repository e decisioni provvisorie

| Famiglia TrendSurfer | Modulo repository | Gap / decisione |
|---|---|---|
| ATR/EMA/SMA/volatilità | `features.py`, `regime.py` | ATR corrente usa SMA TR; Pine `ta.atr` usa smoothing differente. Serve primitive parametrica verificata |
| Swing sweep | `features.py`, `liquidity.py`, `structure.py` | Riutilizzare pivot causali; available_at dopo right bars; sweep definition configurabile |
| Sessioni | `sessions.py` | IANA/DST disponibile; Pine offset fisso e finestre brevi |
| FVG/BPR | `fvg.py` | FVG base già presente; BPR overlap/lifecycle/mitigation non presenti |
| OB | nessun detector canonico completo | Definire algoritmo specifico, lifecycle e invalidazione prima di implementare |
| Butterworth/VIDYA | non presenti | Primitive distinte; niente sostituzione con EMA |
| Volume pressure | volume feed MT5/tick volume | Separare volume per segno candela, relative volume e vero order flow |
| Master Trend | `market_state.py` / Scenario Intelligence futura | Non copiare come voto; conservare component evidence e dipendenze |
| Trade manager | Risk/Trade Management futuro | Non integrare nel detector; simulazione non validata |

## 11. Limiti e prossime verifiche

1. Completare firme, input, chiamanti e formule di tutte le funzioni.
2. Verificare BPR: pairing same-direction/opposite-direction, conferma HTF, lookahead/realtime e mitigazione.
3. Verificare pivot sweep e timestamp disponibile.
4. Ricostruire il Session Engine e le rejection esterne/midline.
5. Scomporre TP system, anomalous TP, signal modes e trade manager.
6. Confrontare Butterworth/VIDYA/ATR/volume su dati identici, senza eseguire ora test o backtest.
7. Aggiornare la matrice 13 prima di qualunque adapter.

Nessun adapter TrendSurfer implementato. Nessun runtime modificato. Nessun test, CI, GitHub Actions, backtest o esecuzione ordini avviati.


## 12. Liquidity Sweep — ricostruzione del detector

### 12.1 Pivot e disponibilità

Il detector usa `ta.pivothigh(high, swingLenSweep_TS, swingLenSweep_TS)` e `ta.pivotlow(low, swingLenSweep_TS, swingLenSweep_TS)`, default `swingLenSweep_TS=5`, configurabile 1–50. Quando il pivot viene restituito, salva il prezzo e l'indice originario `bar_index - swingLenSweep_TS`; conserva anche il pivot precedente per high e low.

Il livello è quindi riferito alla barra pivot, ma diventa conoscibile soltanto dopo `swingLenSweep_TS` barre a destra. Qualsiasi evento deve usare il tempo di conferma/disponibilità, non il timestamp retrodatato del pivot.

### 12.2 Due definizioni di sweep

- **Sweep 1, intrabar e reclaim sulla stessa barra:** bearish se `high > lastSH` e `close < lastSH`; bullish se `low < lastSL` e `close > lastSL`.
- **Sweep 2, rottura precedente e rientro successivo:** per ciascuna delle ultime `sweepLookback_TS` barre (default 1, range 1–10), bearish se una close precedente è sopra l'ultimo swing high e la close corrente torna sotto; bullish speculare sotto l'ultimo swing low e close corrente sopra.

La seconda variante non richiede che la barra corrente tocchi nuovamente il livello con il wick: la condizione è il confronto delle close. Non va quindi fusa semanticamente con lo sweep 1. Il detector non misura volume aggressore, quantità di stop eseguiti o intenzione istituzionale.

### 12.3 Filtri e stato

Il segnale effettivo richiede anche: filtro temporale `isInTimeRange()`; EMA750 direzionale (default attivo); filtri VIDYA e VWAP (default disattivi); Volatility Score; BPR Master Filter; ATR Mode unilaterale; MT Candles Master Filter; SuperTrend Master Filter. Solo dopo tutti questi filtri, se `bullSweep_TS or bearSweep_TS` è vero, `lastSweepBar := bar_index`.

Il Master Filter `passesSweepMasterFilter()` consente gli altri detector entro `sweepMasterFilterBars` barre dall'ultimo sweep qualificato. Non significa che il mercato sia in stato di liquidità confermato in senso universale: è una finestra temporale derivata da un evento specifico e già filtrato.

**Requisiti MIE:** conservare tipo sweep, livello, wick/close, barra di origine, timestamp pivot, timestamp di conferma, variante 1/2, filtri superati e sorgente. Separare evento grezzo da sweep qualificato e dalla finestra di contesto successiva.

## 13. BPR — pairing, lifecycle e limiti MTF

### 13.1 FVG sorgente e pairing

`getBPRFvg()` produce un FVG bullish quando `low > high[2]` e `close[1] > high[2]`; bearish quando `high < low[2]` e `close[1] < low[2]`. Il record conserva tipo, top/bottom e timestamp delle barre usate.

`processBPRDetection()` confronta il nuovo FVG con gli elementi presenti in `bpr_arrFVDD` e usa quattro relazioni geometriche di inclusione/intersezione (c1–c4). Nel blocco di pairing non compare un controllo esplicito `oldfd.Type != bpr_fd.Type`. Questo contrasta con il tooltip che descrive BPR come sovrapposizione di FVG bullish e bearish. La geometria può quindi accettare anche coppie dello stesso tipo. È un'incoerenza tra descrizione e implementazione; prima di replicarla occorre decidere se correggere la semantica o riprodurre fedelmente il codice e registrare il difetto.

Il loop non interrompe il pairing al primo match: può creare più BPR per un singolo FVG se più vecchie zone soddisfano la geometria. La deduplicazione e il criterio di selezione del partner non sono esplicitati.

### 13.2 Mitigazione

La mitigazione usa wick oppure close in base a `bprMitigationTypeWick` (default Close) e una soglia percentuale `bprMitigationPct` (default 100). Per BPR bullish la zona viene rimossa quando la misura di mitigazione scende sotto `maxval - width*pct`; per bearish quando supera `minval + width*pct`. La stessa soglia è applicata anche agli FVG conservati solo per il pairing.

Il significato operativo della percentuale è quindi profondità di penetrazione dal bordo di riferimento, non una percentuale di probabilità. Con 100 il criterio richiede il superamento dell'intera estensione secondo il confronto stretto usato nel codice. Le zone mitigate possono essere conservate graficamente se `showMitigatedBPR`, ma vengono rimosse dagli array attivi.

### 13.3 HTF e causalità

La variante HTF chiama `request.security(syminfo.tickerid, htfBPRTimeframe, getBPRFvg())` e processa il risultato quando cambia `htf_bpr_open_`. Nel sorgente estratto non è dichiarato esplicitamente un contratto `lookahead` né un vincolo che limiti il valore alla candela HTF chiusa. Il controllo del cambio open non dimostra da solo che tutti i campi del tuple siano immutabili e disponibili in tempo reale. Il comportamento storico/realtime e l'eventuale repaint vanno quindi verificati sulla piattaforma, senza assumere equivalenza point-in-time.

La versione HTF è soprattutto visuale: il codice non applica il filtro EMA della BPR normale e non espone un equivalente Master Filter HTF in questo blocco. La fine delle box viene estesa sul timeframe del grafico; il timestamp di creazione e la disponibilità HTF devono restare distinti.

**Requisiti MIE:** un BPR deve contenere i due FVG sorgente, tipo di entrambi, regola di pairing, intervallo sovrapposto, timestamp/available_at per entrambi, timeframe, filtro visibilità, mitigazione e lifecycle. Non inferire un BPR valido dalla sola sovrapposizione senza regola di direzione.

## 14. Session Engine e rejection

### 14.1 Session range

Il sorgente mantiene tre `SessionLiveState` distinti (Tokyo, London, New York), con high, low, start time, box, label e linee live. Le finestre di default sono 15 minuti (02:00–02:15, 08:00–08:15, 14:00–14:15) nel timezone selezionato; non rappresentano l'intera sessione FX/US. Durante la finestra aggiorna high/low. Alla transizione da attiva a non attiva cancella gli oggetti live, disegna il range finale, high/low e midline estesi, e aggiunge una voce a `activeSessionLines`.

La configurazione oraria usa `getTimezoneString()`: se UTC abilitato, offset fisso `UTC±N`; altrimenti `syminfo.timezone`. L'offset fisso non applica DST. Le linee sono estese per un numero di barre configurabile, non per una durata assoluta: la durata effettiva dipende dal timeframe.

### 14.2 External rejection

Per ogni range sessionale ancora entro la finestra di estensione, il codice registra una rottura quando una close supera session high o session low. Dopo la rottura:
- bullish external rejection: la candela successiva/una successiva richiude con tutto il body sopra session high, il low rientra/tocca il livello e la candela mostra wick inferiore;
- bearish: body interamente sotto session low, high rientra/tocca il livello e wick superiore.

Richiede inoltre i filtri EMA750/Butterworth, Sweep Master, BPR, Volatility Score, ATR Mode, MT Candles e SuperTrend. Il flag `high_broken/low_broken` è persistente per quella linea; la rejection non è una semplice wick rejection sulla prima barra.

### 14.3 Midline rejection

La midline rejection non richiede una rottura precedente. Bullish: body interamente sopra il midpoint, low raggiunge/supera il midpoint dal basso e resta sotto il body (wick inferiore); bearish speculare. Anche qui i filtri master sono obbligatori. Il codice scorre le linee attive dalla più recente alla meno recente e interrompe al primo match: una sola session line viene attribuita per barra.

**Requisiti MIE:** range sessionale completo e pubblicato solo dopo la chiusura; timezone IANA con DST; definire sessioni per strumento/feed; mantenere high/low/mid, break direction/time, retest/rejection e scadenza. Distinguere session window, session range e rejection. Non assumere che i 15 minuti configurati siano la sessione di mercato.

## 15. TP signals e anomalous TP

Il sistema TP prevede otto componenti: RSI, MACD, Stochastic, Bollinger Bands, SuperTrend, CCI, EMA crossover e Price Action breakout. Nella configurazione hard-coded sono attive di default cinque componenti (RSI, Stochastic, SuperTrend, CCI, Price Action); MACD, Bollinger ed EMA sono disattivate. `minTPConfirmations=5`: in configurazione predefinita il segnale normale richiede quindi il quorum di tutte e cinque le componenti attive nella stessa direzione, count direzionale maggiore dell'opposto, time filter e filtri VWAP/MT configurati. Le formule esatte sono riportate nella correzione di precisione successiva.

Il conteggio di cinque non equivale a cinque evidenze indipendenti: oscillatori e medie sono correlati e spesso derivano dallo stesso prezzo. Il punteggio è una soglia di consenso interno, non una probabilità né un livello di confidenza calibrato.

Le anomalous TP sono segnali contro il filtro EMA750 (TP bull sotto EMA750 o TP bear sopra EMA750) e possono essere escluse dal MT Candles Master Filter con l'opzione dedicata. Le linee anomale generano poi eventi separati di rejection/first touch, usati anche come modalità d'ingresso del Trade Manager. Non vanno confuse con TP normali né considerate automaticamente inversioni valide.

Le modalità di uscita a evento contano i TP normali nella direzione del trade dopo l'ingresso e possono chiudere al primo/secondo/terzo/quarto/quinto segnale, alla prima candela grigia o gialla. I TP anomali non incrementano il conteggio normale in questa semantica.

**Requisiti MIE:** mantenere per ogni conferma il componente, formula, direzione, timeframe, timestamp, dipendenze e cluster di correlazione. Esporre il conteggio grezzo separato dal numero di famiglie indipendenti. Normal/anomalous TP sono eventi diversi; nessun TP deve essere trattato come target/exit reale senza un modello separato.

## 16. Trade Manager — partial, BE, trailing e simulazione

### 16.1 Partial close

Due modalità:
- **At Fixed RR:** un solo partial quando high/low raggiunge il livello RR precomputato dall'entry e dallo stop iniziale. Default 1R e 50% della posizione.
- **At every TP signal:** chiude la percentuale configurata a ogni TP normale successivo, solo se la close è in profitto; accumula il peso fino al 100%.

Il partial è negato se la stessa candela tocca lo stop (regola prudenziale). Il contributo netto combina quota già chiusa e gamba residua. Questo è un modello contabile OHLC, non esecuzione simulata con spread, slippage, commissioni, gap, latenza o fill parziali.

### 16.2 Stop Loss, Break Even e trailing

Il codice calcola prima `slHit` e `tpHit` usando OHLC e considera loss se TP e SL sono entrambi toccati nella stessa barra. BE si attiva quando high/low raggiunge il livello RR configurato e sposta lo stop a entry. Il commento nel codice dichiara esplicitamente che BE diventa attivo dalla candela successiva, perché non si conosce la sequenza intrabar.

Trailing: si attiva a un RR configurato, memorizza un high-water/low-water e aggiorna lo stop a distanza fissa `trailStepPips_SW * pipSize`; non usa ATR. Anche il trailing è applicato dalla barra successiva secondo il commento. Questo è un miglioramento di prudenza rispetto all'ambiguità intrabar, ma OHLC non consente comunque di ricostruire il percorso del prezzo tra apertura, massimo, minimo e chiusura.

### 16.3 Exit e metriche

Le uscite includono TP/SL, BE/trailing e modalità a evento TP/candle. Le statistiche distinguono WIN/LOSS/BE, sessione e parziali, ma restano dipendenti dal modello OHLC e dalle assunzioni di fill. Non includono in questo modello un simulatore completo di costi/market microstructure. I trade "Off-Filter" sono contati separatamente e non confluiscono nel totale standard.

**Requisiti MIE:** tenere separati signal/assessment, position sizing, order/fill simulation e performance ledger. Specificare priorità intrabar, gap, costi, spread dinamico, slippage, commissioni e dati mancanti; conservare risultati ambigui come AMBIGUOUS se non è possibile ricostruire l'ordine degli eventi. Nessuna logica del Pine abilita ordini reali.

## 17. Rilievi prioritari TrendSurfer emersi da questa tranche

- **TS-G01 — Sweep 1 e Sweep 2 hanno semantiche diverse:** non collassare wick reclaim e close re-entry in un solo evento indistinto.
- **TS-G02 — Pivot availability ritardata:** il pivot è retrodatato al bar origine, ma disponibile soltanto dopo le barre right.
- **TS-G03 — Sweep Master è una finestra temporale:** viene aggiornato solo dopo uno sweep che supera tutti i filtri; non è una misura continua di liquidità.
- **TS-G04 — BPR pairing non verifica esplicitamente direzione opposta:** possibile conflitto con definizione/tooltip e potenziale creazione da FVG omodirezionali.
- **TS-G05 — Pairing potenzialmente multiplo:** un singolo FVG può generare BPR con più vecchi FVG; manca una regola esplicita di partner/deduplicazione.
- **TS-G06 — HTF BPR senza contratto esplicito di barra chiusa:** request.security e trigger su open time non dimostrano da soli assenza di repaint.
- **TS-G07 — Session windows brevi e timezone fixed-offset:** le tre finestre default sono 15 minuti; UTC offset non gestisce DST.
- **TS-G08 — Session external rejection è a due fasi:** richiede prima close oltre il range, poi rientro con body/wick; diversa dalla midline rejection.
- **TS-G09 — Midline rejection attribuisce solo il range più recente che matcha:** loop reverse + break.
- **TS-G10 — TP consensus correlato:** cinque conferme possono essere indicatori dipendenti, non cinque fonti indipendenti.
- **TS-G11 — Anomalous TP separato dal normale:** può bypassare MT filter; line rejection/first touch sono eventi distinti.
- **TS-G12 — Partial/BE/trailing sono simulazione OHLC:** nessun fill realistico o costi completi; BE/trailing dalla barra successiva ma il percorso intrabar resta ignoto.
- **TS-G13 — Session line extension è in barre:** la durata varia con timeframe.
- **TS-G14 — TP event exits contano solo segnali normali post-entry:** non confondere anomalous TP e TP normali.

## 18. Stato e prossime verifiche

Questa tranche amplia l'audit statico, ma non conclude la scomposizione funzione-per-funzione. Restano da verificare il codice completo di Order Block, le funzioni TP secondarie, tutti gli input/call site, la semantica esatta delle condizioni di entry, le alertcondition e i casi di cambio timeframe. Per le chiamate HTF serve una verifica mirata in TradingView con barra storica e realtime prima di dichiarare un comportamento definitivo.

Nessun adapter TrendSurfer implementato. Nessun runtime modificato. Nessun test, CI, GitHub Actions, backtest o esecuzione ordini avviati.


## 19. Order Blocks — algoritmo e lifecycle completo

### 19.1 Impulso qualificato

Parametri predefiniti: z-score period 20 (min 5), soglia 1.5, impulse lookback 5 (min 2), max age 100 barre, rejection threshold 50%, filtro EMA750 attivo. Il calcolo è:

- price_change = close - close[1];
- avg_change = SMA(price_change, zscore_length);
- std_change = stdev(price_change, zscore_length);
- zscore = (price_change - avg_change) / std_change.

Bullish impulse richiede zscore sopra soglia, close > open e close sopra il massimo delle close precedenti nel lookback. Bearish è speculare. La qualificazione include inoltre filtri EMA dedicato, ATR Mode, session/time, VWAP, EMA750 master, Butterworth, Sweep Master, BPR e SuperTrend. La divisione per deviazione standard nulla può produrre un valore non definito; non è presente nel blocco un fallback esplicito.

### 19.2 Selezione della zona

Per bullish OB il codice parte dalla barra precedente e scansiona le ultime ob_lookback barre, selezionando quella con il low più basso e memorizzando il suo high come limite superiore. Per bearish seleziona la barra con high più alto e memorizza il low come limite inferiore.

**Scostamento semantico importante:** il tooltip descrive la ricerca dell'ultima candela opposta all'impulso; l'implementazione seleziona invece l'estremo low/high del lookback e non controlla esplicitamente che la candela selezionata sia bearish/bullish rispetto all'impulso. Non è quindi garantito che sia l'ultima candela contraria. La zona è l'intero range high-low della candela selezionata, non soltanto il body.

Il filtro EMA dedicato verifica che l'intera zona bullish sia sopra l'EMA OB (base_low > obEMA) e che l'intera zona bearish sia sotto (base_high < obEMA). Con prevent_overlap_ob attivo, il codice impedisce sovrapposizione soltanto con zone attive della stessa direzione; una zona bull e una bear possono sovrapporsi. La zona viene creata sulla barra impulso ma il suo bordo sinistro è retrodatato alla barra base selezionata: birth_bar resta la barra corrente di creazione, quindi il timestamp grafico della zona non è la sua available_at.

### 19.3 Lifecycle e invalidazione

Ogni barra estende a destra box e midline delle zone attive. Una bullish zone viene invalidata se close < bottom; bearish se close > top. In alternativa scade quando age = bar_index - birth_bar supera max_age_ob. Il semplice ingresso del prezzo nella zona non la mitiga né la disattiva. La zona può quindi rimanere attiva dopo uno o più test/rejection finché non arriva una close oltre il bordo esterno o scade per età.

La condizione di invalidazione è valutata prima della rejection nella stessa iterazione. Una zona invalidata su quella barra non produce rejection in quella iterazione. Il codice non espone, in questo blocco, un lifecycle distinto per untouched / touched / partially mitigated / fully mitigated: stato attivo o inattivo è il modello essenziale.

### 19.4 Rejection

Bullish rejection: low della barra compreso tra bottom e top della zona (non basta attraversare completamente la zona), candela verde e close-low superiore a zone_height × rejection_threshold%. Bearish: high compreso tra bottom e top, candela rossa e high-close superiore alla stessa soglia.

La distanza misurata è dal wick estremo alla close, non la sola lunghezza del wick; può includere parte del body. Sono richiesti filtri EMA OB, VWAP opzionale, EMA750 master, Butterworth, time, Volatility Score, Sweep Master, BPR, ATR Mode, MT Candles e SuperTrend. Il controllo non è subordinato esplicitamente a barstate.isconfirmed nel blocco: la condizione OHLC può cambiare durante la barra realtime; l'alert testuale è invece configurato once_per_bar_close. Plot e alert devono essere distinti nel contratto temporale.

Il loop visita le zone attive dalla più recente alla più vecchia e non interrompe dopo la prima rejection: più zone possono qualificare la stessa barra, ma l'output finale è un singolo bool bull e un singolo bool bear. Si perde così la provenance della zona che ha generato il segnale e il numero di zone coincidenti.

**Requisiti MIE:** OB event con base candle/time, impulse candle/time, available_at, z-score inputs, direzione, estremi, filtri, lifecycle, invalidation reason e rejection zone ID. Distinguere la definizione implementata dal tooltip e da definizioni metodologiche esterne. Non chiamarlo automaticamente institutional order flow.

## 20. Rilievi aggiuntivi Order Block

- **TS-G15 — Candela base non necessariamente opposta:** il tooltip parla di ultima candela contraria, il codice seleziona estremo low/high senza filtro colore.
- **TS-G16 — Birth time e left edge divergono:** la zona è disegnata retroattivamente sulla candela base, ma viene conosciuta solo sulla barra impulso qualificata.
- **TS-G17 — Overlap solo same-side:** prevent_overlap_ob confronta zone bullish con bullish e bearish con bearish; sovrapposizioni opposte restano ammesse.
- **TS-G18 — Mitigazione non progressiva:** il semplice touch non cambia stato; invalidazione solo su close oltre il bordo opposto o age > max_age_ob.
- **TS-G19 — Rejection è una regola specifica:** wick estremo deve restare dentro la zona; misura close-to-extreme, non wick-only; attraversamento completo della zona non produce il flag.
- **TS-G20 — Segnale intrabar:** checkOBRejections non richiede esplicitamente barra confermata; i valori OHLC possono variare realtime, mentre l'alert è once_per_bar_close.
- **TS-G21 — Provenance aggregata:** più zone possono segnalare nella stessa barra ma l'output restituisce soltanto bool long/short, senza zone ID o conteggio.
- **TS-G22 — Z-score edge case:** std_change nullo non ha fallback esplicito nel calcolo mostrato.



### Correzione di precisione — TP System: numero e formule effettive

La prima sintesi parlava genericamente di dieci famiglie: il conteggio corretto del blocco sorgente è **otto componenti potenziali**, non dieci: RSI, MACD, Stochastic, Bollinger Bands, SuperTrend, CCI, EMA crossover e Price Action breakout. Le impostazioni hard-coded attivano per default soltanto **cinque**: RSI, Stochastic, SuperTrend, CCI e Price Action; MACD, Bollinger e EMA sono disattivati. `minTPConfirmations=5` richiede dunque tutte e cinque le famiglie attive in configurazione predefinita, se ciascuna produce la condizione richiesta. Il numero di conferme è configurabile nel codice ma non è input utente in questo blocco.

Formule/direzioni:
- RSI bullish se RSI(25) > 55; bearish se RSI(25) < 45. Non è una classica soglia ipercomprato/ipervenduto usata per inversione: il segno del filtro segue la direzione del momentum.
- MACD bullish su crossunder della linea signal; bearish su crossover (componente disattivata di default).
- Stochastic bullish su crossunder K/D con K > 80; bearish su crossover con K < 20 (disattivato? no: componente attiva di default). È una combinazione di incrocio e zona estrema.
- Bollinger bullish close > upper band; bearish close < lower band (disattivato).
- SuperTrend bullish se `tpSTDir == -1`, bearish se `tpSTDir == 1`.
- CCI bullish > +100; bearish < -100.
- EMA bullish su crossunder EMA12/EMA26, bearish su crossover (disattivato).
- Price Action bullish se close > close[5], bearish se close < close[5]. È un confronto di close, non breakout di massimo/minimo.

Il segnale richiede count direzionale ≥5, count direzionale maggiore del count opposto, time filter opzionale, VWAP filter opzionale e MT filter. Con `excludeAnomalousTPFromMTFilter=true`, TP bullish sotto EMA750 e TP bearish sopra EMA750 bypassano il MT Candles Master Filter. TP bull/ bear sono mutuamente esclusivi nel codice perché il bear richiede `not tpBullSignal`.

**Conseguenza:** il TP proprietario non è una misura generica di target price. È un consenso di condizioni oscillator/momentum/trend, fortemente correlato e asimmetrico nelle direzioni. In configurazione default, la soglia cinque equivale a un quorum completo delle cinque componenti attive, non a cinque fonti indipendenti. Le labels TP1/TP2 sono contatori consecutivi per direzione e si azzerano al segnale opposto; non indicano target R multipli.



## 21. K-Candle/Boost, PD levels, master filters e alert contract

### 21.1 K-Candle engulfing

Il pattern bullish richiede candela precedente bearish e corrente bullish, con open corrente ≤ close precedente e close corrente ≥ open precedente. Bearish è speculare. La validità aggiunge close sopra EMA KCandle per bullish e sotto per bearish. Non è un engulfing wick-to-wick completo: la regola confronta open/close (body engulfing). Le linee/zone golden sono costruite sul range high-low della candela segnale, con midline al 50% e livelli percentuali configurabili; sono livelli grafici derivati dal pattern, non un FVG né un OB. Il segnale filtrato richiede time window, VWAP se attivo, MT Candles, SuperTrend e ATR Mode. Il disegno delle linee è condizionato anche da Sweep Master e BPR Master.

### 21.2 Previous Day levels

PDC/PDH/PDL sono acquisiti con `request.security` su D usando `close[1]`, `high[1]`, `low[1]` e `lookahead_on`: l'uso della barra giornaliera precedente è intenzionale per pubblicare livelli già chiusi, non il massimo/minimo della giornata corrente. Gli alert touch verificano intersezione del range OHLC con ciascun livello e sono emessi `once_per_bar`, non `once_per_bar_close`. Vanno mantenuti separati da close-confirmed break/reclaim e con timestamp di sessione/giorno sorgente.

### 21.3 Master filter e composizione

- `passesVolScoreFilter()`: passa se il filtro è disattivo oppure ATR Volatility Score ≥ soglia.
- `passesSweepMasterFilter()`: passa se disattivo oppure esiste un lastSweepBar entro N barre.
- `passesBPRMasterFilter()`: passa se disattivo oppure il range corrente interseca almeno una BPR attiva; se display EMA filter attivo, la close deve anche essere dalla parte EMA coerente con tipo BPR. Il filtro può usare BPR anche quando la sua box è resa invisibile dalla regola di visualizzazione.
- `passesMTCandleMasterFilter(direction)`: usa il consenso booleano della tabella MT Candles.
- `passesSTMasterFilter(direction)`: passa se disattivo, se linea SuperTrend non disponibile, oppure close è dal lato direzionale della linea.
- `passesAllMasterFilters()` compone il set di filtri per le modalità che non li ereditano da una funzione specifica; non tutte le famiglie chiamano esattamente lo stesso insieme. Le condizioni sono distribuite nei singoli call site.

Conseguenza architetturale: non esiste un unico filtro globale universalmente applicato a tutti i segnali. Due eventi visualmente simili possono essere generati con insiemi di filtri diversi. La futura matrice eventi deve conservare il filter mask per ogni segnale, invece di attribuire a TrendSurfer una singola policy comune.

### 21.4 Famiglie alert

Il sorgente usa sia `alertcondition()` (condizioni statiche selezionabili dall'utente) sia chiamate `alert()` con messaggi dinamici. Le famiglie includono: PD level touch; Up/Down volume triangle; volume strength; K-Candle; Master Trend e rejection; session external/midline rejection; EMA750 rejection; Butterworth/VIDYA rejection; liquidity sweep; ATR volatility score; BPR In/Out; TP normale/anomalo; OB rejection; trade lifecycle (entry, partial, TP, SL, BE, trailing, exit).

Le frequenze non sono uniformi:
- molti alert di segnale sono `alert.freq_once_per_bar_close`;
- PD touch e alcune entry del Trade Manager sono `alert.freq_once_per_bar`;
- gli alert di lifecycle dipendono dai rami e dal tipo di evento.

Non trattare un alert come evento confermato a close senza controllare la sua frequenza e il call site. Inoltre, quando lo stesso evento è esposto sia tramite alertcondition sia tramite alert(), una configurazione utente che abilita entrambi può produrre notifiche duplicate. Per l'adapter MIE servono event_id, source detector, event_time, available_at, confirmed/provisional, filter mask, alert policy e deduplication key. Gli alert originali non sono un contratto di esecuzione ordini.

## 22. Rilievi aggiuntivi K-Candle / Alert / livelli

- **TS-G23 — TP component count:** otto componenti potenziali, cinque attive di default; `minTPConfirmations=5` richiede il quorum completo di default, non cinque evidenze indipendenti. (Correzione della precedente sintesi generica.)
- **TS-G24 — TP labels non sono target R:** TP1/TP2 sono contatori consecutivi per direzione, azzerati al segnale opposto.
- **TS-G25 — K-Candle body engulfing:** confronta open/close delle due candele e aggiunge filtro EMA; non richiede engulfing completo dei wick.
- **TS-G26 — PD touch alert intrabar:** i touch PDH/PDL/PDC usano range OHLC e `once_per_bar`, non close confermata.
- **TS-G27 — Filter masks differenti:** ogni famiglia applica un sottoinsieme diverso di master filters; non esiste un singolo filtro globale uniforme.
- **TS-G28 — Alert duplication/timing:** alertcondition e alert() coesistono; frequenze per-bar e per-bar-close differiscono e possono duplicare notifiche.



## 23. Entry-mode router e session LTF

### 23.1 Entry modes

Il Trade Manager non riceve un singolo segnale fisso: `entrySignalModeSW` seleziona tra Master Trend Signals, MT Line Rejection, MT Line First Touch, Order Block Rejection, VIDYA Rejection, Butterworth Rejection, Session External Rejection, Session Midline Rejection, EMA750 Rejection, Anomalous TP Signals, Anomalous TP Line Rejection, Anomalous TP Line First Touch, SuperTrend, First MT Candle, First Stochastic Candle, BPR Out e, come fallback, Liquidity Sweep.

La selezione avviene tramite catena condizionale: una sola modalità è valutata come trigger primario per ciascuna direzione. I filtri non sono uniformi: alcune modalità incorporano i master filters nel proprio detector, altre li applicano con `passesAllMasterFilters()`, altre ancora ereditano soltanto una parte. Perciò l'entry mode e il filter mask devono essere registrati separatamente.

**Anomalous TP Signals:** la mappatura è intenzionalmente incrociata nel router: ingresso long è attivato da `tpBearAnomaly`, ingresso short da `tpBullAnomaly`, entrambi con master filters della direzione di ingresso. Non scambiare la direzione del marker TP anomalo con quella dell'eventuale entry candidate. L'Anomalous TP Line Rejection/First Touch sono invece eventi distinti calcolati sulle linee create da quei marker.

**First Stochastic Candle:** scatta quando Stochastic K passa sopra 52 o sotto 48 rispetto alla barra precedente; non è un cross K/D. **First MT Candle:** è la prima barra in cui la tabella MT passa da non-bull a bull o da non-bear a bear. Questi eventi di transizione non sono equivalenti al Master Trend Signal, che richiede il proprio set completo di condizioni.

**MT Line First Touch:** il commento dichiara che non richiede conferma a chiusura; l'intersezione OHLC può avvenire intrabar. La linea può essere marcata touchedForEntry e non riutilizzabile quando overlap trades è disattivato. Il prezzo d'ingresso simulato è il livello della linea, non necessariamente un fill verificato dal percorso intrabar.

### 23.2 Session lower-timeframe reconstruction

Su timeframe intraday fino a H1, quando il grafico è sopra M1, il sorgente usa `request.security_lower_tf` a 1 minuto per ricostruire high/low delle finestre Tokyo/London/New York. La barra del grafico appartiene alla sessione se si sovrappone temporalmente alla finestra, non soltanto se la sua apertura cade al suo interno. Se gli intrabar sono disponibili ma nessun minuto ricade nella finestra, la funzione restituisce `na`; se i dati intrabar non sono disponibili, ricade sul range della barra grafico. Questo fallback rende la precisione del range dipendente dalla copertura intrabar.

Le estensioni delle linee sono convertite da minuti configurati a numero di barre sul timeframe corrente. I livelli definitivi restano quindi soggetti a granularità e disponibilità del feed lower timeframe. Non replicare con un semplice confronto dell'orario di apertura barra.

## 24. Rilievi entry/session

- **TS-G29 — Entry mode è un router discreto:** numerose famiglie sono selezionabili, con filtri diversi; registrare modalità e filter mask per ogni proposta.
- **TS-G30 — Anomalous TP direction mapping:** entry long da tpBearAnomaly e short da tpBullAnomaly; separare direzione del marker e direzione del setup.
- **TS-G31 — First Stochastic/MT Candle sono transizioni:** K threshold 52/48 e cambio stato MT, non segnali equivalenti ai rispettivi indicatori completi.
- **TS-G32 — MT Line First Touch intrabar:** nessuna conferma close; livello teorico di ingresso non prova fill eseguibile.
- **TS-G33 — Session range dipende da LTF data:** usa intrabar 1m sopra M1 fino a H1, con fallback OHLC del timeframe chart se i dati non sono disponibili.
- **TS-G34 — Session overlap semantics:** appartenenza per sovrapposizione temporale della barra con finestra, non solo per bar open.



## 25. Input operativi e configurazione predefinita — profilo sorgente

Questa sezione distingue il comportamento effettivo dalla configurazione iniziale. Gli input sono numerosi e comprendono molte opzioni solo visuali; qui sono registrati i default che cambiano in modo sostanziale l'interpretazione degli eventi e la futura replica.

### 25.1 Timezone e filtri globali

- useUTC = true; utcOffset = +1. L'offset è fisso e non segue automaticamente il DST.
- I tre filtri orari sono tutti abilitati di default: 06:00–14:00, 14:00–22:00 e 22:00–06:00 nel timezone selezionato. Sono filtri di ammissibilità dei segnali, distinti dalle tre finestre di session range Tokyo/London/New York di 15 minuti.
- EMA750 Master Filter attivo; MT Candles Master Filter attivo. VWAP, Butterworth, BPR, Sweep, SuperTrend e Volatility Score Master Filter disattivi di default. Il filtro direzionale EMA750 del detector sweep è invece attivo.
- Volatility Score: ATR period 14, ATR MA base period 5, sensitivity 2.0; soglia minima 40 quando il relativo master filter viene attivato. La lunghezza della media ATR è adattata a scatti al timeframe.
- ATR Mode disattivato; multiplier 5 se attivato.

### 25.2 Sweep e BPR

- Liquidity Sweep abilitato; swingLenSweep_TS = 5 barre a sinistra/destra; sweepLookback_TS = 1; filtro EMA750 attivo; filtro VWAP disattivo.
- BPR visibile/abilitato; timeframe vuoto significa timeframe del grafico; mitigazione Close e 100%; filtro di visualizzazione EMA750 attivo; HTF BPR attivo con timeframe 15 minuti e massimo 10 box. Il BPR Master Filter globale è invece disattivato.
- La visualizzazione BPR e la sua ammissibilità come filtro segnali sono quindi due controlli distinti. Il filtro EMA di display non equivale al BPR Master Filter.

### 25.3 TP consensus

Il sistema TP è attivo di default, applica il filtro temporale e non applica il filtro VWAP. Le cinque componenti attive sono RSI, Stochastic, SuperTrend, CCI e Price Action; MACD, Bollinger Bands ed EMA sono disattivate. minTPConfirmations = 5: nella configurazione predefinita il quorum richiede quindi tutte e cinque le componenti abilitate. Non sono cinque evidenze indipendenti e non sono una probabilità.

Parametri chiave: RSI 25 con soglie 55/45; MACD 12/26/9 (disattivo); Stochastic 14/3 con smoothing 3; Bollinger 20×2 (disattivo); SuperTrend ATR 10 e moltiplicatore 3; CCI 20 con soglie +100/-100; EMA 12/26 (disattiva); price-action lookback 5. TP anomali sono esclusi dal MT Candles Master Filter per default.

### 25.4 Trade Manager: default e semantica

- showSweepRR = false; entrySignalModeSW = Master Trend Signals; tpModeSW = RR Fisso.
- slModeSW = Percent; stopLossPctSW = 0.1% (Wick Buffer non è il default); stopLossPipsSW = 20 e rrSlPips_SW = 50 sono parametri alternativi non attivi in questa modalità.
- rrRatio_SW = 3.0; BE disattivato (soglia 1R); trailing disattivato (start 2R, step 500 pips); partial close disattivato (default modalità Fixed RR, 1R, 50% se attivato).
- Overlap trades disattivato; limite 10 se abilitato.

Questi valori non rappresentano una configurazione validata né raccomandata. Sono default di visualizzazione/simulazione del sorgente. L'entrySignalMode seleziona una sola famiglia di trigger per la simulazione; non rappresenta il Router adattivo della futura Market Intelligence. Il Trade Manager non è un broker execution engine.

### 25.5 Distinzione obbligatoria tra quattro livelli

1. **Detector enabled:** il calcolo/evento può essere generato.
2. **Display enabled:** l'elemento viene disegnato o mostrato.
3. **Master filter enabled:** l'evento può essere bloccato/ammesso da un filtro trasversale.
4. **Entry mode selected:** il trigger è scelto per la simulazione del Trade Manager.

Non sono sinonimi. Ad esempio BPR è visibile e calcolato, ma il BPR Master Filter è disattivato; sweep detector e filtro EMA interno sono attivi, mentre Sweep Master Filter è disattivato; numerosi segnali possono essere visualizzati anche se non sono il trigger selezionato dal Trade Manager.



## 26. Previous Day Levels, triangle signals e Volume Strength

### 26.1 PDH/PDL/PDC

I livelli previous day sono ottenuti con tre chiamate daily a request.security per close[1], high[1] e low[1], con lookahead_on; il valore viene copiato nelle variabili persistenti quando timeframe.change("D") rileva il nuovo giorno. L'uso dell'indice [1] rende il dato riferito alla candela daily precedente e non al massimo/minimo della daily corrente. Il confine del giorno segue il calendario/timezone del simbolo e del feed TradingView, non necessariamente il giorno UTC del sistema MIE.

Il touch è definito come intersezione del range della barra con il livello: high >= level e low <= level. Il controllo può essere vero intrabar. Nonostante il tooltip dica alert "bar close", le chiamate alert usano alert.freq_once_per_bar, non once_per_bar_close: l'avviso può essere emesso alla prima occorrenza intrabar. L'alert è filtrato da isInTimeRange().

### 26.2 Triangle signals

I triangoli derivano dalla variazione di colore di una catena IIR custom (sei stadi) e dal filtro Butterworth. Il colore del filtro è verde quando il valore filtrato sale, rosso quando scende, blu quando resta invariato; colorChange è il cambio di stato rispetto alla barra precedente. Up richiede il cambio verso verde, longRange, candela rialzista, close sopra EMA750, volumeScaled > 5, time filter e volume filter; Down è speculare.

longRange richiede close >= EMA750, close > EMA25 e Stochastic K > 50, oltre al limite ATR Mode se attivo. shortRange richiede close <= EMA750, close < EMA25 e Stochastic K < 50. I master filters aggiuntivi sono applicati singolarmente (VWAP, EMA750, Butterworth, Volatility Score, Sweep, BPR, ATR Mode, MT Candles, SuperTrend). Il volumeScaled è round(volume / SMA(volume,20) × 5), clamp 1–10. Non è volume direzionale aggressore né flusso istituzionale.

Gli input volume filter per i triangoli sono separati da quelli Volume Strength: modalità Singolo o Range; default Range 6–10, ma il segnale richiede comunque volumeScaled > 5. Soglie e gate non vanno fusi con il punteggio Volume Strength.

### 26.3 Volume Strength 1–10

È un sottosistema indipendente dai triangoli. Per ogni barra calcola un valore relativo da volume/SMA(volume, vsVolumeMAPeriod) × 5, con periodo default 20 e clamp 1–10. Le label hanno filtro Range default 7–10, filtro EMA attivo con EMA750 e possono essere nascoste sulle barre con triangolo. Il sottosistema classifica la forza relativa del volume della barra, non la direzione dell'aggressore. La direzione visualizzata dipende dal rapporto prezzo/EMA, non da bid/ask trade classification.

Il volume è quello esposto dal feed TradingView: per CFD può essere tick volume. Nessun dato di questo blocco autorizza a chiamarlo volume centralizzato o order flow.

## 27. Rilievi PD/volume/triangle

- **TS-G39 — PD alert frequency mismatch:** tooltip descrive touch a bar close, ma alert.freq_once_per_bar consente emissione intrabar.
- **TS-G40 — Daily boundary provider-specific:** PDH/PDL/PDC derivano dalla daily precedente del simbolo/feed; il confine giornaliero non è automaticamente UTC o quello del broker MT5.
- **TS-G41 — Triangle volume and Volume Strength are separate:** periodi/filtri e semantiche distinte; non unificare i due score.
- **TS-G42 — Volume direction is inferred:** Volume Strength usa EMA per assegnare contesto long/short, non aggressor-side volume.
- **TS-G43 — Triangle trigger is a filter chain:** cambio colore IIR/Butterworth + range EMA/Stochastic + candle direction + volume threshold + master filter mask; non è un semplice crossover.



## 28. Alert catalogue e last-signal table

### 28.1 Famiglie di alert individuate

Il blocco alert espone famiglie separate, molte con entrambe le forme Pine alertcondition e alert():

- Up/Down Triangle: alert() a once_per_bar_close;
- Volume Strength 1–10: alertcondition + alert() a once_per_bar_close;
- KCandle bullish/bearish: alertcondition + alert() a once_per_bar_close;
- Master Trend bullish/bearish e Master Trend rejection: alertcondition + alert() a once_per_bar_close;
- Order Block bullish/bearish rejection: alertcondition + alert() a once_per_bar_close;
- TP bullish/bearish: alertcondition + alert() a once_per_bar_close;
- Session External Rejection e Session Midline Rejection: alertcondition + alert() a once_per_bar_close;
- EMA750, Butterworth e VIDYA rejection: alertcondition + alert() a once_per_bar_close;
- Liquidity Sweep bullish/bearish: alertcondition + alert() a once_per_bar_close;
- ATR Volatility Score: alertcondition + alert() a once_per_bar_close;
- BPR In/Out: alertcondition + alert() a once_per_bar_close;
- PDH/PDL/PDC touch: alert() dinamico, once_per_bar (vedi TS-G39);
- Trade Manager entry, partial, TP/SL, BE e trailing: alert() dinamici, con frequenze dipendenti dal ramo; entry usa once_per_bar e diversi esiti usano once_per_bar o once_per_bar_close secondo il call site.

Per molte famiglie l'utente può configurare contemporaneamente l'alertcondition e l'alert() dinamico sullo stesso evento. Se crea entrambi gli alert TradingView, può ricevere notifiche duplicate. Il sistema MIE non deve replicare questa ambiguità: un singolo evento canonico può avere più canali di delivery, ma una sola event identity e deduplication key.

### 28.2 Condizioni e frequenze non uniformi

Non tutte le famiglie hanno lo stesso time gate e lo stesso filtro. Alcuni alert incorporano isInTimeRange nella condizione, altri ereditano filtri già applicati dal detector, altri sono legati a eventi Trade Manager. Le frequenze once_per_bar e once_per_bar_close non sono intercambiabili. Un evento intrabar può cambiare prima della chiusura; un alert a close è più stabile ma non retrodata la disponibilità.

L'alert PD touch è il caso più evidente di mismatch documentazione/codice. Anche i segnali MT Line First Touch e alcune entry mode possono essere intrabar, mentre il testo di alert e il prezzo simulato non equivalgono a un fill verificato.

### 28.3 Last Signal Table

La tabella Last Signal aggiorna i tre slot soltanto quando barstate.isconfirmed. Nel blocco osservato registra Master Trend bullish/bearish, TP bullish/bearish e triangoli Up/Down; non è un registro completo di tutti i detector (ad esempio non equivale a un event ledger di OB, sweep, session rejection, BPR e tutte le modalità Trade Manager). La tabella è una vista UI sintetica e non può essere usata come unica fonte storica degli eventi.

### 28.4 Contratto alert per il MIE

Ogni alert deve essere prodotto a partire da un evento canonico con event_id, source detector, strumento/timeframe, event_time, available_at, stato provisional/confirmed, direzione, filter mask, condizioni, priorità e policy di deduplica. I canali push/email/desktop non devono cambiare la semantica dell'evento. I messaggi dinamici devono essere output di presentazione, non la fonte primaria per ricostruire l'evento.

## 29. Rilievi alert e reporting

- **TS-G44 — Duplicate delivery paths:** molte condizioni sono esposte sia con alertcondition sia con alert(); abilitare entrambi può duplicare notifiche.
- **TS-G45 — Frequency heterogeneity:** once_per_bar e once_per_bar_close convivono; i detector non condividono un contratto temporale uniforme.
- **TS-G46 — Filter heterogeneity:** alcune condizioni alert hanno time filter esplicito, altre si basano su gate interni del detector o del Trade Manager.
- **TS-G47 — Last Signal is not an event ledger:** tabella aggiornata a barra confermata e solo per un sottoinsieme di segnali.
- **TS-G48 — Dynamic Trade Manager alerts:** entry/partial/exit sono messaggi di simulazione con prezzi teorici e frequenze per ramo; non sono conferme di esecuzione broker.



## 30. Inventario input — copertura e gruppi

L'estrazione del blocco TrendSurfer Pro 8.6 dal PDF restituisce **268 dichiarazioni input univoche** prima delle funzioni. Tipi: 123 bool, 58 color, 44 int, 20 float, 15 string, 6 session e 2 timeframe. Il conteggio è sul testo Pine estratto dalla fonte PDF; non è una verifica di compilazione TradingView. L'inventario è suddiviso per blocchi contigui del sorgente:

| Range indice | Gruppo | N. input | Variabili / perimetro |
|---:|---|---:|---|
| 1–2 | Timezone | 2 | useUTC, utcOffset |
| 3–21 | Global Signals Filters, Volatility Score, ATR Mode | 19 | clean/mobile, VWAP/EMA/Butterworth/BPR/MT/sweep/SuperTrend master filters, ATR score e bande |
| 22–55 | Trade Manager System | 34 | entry mode, TP/SL mode, RR, BE, trailing, partial, overlap, statistiche, alert e Telegram options |
| 56–62 | Liquidity Sweep | 7 | enable, linee, lookback, swing length, EMA/VIDYA/VWAP filters |
| 63–89 | BPR/HTF BPR | 27 | timeframe, mitigazione, EMA display, HTF, quantità box e colori/label |
| 90–100 | Triangle Signals | 11 | up/down, smoothing, volume filter, label cap e VWAP proximity |
| 101–117 | Volume Strength | 17 | volume MA, label, range/single filter, EMA, colori e cap |
| 118–136 | Order Blocks | 19 | z-score, impulse lookback, zone, overlap, age, rejection ed EMA |
| 137–142 | Butterworth | 6 | enable, display, rejection, EMA filter e stile |
| 143–149 | VIDYA | 7 | display, rejection, EMA filter e stile |
| 150–161 | K-Candle/Boost | 12 | EMA, estensioni, golden area, linee e colori |
| 162–173 | Time Filters | 12 | tre session windows e relativi background |
| 174–184 | VWAP display / Previous Day Levels | 11 | VWAP candles e livelli PDH/PDL/PDC/alert |
| 185–199 | Master Trend / Dashboard | 15 | colori/linea, rejection, tabelle, Best MT Hour, Last Signal |
| 200–219 | Session Engine | 20 | Tokyo/London/NY windows, range, estensioni, linee e rejection |
| 220–241 | TP System / Chart Customization | 22 | TP enable/filters/labels/lines, EMA750, VWAP e MT bar colors |
| 242–268 | Alerts Settings | 27 | alert toggle per famiglie di segnali |

Il conteggio non significa che ogni input sia un parametro di calcolo. Gli input colore, label, linee, dimensioni, trasparenza e dashboard sono presentazione; toggle come show/enable possono invece governare anche il calcolo o il lifecycle e vanno controllati nei call site. Non classificare un input soltanto dal suo nome.

Per il porting, la matrice deve associare ogni input a: default, range/enum, call site, funzione influenzata, effetto su calcolo/stato/display/alert, dipendenze, eventuale duplicazione con altri input e se è necessario conservarlo nel contratto adapter. I parametri hardcoded (Butterworth length/poles, VIDYA length/momentum, TP component switches/thresholds, ecc.) vanno registrati separatamente dagli input utente.



## 31. Telegram JSON wrapper e confine di delivery

Il Trade Manager può formattare i messaggi tramite tgWrap(). Il messaggio contiene ticker, timeframe e testo dell'evento; quando tgJsonSW è attivo, il wrapper produce un JSON con chat_id e text usando tgChatId. Il sorgente commenta che il bot token non deve essere inserito nell'input: viene configurato soltanto nell'URL webhook di TradingView che punta all'API Telegram sendMessage.

Pine non effettua direttamente una chiamata HTTP a Telegram. Produce il payload dell'alert; la consegna dipende dalla configurazione esterna dell'alert/webhook in TradingView e dai permessi del bot. tgChatId è un identificativo di destinazione, non un token; non va comunque committato un valore personale reale in repository/config pubblica. Il bot token è una credenziale segreta e non deve mai essere inserito in codice, input Pine, messaggi o log.

Il wrapper sostituisce backslash e doppi apici con slash/apostrofo, ma non costituisce un encoder JSON generale per tutti i caratteri di controllo Unicode/newline. Un adapter MIE dovrebbe serializzare JSON con libreria affidabile e tenere segreti in un secret store, non costruire JSON tramite concatenazione di stringhe.

**Requisito MIE:** separare evento, payload e delivery provider; mantenere canali opzionali (desktop/email/Telegram) indipendenti dalla logica analitica. Nessun invio deve avvenire senza configurazione e consenso esplicito. La delivery non deve essere confusa con esecuzione broker.

## 32. Rilievi Telegram/webhook

- **TS-G51 — Telegram is external webhook delivery:** Pine costruisce il payload, ma non invia HTTP direttamente; dipende da alert/webhook TradingView.
- **TS-G52 — Secret separation:** bot token deve restare nell'URL webhook protetto, mai nel sorgente o nei messaggi; chat_id non è token ma è comunque dato di configurazione da non pubblicare.
- **TS-G53 — JSON escaping is partial:** tgWrap sostituisce solo backslash e doppi apici; non è un encoder JSON robusto per ogni carattere di controllo. Il MIE deve usare serializer standard e secret store.



## 33. Trade Manager — costruzione effettiva di entry, SL e TP

La catena sw_entryBull/sw_entryBear sceglie un solo trigger in base a entrySignalModeSW. Le modalità MT Line First Touch e Anomalous TP Line First Touch usano il prezzo della linea come entry teorica; tutte le altre modalità usano close della barra del segnale. La simulazione viene aperta soltanto se showSweepRR è true e il limite overlap/sessione lo consente. Quindi showSweepRR non è un semplice toggle grafico: abilita il ramo di apertura e gestione delle posizioni simulate.

### 33.1 Stop distance

- Percent: distanza = entry × stopLossPctSW / 100 (default 0.1%).
- Pips: distanza = stopLossPipsSW × pipSize (default alternativo 20 pips).
- Wick Buffer: long usa max(entry − low, pipSize) + rrSlPips_SW×pipSize; short usa max(high − entry, pipSize) + buffer. Default buffer 50 pips.

Il pipSize è syminfo.mintick × 10 per forex e syminfo.mintick per gli altri strumenti. Questa convenzione può divergere tra CFD, metalli, indici e specifiche broker; non è un'unità universale. In Percent mode il default 0.1% produce distanza diversa in termini di punti/pips a seconda del prezzo dello strumento.

### 33.2 Take profit

- RR Fisso: entry ± SL distance × rrRatio_SW (default 3R).
- Swing Mode: long usa previous swing high disponibile se sopra entry; short previous swing low se sotto entry; se non esiste un livello valido, fallback a RR fisso.
- First Grey/Yellow Candle e 1st–5th TP Signal: non hanno un prezzo TP predefinito; la posizione attende l'evento di uscita. SL/BE/trailing possono restare attivi nel frattempo.

I nomi TP1–TP5 sono contatori di eventi normali per direzione, non livelli di target in R. Gli anomalous TP sono ignorati nelle modalità TP event.

### 33.3 Gate di apertura e limiti

Il Trade Manager usa una sola modalità di ingresso per volta. Con overlap disattivato consente zero o un trade aperto nel proprio conteggio; con overlap attivo applica overlapLimit_SW. Il controllo viene ricalcolato dopo l'apertura long prima di valutare l'apertura short, per applicare il limite anche sulla stessa barra. I trade fuori dai time filter sono conteggiati separatamente e non confluiscono nelle statistiche aggregate standard.

**Requisiti MIE:** entry candidate e fill model separati; unità tick/pip/point specifiche per strumento e broker; SL/TP calcolati con configurazione versionata; target swing con provenance/time; evento TP con event_id; capacità su posizioni + pending; simulazione OHLC e costi dichiarati. Il default Pine non è un modello di rischio da adottare.

## 34. Rilievo Trade Manager — gating e unità

- **TS-G54 — showSweepRR è execution-simulation gate:** il ramo che apre/gestisce i trade simulati è condizionato da showSweepRR; non è soltanto display. Default false.
- **TS-G55 — Entry price dipende dal trigger:** close per la maggior parte delle modalità, prezzo linea teorico per First Touch. Nessun fill path verificato.
- **TS-G56 — SL unità dipende da syminfo:** Percent/Pips/Wick Buffer e pipSize diverso per forex/altro possono non coincidere con convenzioni del CFD/broker MT5.
- **TS-G57 — Swing TP provenance:** usa ultimo swing high/low memorizzato come TP se valido, altrimenti fallback RR; il livello e il suo available_at devono essere tracciati.



## 35. Parametri hardcoded e indicatori omonimi con semantica diversa

Oltre ai 268 input utente, il sorgente contiene parametri fissi che modificano i calcoli e non compaiono nel pannello input:

- **Master Trend Table:** RSI 14; EMA 4, EMA 5, EMA 21, SMA 50, EMA 55, EMA 89 e EMA 750. La tabella bull/bear richiede tutte le condizioni simultanee. EMA 89 e periodi sono hardcoded.
- **EMA di contesto:** EMA25, EMA125 ed EMA750 sono calcolate separatamente; non tutte hanno lo stesso ruolo. EMA125 è disponibile nel sorgente ma non costituisce da sola il Master Trend Table gate.
- **ATR Mode:** smootherATR = EMA(True Range, 750), upper/lower = EMA750 ± multiplier × smootherATR. Non è ATR(14) e non è il classico canale con ATR Wilder(14).
- **Butterworth:** length 20, poles 2, source close; il filtro di rejection ha EMA separata configurabile (default 5).
- **VIDYA:** length 10, momentum 20, ATR(200), band_distance 0.0, pivot_left_bars 3. Con distanza zero, upper/lower band coincidono con la linea VIDYA: i crossover sono di fatto rispetto alla VIDYA, non a bande con ampiezza positiva.
- **K-Candle bar state:** Stochastic calcolato con length 10 e smoothing 3; colori di transizione sopra 52/sotto 48 e zona gialla 47–53. È distinto dallo Stochastic TP (14, D3, smoothK3).
- **Volume per triangoli:** SMA volume 20 e volumeScaled = volume/SMA×5, clamp 1–10. La soglia >5 è parte della formula segnale oltre al filtro configurabile.
- **TP:** le attivazioni delle otto famiglie sono hardcoded: RSI, Stochastic, SuperTrend, CCI e Price Action attive; MACD, Bollinger ed EMA disattive. Il quorum è hardcoded a 5, come i periodi/soglie indicati in sezione 25.
- **VWAP:** ta.vwap(hl2), con semantica ancorata al feed/timeframe TradingView; non assumere equivalenza con un VWAP MT5 senza verificare sessione e volume.

**Rischio di omonimia:** TrendSurfer contiene più calcoli chiamati ATR/Stochastic/SuperTrend e più filtri EMA con parametri diversi. Il futuro adapter deve assegnare ID distinti a ciascuna formula/istanza (es. atr_volatility_score, atr_mode_smoother, vidya_atr200, tp_stoch14, candle_stoch10, tp_supertrend3x10, master_supertrend_input) e non unificare solo perché condividono un nome colloquiale.

## 36. Rilievi parametri hardcoded

- **TS-G58 — ATR Mode non usa ATR(14):** EMA del True Range su 750 barre, attorno a EMA750.
- **TS-G59 — VIDYA bands collapse:** band_distance hardcoded 0.0 rende upper/lower band coincidenti con VIDYA.
- **TS-G60 — Stochastic instances differ:** K-Candle 10/3 vs TP Stochastic 14/3/3; non sono la stessa feature.
- **TS-G61 — Multiple trend/volatility instances:** Master Trend, TP SuperTrend, SuperTrend master filter, EMA750/EMA125/EMA25 e ATR score usano formule/periodi distinti; deduplicare solo dopo confronto matematico, non per nome.



## 37. BPR — pairing, stato delle zone e dipendenze dai parametri

### 37.1 Pairing effettivo: manca il vincolo di direzione opposta

La descrizione input di `enableBPR` parla di sovrapposizione tra un FVG rialzista e uno ribassista. Nel loop `processBPRDetection()`, però, ogni nuovo FVG viene confrontato con tutti gli elementi in `bpr_arrFVDD` usando soltanto le quattro condizioni geometriche c1–c4. Non viene verificato `bpr_fd.Type != oldfd.Type` né un requisito equivalente. Quindi il codice può creare una BPR anche da due FVG della stessa direzione, se le zone si sovrappongono. È uno scostamento concreto tra tooltip e implementazione, non una questione interpretativa.

Il loop non interrompe la scansione dopo la prima corrispondenza: un nuovo FVG può generare più BPR con FVG precedenti diversi. Gli FVG sorgente non vengono consumati al pairing; possono partecipare a pairing successivi finché non sono rimossi dal controllo di mitigazione. Il sistema può dunque produrre più zone derivate dalla stessa evidenza FVG. L'adapter dovrà conservare source_fvg_ids e la relazione di dipendenza, senza contare ogni BPR come evidenza indipendente.

### 37.2 BPR e filtro EMA

`enableBPREMADisplayFilter` decide se i box BPR sono visibili: bullish se close > EMA configurata, bearish se close < EMA. Il codice inserisce comunque la BPR nelle strutture dati anche quando il filtro EMA ne rende trasparenti box/label. Il BPR Master Filter interroga le BPR attive e non usa il filtro di display. Pertanto una BPR invisibile può comunque qualificare un segnale quando `enableBPRMasterFilter` è attivo.

Il filtro display non è quindi un filtro di validità della zona né una condizione di creazione. `bprEMAPeriod` è configurabile e default 750; la EMA display non è necessariamente EMA750 Master Filter se l'utente cambia periodo.

### 37.3 Lifecycle e mitigazione

Le zone BPR attive sono memorizzate in array persistenti. A ogni update la box colorata viene estesa; la parte grigia che rappresenta il primo FVG fino alla conferma resta statica. La mitigazione usa Wick (low/high) oppure Close e una percentuale della profondità. Con il default 100%, la rimozione avviene quando la misura scelta oltrepassa il bordo opposto della zona; percentuali inferiori anticipano la rimozione al raggiungimento della soglia interna. La zona mitigata viene rimossa dagli array; se `showMitigatedBPR` è true, la box colorata viene congelata sul grafico, ma la zona non resta attiva per il filtro.

Gli FVG candidati al pairing hanno un lifecycle separato: vengono rimossi quando la stessa regola di mitigazione è raggiunta. Non è previsto un limite temporale esplicito di età per gli FVG candidati. Il limite `bprCount` riguarda le box BPR mostrate e non equivale a un limite esplicito del numero di FVG candidati.

### 37.4 HTF BPR e disponibilità temporale

Il detector HTF usa lo stesso `getBPRFvg()` tramite `request.security()` senza dichiarare esplicitamente `lookahead` o `gaps`. In storico il default Pine è lookahead_off; in realtime la candela HTF ancora aperta può aggiornare i valori prima della chiusura. Il gate `htf_bpr_open_ != htf_bpr_open_[1]` identifica il cambio della barra HTF, ma non rende automaticamente immutabili le informazioni calcolate sulla barra in corso. Per il MIE occorre distinguere HTF provisional dalla zona HTF confirmed e fissare available_at al close HTF quando si richiede conferma.

### 37.5 Parametri BPR da mappare

- enableBPR: abilita calcolo/pairing e display, non soltanto il disegno.
- bprTimeframe: timeframe sorgente; stringa vuota segue il chart.
- bprCount: limite box BPR, non limite dei candidati FVG.
- bprMitigationTypeWick: seleziona Wick vs Close.
- bprMitigationPct: profondità di mitigazione 1–100%, default 100.
- enableBPREMADisplayFilter/bprEMAPeriod: visibilità, non membership della zona né BPR Master Filter.
- enableHTFBPR/htfBPRTimeframe/htfBprCount: motore visivo HTF separato.

## 38. Rilievi BPR aggiuntivi

- **TS-G62 — Opposite-type check absent:** il pairing non controlla che i due FVG siano di direzione opposta, nonostante la descrizione BPR.
- **TS-G63 — Multi-pair and source reuse:** un nuovo FVG può creare più BPR nella stessa scansione e gli FVG sorgente possono essere riutilizzati; deduplicare per source IDs.
- **TS-G64 — Display EMA is not validity:** BPR invisibili per filtro EMA restano nelle strutture attive e possono qualificare il Master Filter.
- **TS-G65 — Candidate FVG lifecycle unbounded by age:** rimozione per mitigazione ma nessun expiry temporale esplicito; bprCount limita box BPR, non il pool candidati.
- **TS-G66 — HTF provisional state:** request.security senza lookahead esplicito; barra HTF realtime può mutare fino a close. Conservare provisional/confirmed e available_at.



## 39. Liquidity Sweep — mappatura input, pivot e interazione con il Trade Manager

### 39.1 Input e call site

- `enableLiqSweep` (true): abilita i due pattern di sweep, i marker/linee, l'input del Trade Manager `Liquidity Sweep` e gli alert sweep. Se disattivato, i relativi segnali non vengono prodotti.
- `sweepLookback_TS` (1, range 1–10): usato soltanto dal pattern di re-entry su più barre, che cerca una chiusura precedente oltre lo swing e una chiusura corrente di rientro.
- `swingLenSweep_TS` (5, range 1–50): destra/sinistra del pivot; determina il ritardo di conferma e l'origine storica del livello.
- `sweepEMAFilter_TS` (true): long solo sopra EMA750, short solo sotto.
- `sweepVIDYAFilter_TS` (false): long sopra VIDYA, short sotto.
- `sweepVWAPFilter_TS` (false): long sopra VWAP, short sotto.
- `showSweepLines_TS` (true): solo linea grafica; non abilita/disabilita il detector.

Il detector applica inoltre time filter, Volatility Score, BPR Master Filter, ATR Mode, MT Candles e SuperTrend Master Filter. Non applica direttamente VWAP/EMA750 Master Filter globali: usa i propri toggle sweepEMA/VIDYA/VWAP; quindi il filtro locale può restare attivo anche quando un master filter globale è disattivato.

### 39.2 Due pattern non equivalenti

1. **Sweep same-bar:** bearish se high supera l'ultimo swing high confermato e close torna sotto; bullish se low scende sotto l'ultimo swing low e close torna sopra.
2. **Re-entry multi-bar:** bearish se una delle chiusure precedenti entro `sweepLookback_TS` era sopra l'ultimo swing high e la close corrente rientra sotto; bullish speculare. Non richiede che la barra corrente ripassi con il wick oltre il livello: è una conferma di rientro dopo una precedente close esterna.

Il secondo pattern non è semplicemente un wick sweep più lungo: la condizione è basata su close precedente fuori livello e close corrente di rientro. L'adapter deve mantenere `same_bar_reclaim` e `delayed_close_reentry` come eventi distinti.

### 39.3 Pivot confirmation e causalità

`ta.pivothigh/low` usa `swingLenSweep_TS` barre a sinistra e a destra. Il livello è attribuito a `bar_index - swingLenSweep_TS`, ma diventa conoscibile soltanto sulla barra di conferma corrente. Le variabili last/previous pivot conservano sia il prezzo sia l'indice d'origine. I marker e le linee possono quindi essere disegnati sulla barra del segnale o retrodatati al pivot, ma `available_at` non può essere retrodatato.

### 39.4 Sweep Master Filter

`lastSweepBar` viene aggiornato solo quando `bullSweep_TS` o `bearSweep_TS` finali sono veri, dopo i filtri locali e globali applicati dal detector. Non viene aggiornato da un pattern grezzo che fallisce uno dei filtri. `passesSweepMasterFilter()` consente poi segnali nelle `sweepMasterFilterBars` successive (default 5). Il filtro globale può quindi significare, più precisamente, "entro N barre da un sweep qualificato dal set corrente di filtri", non entro N barre da qualsiasi breach/reclaim osservato.

Il segnale sweep non applica a sé stesso `passesSweepMasterFilter()`, evitando la dipendenza circolare. La condizione realtime può variare intrabar; gli alert dedicati sono configurati a bar close, ma lo stato del detector durante la barra non va considerato definitivo.

### 39.5 Swing Mode TP e provenienza del livello

Il Trade Manager usa `prevSHSweepTS`/`prevSLSweepTS` (il pivot precedente al più recente) come target in Swing Mode, non `lastSHSweepTS`/`lastSLSweepTS`. Se il pivot precedente non è sul lato utile dell'entry, il prezzo target ricade sul RR fisso. Tuttavia `tpBar` viene comunque assegnato al precedente pivot se esiste, anche quando il prezzo TP è il fallback RR; `swOpenTrade()` riceve quel prezzo TP e quell'indice per la linea Swing→TP. Ne può derivare una linea grafica che parte dalla barra di un vecchio pivot ma termina al prezzo fallback RR, creando un'associazione visiva fuorviante.

Questo non cambia il prezzo TP simulato, ma è un problema di provenance/presentazione. Per il MIE, un target swing deve contenere `target_source_level_id`, `target_price`, `target_origin_time`, `target_available_at` e `fallback_reason`; se si usa fallback RR non deve restare un riferimento grafico al pivot scartato.

## 40. Rilievi Sweep aggiuntivi

- **TS-G67 — Two distinct sweep patterns:** same-bar wick reclaim e delayed close re-entry sono condizioni diverse; conservarle come event_type distinti.
- **TS-G68 — Pivot origin vs availability:** pivot retrodatato di N barre ma confermato solo alla barra corrente; available_at causale.
- **TS-G69 — Sweep Master Filter qualified-only:** lastSweepBar si aggiorna dopo i filtri, non per ogni pattern grezzo; descrivere il gate come sweep qualificato.
- **TS-G70 — Local vs global filters:** i filtri locali EMA/VIDYA/VWAP sweep sono indipendenti da alcuni master filter globali; registrare entrambi.
- **TS-G71 — Swing TP origin mismatch on fallback:** target può ricadere su RR ma tpBar resta riferito al precedente pivot, con linea Swing→TP potenzialmente fuorviante.



## 41. Trade Manager — input-to-call-site map

| Input | Default | Effetto effettivo | Categoria |
|---|---:|---|---|
| showSweepRR | false | Abilita apertura/gestione trade simulati e disegni collegati. | Simulation gate + display |
| entrySignalModeSW | Master Trend Signals | Seleziona una sola famiglia trigger. | Routing |
| tpModeSW | RR Fisso | Seleziona target price o uscita a evento. | Exit model |
| slModeSW | Percent | Sceglie calcolo distanza stop. | Risk simulation |
| rrSlPips_SW | 50 | Buffer oltre wick in modalità Wick Buffer. | Risk parameter |
| stopLossPctSW | 0.1 | Distanza % da entry in Percent mode. | Risk parameter |
| stopLossPipsSW | 20 | Distanza fissa pip in Pips mode. | Risk parameter |
| rrRatio_SW | 3 | Moltiplicatore target RR e fallback Swing. | Exit parameter |
| enableBE_SW / beRatio_SW | false / 1R | Attiva spostamento SL a entry al raggiungimento del trigger R. | Stop management |
| enableTrailing_SW / trailStartRR_SW / trailStepPips_SW | false / 2R / 500 pips | Attiva trailing dopo soglia R, distanza fissa pip dal massimo/minimo favorevole. | Stop management |
| enablePartialSW | false | Attiva parziali simulati/contabili. | Position simulation |
| partialModeSW | At Fixed RR | Parziale a RR fisso o a ogni TP normale. | Position simulation |
| partialRRSW / partialPctSW | 1R / 50% | Soglia e quota di ciascun parziale. | Position simulation |
| overlapTrades_SW / overlapLimit_SW | false / 10 | Consente più trade contemporanei e imposta il limite. | Concurrency |
| showPipLabels_SW / showEntryLabel_SW / showPartialLabelSW | false / false / false | Mostra etichette di distanza, entry e partial. | Display |
| showLivePnL_SW | true | Aggiorna label P&L live su trade aperto. | Display |
| showSwingLine_SW / showRLinesSW | true / true | Disegna linea swing e linee R nel box. | Display |
| showSweepTable / sweepTableTextSize / showSweepSessStats | false / small / true | Tabella statistiche e breakdown per sessione. | Reporting UI |
| bestByPips_SW | true | Ordina sessioni per pips netti anziché win rate. | Reporting metric |
| alertSweepTPSL / entryAlertSW / tradeUpdateAlertSW | true / true / true | Abilita alert di uscita/partial, entry e nuovi multipli R. | Delivery |
| tgJsonSW / tgChatId | false / empty | Formatta payload JSON Telegram e destinatario; non esegue delivery. | Delivery config |

### 41.1 Call-site e comportamento non intuitivo

- `showSweepRR` è il gate del blocco `swOpenTrade`: se false, i segnali selezionati non aprono trade simulati e il motore di gestione non ha posizioni da aggiornare. Non è un semplice controllo di visibilità.
- `showLivePnL_SW`, `showSwingLine_SW`, `showRLinesSW`, `showPipLabels_SW` e gli altri `show...` sono in gran parte display; non confonderli con `enableBE_SW`, `enableTrailing_SW` o `enablePartialSW`, che cambiano lo stato simulato.
- `showSweepTable` mostra dati derivati dal Trade Manager, non un backtest indipendente. `bestByPips_SW` cambia soltanto il criterio di classifica della sessione migliore.
- `alertSweepTPSL`, `entryAlertSW` e `tradeUpdateAlertSW` sono controlli di delivery: non cambiano il trigger né il prezzo simulato.
- `tgJsonSW`/`tgChatId` cambiano il formato/destinazione del messaggio; il bot token rimane esterno nella configurazione webhook.

### 41.2 Timing degli ingressi e degli alert

La catena di selezione `sw_entryBull/sw_entryBear` non applica un `barstate.isconfirmed` globale. `swOpenTrade()` invia l'entry alert con `alert.freq_once_per_bar`, non `once_per_bar_close`. Un trigger che si manifesta durante la candela realtime può quindi generare notifica prima della chiusura; se il segnale si ritira prima del close, l'alert già inviato non viene annullato. Le variabili Pine possono essere soggette a rollback intrabar, ma la notifica esterna già consegnata resta. Il MIE deve separare candidate intrabar, candidate confermata e notifica già emessa.

Anche Trade Update usa high/low correnti per determinare il massimo R raggiunto e invia con `once_per_bar`: il messaggio significa che quel livello è stato toccato durante la barra, non che il prezzo vi abbia chiuso né che un fill sia stato eseguito. BE e trailing sono applicati dalla barra successiva, per evitare di inventare una sequenza intrabar tra trigger e stop.

## 42. Rilievi Trade Manager aggiuntivi

- **TS-G72 — Entry alert can be intrabar:** il ramo d'ingresso non impone close confirmation e alert è once_per_bar; notifica non revocabile se il trigger si ritira.
- **TS-G73 — R milestone is intrabar excursion:** Trade Update usa high/low della barra e once_per_bar; non equivale a close, fill o permanenza al multiplo R.
- **TS-G74 — UI toggles vs state toggles:** distinguere showSweepRR gate di simulazione, enableBE/trailing/partial di stato e show* puramente visuali.



## 43. TP System — formule, quorum e utilizzo downstream

### 43.1 Otto componenti hardcoded

Le componenti non sono input utente e sono fissate nel sorgente. Di default sono attive cinque famiglie:

| Componente | Bullish TP | Bearish TP | Default |
|---|---|---|---|
| RSI(25) | RSI > 55 | RSI < 45 | ON |
| MACD(12,26,9) | MACD crossunder signal | MACD crossover signal | OFF |
| Stochastic(14, K smooth 3, D 3) | K/D crossunder e K > 80 | K/D crossover e K < 20 | ON |
| Bollinger(20, 2σ) | close > upper | close < lower | OFF |
| SuperTrend(ATR10, factor3) | direzione ST = -1 | direzione ST = +1 | ON |
| CCI(20) | CCI > +100 | CCI < -100 | ON |
| EMA(12/26) | fast crossunder slow | fast crossover slow | OFF |
| Price Action(5) | close > close[5] | close < close[5] | ON |

Il conteggio somma le condizioni vere; `minTPConfirmations=5` e cinque componenti attive implicano che il default richiede il quorum completo delle cinque. Il quorum è hardcoded, non configurabile nel pannello. Le componenti condividono prezzo, momentum e trend e non sono prove statisticamente indipendenti.

### 43.2 Gate finale e precedenza direzionale

Oltre al quorum, il segnale richiede `tpBullCount > tpBearCount` o viceversa. Il time filter è attivo di default; il VWAP filter è disattivato. Il filtro MT Candle è applicato con una regola particolare: i TP anomali possono essere esclusi dal filtro MT (default true), per cui se il prezzo è sul lato anomalo dell'EMA750 il filtro MT può essere bypassato. Il TP non eredita automaticamente tutti i Master Filters globali: per esempio Sweep, BPR, Volatility Score, ATR Mode, Butterworth e SuperTrend Master Filter non sono tutti gate generali del TP. Il tooltip del SuperTrend Master Filter dichiara esplicitamente l'esclusione dei TP.

La costruzione di `tpBearSignal` include `not tpBullSignal`: se entrambi i conteggi raggiungessero il quorum sulla stessa barra, il ramo bullish ha precedenza e il bearish viene soppresso, anche se il conteggio bear fosse maggiore. In condizioni normali la mutua esclusione dovrebbe essere rara, ma è una precedenza asimmetrica da preservare o correggere consapevolmente.

### 43.3 Segnale, normalità e anomalia

Il segnale TP è classificato rispetto a EMA750:
- Bull TP normale se close >= EMA750; anomalo se close < EMA750.
- Bear TP normale se close <= EMA750; anomalo se close > EMA750.

Quindi l'anomalia è un TP che si manifesta contro il lato della EMA750. Le etichette/marker normali e anomali hanno presentazione differente, ma il contatore TP1/TP2... continua anche se le label sono nascoste. Il contatore della direzione opposta viene azzerato quando arriva un segnale dell'altra direzione.

### 43.4 Uso downstream: due semantiche diverse

- **Entry mode Anomalous TP Signals:** mapping contrarian incrociato: long da TP bearish anomalo e short da TP bullish anomalo, con `passesAllMasterFilters()` della direzione di entry.
- **TP event exit:** conta soltanto i TP normali post-entry nella direzione del trade. I TP anomali non incrementano il contatore usato per l'uscita 1st–5th TP Signal.

Il marker TP e l'eventuale proposta contrarian sono quindi entità differenti; anche un TP normale usato come uscita non è un target di prezzo fisso. Il sistema MIE deve produrre un evento `tp_signal` con direction, normal/anomalous, component mask e provenance; poi un adapter/consumer può interpretarlo come contesto, entry candidate o exit event in modo esplicito.

## 44. Rilievi TP System aggiuntivi

- **TS-G75 — Hardcoded component mask and quorum:** 5 componenti ON, 3 OFF, quorum 5; non configurabile da input e non indipendente.
- **TS-G76 — TP filter mask differs from global filters:** time/VWAP/MT Candle specifici; non eredita tutti i master filter. TP esclusi dal SuperTrend Master Filter.
- **TS-G77 — Bull precedence on dual quorum:** `not tpBullSignal` sopprime TP bearish se bullish già true sulla stessa barra.
- **TS-G78 — Normal/anomalous is EMA-side classification:** TP contro EMA750 è anomalo; mapping contrarian in entry e conteggio normale in exit sono consumer distinti.



## 45. Session Engine — call-site e semantica delle rejection

### 45.1 Toggle sessione e produzione dei livelli

Le funzioni `updateSessionLive()` vengono chiamate soltanto sotto i rispettivi toggle `showTokyoSession`, `showLondonSession` e `showNewYorkSession`. Questi input non sono puramente display: se disattivati, il relativo stato live non viene aggiornato, non viene creata la SessionLine definitiva e non esistono livelli da usare per Session External/Midline Rejection. La UI toggle è quindi anche un gate del dato metodologico.

Il motore calcola range sessionale solo su timeframe intraday fino a H1. Sopra M1 fino a H1 tenta ricostruzione da intrabar 1m; su M1 e sotto usa le barre del grafico. La barra chart è considerata attiva se si sovrappone temporalmente alla finestra. Quando gli intrabar sono disponibili ma nessun minuto ricade nella finestra, sessionBarHL restituisce na e non aggiorna il range; se i dati LTF non sono disponibili (array vuoto), usa high/low della barra chart come fallback. La copertura LTF deve essere registrata.

Le linee high/low/mid vengono estese di `extensionLength` minuti convertiti in barre sul timeframe corrente. Il valore è arrotondato, quindi la scadenza effettiva dipende dal timeframe e dalla granularità del grafico. Le sessioni configurate sono finestre di 15 minuti, non sessioni complete di mercato.

### 45.2 External Rejection

Per ogni SessionLine, `high_broken` diventa true quando una barra chiude sopra il session high; `low_broken` diventa true quando una barra chiude sotto il session low. Una volta impostati, i flag restano true per la vita della linea: non vengono azzerati se il prezzo rientra nel range. Entro la durata della linea, il bullish external rejection richiede che il low tocchi/attraversi il session high, ma il corpo resti interamente sopra il livello (`min(open,close) > sessionHigh`) e la geometria del wick sia coerente; il bearish è speculare sul session low.

È quindi una sequenza break-on-close → wick retest/hold oltre il livello. Il break può essere avvenuto su una barra precedente; il flag è persistente. Non è sufficiente un semplice tocco del livello e non è richiesto un nuovo close sopra/sotto nella barra di rejection.

### 45.3 Midline Rejection

La midline rejection non richiede il flag `high_broken` o `low_broken` né un precedente breakout. Bullish: corpo interamente sopra la midline e low che raggiunge/scende sotto la midline (wick di rifiuto); bearish: corpo interamente sotto e high che raggiunge/supera la midline. Si applicano i master filter direzionali, time filter, sweep/BPR/volatility, ATR mode, MT Candles e SuperTrend.

External Rejection e Midline Rejection sono dunque due famiglie distinte: la prima richiede una precedente accettazione/break del bordo esterno; la seconda è una reazione geometrica alla metà del range senza prerequisito di breakout.

### 45.4 Limiti e stato

Le SessionLine vengono scansionate dal più recente verso il più vecchio e, dopo una rejection, il loop esegue `break`: su una barra che qualifica più livelli viene restituito soltanto il primo trovato. Il bool aggregato non espone quale sessione/linea ha generato l'evento. Il MIE deve emettere eventi per singolo livello con `session_id`, `level_id`, `break_event_id`, `touch/rejection geometry` e timestamp, prima di aggregarli.

## 46. Rilievi Session Engine aggiuntivi

- **TS-G79 — Session visibility toggle is also data gate:** showTokyo/London/NewYork controllano la chiamata al motore e quindi la creazione dei livelli, non solo la visibilità.
- **TS-G80 — External rejection requires prior close break:** flag high_broken/low_broken persistono per la vita della linea e abilitano il successivo wick retest/hold.
- **TS-G81 — Midline rejection has no breakout prerequisite:** è geometria wick/body rispetto alla metà del range, non external break-and-retest.
- **TS-G82 — Rejection loop returns only first match:** scansiona linee recenti e fa break al primo evento; non espone tutte le linee qualificate.



### 46.1 Nota timezone: tooltip e comportamento reale

`getTimezoneString()` restituisce `UTC±offset` quando `useUTC=true` (default) e soltanto in alternativa `syminfo.timezone`. Il default `utcOffset=+1` è un offset fisso e non applica automaticamente DST. I tooltip dei campi Tokyo/London/New York affermano che la sessione si adatta automaticamente al timezone dell'asset, ma questo avviene solo se l'utente disattiva `useUTC`; con il default il riferimento è UTC+1 fisso. La stessa funzione è usata da time filters, session detection, orari delle statistiche e finestre operative.

**TS-G83 — Timezone tooltip mismatch:** documentazione UI suggerisce asset timezone automatico, mentre default effettivo è UTC+1 fisso senza DST. MIE deve usare timezone IANA e regole DST esplicite; non copiare l'offset statico.


## 47. Master Trend — formula, trigger e contesto tabellare

### 47.1 Stato di contesto e segnale evento sono due cose diverse

`mtTableAllBull`/`mtTableAllBear` descrivono uno stato congiunto: EMA4 sopra/sotto EMA5, RSI14 sopra/sotto 50, close simultaneamente sopra/sotto EMA21, SMA50, EMA55, EMA89 ed EMA750. La tabella `allBullish/allBearish` espone condizioni sostanzialmente corrispondenti come stato di contesto; non è di per sé il segnale Master Trend.

Il segnale evento richiede anche il crossover EMA4/EMA5 sulla barra corrente, RSI14 >50/<50, prezzo oltre tutte le medie, gate candle (Stochastic K >52/<48 oppure breakout EMA89 confermato in time filter oppure engulfing KCandle valido), time filter, VWAP/EMA750/Butterworth opzionali, Volatility Score, Sweep Master, BPR Master, MT Candle Master e SuperTrend Master. È quindi un trigger di transizione con una serie di conferme e filtri, non la semplice condizione “trend rialzista”.

Il Master Trend Table e `mtTableAllBull` sono correlati: il primo visualizza in gran parte gli stessi ingredienti. Non contarli come due conferme. `Current Trend` nella tabella usa un'altra regola ancora: VERY BULL/BEAR con tutti i componenti, BULL/BEAR se close ed EMA750/VIDYA sono concordi, altrimenti neutral. La UI contiene dunque almeno tre semantiche: stato completo, trigger crossover e trend sintetico.

### 47.2 Linea Master Trend e rejection

Quando scatta un segnale, il codice crea una linea orizzontale al prezzo `open` della candela segnale, estesa per `masterTrendLineExtension` (default 25 barre). La rejection successiva richiede una candela con wick che attraversa la linea e open/close entrambi dalla parte corretta: bullish `low <= linePrice`, `open > linePrice`, `close > linePrice`; bearish speculare. La condizione viene valutata a barra corrente, con time filter, EMA750/Butterworth opzionali, SuperTrend e ATR Mode; non eredita Volatility Score, Sweep Master, BPR Master o MT Candle Master.

Il loop scansiona le linee dalla più recente alla più vecchia e interrompe alla prima rejection. Su una barra che soddisfa più linee, l'evento aggregato non conserva il riferimento esplicito alla linea. Il MIE deve registrare `master_trend_line_id`, prezzo open sorgente, barra/time origine, expiry e filtro applicato.

### 47.3 First touch è distinto da rejection

`checkMTLineFirstTouch()` considera touch qualsiasi intersezione del range OHLC con la linea entro la sua estensione. Non richiede wick rejection, close dalla parte corretta né chiusura barra. La direzione è determinata dalla posizione della close rispetto a EMA750 e dai filtri EMA750/Butterworth/SuperTrend/ATR Mode. La linea viene marcata `touchedForEntry` solo se il touch è direzionalmente valido. Con overlap disattivato segnala una volta per linea; con overlap attivo la stessa linea può produrre nuovi ingressi a ogni successivo touch. Il consumer Trade Manager può quindi ricevere un prezzo teorico linea durante la barra.

### 47.4 Best MT Hour — statistica distinta e limitata

Il segnale Master Trend crea una simulazione oraria separata: entry = close della barra segnale; TP e SL = distanza pari all'intero range high-low della barra, quindi RR 1:1. Si inizia a valutare dalla barra successiva. Se TP e SL sono entrambi toccati nella stessa barra, è classificata come perdita. Il bucket orario usa `hour(time, getTimezoneString())`; con UTC+1 fisso la classifica eredita lo stesso limite timezone/DST. Non sono inclusi spread, slippage, commissioni o fill model e il test non prova la sequenza intrabar. È una statistica descrittiva interna, non validazione robusta della strategia.

## 48. Butterworth e VIDYA — detector di rejection

### 48.1 Butterworth

Il filtro è un IIR ricorsivo a due poli per default (lunghezza 20, sorgente close); la variante a tre poli esiste ma non è il default. La rejection bullish richiede: candela verde, low <= BF, corpo interamente sopra BF (`min(open,close)>BF`), close sopra EMA locale BF (default EMA5), VWAP opzionale, EMA750 opzionale, ATR Mode e i filtri Volatility Score, Sweep Master, BPR Master, MT Candle Master e SuperTrend Master. Bearish speculare.

È un pattern wick-touch + body hold sulla linea filtrata, non un crossover del filtro. `showBFRejection` governa la produzione del detector; `enableButterworthFilter` governa il filtro master per altri segnali e il plot, ma non sostituisce il toggle `showBFRejection`. La rejection può quindi essere attiva anche se la linea BF non è visualizzata (a seconda di Clean Mode/plot settings).

### 48.2 VIDYA

`vidya_calc` usa momentum 20, CMO assoluto come coefficiente adattivo, alpha base da length 10 e restituisce una SMA(15) del valore ricorsivo. La linea cambia regime con close crossover/crossunder rispetto alla VIDYA; con `band_distance=0.0`, le bande coincidono con la linea, quindi non esiste margine ATR positivo. Al cambio trend la linea viene interrotta e i volumi up/down accumulati vengono azzerati.

Il cosiddetto Buy/Sell Volume è volume delle candele close>open e close<open accumulato dal flip VIDYA, non classificazione aggressor-side. `avg_volume_delta` normalizza la differenza tra i due accumuli; non equivale a delta bid/ask.

VIDYA rejection usa il valore `vidya_value` (non il punto visibile della linea `vidya_plot_value` che può essere `na` sul flip), con wick touch e corpo interamente dall'altro lato, candela direzionale, EMA locale default 5, VWAP/EMA750/ATR Mode e gli stessi master filters di BF. Detector abilitato da `showVidyaRejection`, indipendentemente dal display `showVidyaLine`.

## 49. KCandle / Engulfing — semantica effettiva

Bullish KCandle: candela precedente bearish, candela corrente bullish, open corrente <= close precedente e close corrente >= open precedente. Bearish è speculare. È engulfing del corpo, non obbliga a inglobare high/low/wick precedenti. Validità direzionale richiede close sopra EMA configurabile `emaLen` (default 750) per bull e sotto per bear.

L'evento engulfing viene riusato come componente del gate candle Master Trend e come possibile prima candela di un nuovo stato. Le linee 25/50/75 e la Golden Area sono solo overlay; la loro creazione richiede `showKCandleLines`, time filter e alcuni master filters. `showGoldenArea` controlla il box, non l'esistenza dell'engulfing. Il bar color KCandle richiede `showKCandleBarcolor` e `isOrangeFiltered`, che applica Sweep/BPR/VWAP/EMA750/Butterworth/SuperTrend/ATR Mode ma non Volatility Score né MT Candle Master. Questi overlay non sono segnali indipendenti.

Lo Stochastic per bar color e first stochastic candle è K = SMA(Stoch(10),3), D = SMA(K,3); K>52 è stato bullish, K<48 bearish, zona stretta 47–53 gialla. Tra 48 e 52 il colore può restare `na`/non classificato. La prima candela Stochastic scatta quando si entra per la prima volta sopra 52 o sotto 48, e passa `passesAllMasterFilters()`.

## 50. Rilievi Master Trend, BF, VIDYA e KCandle

- **TS-G84 — Master Trend state/trigger/UI are distinct:** stato tabellare, crossover trigger e Current Trend hanno semantiche diverse ma condividono indicatori; deduplicare.
- **TS-G85 — MT rejection filter mask is narrower:** non eredita Volatility Score, Sweep/BPR Master e MT Candle Master; non assumere filter mask universale.
- **TS-G86 — MT line first touch is intrabar:** basta intersezione OHLC, senza close confirmation; overlap può consentire ritocchi ripetuti sulla stessa linea.
- **TS-G87 — Best MT Hour is simplified RR1:1 simulation:** entry close, stop/target = range barra, same-bar ambiguity loss; nessun costo/fill model.
- **TS-G88 — BF rejection is wick/body hold:** detector distinto dal master filter BF; dipende da showBFRejection, non solo da enableButterworthFilter.
- **TS-G89 — VIDYA Buy/Sell Volume is candle-body proxy:** accumulo volume per segno candela tra trend flip, non order flow.
- **TS-G90 — VIDYA detector vs plotted line:** rejection usa vidya_value anche quando vidya_plot_value è na sul flip; display toggle indipendente.
- **TS-G91 — KCandle engulfing is body-only:** non richiede engulfing di high/low; overlay lines/golden area non sono conferme separate.
- **TS-G92 — KCandle bar-color filter mask differs:** isOrangeFiltered non include Volatility Score né MT Candle Master; non generalizzare il gate.



## 51. KCandle alerts, VIDYA volume initialization e stato UI

### 51.1 KCandle alert toggle è accoppiato al disegno

`kCandleBullSignalFiltered`/`kCandleBearSignalFiltered` richiedono `showKCandleLines=true`, oltre a time filter, VWAP, MT Candle Master, SuperTrend Master e ATR Mode. Non richiedono Volatility Score, Sweep Master, BPR Master, EMA750 Master o Butterworth Master. Il toggle chiamato "Show KCandle Lines" governa quindi anche la disponibilità dei segnali alert e non soltanto le linee. Inoltre `showGoldenArea` è valutato dentro lo stesso ramo `if ... showKCandleLines`: attivare Golden Area da solo, lasciando KCandle Lines off, non crea il box. Questo accoppiamento UI/calcolo va separato nel MIE.

### 51.2 VIDYA volume accumulator: stato iniziale

`up_trend_volume` e `down_trend_volume` sono dichiarate `var float` con valore iniziale `na`. Sono portate a zero soltanto quando `vidyaTrendFlip` è vero; altrimenti il codice somma volume a `na`, che resta `na`. Fino al primo flip VIDYA, i valori della dashboard Buy/Sell Volume e il delta derivato possono quindi risultare `na`/non disponibili. Il MIE deve rappresentare `not_initialized`/`warmup`, non trasformare automaticamente un valore mancante in zero. Il testo `delta_volume_percent` converte la differenza tra volumi candle-up/down in percentuale rispetto alla loro media aritmetica; non è delta bid/ask e può arrivare a ±200% secondo questa normalizzazione.

### 51.3 Detector e presentation coupling

- `showBFRejection` e `showVidyaRejection` sono toggle del detector, non solo display.
- `showVidyaLine` governa soltanto il plot; VIDYA rejection può funzionare con linea nascosta.
- `enableButterworthFilter` governa plot/filtro master, ma il detector BF ha toggle dedicato `showBFRejection`.
- `showKCandleBarcolor` governa colorazione, mentre `showKCandleLines` governa anche linee, Golden Area e KCandle alert signal.

## 52. Rilievi KCandle/VIDYA aggiuntivi

- **TS-G93 — KCandle lines toggle gates alerts:** `showKCandleLines` è condizione del segnale KCandle alert, non solo display.
- **TS-G94 — Golden Area nested under KCandle Lines:** `showGoldenArea=true` non basta se `showKCandleLines=false`.
- **TS-G95 — VIDYA volume accumulators start as na:** dashboard volume/delta non inizializzati fino al primo VIDYA trend flip; distinguere warmup da zero.
- **TS-G96 — Candle volume delta is nonstandard normalization:** differenza up/down candle volume divisa per media aritmetica, non aggressor delta.



## 53. Order Blocks — formula di creazione e scelta della candela base

### 53.1 Impulso e breakout

Il detector calcola `price_change = close - close[1]`, la media mobile e deviazione standard su `zscore_length` (default 20), quindi `zscore = (price_change - avg_change) / std_change`. Bullish impulse richiede z-score > 1.5 e candela verde; bearish richiede z-score < -1.5 e candela rossa. In aggiunta, close deve superare il massimo/minimo dei close delle precedenti `ob_lookback` barre (default 5). Non è un breakout del massimo/minimo wick: è breakout dei close.

La deviazione standard nulla può rendere il rapporto non definito; il sorgente non espone un fallback esplicito nel calcolo z-score. Il MIE deve gestire il caso `std_change <= 0` come feature non disponibile/insufficiente, non come impulso.

### 53.2 Selezione base candle: tooltip e algoritmo non coincidono

Il tooltip parla di "last opposing candle" prima dell'impulso. L'algoritmo bullish inizializza la zona sulla barra precedente e poi sceglie la barra con il LOW più basso tra tutte le ultime `ob_lookback` barre; non verifica che la candela selezionata sia bearish/opposta. Il bearish seleziona la barra con HIGH più alto, senza verificare che sia bullish/opposta. La zona è l'intero high-low della candela selezionata, non solo corpo o open-close.

La box viene disegnata retrodatata all'indice della candela scelta, ma `birth_bar` dell'OrderBlock è la barra corrente d'impulso. La zona diventa quindi conoscibile solo dopo il breakout/impulso; non deve essere resa disponibile al sistema nel timestamp storico della candela base.

### 53.3 Gate di creazione e overlap

La creazione richiede `enableOrderBlocks`, `show_bullish_ob`/`show_bearish_ob`, impulso, breakout close, filtro EMA locale e filtri direzionali: ATR Mode, time, VWAP, EMA750 Master, Butterworth Master, Sweep Master, BPR Master e SuperTrend Master. Non applica Volatility Score Master né MT Candle Master. La funzione di creazione applica inoltre un secondo controllo EMA sulla candela base: bull `base_low > obEMA`, bear `base_high < obEMA`. È più restrittivo del solo controllo sul close della barra impulso.

`show_bullish_ob` e `show_bearish_ob` sono presentati come "Show Zones", ma sono nel gate di creazione: disattivarli impedisce la creazione di nuove zone di quel lato. `show_midline_ob` è invece solo display. `prevent_overlap_ob` confronta la nuova zona soltanto con zone attive della stessa direzione; OB bull e bear possono sovrapporsi.

### 53.4 Lifecycle, invalidazione e rejection

Una zona bull resta attiva finché non c'è close sotto il suo bottom oppure `bar_index - birth_bar > max_age_ob` (default 100 barre). Bear: close sopra top o age oltre limite. Il controllo usa close, non wick, per invalidare. La zona viene congelata al bordo temporale quando invalidata/scaduta.

Bull rejection: low corrente deve cadere dentro la zona (`bottom <= low <= top`), candela verde e `close - low` maggiore della soglia percentuale dell'altezza zona (default 50%). Bear rejection: high dentro la zona (`bottom <= high <= top`), candela rossa e `high - close` oltre soglia. Non è richiesta una close fuori dalla zona né una candela che attraversi il bordo esterno. Un wick che attraversa completamente la zona (low sotto bottom per bull / high sopra top per bear) non soddisfa il test di touch, anche se visivamente ha attraversato il blocco.

Il rejection detector applica un filter mask più ampia della creazione: EMA locale, VWAP, EMA750 Master, Butterworth Master, time, Volatility Score, Sweep Master, BPR Master, ATR Mode, MT Candle Master e SuperTrend Master. `show_rejections_ob` governa la produzione delle rejection; disattivandolo le zone continuano a essere mantenute ma non generano il flag.

### 53.5 Implicazioni semantiche

Il nome Order Block è una convenzione metodologica del sorgente; la formula non dimostra la presenza di ordini istituzionali, flussi bancari o attività di un singolo operatore. Per il MIE va classificato come `impulse_origin_candle_zone` o `order_block_candidate` con algoritmo dichiarato, non come footprint istituzionale verificato. Conservare `impulse_event_id`, `base_candle_time`, `available_at`, `zone_top/bottom`, `selection_rule`, `filter_mask`, `birth_bar`, expiry e invalidation reason.

## 54. Rilievi Order Block aggiuntivi

- **TS-G97 — Z-score zero-variance handling absent:** nessun fallback esplicito se std_change è zero/non disponibile.
- **TS-G98 — Base candle not required to oppose impulse:** selezione per lowest low/highest high, non ultima candela di colore opposto come tooltip.
- **TS-G99 — Wick-extreme zone and delayed availability:** zona intero high-low; box retrodatata ma disponibile solo alla barra impulso.
- **TS-G100 — OB side visibility toggles gate creation:** show_bullish_ob/show_bearish_ob impediscono anche il calcolo/creazione.
- **TS-G101 — Same-direction overlap only:** prevenzione overlap confronta solo zone dello stesso lato.
- **TS-G102 — Creation and rejection filter masks differ:** creazione senza Volatility Score e MT Candle Master; rejection li applica.
- **TS-G103 — Rejection requires wick endpoint inside zone:** low/high completamente oltre il bordo non soddisfa touches_zone.
- **TS-G104 — OB label is not institutional proof:** formula price-action proxy, nessuna prova di ordini istituzionali.

## 55. Master Filters — default, formule e non-universalità

### 55.1 Configurazione default sorgente

| Filtro | Default | Parametri | Semantica |
|---|---:|---|---|
| VWAP Master | OFF | VWAP `ta.vwap(hl2)` | Bull close > VWAP, bear close < VWAP. |
| EMA750 Master | ON | EMA750 | Direzione rispetto a EMA750. |
| Butterworth Master | OFF | BF length20/poles2 | Bull close > BF, bear close < BF. |
| BPR Master | OFF | BPR attiva e touch range | Richiede prezzo nella zona BPR attiva e, se display EMA filter attivo, close sul lato EMA della BPR. |
| MT Candles Master | ON | mtTableAllBull/Bear | Richiede tutte le condizioni EMA/RSI/prezzo della tabella MT. |
| Liquidity Sweep Master | OFF | default 5 barre | Richiede sweep finale qualificato entro N barre. |
| SuperTrend Master | OFF | ATR10, multiplier 2.0 | Bull close > linea ST, bear close < linea; se linea `na`, il filtro passa. |
| Volatility Score Master | OFF | ATR14, ATR MA base 5, sensitivity 2, threshold 40 | Score relativo ATR vs sua SMA adattata al timeframe. |
| ATR Mode | OFF | EMA750 ± 5 × EMA(True Range,750) | Bull close <= upper band, bear close >= lower band; gate unilaterale. |

Solo EMA750 Master e MT Candles Master sono attivi per default tra i master filters elencati. Il toggle `enableCleanMode` è ON ma solo nasconde alcune linee (VWAP, BF, VIDYA, EMA750, SuperTrend) con trasparenza; non disattiva i calcoli. `enableMobileMode` riduce soltanto le righe della dashboard.

### 55.2 Volatility Score adattivo

Il punteggio usa ATR configurabile (default 14) e SMA dell'ATR con periodo base 5, adattato per timeframe con moltiplicatori/rapporti a scatti: fino a 1m ×5; fino a 2m ×3; fino a 3m ×2; fino a 5m invariato; fino a 15m circa metà; fino a 30m circa un terzo; fino a 1h circa un quinto; fino a 4h ×3; oltre 4h periodo base. Il periodo finale è clampato a minimo 2. Score = clamp(round(50 + ((ATR/ATR_MA)-1) × 100 × sensitivity), 1,100). Default sensitivity 2 e soglia filtro 40.

Non misura direzione, probabilità di successo né volatilità assoluta confrontabile tra strumenti: è ATR relativo alla propria media, con periodo di riferimento che cambia a scatti con il timeframe.

### 55.3 Le maschere globali non sono realmente universali

`passesAllMasterFilters()` contiene time, VWAP, EMA750, BF, Volatility Score, Sweep, BPR, ATR Mode, MT Candle e SuperTrend. È usata da consumer specifici (per esempio Anomalous TP Signals e TP anomaly line checks), non applicata automaticamente a ogni detector. Ogni detector costruisce la propria maschera: Master Trend, MT rejection, MT first touch, BF/VIDYA rejection, KCandle alert, OB creation/rejection, session rejection, sweep e TP hanno combinazioni differenti documentate nelle sezioni precedenti.

La dicitura UI "for all signals" descrive l'intento del master filter ma non sostituisce l'ispezione dei call site. `passesSTMasterFilter()` è permissiva quando la linea SuperTrend è `na`; `passesMTCandleMasterFilter()` è un gate di stato basato su tutte le condizioni della tabella MT. Non presumere che l'assenza di dati equivalga a filtro fallito.

### 55.4 Master Trend settings e side effects

- `showMasterTrend` (true) abilita il trigger Master Trend e la creazione della relativa linea; non disattiva la tabella/altre feature di contesto.
- `showMasterTrendRejection` (true) governa il detector rejection delle linee.
- `masterTrendLineExtension` (25 barre) determina finestra di validità per rejection e first touch.
- `showMasterTrendTable`/`showLastSigTable` sono presentation; `showBestMTHour` mostra la riga statistica, mentre `mtHourWindowSize` cambia il bucket orario della statistica.
- RSI14, EMA4/5/21, SMA50, EMA55 ed EMA89 sono istanze hardcoded/configurate nel codice; la tabella e il trigger condividono gran parte dei calcoli.

## 56. Rilievi Master Filters e dashboard

- **TS-G105 — Default master filter mask:** solo EMA750 e MT Candles ON; VWAP/BF/BPR/Sweep/SuperTrend/VolScore/ATR Mode OFF.
- **TS-G106 — Volatility Score is timeframe-adaptive:** ATR14 relativo a SMA ATR con periodo che cambia a scatti; non è volatilità assoluta o probabilità.
- **TS-G107 — Global filter API is call-site scoped:** passesAllMasterFilters non è applicato automaticamente a ogni detector; ogni famiglia ha filter mask propria.
- **TS-G108 — SuperTrend missing-line permissive:** se stFilterLine è na, passesSTMasterFilter restituisce true.
- **TS-G109 — Clean/Mobile are presentation modes:** Clean nasconde plot senza disattivare calcoli; Mobile riduce righe tabella.
- **TS-G110 — Master Trend toggles have separate scope:** showMasterTrend, showMasterTrendRejection, table toggles e line extension governano oggetti/fasi differenti.



## 57. Matrice comparativa delle filter mask per call site

Legenda: T=time, V=VWAP, E=EMA750, B=Butterworth, VS=Volatility Score, SW=Sweep Master, BR=BPR Master, A=ATR Mode, MT=MT Candles Master, ST=SuperTrend Master, L=EMA/VIDYA locale. "—" significa che il gate non compare nel call site esaminato; non che la condizione sia stata verificata altrove.

| Detector / consumer | Filtri effettivi principali | Note distintive |
|---|---|---|
| Master Trend signal | T,V,E,B,VS,SW,BR,A,MT,ST | Trigger crossover EMA4/5 e gate candle; formula completa in §47. |
| Master Trend line rejection | T,E,B,A,ST | Non applica V,VS,SW,BR,MT. |
| Master Trend line first touch | T,E (direzione close> / < EMA750 hard gate),B,A,ST | Touch intrabar; non applica V,VS,SW,BR,MT. |
| SuperTrend flip | T,V,E,B,VS,SW,BR,A,MT | Non applica ST Master perché il flip ST è l'evento sorgente. |
| OB creation | T,V,E,B,SW,BR,A,ST,L(OB EMA) | Non applica VS né MT; EMA locale verificata anche sulla base candle. |
| OB rejection | T,V,E,B,VS,SW,BR,A,MT,ST,L(OB EMA) | Mask più ampia della creazione. |
| BF rejection | T,V,E,VS,SW,BR,A,MT,ST,L(BF EMA) | Non usa B come master filter sul proprio detector; usa BF come livello geometrico e EMA locale. |
| VIDYA rejection | T,V,E,VS,SW,BR,A,MT,ST,L(VIDYA EMA) | Livello geometrico VIDYA, EMA locale separata. |
| Session external/midline rejection | T,E,B,VS,SW,BR,A,MT,ST | Non applica VWAP. |
| EMA750 rejection | T,E,B,VS,SW,BR,A,MT,ST | E ridondante rispetto a body-side geometry, ma il toggle è comunque consultato. |
| Liquidity Sweep | T,VS,BR,A,MT,ST,L(EMA750/VIDYA/VWAP locali) | Non applica B; non usa direttamente VWAP/EMA750 Master toggle. |
| Triangle signal | T,V,E,B,VS,SW,BR,A,MT,ST + volume filter | VolumeScaled >5 è ulteriore condizione obbligatoria. |
| Volume Strength labels | T,VS,SW,BR,A,MT,ST,L(EMA direzionale) + volume filter | Non applica V/B; local EMA default750. |
| KCandle alert | T,V,MT,ST,A + `showKCandleLines` | Non applica VS/SW/BR/B/E; il toggle grafico è anche gate. |
| KCandle bar color | V,E,B,SW,BR,A,ST | Non applica T/VS/MT. |
| BPR In/Out alerts | T,BR-local EMA,MT,ST | BPR Master globale non è il medesimo filtro; verifica transizione inside/outside. |
| TP signal | T, V opzionale, MT con eccezione anomalous | Non eredita VS/SW/BR/A/ST e altri master globali. |
| Anomalous TP Signals entry | `passesAllMasterFilters`: T,V,E,B,VS,SW,BR,A,MT,ST | Il consumer applica la mask completa, oltre alla condizione TP anomalous. |
| BPR Out Trade Manager entry | `passesAllMasterFilters`: T,V,E,B,VS,SW,BR,A,MT,ST | Il segnale BPR Out da alert e il consumer entry hanno mask differenti. |

La tabella è una mappa del codice attuale e non una proposta di configurazione ottimale. La stessa famiglia può avere mask diverse in detector, alert e Trade Manager. La progettazione MIE deve conservare `filter_mask` a livello di evento/consumer e non inferirla dal nome del modulo.

## 58. Rilievi cross-call-site

- **TS-G111 — Filter mask varies by consumer:** un medesimo evento (es. BPR Out o anomalous TP) può avere mask diversa tra detector, alert e Trade Manager.
- **TS-G112 — SuperTrend flip excludes its own master gate:** il detector del flip applica gli altri filtri ma non `passesSTMasterFilter`; è corretto rispetto alla semantica dell'evento sorgente.
- **TS-G113 — BF/VIDYA/Session filters omit VWAP or BF master selectively:** non assumere che un filtro locale o una geometria rispetto a una linea equivalga al relativo master filter.
- **TS-G114 — Display and signal paths diverge:** KCandle, OB e altri toggle grafici possono governare anche il calcolo; il porting deve introdurre toggle compute/display indipendenti.

## 59. BPR In/Out — eventi di transizione e consumer

bprBullIn/bprBearIn confrontano close[1] e close con i bordi della zona attiva: evento In quando la close precedente era fuori e quella corrente è dentro. Out richiede la close precedente dentro e la corrente fuori dal bordo direzionale: bull close>bTop, bear close<bBtm. Non basta che il range OHLC tocchi la zona: è una transizione close-to-close. Il ciclo è valutato solo nel time range e con bprEmaOk; per ogni tipo richiede anche MT Candle Master e SuperTrend Master. Il controllo EMA usa enableBPREMADisplayFilter, che nel sorgente governa anche l'ammissibilità degli eventi, non solo il rendering.

I flag vengono aggregati scansionando tutte le BPR attive: non restituiscono zona/ID, e più zone possono concorrere nella stessa barra. Gli alert BPR In/Out usano alert.freq_once_per_bar_close, ma sono comunque eventi derivati da close e dai filtri sopra descritti. Il consumer Trade Manager “BPR Out” aggiunge passesAllMasterFilters: time, VWAP, EMA750, Butterworth, Volatility Score, Sweep, BPR Master, ATR Mode, MT Candle e SuperTrend. Quindi il filtro dell'evento e quello dell'entry non coincidono: l'entry è più restrittiva e può richiedere nuovamente BPR Master proprio sulla barra che è uscita dalla zona; se il range della barra non interseca più alcuna BPR, il gate può bloccare l'ingresso.

## 60. Entry Signal Router — modalità e inheritance dei filtri

entrySignalModeSW seleziona una sola famiglia di trigger alla volta. Non esiste una filter mask universale: alcuni detector applicano i propri filtri internamente, altri richiamano passesAllMasterFilters, altri ancora hanno maschere più strette. La matrice è la lettura dei call site, non una raccomandazione di trading.

| Modalità | Provenienza trigger | Filtri/gate principali |
|---|---|---|
| Master Trend Signals | masterTrendBull/BearSignal | Gate interno Master Trend; non aggiungere una seconda conferma per la tabella/stato che riusa gli stessi input. |
| Liquidity Sweep | bullSweep_TS/bearSweep_TS | Gate del detector sweep e relativi filtri locali già descritti; non presumere passesAllMasterFilters. |
| MT Line Rejection | masterTrendBull/BearRejection | Time, EMA750/BF opzionali, ST e ATR; mask più stretta, senza VolScore/Sweep/BPR/MT Candle Master. |
| MT Line First Touch | mtTouchBull/Bear | Time, direzione EMA750, BF/ST/ATR; touch intrabar OHLC, non close-confirmed. |
| Order Block Rejection | bull/bear_rejection_ob | Mask estesa interna alla rejection, inclusi VolScore, Sweep/BPR, ATR, MT Candle e ST. |
| VIDYA / Butterworth Rejection | Detector dedicati | Time, EMA locale, VWAP/EMA750, ATR, VolScore, Sweep/BPR, MT Candle e ST; non sono la stessa mask del filtro master BF. |
| Session External / Midline Rejection | Detector sessione dedicati | Condizioni di break/retest o geometria midline e filtri implementati nel rispettivo detector; preservare il tipo evento. |
| EMA 750 Rejection | Detector dedicato | Condizioni proprie; non inferire automaticamente l'intera mask. |
| Anomalous TP Signals | TP anomalo del lato opposto | Aggiunge passesAllMasterFilters nella direzione dell'entry. |
| Anomalous TP Line Rejection / First Touch | Linee TP anomale | checkTPAnomalyLineSignals usa passesAllMasterFilters più controlli linea/direzione; first touch è intrabar. |
| SuperTrend | Cambio stFilterDir | Time, VWAP, EMA750, BF, VolScore, Sweep/BPR, ATR e MT Candle; il flip stesso è trigger, non equivale al filtro ST Master. |
| First MT Candle / First Stochastic Candle | Transizione di stato/threshold | Entrambe passano passesAllMasterFilters. |
| BPR Out | bprBullOut/bprBearOut | Evento BPR In/Out + passesAllMasterFilters; filtro cumulativo più restrittivo. |

Il ramo finale apre la simulazione soltanto se showSweepRR è true e il limite di trade/sessione lo consente. Per i trigger First Touch l'entry price può essere il prezzo della linea; per gli altri è la close corrente. showSweepRR non è quindi un semplice toggle grafico: disabilitandolo si disabilita anche la creazione dei trade simulati gestiti da questo blocco. Separare nel MIE signal_detected, simulation_enabled, risk_model e visualization_enabled.

## 61. Rilievi BPR ed Entry Router

- **TS-G115 — BPR In/Out is close-to-close transition:** non è semplice touch; evento dipende da time, EMA BPR, MT Candle e ST.
- **TS-G116 — BPR Out entry adds a second master-filter gate:** passesAllMasterFilters può bloccare l'entry anche quando alert/evento Out è valido, incluso BPR Master che può non passare dopo l'uscita completa.
- **TS-G117 — Entry Router filter inheritance is heterogeneous:** ogni modalità ha mask specifica; non aggiungere un filtro universale o contare trigger e gate come evidenze indipendenti.

## 62. Alert delivery — wrapper scope e canali effettivi

Nel blocco TrendSurfer estratto dalla fonte risultano 26 chiamate alertcondition() e 40 chiamate alert() (conteggio statico sul sorgente Pine contenuto nel PDF, non una verifica del runtime). Il catalogo e il rischio di doppia consegna sono già descritti in §28–29: molte famiglie espongono la stessa condizione sia come alertcondition selezionabile sia come alert() dinamico. Se l'utente crea entrambi i tipi di alert TradingView per la stessa famiglia, può ricevere due notifiche per lo stesso evento.

Il wrapper tgWrap() non è un trasporto globale. Viene usato per gli alert del Trade Manager: apertura simulata, partial, TP/SL, BE, trailing/exit e aggiornamento a nuovi multipli R. Le chiamate alert() delle famiglie indicator-level (KCandle, Master Trend, rejection, sweep, TP, Volatility Score, BPR e PD levels) non passano da tgWrap(). Quindi attivare tgJsonSW non converte automaticamente tutti gli alert dell'indicatore in payload Telegram: riguarda i messaggi del Trade Manager. La consegna Telegram resta subordinata alla configurazione webhook esterna di TradingView.

I canali devono essere modellati separatamente: evento canonico → policy/frequenza → formatter → provider di delivery. Il payload JSON non deve diventare la fonte del dato analitico, e la presenza di un alert non deve essere interpretata come fill, ordine o conferma broker. Il MIE dovrà usare un serializer JSON reale, idempotency/deduplication key e un outbox/log di delivery separato dal Forecast Ledger.

## 63. Rilievi alert delivery aggiuntivi

- **TS-G118 — Telegram JSON wrapper is Trade Manager scoped:** tgJsonSW/tgWrap si applicano agli alert del Trade Manager, non alle famiglie alert() generali dell'indicatore. Il MIE deve separare provider formatting e event generation.

## 64. Triangle Signals e Volume Strength — call-site audit approfondito

### 64.1 Triangle Signals: sorgente del cambio colore

Il trigger usa la catena ricorsiva custom a sei stadi (i1…i6) con parametri sm e cd per calcolare bfr e il colore bfrC. Il cambio segnale è colorChange = bfrC != bfrC[1]; Up richiede passaggio verso verde, Down verso rosso. Questo filtro IIR custom non è la linea Butterworth bf: sono due calcoli distinti. Il Master Butterworth, se abilitato, è un ulteriore gate close > bf / close < bf; non è la sorgente del colore del triangolo.

### 64.2 Condizioni effettive del triangolo

Up richiede contemporaneamente: enableUpSignal, cambio colore IIR verso verde, longRange, candela verde, close > EMA750, volumeScaled > 5, time range, volume filter e master filters direzionali (VWAP, EMA750, BF, Volatility Score, Sweep, BPR, ATR Mode, MT Candle, SuperTrend). longRange aggiunge close >= EMA750, close > EMA25, Stochastic K > 50 e ATR upper-band gate se attivo. Down è speculare con close < EMA750, close < EMA25 e Stochastic K < 50.

Il controllo close > EMA750 / close < EMA750 è hardcoded nel segnale oltre al toggle EMA750 Master: disabilitare enableEMA750MasterFilter non rimuove il vincolo direzionale EMA750 dei triangoli. Il volume score è round(volume / SMA(volume,20) × 5), clamp 1–10. volumeScaled > 5 resta obbligatorio anche se enableVolumeFilter è disattivato; il filtro configurabile Singolo/Range è un gate aggiuntivo, non sostitutivo. Default Range 6–10 rende il gate coerente con >5 ma non lo rende ridondante in tutte le configurazioni.

La condizione plotshape può cambiare intrabar; gli alert triangolo sono invece inviati once_per_bar_close. Il MIE deve conservare candidate/provisional e confirmed separati, e registrare la configurazione del volume filter oltre al gate hardcoded.

### 64.3 Volume Strength 1–10: formula e gate

Volume Strength usa una SMA volume separata e configurabile (default 20), distinta dal calcolo hardcoded dei triangoli, anche se i due periodi iniziali coincidono. Score = clamp(round(volume / SMA(volume, vsVolumeMAPeriod) × 5), 1, 10). Non è un flusso direzionale; il lato visualizzato deriva da vsIsBull = close >= open, mentre il filtro EMA locale (default 750) richiede close sopra EMA per barre bull e sotto EMA per barre bear. Non è aggressor-side volume.

La disponibilità dipende dal feed: su CFD il campo volume può rappresentare tick volume; se volume o SMA non sono disponibili/validi, il valore deve essere unknown/unavailable, non zero o un punteggio inventato. Il sorgente non definisce un fallback esplicito per SMA nulla/non disponibile.

### 64.4 Coupling tra label e alert Volume Strength

vsShowThisBar include showVolStrengthLabels, quindi il toggle “Enable Volume Strength Labels” governa anche la condizione alert. Inoltre vsHideOnSignalBars elimina la label sulle barre con Up/Down Triangle e, poiché è dentro vsShowThisBar, sopprime anche l'alert Volume Strength su quelle barre. Il filtro EMA, il filtro volume, time, Sweep/BPR/VolScore/ATR/MT Candle/ST sono ulteriori gate. La direzione viene derivata dal colore candela e verificata rispetto all'EMA locale.

Separare compute_volume_strength, render_label e alert_enabled; non usare un toggle grafico come gate dell'evento analitico o della delivery.

## 65. Rilievi Triangle Signals e Volume Strength

- **TS-G119 — Triangle hard EMA750 gate survives master toggle:** close>EMA750 / close<EMA750 è richiesto direttamente; disattivare EMA750 Master non rimuove il vincolo del detector.
- **TS-G120 — Triangle volume threshold is always active:** volumeScaled > 5 resta obbligatorio anche se il volume filter configurabile è OFF.
- **TS-G121 — Triangle IIR and Butterworth are distinct:** il colore deriva da una catena custom a sei stadi; bf/Butterworth è un gate separato e opzionale.
- **TS-G122 — Volume Strength display toggles gate alerts:** showVolStrengthLabels e vsHideOnSignalBars partecipano a vsShowThisBar, quindi possono sopprimere anche alert.
- **TS-G123 — Volume Strength direction is candle-derived:** close>=open determina il lato; EMA locale filtra la coerenza, ma non esiste aggressor-side classification.
- **TS-G124 — Volume ratio has no explicit invalid-data fallback:** volume/SMA non disponibile deve restare unknown/unavailable nel MIE, non diventare zero.

## 66. Time Filters, VWAP Breaking Candles e Chart Customization — call-site

### 66.1 Tre Time Filter

enableTimeFilter / enableTimeFilter2 / enableTimeFilter3 (default tutti ON) controllano tre session windows, default 06:00–14:00, 14:00–22:00 e 22:00–06:00. isInTimeRange() restituisce OR dei range abilitati: le finestre possono sovrapporsi e non hanno precedenza per l'ammissibilità del segnale. Se tutti e tre i toggle sono OFF, la funzione restituisce true (nessun filtro orario), non false.

Le session windows vengono valutate con time(timeframe.period, session, getTimezoneString()). Il tooltip degli input session dichiara adattamento automatico al timezone dell'asset, ma il default useUTC=true porta a UTC+1 fisso senza DST (TS-G83). I toggle showTimeFilter1/2/3Background e i relativi colori non partecipano a isInTimeRange: governano soltanto bgcolor. Se più background sono contemporaneamente attivi, la ternaria assegna precedenza visiva a Filter 1, poi 2, poi 3; questa precedenza non esiste nel gate OR dei segnali.

### 66.2 VWAP Breaking Candles

vwapCloseBull richiede open <= VWAP e close > VWAP; vwapCloseBear richiede open >= VWAP e close < VWAP. È un attraversamento open-to-close della VWAP sulla stessa candela, non un wick touch. showVWAPPurpleCandles abilita soltanto il colore candela; non genera un detector/entry dedicato né un alert autonomo.

La colorazione è soggetta a priorità: KCandle filtrato con showKCandleBarcolor prevale su VWAP break; VWAP break prevale su Master Trend bar color; MT prevale sul colore Stochastic. Un evento VWAP break può quindi essere vero ma non visibile se un overlay con priorità maggiore colora la stessa barra.

### 66.3 Chart Customization e EMA750 Rejection

ema750Color/ema750Thickness e vwapColor/vwapThickness sono display. enableMTBarColor abilita il colore delle barre in base a mtTableAllBull/mtTableAllBear/neutral; i tre colori MT sono presentation. Al contrario, showEMA750Rejection è un toggle del detector: se OFF non viene prodotto ema750BullRejection/ema750BearRejection, non viene disegnata la R e non sono disponibili l'alert dedicato e la modalità entry “EMA 750 Rejection”.

La rejection bull richiede candela verde, low <= EMA750, corpo interamente sopra EMA750, time range, filtri EMA750/BF opzionali, BPR, Sweep, Volatility Score, MT Candle, SuperTrend e ATR Mode. Bear è speculare. Non applica VWAP Master. Il nome del gruppo “Chart customization” non descrive quindi la semantica compute del toggle showEMA750Rejection.

## 67. TP Visual Settings — display vs durata dei segnali linea

tpBullColor/tpBearColor sono colori dei marker TP normali. showTPLabels/showTPAnomalyLabels e tpLabelDistanceATR governano etichette e posizione; la numerazione TP continua anche quando le label sono nascoste. Non cambiano tpBullSignal/tpBearSignal né i contatori.

tpLineExtension controlla l'estensione delle linee TP normali. tpAnomalyLineExtension controlla invece la durata delle linee TP anomale che vengono inserite in activeTPAnomalyLines e consumate da Anomalous TP Line Rejection / First Touch. Il valore zero impedisce la creazione/validità della linea anomala e quindi elimina anche quei trigger di entry; non è solo un'impostazione grafica. tpAnomalyLineColor e tpLineColor sono presentation.

## 68. Rilievi Time Filters, VWAP break, EMA750 e TP visuals

- **TS-G125 — Time filters are a union with permissive all-off behavior:** i tre range sono OR; tutti OFF significa nessun time gate. Non assumere finestre mutuamente esclusive.
- **TS-G126 — Background priority differs from signal eligibility:** i background hanno precedenza 1→2→3, mentre i segnali usano OR; il rendering non descrive la logica di gate.
- **TS-G127 — VWAP Breaking Candles is presentation-only:** open/close cross VWAP colora la barra, senza detector/entry/alert autonomo; la priorità barcolor può nasconderlo.
- **TS-G128 — showEMA750Rejection gates computation:** il toggle nel gruppo Chart Customization abilita/disabilita il detector, alert e entry mode, non solo la R visiva.
- **TS-G129 — EMA750 rejection omits VWAP Master:** la mask include time/EMA750/BF/BPR/Sweep/VolScore/MT/ ST/ATR, ma non VWAP; non ereditare mask altrui.
- **TS-G130 — Anomalous TP line extension gates entry window:** tpAnomalyLineExtension determina anche disponibilità temporale di rejection/first-touch entry; separare active-window config da line rendering.

## 69. Alerts Settings — input-to-call-site map (27 toggle)

I 27 input del gruppo Alerts Settings controllano il gate di pubblicazione delle rispettive famiglie. Non sono un'unica opzione globale. La maggior parte delle famiglie ha sia alertcondition() sia alert() dinamico; Up/Down Triangle usa alert() dinamico, mentre il wrapper Telegram resta limitato al Trade Manager (TS-G118). I default sono ON salvo BPR In e Volatility Score.

| Input | Default | Condizione/call-site | Canale Pine e timing del ramo alert() |
|---|---:|---|---|
| enableUpTriangleAlert | ON | upSignal | alert() dinamico, once_per_bar_close |
| enableDownTriangleAlert | ON | downSignal | alert() dinamico, once_per_bar_close |
| enableVolStrengthAlert | ON | vsShowThisBar | alertcondition + alert(); alert() close-confirmed; eredita i gate UI di TS-G122 |
| enableKCandleBullAlert / enableKCandleBearAlert | ON / ON | kCandleBullSignalFiltered / Bear | alertcondition + alert(); alert() close-confirmed; showKCandleLines è anche gate |
| enableMasterTrendBullAlert / enableMasterTrendBearAlert | ON / ON | masterTrendBullSignal / BearSignal + time | alertcondition + alert(); alert() close-confirmed |
| enableBullOBRejectionAlert / enableBearOBRejectionAlert | ON / ON | bull_rejection_ob / bear_rejection_ob | alertcondition + alert(); alert() close-confirmed |
| enableMasterTrendRejectionAlert | ON | masterTrendBullRejection / BearRejection + time | alertcondition + alert() per entrambi i lati; alert() close-confirmed |
| enableSessionBullERAlert / enableSessionBearERAlert | ON / ON | sessionBullishER / sessionBearishER + time | alertcondition + alert(); alert() close-confirmed |
| enableEMA750BullRejectionAlert / enableEMA750BearRejectionAlert | ON / ON | ema750BullRejection / BearRejection + time | alertcondition + alert(); alert() close-confirmed |
| enableSessionMidlineBullRejectionAlert / enableSessionMidlineBearRejectionAlert | ON / ON | sessionMidlineBullRejection / BearRejection + time | alertcondition + alert(); alert() close-confirmed |
| enableTPBullAlert / enableTPBearAlert | ON / ON | tpBullSignal / tpBearSignal | alertcondition + alert(); alert() close-confirmed |
| enableBFBullRejectionAlert / enableBFBearRejectionAlert | ON / ON | bfBullRejection / bfBearRejection + time | alertcondition + alert(); alert() close-confirmed |
| enableVidyaBullRejectionAlert / enableVidyaBearRejectionAlert | ON / ON | vidyaBullRejection / vidyaBearRejection + time | alertcondition + alert(); alert() close-confirmed |
| enableBullSweepAlert_TS / enableBearSweepAlert_TS | ON / ON | bullSweep_TS / bearSweep_TS | alertcondition + alert(); alert() close-confirmed; detector dipende da enableLiqSweep |
| enableBPRInAlert | OFF | bprBullIn / bprBearIn aggregati | alertcondition + alert(); alert() close-confirmed |
| enableBPROutAlert | ON | bprBullOut / bprBearOut aggregati | alertcondition + alert(); alert() close-confirmed |
| enableVolScoreAlert | OFF | atrVolScore >= volScoreMinThreshold + time | alertcondition + alert(); alert() close-confirmed |

Altri input di alert non appartengono a questo gruppo: enablePDAlert governa i touch PDH/PDL/PDC (alert() once_per_bar); entryAlertSW, alertSweepTPSL e tradeUpdateAlertSW governano gli eventi della simulazione Trade Manager (frequenze once_per_bar nei rispettivi rami). Non confondere l'attivazione di un alert con l'abilitazione del detector: per esempio enableBullSweepAlert_TS non crea sweep se enableLiqSweep è OFF.

### 69.1 Semantica alertcondition vs alert

alertcondition() dichiara una condizione selezionabile nell'interfaccia TradingView, ma non contiene un parametro Pine di frequenza: la frequenza dell'alert creato dall'utente è configurata nella UI TradingView. Le chiamate alert() invece specificano nel codice alert.freq_once_per_bar o alert.freq_once_per_bar_close. La documentazione deve quindi attribuire il timing soltanto alla chiamata alert() e registrare separatamente la delivery frequency scelta per alertcondition. Se entrambi i canali sono configurati sullo stesso evento, rimane il rischio duplicazione già descritto in §28–29.

## 70. Rilievo frequenza alertcondition

- **TS-G131 — alertcondition frequency is configured externally:** alertcondition() non specifica la frequenza nel codice Pine; l'utente la sceglie nella UI TradingView. La frequenza esplicita nel sorgente riguarda le chiamate alert(). MIE deve separare event timing da delivery frequency.

## 71. Indice completo dei 268 input — dichiarazione → gruppo → audit call-site

Questa tabella chiude l'indice dei nomi delle 268 dichiarazioni input univoche estratte dal sorgente TrendSurfer nel PDF. I riferimenti indicano le sezioni in cui sono stati ricostruiti i principali call site; non implicano che ogni input agisca in un solo punto. Alcuni toggle hanno effetti multipli (compute, lifecycle, display e alert) e la semantica prevale sul nome/gruppo UI.

| Gruppo sorgente | N. | Input dichiarati | Audit call-site primario |
|---|---:|---|---|
| Timezone | 2 | useUTC, utcOffset | §8, §46.1, §66.1 |
| Signals Filters | 12 | enableCleanMode, enableMobileMode, enableVWAPFilter, enableEMA750MasterFilter, enableButterworthMasterFilter, enableBPRMasterFilter, enableMTCandleMasterFilter, enableSweepMasterFilter, sweepMasterFilterBars, enableSuperTrendMasterFilter, superTrendFactor, superTrendAtrLen | §2, §55–58 |
| ATR Volatility Score | 5 | enableVolScoreFilter, volScoreMinThreshold, atrVolPeriod, atrVolMAPeriod, atrVolSensitivity | §3, §55.2, §64–65 |
| ATR Bands Filter | 2 | enableATRMode, atrMultiplier | §2, §35, §55 |
| Trade Manager System (grpSweepRR) | 34 | showSweepRR, entrySignalModeSW, tpModeSW, slModeSW, rrSlPips_SW, stopLossPctSW, stopLossPipsSW, rrRatio_SW, enableBE_SW, beRatio_SW, enableTrailing_SW, trailStartRR_SW, trailStepPips_SW, enablePartialSW, partialModeSW, partialRRSW, partialPctSW, overlapTrades_SW, overlapLimit_SW, showPipLabels_SW, showEntryLabel_SW, showPartialLabelSW, showLivePnL_SW, showSwingLine_SW, showRLinesSW, showSweepTable, sweepTableTextSize, showSweepSessStats, bestByPips_SW, alertSweepTPSL, entryAlertSW, tradeUpdateAlertSW, tgJsonSW, tgChatId | §33–34, §41–42, §60, §69 |
| Liquidity Sweep | 7 | enableLiqSweep, showSweepLines_TS, sweepLookback_TS, swingLenSweep_TS, sweepEMAFilter_TS, sweepVIDYAFilter_TS, sweepVWAPFilter_TS | §4, §12, §39–40, §57 |
| BPR Settings | 27 | enableBPR, bprTimeframe, bprCount, bprMitigationTypeWick, bprMitigationPct, bprStyleInput, bprBullColor, bprBearColor, bprGrayBorderColor, bprGrayFillColor, bprBullFillColor, bprBearFillColor, bprLabelSize, bprBullLabelColor, bprBearLabelColor, enableBPREMADisplayFilter, bprEMAPeriod, showMitigatedBPR, enableHTFBPR, htfBPRTimeframe, htfBprCount, htfBprBullColor, htfBprBearColor, htfBprBullFillColor, htfBprBearFillColor, htfBprBullLabelColor, htfBprBearLabelColor | §5, §13, §37–38, §54, §59 |
| Triangle Signals + volume filter + ungrouped triangle inputs | 11 | enableUpSignal, enableDownSignal, sm, cd, maxLabels, vwapProximityPercentage, enableVolumeFilter, volumeFilterMode, volumeFilterSingle, volumeFilterMin, volumeFilterMax | §26.2, §64–65 |
| Volume Strength (grpVolStrength) | 17 | showVolStrengthLabels, vsHideOnSignalBars, vsVolumeMAPeriod, vsLabelSize, vsColorByStrength, vsLabelOffset, vsEnableVolumeFilter, vsVolumeFilterMode, vsVolumeFilterSingle, vsVolumeFilterMin, vsVolumeFilterMax, vsEnableEMAFilter, vsEmaFilterPeriod, vsLowColor, vsMidColor, vsHighColor, vsMaxLabels | §26.3, §64.3–64.4 |
| Order Blocks | 19 | enableOrderBlocks, zscore_length, zscore_threshold, ob_lookback, show_bullish_ob, show_bearish_ob, prevent_overlap_ob, show_midline_ob, max_age_ob, bull_color_ob, bear_color_ob, bull_border_ob, bear_border_ob, bull_midline_ob, bear_midline_ob, show_rejections_ob, rejection_threshold_ob, useOBEMAFilter, obEMAPeriod | §6, §19, §53–54 |
| Butterworth Filter | 6 | enableButterworthFilter, bfColor, bfThickness, showBFRejection, useBFEMAFilter, bfEMAPeriod | §3, §48, §50 |
| VIDYA | 7 | showVidyaLine, vidyaUpColor, vidyaDownColor, vidyaLineThickness, showVidyaRejection, useVidyaEMAFilter, vidyaRejEMAPeriod | §3, §48, §50–52 |
| KCandle/Boost | 12 | emaLen, extendBars, maxLines, goldenAreaUpperLevel, goldenAreaLowerLevel, showKCandleLines, showGoldenArea, line25Color, line75Color, showKCandleBarcolor, kCandleBullColor, kCandleBearColor | §21, §49–52, §51 |
| Time Filters 1–3 | 12 | enableTimeFilter, timeFilter1Session, showTimeFilter1Background, timeFilter1BgColor, enableTimeFilter2, timeFilter2Session, showTimeFilter2Background, timeFilter2BgColor, enableTimeFilter3, timeFilter3Session, showTimeFilter3Background, timeFilter3BgColor | §8, §66.1 |
| VWAP Breaking Candles | 3 | showVWAPPurpleCandles, vwapPurpleBullColor, vwapPurpleBearColor | §66.2 |
| Previous Day Levels | 8 | showPrevDayClose, showPrevDayHigh, showPrevDayLow, prevDayCloseColor, prevDayHighColor, prevDayLowColor, showPrevDayLabel, enablePDAlert | §21, §26.1, §28, §66 |
| Master Trend | 15 | showMasterTrend, masterTrendBullColor, masterTrendBearColor, masterTrendEngulfBullColor, masterTrendEngulfBearColor, masterTrendLineColor, masterTrendLineStyle, masterTrendLineExtension, showMasterTrendRejection, showMasterTrendTable, showBestMTHour, mtHourWindowSize, tableTextSize, showLastSigTable, lastSigTableTextSize | §7, §21, §47, §55.4 |
| Sessions | 20 | showTokyoSession, tokyoSessionTime, tokyoSessionColor, tokyoExtensionLength, showTokyoSessionLabel, showLondonSession, londonSessionTime, londonSessionColor, londonExtensionLength, showLondonSessionLabel, showNewYorkSession, newYorkSessionTime, newYorkSessionColor, newYorkExtensionLength, showNewYorkSessionLabel, tokyoSessionLineColor, londonSessionLineColor, newYorkSessionLineColor, showSessionExternalRejection, showSessionMidlineRejection | §8, §14, §45–46 |
| Take Profit System | 4 | enableTakeProfit, applyTPTimeFilter, applyTPVWAPFilter, excludeAnomalousTPFromMTFilter | §15, §43–44 |
| TP Visual Settings | 9 | tpBullColor, tpBearColor, tpLineExtension, tpLineColor, tpAnomalyLineExtension, tpAnomalyLineColor, showTPLabels, showTPAnomalyLabels, tpLabelDistanceATR | §15, §43, §67 |
| Chart customization | 9 | ema750Color, ema750Thickness, showEMA750Rejection, vwapColor, vwapThickness, enableMTBarColor, mtBarColorBull, mtBarColorBear, mtBarColorNeutral | §47, §55.4, §66.3 |
| Alerts Settings | 27 | enableUpTriangleAlert, enableDownTriangleAlert, enableVolStrengthAlert, enableKCandleBullAlert, enableKCandleBearAlert, enableMasterTrendBullAlert, enableMasterTrendBearAlert, enableBullOBRejectionAlert, enableBearOBRejectionAlert, enableMasterTrendRejectionAlert, enableSessionBullERAlert, enableSessionBearERAlert, enableEMA750BullRejectionAlert, enableEMA750BearRejectionAlert, enableSessionMidlineBullRejectionAlert, enableSessionMidlineBearRejectionAlert, enableTPBullAlert, enableTPBearAlert, enableBFBullRejectionAlert, enableBFBearRejectionAlert, enableVidyaBullRejectionAlert, enableVidyaBearRejectionAlert, enableBullSweepAlert_TS, enableBearSweepAlert_TS, enableBPRInAlert, enableBPROutAlert, enableVolScoreAlert | §28–32, §62–63, §69–70 |

**Controllo di copertura:** la somma dei gruppi è 268; ogni nome compare una sola volta nell'indice. La mappatura è statica sul sorgente PDF e non equivale a compilazione o verifica realtime. Le sezioni referenziate documentano gli effetti e i call site principali; i casi con side effect UI/data/alert sono evidenziati nei rilievi TS-G01…TS-G131.
