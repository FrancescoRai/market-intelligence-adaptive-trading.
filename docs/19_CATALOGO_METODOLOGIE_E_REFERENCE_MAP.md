# 19 — Catalogo generale delle metodologie, dei modelli di mercato e delle famiglie di evidenze

Versione: 0.1 — 23 novembre 2026  
Stato: **TASSONOMIA ARCHITETTURALE INIZIALE — da verificare contro l'intero corpus di 86 PDF e fonti primarie**  
Dipendenze: docs/05 Knowledge & Methodology Engine; docs/11 Blueprint; docs/14 Operating Intelligence; docs/17 Contratto di integrazione.

---

## 1. Perché questo catalogo è necessario

Il progetto non può essere sviluppato come una sequenza di piccoli detector scelti perché sono facili da implementare o perché compaiono nei tre Pine già analizzati. FVG, sweep e sessioni sono una parte limitata del dominio. La Market Intelligence deve conoscere, confrontare e saper applicare — quando i prerequisiti lo consentono — un insieme molto più ampio di modelli, metodologie, strumenti di analisi e contesti.

Questo catalogo crea una mappa di lavoro che include, senza privilegiare una scuola:
- Price Action classica e strutturale, supporti/resistenze, trendline, canali e pattern;
- Auction Market Theory, Volume Profile, Market Profile, VWAP e varianti anchored;
- Wyckoff e le sue fasi, eventi e schematics;
- ICT, Smart Money Concepts (SMC), PD Arrays e concetti collegati;
- CRT / Candle Range Theory e varianti che emergeranno dalle fonti;
- IPDA, dealing range, IRL/ERL e delivery;
- liquidità, swing, stop pools, sweep, inducement e target;
- supply/demand, order blocks, breaker, mitigation e imbalance;
- market structure, trend, momentum, volatilità e modelli quantitativi;
- livelli istituzionali e riferimenti multi-sessione/multi-timeframe;
- order flow, footprint, delta, CVD, open interest e dati derivati;
- macroeconomia, intermarket, positioning, sentiment, news e geopolitica;
- gestione del rischio, execution e valutazione statistica.

La tassonomia è una mappa di scoperta, non un'affermazione che ogni concetto sia universalmente definito, presente nei PDF, disponibile nei feed o profittevole. Le definizioni vanno ricondotte a fonti, versioni e autori specifici. Il catalogo crescerà in base al corpus e alla ricerca documentale, non soltanto agli esempi citati in conversazione.

## 2. Architettura a livelli: non confondere fatti, pattern e interpretazioni

Ogni concetto deve essere collocato in uno o più livelli espliciti:

1. **Market observations:** OHLC, quote, spread, volume/tick volume, transazioni, calendario, dati macro pubblicati, posizionamento e contenuti esterni.
2. **Deterministic primitives:** swing, range, pivot confermati, livelli, session boundaries, VWAP, profili, volatilità, deviazioni, volume delta quando disponibile, interazioni prezzo-livello.
3. **Pattern/event detectors:** break, reclaim, rejection, acceptance, sweep, displacement, imbalance, spring, upthrust, failed auction, opening-range break, ecc.
4. **Methodology interpretation:** Wyckoff accumulation/distribution, ICT/SMC narrative, CRT setup, IPDA delivery, auction rotation, trend-following, mean reversion e altre lenti.
5. **Context and regime:** regime multi-timeframe, sessione, macro, intermarket, liquidità, volatilità, calendario e qualità dei dati.
6. **Scenario reasoning:** spiegazioni concorrenti, trigger, invalidazioni, percorsi alternativi e orizzonti.
7. **Opportunity assessment:** confronto tra framework applicabili, costi, rischio, qualità delle evidenze e scelta esplicita di WAIT/NO_OPPORTUNITY quando necessario.
8. **Risk and evaluation:** limiti deterministici, simulazione, ledger, validazione out-of-sample e misurazione.

Un medesimo fatto può essere interpretato da più metodologie. Il fatto grezzo non va duplicato; le interpretazioni restano distinte, attribuite e versionate.

## 3. Tassonomia delle famiglie

### 3.1 Price Action classica e supporti/resistenze

Concetti da censire:
- supporto/resistenza orizzontali, statici e dinamici;
- swing high/low, pivot, massimi/minimi precedenti;
- zone, livelli puntuali, cluster e aree di congestione;
- supporto/resistenza trasformati (role reversal);
- trendline, canali, median line e parallel channels;
- range, box, consolidamento, breakout e false breakout;
- retest, throwback, pullback, rejection, acceptance e failed breakout;
- massimi/minimi giornalieri, settimanali, mensili e annuali;
- opening range, initial balance e range overnight;
- round numbers, figure intere e mezze figure;
- candlestick patterns: pin bar, engulfing, inside/outside bar, doji, marubozu e varianti;
- chart patterns: double top/bottom, head and shoulders, triangles, flags, wedges, rectangles e pattern armonici se presenti nelle fonti.

Non trattare ogni tocco come conferma indipendente. Definire: origine del livello, metodo di costruzione, timeframe, numero e qualità delle reazioni, distanza, invalidazione, scadenza, sovrapposizioni e dipendenza da un medesimo movimento. Una zona non deve essere trasformata arbitrariamente in una linea precisa.

### 3.2 Struttura del mercato e trend

Concetti:
- sequenze HH/HL/LH/LL e swing interni/esterni;
- BOS, CHoCH, MSS, market structure shift e varianti;
- trend primario, secondario, microstruttura e allineamento multi-timeframe;
- trend continuation, pullback, exhaustion, transition e range;
- break confermato a close vs wick breach vs intrabar;
- displacement, impulsive leg, retracement e dealing leg;
- trendline break e struttura basata su close;
- regime classification: directional, rotational, compressed, expanding, volatile, quiet, transitional.

BOS/CHoCH/MSS non hanno definizione unica: registrare swing source, close/wick policy, timeframe, soglia, conferma e autore della variante. Non costruire un singolo “trend score” che mescoli segnali correlati senza dipendenze.

### 3.3 Wyckoff: accumulazione, distribuzione e schematics

Censire e formalizzare almeno:
- trading range e cause/effects;
- Accumulation e Re-Accumulation;
- Distribution e Re-Distribution;
- Phase A–E, con varianti e limiti;
- Preliminary Support (PS), Selling Climax (SC), Automatic Rally (AR), Secondary Test (ST);
- Spring, Test, Sign of Strength (SOS), Last Point of Support (LPS), Backup (BU);
- Preliminary Supply (PSY), Buying Climax (BC), Automatic Reaction (AR), Secondary Test (ST);
- Upthrust (UT), UTAD, Sign of Weakness (SOW), Last Point of Supply (LPSY);
- Effort vs Result, cause building, absorption e volume spread analysis quando la fonte li definisce;
- Wyckoff schematics classici e varianti moderne, con eventi mancanti, sequenze alternative e casi non canonici.

Il sistema non deve etichettare un range come accumulazione soltanto perché si osserva una fase laterale. Richiedere sequenza, contesto, evidenze volume/price disponibili, conferme successive e invalidazioni. Le fasi possono essere riconosciute retrospettivamente con maggiore sicurezza: il ledger deve conservare quando l'ipotesi era effettivamente formulabile, senza anticipare informazioni future.

### 3.4 ICT, Smart Money Concepts e Price Delivery Arrays

Catalogare come framework e sottofamiglie distinte, evitando di assumere che tutti gli autori usino gli stessi significati:
- dealing range, equilibrium, premium e discount;
- liquidity pools: BSL/SSL, equal highs/lows, relative equal highs/lows;
- liquidity sweep/grab, raid, inducement e liquidity draw;
- displacement, fair value gap, inverse FVG e imbalance;
- Order Block, breaker block, mitigation block e rejection block;
- consequent encroachment e midpoint;
- balanced price range (BPR);
- rejection block e vacuum/inefficiency se definiti dalla fonte;
- market structure shift, BOS/CHoCH e swing/internal structure;
- PD Arrays (Price Delivery Arrays): catalogare ogni tipo separatamente e non ridurli a una lista indistinta;
- premium/discount arrays, liquidity void, volume imbalance e opening gaps;
- session timing, kill zones, daily/weekly profiles e time-based models;
- Judas swing, liquidity run, power of three / AMD;
- SMT divergence e relative-strength comparison tra strumenti correlati;
- daily bias, weekly bias e narrative multi-timeframe;
- IPDA lookback/delivery concepts quando supportati dalla fonte.

Per ogni concetto registrare autore/fonte/versione, definizione operativa esatta, condizioni, timeframe, sequenza, invalidazione e varianti. La terminologia SMC spesso riutilizza o modifica concetti ICT e price action: sinonimi e relazioni vanno registrati, non fusi automaticamente. Un “Order Block” non prova un ordine istituzionale né la presenza identificata di una banca.

### 3.5 CRT — Candle Range Theory e modelli basati sul range della candela

CRT deve essere censita come famiglia autonoma. Non fissare una definizione unica sulla base del solo acronimo. Raccogliere le varianti presenti nel corpus e nelle fonti:
- candela/range di riferimento e timeframe;
- high/low, midpoint/equilibrium e intervallo operativo;
- sweep di un estremo e re-entry nel range;
- range expansion, inversione o continuazione;
- condizioni di conferma, retest e target;
- sessione e finestre temporali;
- invalidazione e casi in cui il pattern fallisce;
- varianti multi-candle, multi-timeframe e nested range.

Il catalogo deve mantenere le versioni distinte fino a quando le fonti non dimostrano equivalenza. Non codificare un setup CRT perché “somiglia” a un liquidity sweep generico.

### 3.6 IPDA, dealing range e liquidity delivery

Concetti:
- dealing range selezionato e relativa origine;
- IRL/ERL e relazioni con livelli interni/esterni;
- BSL/SSL, liquidity pools e draw on liquidity;
- equilibrium, premium/discount;
- imbalance/FVG e relazioni con il range;
- sequenze di delivery e possibili rotazioni IRL↔ERL;
- timeframe e lookback utilizzati dalla fonte;
- livelli target, livelli attraversati e livelli ancora intatti.

La classificazione geometrica interno/esterno è una feature; l'interpretazione IPDA richiede definizione del dealing range e regole della fonte. Non assumere che ogni FVG sia IRL, target o causa del movimento.

### 3.7 Auction Market Theory, Market Profile e Volume Profile

Concetti:
- auction process, balance/imbalance, acceptance/rejection;
- value area, Value Area High (VAH), Value Area Low (VAL), Point of Control (POC);
- developing POC/value area e profili completati;
- High Volume Nodes (HVN), Low Volume Nodes (LVN), volume shelves;
- single prints, excess, poor highs/lows, initial balance;
- session profile, daily/weekly/composite/anchored profiles;
- volume distribution, rotations, failed auction e responsive vs initiative activity;
- TPO/Market Profile vs Volume Profile: non sono lo stesso dato;
- volume per prezzo, tick aggregation, session definition e feed provenance.

Specificare sempre: sorgente del volume, granularità, session template, timezone, value-area algorithm, row size/tick aggregation, developing vs completed, futures centralizzati vs CFD proxy. Un profilo costruito su tick volume CFD non va presentato come volume exchange consolidato.

### 3.8 VWAP e benchmark di prezzo/volume

Famiglie da censire:
- session VWAP;
- anchored VWAP da swing, evento, earnings/macro release, high/low o data scelta;
- weekly/monthly VWAP;
- rolling VWAP;
- VWAP bands e deviazioni standard;
- VWAP cross, reclaim, rejection, slope e distance;
- multi-anchor con gerarchia e criteri di selezione;
- VWAP come benchmark dinamico, supporto/resistenza contestuale o misura di fair value.

Contratto minimo: tipo di VWAP, anchor timestamp e motivazione, reset/sessione, fonte volume, formula, timezone, bands, dati mancanti, disponibilità point-in-time. Distinguere VWAP da moving average e da POC. Con volume CFD/tick non dichiarare equivalenza con VWAP istituzionale calcolata su futures centralizzati.

### 3.9 Livelli istituzionali e reference map

Il termine “livello istituzionale” non deve diventare un'etichetta di autorità senza prova. Il sistema deve mantenere un Reference Registry con categorie e provenienza:
- Previous Day/Week/Month High/Low/Close;
- prior settlement e futures reference quando disponibili;
- session high/low, overnight high/low, Asia/London/New York range;
- opening price, cash open, futures open, daily open e weekly open;
- opening range e initial balance;
- swing highs/lows, equal highs/lows e liquidity pools;
- range extremes, midpoint, equilibrium, premium/discount;
- VWAP session/anchored e bands;
- POC, VAH/VAL, HVN/LVN;
- gap levels, unfilled gaps, weekly/monthly gaps;
- round numbers e livelli psicologici;
- livelli derivati da opzioni (gamma exposure, call/put walls, zero-gamma) solo con provider, metodologia, timestamp e copertura espliciti;
- futures volume/open-interest references e COT positioning, senza confondere posizionamento settimanale con livelli intraday;
- livelli macro/evento, release price, reaction high/low e pre-event range.

Ogni reference deve avere ID, tipo, strumento/feed, timeframe, formula o fonte, origin_time, available_at, prezzo/intervallo, session/calendar, lifecycle, invalidazione, priorità e legami con altri riferimenti. I livelli sovrapposti restano distinti ma possono essere raggruppati in confluence cluster; il cluster non crea una nuova evidenza indipendente.

### 3.10 Supply/Demand, Order Blocks e zone

Catalogare separatamente:
- supply/demand zones classiche;
- order blocks per ogni definizione/autore;
- breaker, mitigation e rejection blocks;
- base candles, last opposing candle, impulse origin;
- imbalance/displacement qualification;
- mitigation, touch, partial fill, full fill, invalidation, expiry;
- nested/overlapping zones, timeframe e source IDs.

Non assumere che una zona rappresenti ordini pendenti reali o istituzionali. Distinguere zona geometrica, ipotesi metodologica e flusso ordini osservato.

### 3.11 Liquidità e microstruttura

Concetti:
- equal highs/lows, clustered highs/lows, stop pools;
- sweep, stop run, raid, failed breakout, reclaim;
- internal/external liquidity;
- resting liquidity, order book depth, imbalance, spread e resilienza;
- bid/ask aggressor volume, footprint, delta, cumulative volume delta (CVD);
- absorption, exhaustion, iceberg/hidden liquidity soltanto se il feed consente inferenze affidabili;
- futures open interest, volume e basis;
- liquidity gaps, thin books e slippage.

OHLC wick/body e tick volume sono proxy, non misure dirette di aggressor flow o ordini istituzionali. Le feature order-book/footprint richiedono dati granulari e provider adatti; in loro assenza lo stato è unavailable, non stimato arbitrariamente.

### 3.12 Volatilità, range e statistiche quantitative

Famiglie:
- True Range, ATR (RMA/Wilder, SMA e altre formule);
- realized volatility, Parkinson/Garman-Klass/Rogers-Satchell se dati disponibili;
- range expansion/contraction, compression, volatility regime;
- standard deviation, z-score, percentile e rank;
- Bollinger/Keltner channels, ATR bands e volatility envelopes;
- efficiency ratio, directional efficiency, autocorrelation e momentum;
- mean reversion, trend following, breakout e statistical arbitrage come famiglie di ipotesi;
- seasonality intraday/weekday/monthly e calendar effects;
- distribution tails, gaps, jumps e event volatility.

Ogni feature conserva formula/versione, input, warm-up, timeframe, annualizzazione/unità e disponibilità. Nessun indicatore è un metodo autonomo senza contesto e regole decisionali.

### 3.13 Sessioni, tempo e ciclicità

Censire:
- sessioni Asia/Tokyo, London, New York, futures electronic/regular trading hours;
- session overlap, lunch, opens/closes, settlement;
- kill zones e time windows specifiche di ciascun framework;
- daily/weekly/monthly opens e range;
- opening drive, initial balance e opening range breakout;
- AMD e Quarterly Theory, con definizioni attribuite;
- session/day-of-week/month-of-year statistics.

Le sessioni dipendono da strumento, venue, provider, daylight saving e calendario festivo. Gli offset fissi dei Pine sono varianti legacy, non definizioni universali. Non attribuire un comportamento causale a un'ora del giorno senza validazione per strumento e periodo.

### 3.14 Indicatori tecnici e sistemi classici

Inventario da verificare nelle fonti:
- medie mobili SMA/EMA/WMA/HMA e ribbon;
- RSI, Stochastic, CCI, ROC, Momentum;
- MACD e divergenze;
- ADX/DMI;
- SuperTrend, Parabolic SAR;
- Ichimoku;
- Bollinger Bands, Keltner Channels, Donchian;
- oscillatori volume e breadth;
- custom filters (Butterworth, VIDYA e varianti);
- divergence, con pivot origin e confirmation time;
- indicator ensembles e sistemi multi-condition.

Catalogare formula, parametri, fonte, timeframe, warm-up, repaint/lookahead, dipendenze e ruolo (feature, filter, trigger, exit, display). Non contare indicatore e composite che lo contiene come due conferme.

### 3.15 Macro, intermarket, positioning e sentiment

Integrare, con dati puntuali e provenienza:
- policy rate, curva Treasury, real yields, breakeven inflation;
- USD/DXY, valute principali e cross-asset;
- inflazione, occupazione, crescita, consumi, salari, credito e liquidità;
- Fed/ECB/BoE/BoJ e comunicazioni ufficiali;
- aste Treasury, issuance, term premium e condizioni finanziarie;
- oro, argento, energia, rame, equity index, bond e volatilità;
- COT, futures positioning, ETF flows, options positioning/volatility e open interest;
- news, geopolitica, policy, sanzioni e shock;
- sell-side/strategist consensus;
- retail/social sentiment, Reddit/community, crowd attention e disagreement.

Separare dato osservato, consenso, previsione, revisione e interpretazione. Il sentiment retail non è posizionamento futures; COT non è dato intraday; options gamma non è universale né osservabile senza provider. Ogni fonte ha frequenza e ritardo propri.

### 3.16 Gestione rischio, esecuzione e valutazione

Catalogare:
- sizing per rischio monetario/percentuale e volatilità;
- stop strutturale, stop volatility-based e invalidazione metodologica;
- target, R-multiple, scaling, partial, break-even e trailing;
- spread, commissioni, swap, slippage, latency e fill assumptions;
- expectancy, profit factor, drawdown, MAE/MFE, risk of ruin;
- calibration, reliability, Brier/log loss per probabilità valide;
- walk-forward, out-of-sample, regime split, robustness e sensitivity;
- portfolio exposure, correlation, concentration e event risk.

Un backtest deve distinguere segnale, ordine simulato, fill ipotetico e costi. Nessun risultato dei tre Pine è assunto come edge verificato.

## 4. Scheda obbligatoria per ogni metodologia

Ogni metodologia, variante o setup deve avere una scheda versionata con:

| Campo | Contenuto richiesto |
|---|---|
| Identity | methodology_id, nome canonico, sinonimi, autore/scuola, versione |
| Source | document_id, hash, URL/provider, pagina/sezione, data e citazione |
| Scope | strumenti, venue/feed, timeframe, sessioni, orizzonte |
| Purpose | fenomeno che intende descrivere o sfruttare |
| Preconditions | prerequisiti e contesto necessario |
| Inputs | primitive, dati esterni, feature, qualità e granularità |
| Sequence | stati/eventi ordinati, condizioni e timeout |
| Trigger | condizione che rende l'ipotesi operativa/osservabile |
| Invalidation | condizione di falsificazione, invalidazione e scadenza |
| Alternatives | interpretazioni concorrenti e controevidenze |
| Dependencies | primitive/event IDs, correlazioni e doppio conteggio |
| Failure modes | casi di fallimento, ambiguità, look-ahead, repaint |
| Output | evidenze, stato, scenario, confidence type e motivazione |
| Validation | test, replay, campione, metriche, costi e limiti |
| Status | stato documentale, implementativo e di validazione separati |

Stati documentali: UNMAPPED, SOURCE_FOUND, EXTRACTED, FORMALIZED, REVIEWED, CONFLICTING_DEFINITIONS.  
Stati implementativi: NOT_IMPLEMENTED, PRIMITIVE_AVAILABLE, ADAPTER_DRAFT, IMPLEMENTED, DEPRECATED.  
Stati di validazione: UNTESTED, UNIT_TESTED, REPLAY_TESTED, OUT_OF_SAMPLE_TESTED, LIVE_OBSERVED, VALIDATED_WITH_LIMITS.  
Non collassare questi assi in un solo badge “verified”.

## 5. Methodology Router: applicabilità, non voto

Per ogni strumento e orizzonte, il Router:
1. costruisce il contesto comune da dati verificabili;
2. seleziona le metodologie potenzialmente applicabili sulla base di prerequisiti espliciti;
3. valuta ogni framework separatamente;
4. registra evidenze favorevoli, contrarie, mancanti e dipendenze;
5. mantiene interpretazioni concorrenti se più lenti descrivono il mercato;
6. segnala conflitti di definizione e di timeframe;
7. confronta qualità dati, rischio evento, liquidità, costi e invalidazioni;
8. propone uno scenario o WAIT/NO_OPPORTUNITY, spiegando perché.

Stati di risposta: APPLICABLE, PARTIALLY_APPLICABLE, NOT_APPLICABLE, INSUFFICIENT_DATA, CONFLICTING_DEFINITIONS, UNVALIDATED. Una metodologia non applicabile non è “sbagliata”; semplicemente i suoi prerequisiti non sono presenti. Una metodologia non validata può essere studiata e mostrata come ipotesi, ma non elevata a edge dimostrato.

## 6. Confluence e anti-double-counting

La confluence non è la somma del numero di etichette. Per ogni evidenza conservare:
- raw observation condivisa;
- detector che l'ha interpretata;
- metodologia e versione;
- input e feature upstream;
- correlation_group_id;
- causal/dependency graph;
- indipendenza nota o sconosciuta.

Esempio: stesso wick oltre PDH può produrre sweep detector, ICT liquidity raid e Wyckoff upthrust candidate. Sono tre interpretazioni collegate alla stessa interazione, non tre prove indipendenti. Una VWAP session e una VWAP anchored possono condividere la stessa sorgente volume e prezzo; le dipendenze restano visibili. Una Master Trend che incorpora EMA/RSI non vale come conferma aggiuntiva alle sue componenti.

## 7. Ricerca e studio degli 86 PDF

Il corpus di 86 PDF trading deve essere esaminato integralmente, non soltanto indicizzato per parole chiave. Per ciascun documento:
- inventario e hash;
- estrazione pagina per pagina e report OCR/figure/tabelle;
- mappa capitoli e concetti;
- schede per metodologie e varianti;
- esempi e case study con sequenza point-in-time;
- definizioni discordanti e fonti mancanti;
- domande aperte e riferimenti pagina;
- review umana/tecnica e stato di completezza.

Non presumere che i nomi citati in questo catalogo siano tutti presenti nei PDF. La ricerca esterna può ampliare il catalogo, ma non sostituisce le fonti originarie né la loro attribuzione.

## 8. Roadmap di lavoro — ampiezza prima della codifica

La roadmap è deliberatamente più ampia dei test FVG/session/liquidity già scritti:

**A. Domain inventory**
- estrarre l'indice completo dei concetti dai documenti 00–10 e dagli 86 PDF;
- costruire un inventario canonico di scuole, metodologie, setup, indicatori e reference;
- individuare sinonimi, varianti, sovrapposizioni e contraddizioni;
- non scegliere ancora una strategia vincente.

**B. Formalization**
- schede per famiglie e setup;
- definizioni operative e sequenze causali;
- prerequisiti, invalidazioni, timeframe e dati necessari;
- casi positivi, negativi, borderline e controesempi;
- separazione tra concetti descrittivi e regole tradabili.

**C. Market reference foundation**
- Reference Registry tipizzato per livelli statici/dinamici, zone, range, VWAP, Profile, sessione e livelli macro;
- lifecycle, provenance, confluence clusters e available_at;
- livelli per XAUUSD e Nasdaq con calendari/feed appropriati.

**D. Methodology engine**
- primitive condivise;
- adapter per metodologia con definizioni versionate;
- state machines per sequenze complesse;
- dependency graph e correlation groups;
- nessuna fusione di definizioni discordanti.

**E. Intelligence and research**
- ricerca web/news/social e macro/intermarket;
- scenario generation/challenge;
- analoghi storici e Forecast Ledger;
- misurazione del contributo incrementale di ogni famiglia.

**F. Validation**
- test deterministici;
- replay point-in-time;
- parity delle fonti quando disponibili;
- out-of-sample, costi, sensitivity e regime split;
- nessuna promessa di accuratezza senza misurazione.

I test già aggiunti a FVG, sessioni e liquidity sono una tranche di qualità tecnica sulle primitive presenti; non costituiscono la roadmap principale né una misura della completezza del sistema.

## 9. Ordine di priorità documentale immediato

1. Inventario completo delle metodologie e dei concetti nei documenti già presenti, non soltanto nei tre Pine.
2. Price Action e supporti/resistenze con tassonomia e regole di costruzione/lifecycle.
3. Reference Map: livelli istituzionali, sessioni, VWAP, Volume/Market Profile, opening range e riferimenti multi-timeframe.
4. Wyckoff: schematics, fasi, eventi, sequenze e invalidazioni.
5. ICT/SMC/PD Arrays/IPDA: concetti, definizioni concorrenti e dipendenze.
6. CRT: confronto delle varianti e formalizzazione della fonte.
7. Auction/Order Flow/Positioning e requisiti dati.
8. Macro/intermarket/news/social e integrazione con scenari.
9. Collegamento ai tre Pine, senza lasciarli definire da soli l'intero universo metodologico.

Questo ordine organizza l'analisi; non implica che un framework abbia priorità economica o maggiore efficacia.

## 10. Criteri di accettazione del catalogo

Il catalogo non è completo quando contiene un elenco di nomi. È accettabile quando:
- ogni famiglia è suddivisa in concetti e varianti;
- ogni definizione ha fonte e provenienza, oppure è marcata come domanda di ricerca;
- sono espliciti input, prerequisiti, sequenza, trigger, invalidazioni e limiti;
- sono distinte le definizioni concorrenti;
- le primitive condivise sono separate dalle interpretazioni metodologiche;
- ogni metodologia è collegata a dati e timeframe necessari;
- i livelli e le zone hanno identità e lifecycle;
- le dipendenze e i doppi conteggi sono rappresentabili;
- esistono casi positivi, negativi e controesempi;
- le lacune del corpus e dei feed sono dichiarate;
- non è stata scelta una strategia unica per semplificare il sistema.

## 11. Stato e limiti

- Tassonomia iniziale: scritta in questo documento.
- Inventario esaustivo degli 86 PDF: NON COMPLETATO.
- Schede metodologiche verificate: NON COMPLETATE.
- Reference Registry completo: NON IMPLEMENTATO.
- VWAP e Volume/Market Profile MIE: NON IMPLEMENTATI come registry condiviso.
- Wyckoff/CRT/ICT/SMC adapters: NON IMPLEMENTATI.
- Market Intelligence esterna/social: specificata in docs/14 e docs/17, non operativa.
- Test già presenti: coprono soltanto alcune primitive tecniche; non misurano copertura metodologica.
- Test eseguiti: NO.
- Nessuna modifica runtime, nessun adapter autorizzato, nessun ordine.

La regola guida è: **ampiezza della conoscenza, profondità delle definizioni, precisione della causalità e validazione separata**. Non costruire una macchina che riconosce bene un solo pattern ma non comprende il resto del mercato.


## Approfondimento Price Action e Reference Map

La specifica funzionale dettagliata per livelli, zone, range, period/session references, VWAP, Volume/Market Profile, opzioni/futures references, interazioni e lifecycle è in [docs/20_PRICE_ACTION_REFERENCE_MAP.md](20_PRICE_ACTION_REFERENCE_MAP.md). Il catalogo 19 definisce il perimetro metodologico; il documento 20 definisce il primo contratto funzionale per una sua area centrale.


## Avvio verifica sulle fonti reali

L'inventario dei file Library e la prima estrazione source-backed sono registrati in [docs/21 — Inventario corpus 86 PDF](21_INVENTARIO_CORPUS_86_PDF.md) e [docs/22 — Analisi preliminare delle fonti PA/Wyckoff/ICT/CRT](22_ANALISI_FONTI_PRICE_ACTION_WYCKOFF_ICT_CRT.md). Docs/21 censisce 86 PDF candidati; docs/22 collega i primi estratti a documenti e pagine. Il censimento non equivale a studio completo: hash/page count, deduplica, review integrale e formalizzazione restano aperti.


## Matrice comparativa cross-methodology — 23 novembre 2026

La prima matrice source-backed tra Price Action, Wyckoff, ICT/SMC e CRT è in [docs/23_MATRICE_COMPARATIVA_PRICE_ACTION_METODOLOGIE.md](23_MATRICE_COMPARATIVA_PRICE_ACTION_METODOLOGIE.md). Distingue geometria, evento osservabile, interpretazione metodologica e narrativa causale; conserva le definizioni attribuite alle fonti e impedisce equivalenze automatiche tra false breakout, Spring, liquidity raid e CRT purge. È preliminare: le fonti e le varianti del corpus non sono ancora state completate.

## Estensione istituzionale — Market Structure, Positioning ed Execution

La tassonomia include ora una lente istituzionale distinta dalle sole metodologie grafiche/retail. Il framework operativo di ricerca è in [docs/24_INSTITUTIONAL_MARKET_STRUCTURE_POSITIONING_EXECUTION.md](24_INSTITUTIONAL_MARKET_STRUCTURE_POSITIONING_EXECUTION.md).

Famiglie da censire e confrontare:
- microstruttura: order book, quote, spread, profondità, aggressor classification, resilienza, adverse selection e market impact;
- partecipanti e mandati: asset manager, hedge fund/CTA, dealer, swap dealer, market maker, HFT/liquidity provider, hedger commerciali, corporate, sovereign e retail;
- inventory/risk transfer: apertura/chiusura, hedge, roll, spread, basis, collateral e deleveraging;
- opzioni: surface, skew, term structure, Greeks, dealer/customer positioning e hedging;
- futures/positioning: curve, expiry, settlement, OI, COT per categoria e report type;
- execution: VWAP, TWAP, POV, arrival price, implementation shortfall, spread, fees e market impact;
- macro/intermarket: tassi nominali/reali, USD, curve, equity futures, volatilità, credito, commodities e flussi cross-asset.

Questa estensione non presume la disponibilità dei dati L2/L3, opzioni o execution proprietaria. Ogni famiglia deve dichiarare prerequisiti, latenza, qualità, mapping dello strumento e livello di inferenza consentito. “Istituzionale” non è un'etichetta assegnabile da una candela o da un volume elevato.

## Matrice di capacità dei dati e prerequisiti istituzionali

La capability matrix MT5/broker/provider è in [docs/25_DATA_CAPABILITY_MATRIX_MT5_BROKER_INSTITUTIONAL.md](25_DATA_CAPABILITY_MATRIX_MT5_BROKER_INSTITUTIONAL.md). La disponibilità delle API MT5 non garantisce la presenza di DOM, OI, volume exchange o dati opzioni sul singolo simbolo. Ogni metodologia deve rispettare gli stati AVAILABLE_VERIFIED, AVAILABLE_LIMITED, BROKER_DEPENDENT_UNVERIFIED, EXTERNAL_PROVIDER_REQUIRED, NOT_AVAILABLE, STALE_OR_INCOMPLETE e LICENSE_RESTRICTED.

## Microstruttura ed execution: tassonomia operativa

La famiglia è scomposta in: quote/spread; depth e order book imbalance; order-level events/cancellazioni/replenishment; trade signing/aggressor flow; absorption/resiliency/adverse selection; price impact (Amihud/Kyle); liquidity stress/toxicity (VPIN come misura controversa); execution algorithms (VWAP/TWAP/POV/passive/aggressive); execution benchmarks (arrival price/implementation shortfall); transaction cost analysis. Requisiti, limiti, capability L0–L6, mapping XAUUSD/Nasdaq e piano di validazione sono in [docs/26_MICROSTRUCTURE_AND_INSTITUTIONAL_EXECUTION_RESEARCH.md](26_MICROSTRUCTURE_AND_INSTITUTIONAL_EXECUTION_RESEARCH.md).

Non equiparare market structure a market microstructure. Non classificare absorption, spoofing o institutional intent da OHLC. Le metriche che condividono feed e trasformazioni devono condividere dependency_group.

## Dealer positioning, opzioni, hedging e price discovery

Nuova famiglia: OI per strike/expiry; option flow; IV surface/skew/term structure; Greeks; dealer inventory attribuita; GEX/DEX e gamma flip model-based; hedging condizionale e cross-hedging; FX internalisation; futures price discovery; auction/open-close imbalance (NOII) e session-state. Requisiti, livelli P0–P4, limiti e validazione in [docs/27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md](27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md).

OI pubblico non rivela quale partecipante detiene ciascun lato. GEX non è statistica ufficiale se calcolato con assunzioni dealer-side. Aste e imbalance sono specifici della venue; non presumere che siano presenti nel feed CFD/MT5.

## Institutional positioning, capital flows e intermarket transmission

Famiglie: COT (Legacy, Disaggregated, TFF; futures-only/combined), OI/positioning, ETF/ETP creations-redemptions e fund flows, holdings, official-sector flows, futures basis/curve, repo/funding/leverage, prime-broker/dealer positioning quando accessibile, intermarket lead-lag/conditional correlations, regime-conditioned cross-asset, Auction Market Theory/Market Profile (TPO separato da volume-at-price). Requisiti, limiti, point-in-time e validazione in [docs/28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md](28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md).

## Auction Market Theory e Market Profile

Famiglie: TPO/Market Profile, Volume Profile, session/composite profiles, Initial Balance/range extension, value migration, acceptance/rejection, balance/imbalance, responsive/initiative interpretation, day-type classification, HVN/LVN, naked POC, VWAP/anchored VWAP (famiglia distinta), venue call auctions/NOII. Requisiti, metric namespaces, mapping GC/XAUUSD e NQ/Nasdaq, Router e validazione in [docs/29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md](29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md).

## Financial plumbing, Fed operations e options expiry

Famiglie: Fed policy/implementation, reserves/TGA/ON RRP/SRF, repo/funding/collateral, Treasury issuance/refunding/auctions/buybacks, dealer balance sheet/intermediation, basis and margin dynamics, options expiry taxonomy, AM/PM settlement, exercise/assignment/pin risk, Greeks/vol surface/hedge demand, 0DTE and cross-expiry hedging, calendar confluence. Requisiti, modelli, limiti e falsificazione in [docs/30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md](30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md).
