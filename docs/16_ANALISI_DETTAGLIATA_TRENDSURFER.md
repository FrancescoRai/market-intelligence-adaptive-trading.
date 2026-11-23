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
