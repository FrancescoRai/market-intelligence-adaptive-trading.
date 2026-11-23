# 35 — Dossier fonte Price Action: Galen Woods, How to Trade with Price Action

Data review: 23 novembre 2026  
Source ID: **SRC-024**  
Library ID: `libfile_0fb99a745d808191926f5d5dbdc62af4`  
Version Library: 1  
File: `How To Trade Price Action.pdf`  
Metadati osservati: PDF, 6,708,431 bytes, 143 pagine.  
Stato: **PAGE_REVIEW PARZIALE — PDF pp. 2–50 lette; figure non revisionate sistematicamente; nessuna validazione empirica**.  
Autore indicato nel documento: Galen Woods; copyright 2014; First Edition October 2014.

## 1. Perimetro della review

Sono state lette le pagine PDF 2–50 (pagine stampate/front matter e capitoli 1–4, fino all'avvio del pattern Three-Bar Pullback). Le pagine PDF 114–134 erano già indicate in docs/21 §10 come lette in una precedente tranche. Non si assume che le due tranche coprano tutte le pagine intermedie o che il libro sia stato revisionato integralmente. Figure e grafici incorporati non sono stati sottoposti a visual audit in questa tranche.

La fonte è un testo didattico di Price Action pubblicato dall'autore; non è uno studio accademico di efficacia predittiva e non dimostra che i pattern descritti producano edge.

## 2. Evidenze source-backed per pagina

| Tema | Evidenza sintetizzata dalla fonte | Localizzatore |
|---|---|---|
| Definizione ampia di Price Action | L'autore usa Price Action come termine ombrello per osservazione del movimento dei prezzi, pattern di chart, bar e candlestick; nota che l'uso del termine varia | PDF pp.10–11; stampate 1–2 |
| Relazione con Dow Theory | La fonte collega le radici della PA alla Dow Theory e all'idea che il prezzo rifletta le informazioni disponibili | PDF pp.11–12; stampate 2–3 |
| Candela OHLC | La candela rappresenta open, high, low, close; body, range e shadows sono scomposizioni descrittive della stessa barra | PDF pp.13, 22–25; stampate 4, 13–16 |
| Swing e trend | La fonte descrive uptrend tramite higher highs/higher lows e downtrend tramite lower highs/lower lows | PDF p.16; stampata 7 |
| Support/resistance | La fonte propone swing pivot points come riferimenti per aree di supporto/resistenza | PDF p.17; stampata 8 |
| Trendline e channel | Trendline collega swing pivots; la parallela genera un canale usato come riferimento dinamico | PDF p.17; stampata 8 |
| Pattern + contesto | Le strategie PA combinano pattern e aree S/R; il testo invita a non trattare le configurazioni come segnali isolati | PDF pp.18–19; stampate 9–10 |
| Volume e VSA | La fonte presenta volume nella direzione del trend e VSA come filone collegato a Wyckoff; affermazione teorica dell'autore, da testare per feed/mercato | PDF p.19; stampata 10 |
| Indicatori complementari | La fonte non considera PA e indicatori necessariamente incompatibili; cita moving average come trend/dynamic S/R tool | PDF p.20; stampata 11 |
| Anti-label / lettura bar-by-bar | Il testo avverte che fissarsi sui nomi dei pattern può far perdere il contesto; propone lettura di range, body, shadows e sequenze | PDF pp.21, 29–32; stampate 12, 20–23 |
| OHLC e componenti | Range, body, upper wick e lower wick vengono usati per descrivere la barra; il range è trattato come proxy della volatilità realizzata nel periodo | PDF pp.22–25; stampate 13–16 |
| Contesto comparativo | La barra precedente funge da benchmark locale per descrivere espansione/contrazione del range e variazioni delle shadows | PDF pp.26–27; stampate 17–18 |
| Test di livelli | La fonte considera high/low della barra precedente come livelli da testare e distingue penetration con rejection da penetration con continuazione | PDF p.27; stampata 18 |
| Aspettativa e fallimento | La sequenza a tre barre formula un'aspettativa a breve e osserva conferma o fallimento; il fallimento dell'aspettativa è trattato come informazione | PDF pp.28–32; stampate 19–23 |
| Scelta mercato/contratto | Per day trading futures la fonte considera volatilità, liquidità, spread/slippage, orari attivi e peculiarità del contratto | PDF pp.33–35; stampate 24–26 |
| Overtrading | Il testo avverte contro vedere pattern ovunque; suggerisce di definire il landscape S/R e concentrarsi su pochi setup | PDF pp.35–36; stampate 26–27 |
| Reversal bar | Variante bullish: barra scende sotto il low precedente e chiude più in alto; variante bearish speculare | PDF pp.39–40; stampate 30–31 |
| Key reversal | La definizione richiede gap e close oltre l'intero range precedente; la fonte nota che è più frequente su timeframe daily e superiori | PDF pp.41–42; stampate 32–33 |
| Pin bar | La fonte descrive una lunga shadow e propone una lettura di rifiuto del livello; la spiegazione di “trapped traders” è una narrativa interpretativa dell'autore, non osservazione diretta | PDF pp.44–45; stampate 35–36 |
| Two-bar reversal | Due barre forti in direzioni opposte sono interpretate come thrust iniziale e rifiuto | PDF pp.46–47; stampate 37–38 |
| Three-bar reversal | La terza barra fornisce conferma strutturale rispetto alle prime due | PDF pp.48–50; stampate 39–41 |

## 3. Traduzione nel modello dati della Market Intelligence

La fonte è utile soprattutto come tassonomia descrittiva e come supporto alla definizione di eventi. Non autorizza a convertire automaticamente le sue interpretazioni in causalità.

| Concetto | Livello corretto nel sistema | Feature/eventi da conservare separatamente |
|---|---|---|
| OHLC | OBSERVED se il feed è verificato | O, H, L, C, timestamp, venue/feed, sessione |
| Range | DERIVED | H-L, range normalizzato per volatilità e timeframe |
| Body | DERIVED | C-O, body/range, close location |
| Upper/lower wick | DERIVED | lunghezza assoluta/relativa, posizione nel range |
| Swing pivot | DERIVED con regola di conferma | pivot candidate time, confirmation time, lookback/lookforward, repaint policy |
| Trend HH/HL o LH/LL | INFERRED da swing confermati | sequenza, timeframe, stato e invalidazione |
| Support/resistance | DERIVED/INFERRED secondo metodo di costruzione | pivot source, zone width, touches, penetration, close-through, retest, age |
| Trendline/channel | DERIVED | pivot anchors, slope, construction time, update policy |
| Bar test | EVENT osservabile solo con regola precisa | approach, touch, penetration, close, rejection/continuation, next-bar response |
| Reversal bar / pin bar | PATTERN_EVENT | geometria esatta e parametri; interpretazione separata |
| “Buying/selling pressure” | INFERRED, non OBSERVED dal solo wick | richiede quote/trade aggressor o altra misura di order flow per una lettura più diretta |
| “Trapped traders” | HYPOTHESIS/NARRATIVE | non inferire identità o posizioni da una singola candela |
| Volume + price | FEATURE_SET | volume source, venue, sessione, contract; non sommare due volte VSA e pattern derivati dalla stessa barra |
| Failed expectation | EVENT/INFERENCE | aspettativa registrata ex-ante, deadline, invalidazione e outcome osservato |

## 4. Correzioni epistemiche necessarie

### 4.1 Wick non equivale ad aggressione osservata

La fonte interpreta la upper shadow come selling pressure e la lower shadow come buying pressure. Nel sistema questa è una lettura convenzionale, non un dato diretto su aggressor side, aggressività degli ordini o identità dei partecipanti. Una wick è il risultato netto del percorso dei prezzi nel timeframe; senza trade/quote e regole di aggressor classification non identifica chi ha agito né perché.

### 4.2 “Rejection” deve essere operazionalizzata

Una candela che penetra un livello e chiude all'interno non prova da sola una rejection strutturale. Registrare almeno:
- livello/area e provenienza;
- touch vs penetration e profondità;
- close rispetto al livello e alla zona;
- durata e numero di osservazioni;
- follow-through, retest e acceptance successiva;
- timeframe e feed.

La lettura resta un'interpretazione fino alla formalizzazione e al test.

### 4.3 “Trapped traders” non è una spiegazione causale

La descrizione del pin bar come falsa rottura che intrappola operatori è attribuita alla fonte. Non è possibile inferire posizioni aperte, stop colpiti, intenzioni o P&L dei partecipanti dalla forma della candela. Questa narrativa non deve entrare nel grafo causale come fatto.

### 4.4 Pattern names non devono generare evidenze indipendenti

Pin bar, reversal bar, hammer/shooting star e alcune definizioni di sweep/reclaim possono descrivere porzioni sovrapposte della stessa geometria. Il sistema conserva:
- primitive grezze;
- regole di pattern specifiche della fonte;
- evento normalizzato condiviso;
- interpretazione metodologica attribuita.

Un pattern composito non incrementa automaticamente il conteggio delle evidenze.

## 5. Definizioni candidate e differenze da preservare

Le definizioni del libro sono source-specific. Il registry deve consentire più versioni:
- Reversal bar: penetrazione oltre il massimo/minimo precedente e close in direzione opposta; la definizione è meno restrittiva della key reversal.
- Key reversal: gap open oltre il range precedente e close oltre il lato opposto; non generalizzare ai timeframe intraday senza gap reali del feed.
- Pin bar: geometria di lunga shadow; la soglia quantitativa non è standardizzata nel testo esaminato.
- Three-bar reversal: sequenza a tre barre con struttura e conferma; non equiparare automaticamente a Wyckoff Spring/UTAD, ICT sweep/MSS o CRT.
- Support/resistance: aree costruite da swing pivot; non è definita una formula universale per clustering, larghezza o decay.

## 6. Implicazioni per il Reference Map e il Methodology Router

1. I pivot devono essere confermati point-in-time: la barra che rende visibile un pivot e la barra che ne conferma la regola non coincidono necessariamente.
2. Support/resistance va memorizzato come zone/reference con origine, timeframe, regola, ampiezza e lifecycle, non come singolo prezzo senza provenance.
3. I test dei livelli devono distinguere touch, wick penetration, close beyond, reclaim, retest, continuation e failure.
4. I pattern sono applicabili solo se il feed/timeframe e la definizione sono coerenti.
5. La stessa osservazione può essere descritta da PA classica, Wyckoff, ICT/SMC o CRT; il Router deve mantenere definizioni concorrenti e dipendenze comuni.
6. I risultati futures intraday del libro non si trasferiscono automaticamente a XAUUSD CFD, spot OTC, GC, NQ, Nasdaq index o CFD Nasdaq.

## 7. Gap che restano aperti

- Completare lettura del documento, incluse le sezioni su pattern, chart patterns, strategie, S/R, channels e trading records.
- Visual review delle figure usate per definire pattern e swing.
- Estrarre definizioni operative per tutte le figure con coordinate e regole, senza inventare soglie mancanti.
- Confrontare con Murphy, Defendi, Nison, Ross, Wyckoff, ICT/SMC e CRT.
- Verificare la trasferibilità e il valore incrementale con dataset point-in-time e costi.
- Non è stato testato alcun pattern e non è dimostrato alcun edge.

## 8. Changelog

- 2026-11-23: review pagine PDF 2–50; aggiornamento source-backed di SRC-024. Nessuna acquisizione binaria, hash, OCR o validazione quantitativa eseguiti.
