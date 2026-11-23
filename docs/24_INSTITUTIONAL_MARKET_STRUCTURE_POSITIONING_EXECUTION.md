# 24 — Institutional Market Structure, Positioning & Execution Intelligence

Versione: 0.1 — 23 novembre 2026  
Stato: **FRAMEWORK ARCHITETTURALE E RICERCA PRELIMINARE — non validato empiricamente**  
Dipendenze: docs/14, docs/17, docs/19, docs/20, docs/21, docs/22.

## 1. Obiettivo

La Market Intelligence non deve limitarsi alla lettura retail di candele, pattern e indicatori. Deve modellare, quando i dati lo consentono, il mercato come sistema composto da partecipanti con mandati, orizzonti, vincoli e modalità di esecuzione differenti.

La prospettiva istituzionale non consiste nell'attribuire ogni movimento a una banca o a uno stop hunt. Consiste nel formulare domande verificabili:
- Quali partecipanti possono essere attivi e con quale mandato?
- Quali flussi sono direzionali, di copertura, arbitraggio, market making o ribilanciamento?
- Dove la liquidità è disponibile, fragile, ritirata o concentrata?
- Quali vincoli di inventario, margine, rischio, benchmark o scadenza influenzano l'esecuzione?
- Quali mercati collegati possono trasmettere shock o generare coperture?
- Quali osservazioni distinguono un trasferimento di rischio da una nuova posizione direzionale?

La MIE deve poter dire **non osservabile dai dati disponibili**. Non deve fingere di conoscere identità o intenzione di chi ha generato un trade.

## 2. Tassonomia dei partecipanti: non esiste un unico blocco “istituzionale”

Le categorie seguenti sono ruoli economici/funzionali, non etichette deducibili automaticamente dal singolo ordine.

| Partecipante/ruolo | Mandato o vincolo possibile | Possibile impronta osservabile | Limite inferenziale |
|---|---|---|---|
| Asset manager / fondi long-only | Allocazione, benchmark, flussi clienti, ribilanciamento | Flussi aggregati, holdings/reporting ritardati | Il singolo trade non rivela il gestore |
| Hedge fund / CTA / systematic | Trend, relative value, macro, stat arb, risk target | Posizionamento aggregato, futures, COT | I report non rivelano strategia o timing |
| Dealer / market maker / swap dealer | Quotazione, intermediazione, hedging di inventory e rischio cliente | Spread, quote/depth, inventory proxy, opzioni | Lato dealer e segno inventario spesso non osservabili |
| Banche / prime broker | Financing, intermediazione, clearing, hedging | Funding, basis, report pubblici, proxy di stress | Non attribuire ogni flusso a una banca |
| Produttori / consumatori / hedger | Copertura di produzione, acquisti o esposizione fisica | COT per categorie pertinenti, basis, curve, dati fisici | Commercial non significa “smart money” |
| HFT / liquidity providers | Market making, arbitraggio, gestione rapida del rischio | Quote/trade ad alta frequenza, spread, resilienza book | Identità HFT non deducibile dal solo tick |
| Corporate / sovereign / central bank | Copertura, riserve, interventi, funding | Comunicati, dati ufficiali, flussi aggregati | Timing e motivazione spesso non identificabili |
| Retail / leveraged accounts | Speculazione, investimento, hedging personale | Dati aggregati specifici, se disponibili | Retail non è sinonimo di errore |

La classificazione COT va letta secondo la specifica reportistica e il singolo mercato. Non comprimere Commercial, Swap Dealer, Managed Money, Other Reportables e Nonreportable in una dicotomia universale “istituzionali contro retail”.

## 3. Sei piani di lettura istituzionale

### 3.1 Market microstructure e formazione del prezzo
Concetti da formalizzare:
- central limit order book, quote, bid/ask, spread e profondità per livello;
- marketable orders, limit orders, cancellazioni, modifiche e queue priority;
- aggressor-side trade classification, con metodo e limiti espliciti;
- resilienza del book, replenishment, quote fade e liquidity gaps;
- price impact, temporary/permanent impact e adverse selection;
- auction/open/close mechanisms e price discovery;
- internalizzazione, OTC e mercati frammentati quando pertinenti.

Una candela OHLC non contiene la sequenza del book. Tick volume, volume aggregato e footprint non sono sostituti equivalenti di order-by-order data.

### 3.2 Inventario, copertura e trasferimento del rischio
Distinguere:
- apertura di nuova esposizione e chiusura/riduzione;
- roll e calendar spread;
- basis/cash-and-carry e arbitraggio;
- hedge di sottostante o posizione OTC;
- dealer inventory management;
- gamma/delta/vega hedging;
- collateral, margin calls e deleveraging.

Prezzo + volume + open interest possono restringere le ipotesi ma non identificano in modo univoco chi ha aperto/chiuso, né il lato economico netto di un partecipante. Ogni contratto future aperto ha una controparte; l'OI aggregato non è una misura direzionale.

### 3.3 Opzioni e dealer positioning
Possibili input: OI per strike/scadenza/call-put, volume opzioni e trade classification, implied volatility, skew, term structure, Greeks, dealer/customer positioning se attribuibile, scadenze e exercise/assignment.

**Divieto inferenziale:** open interest per strike, da solo, non rivela se il dealer sia long o short gamma. Senza classificazione del lato cliente/dealer e segno dell'esposizione, “gamma wall”, “pinning” e “dealer hedging flow” restano ipotesi o proxy, non fatti. Le stime di gamma aggregata devono dichiarare modello, assunzioni, copertura e incertezza.

### 3.4 Futures, basis, curve e positioning
Riferimenti da distinguere:
- contratto, exchange, expiry, first notice/last trade e rollover;
- front/next/deferred contract, calendar spread e curva;
- cash-futures basis e fair-value proxy;
- volume e open interest per scadenza;
- settlement, sessione e trading hours;
- COT per mercato e categoria, report type, as-of date e publication time;
- posizioni lorde long/short, net, change, spread, OI e percent-of-OI.

Il COT è periodico e ritardato, non un flusso intraday. Data di riferimento e pubblicazione sono diverse: simulazioni e briefing storici devono usare soltanto ciò che era disponibile dopo la release. Per futures finanziari, hedging e posizioni cross-market possono rendere meno intuitiva la lettura direzionale delle categorie.

### 3.5 Execution intelligence e benchmark istituzionali
Concetti da modellare:
- VWAP, TWAP, POV/participation rate;
- arrival price, implementation shortfall e decision price;
- spread cost, fees, slippage, market impact e opportunity cost;
- execution schedule, urgency, participation constraints e liquidity windows;
- benchmark side-aware: buy e sell non hanno la stessa interpretazione;
- execution quality distinta dalla bontà della previsione direzionale.

VWAP è benchmark di esecuzione e riferimento descrittivo; non prova “controllo dei compratori” e non garantisce che un operatore istituzionale stia difendendo il livello. La validità dipende da mercato, feed volumetrico, sessione e benchmark scelto.

### 3.6 Macro, intermarket e cross-asset flows
Per XAUUSD e Nasdaq valutare, senza imporre correlazioni fisse:
- rendimenti nominali/reali, curva Treasury e aspettative sui tassi;
- USD/DXY e principali cross;
- oro spot, futures COMEX, curve e basis;
- equity index futures NQ/ES, cash index e relative performance;
- volatilità implicita/realizzata (VIX e proxy Nasdaq, se disponibili);
- credito, spread e segnali di stress;
- energia/commodities quando il canale macro è pertinente;
- calendario macro, aste Treasury, decisioni banche centrali, dati e comunicati.

Le correlazioni sono condizionate da regime, orizzonte e shock dominante. “Dollaro forte = oro debole” e “risk-off = oro sale” non sono leggi permanenti. Testare rolling correlation, beta condizionali, lead/lag e break strutturali.

## 4. Applicazione ai mercati target: XAUUSD e Nasdaq CFD

Il CFD del broker è il prodotto eseguito, non necessariamente il mercato di price discovery di riferimento. La MIE mantiene separati:
1. broker symbol e specifica CFD;
2. feed, timezone, sessione, spread, swap e regole broker;
3. spot/OTC reference;
4. futures exchange contract e calendario;
5. opzioni e dati derivati collegati, se disponibili;
6. proxy macro/intermarket.

### XAUUSD
Possibili fonti contestuali: spot OTC feed, COMEX Gold futures GC/MGC, USD, Treasury yields/real yields, curve e basis, opzioni su oro, COT sul mercato pertinente, dati di domanda/offerta fisica verificabili. COMEX non è intercambiabile con CFD spot: scadenza, basis, sessione, rollover e unità vanno normalizzati.

### Nasdaq
Specificare se il riferimento è Nasdaq-100 cash, NQ/MNQ futures, QQQ o CFD broker. Considerare ES come confronto, breadth/market internals, Treasury yields, USD, VIX/volatility surface e opzioni su indice/ETF/futures. NQ e CFD non sono lo stesso strumento; sessioni e liquidità overnight sono rilevanti.

Nessun benchmark è dichiarato disponibile finché provider, licenza, copertura storica, timestamp, qualità e costo non sono verificati.

## 5. Evidence contract: osservazione, inferenza, ipotesi

Ogni output istituzionale deve contenere:
- claim ID e tipo: OBSERVATION / DERIVED_METRIC / INFERENCE / HYPOTHESIS;
- source ID, provider, venue, instrument/contract e report type;
- event time, as-of time, published_at, available_at e ingested_at;
- metodologia, formula, versione, parametri e unità;
- coverage, missingness, stale flag e quality status;
- assunzioni, alternative plausibili e confidence calibration;
- invalidation condition e dati che potrebbero falsificare la tesi.

Esempio:
- Osservazione: OI del future aumentato nel periodo secondo il dato exchange.
- Derivato: variazione percentuale OI e relazione temporale con prezzo/volume.
- Inferenza: aumento dell'esposizione aperta è compatibile con nuove posizioni aggregate.
- Non consentito: “i fondi hanno aperto long” senza dati che identifichino direzione e partecipanti.

## 6. Gerarchia dei dati e livelli di disponibilità

| Livello | Dati | Cosa consente | Cosa non consente |
|---|---|---|---|
| L0 | OHLC, spread, tick volume CFD | Struttura prezzo e proxy limitati | Exchange volume, aggressor flow, inventory |
| L1 | Exchange trades/volume/OI | Attività e contratti aperti aggregati | Identità e direzione dei singoli partecipanti |
| L2 | Bid/ask depth e quote | Liquidità visibile e dinamica book | Liquidità nascosta o intenzioni certe |
| L3 | Order-by-order / MBO | Queue dynamics e ricostruzioni fini | Identità economica completa se anonima |
| L4 | Options surface + trade classification | Volatilità e possibili hedging proxy | Dealer gamma certa senza segno/attribution |
| L5 | COT, holdings, flows, macro ufficiale | Posizionamento/contesto aggregato ritardato | Timing intraday o causalità automatica |
| L6 | Execution reports proprietari | Qualità effettiva di esecuzione del soggetto | Generalizzazione a tutti gli operatori |

Il sistema deve degradare esplicitamente la granularità dell'interpretazione quando il feed non raggiunge il livello necessario. Non simulare L2/L3 con dati L0.

## 7. Methodology Router istituzionale

Le lenti istituzionali sono attivate solo quando contesto e dati lo consentono:
- MICROSTRUCTURE: intraday, order book/trades di qualità adeguata;
- INVENTORY/HEDGING: OI, futures/options e dati di posizionamento adeguati;
- EXECUTION: benchmark e volume affidabile sulla stessa venue/sessione;
- POSITIONING: COT/report con mapping contratto e ritardo esplicito;
- MACRO/INTERMARKET: serie cross-asset sincronizzate e regime/horizon coerenti;
- DEALER OPTIONS: opzioni e attribution; altrimenti solo proxy con confidence ridotta.

Stati: APPLICABLE, PARTIALLY_APPLICABLE, INSUFFICIENT_DATA, STALE_DATA, NOT_APPLICABLE, CONFLICTING_EVIDENCE, UNVALIDATED. Le lenti non votano a maggioranza: possono produrre scenari concorrenti o nessuna opportunità.

## 8. Anti-double-counting e causal graph

Dipendenze da rappresentare:
- prezzo, delta, CVD e footprint possono derivare dagli stessi trade;
- volume e OI sono misure diverse ma riferite allo stesso mercato/periodo;
- VWAP e volume profile derivano dalla stessa base transazioni se usano lo stesso feed;
- gamma exposure stimata, gamma walls e pinning possono essere trasformazioni della stessa options OI;
- DXY e componenti valutarie possono introdurre correlazioni meccaniche;
- NQ, QQQ e Nasdaq CFD possono rappresentare la stessa esposizione sottostante;
- COT net positioning e percent-of-OI condividono le stesse posizioni.

Ogni evidenza deve avere dependency group e lineage. Più metriche derivate dalla stessa fonte non costituiscono conferme indipendenti.

## 9. Requisiti point-in-time e validazione

- COT: as-of date distinta da release date; usare solo il dato disponibile dopo la pubblicazione.
- Macro: distinguere release timestamp, revisioni e vintage; usare il valore noto allora.
- Options: preservare quote/trade timestamp, expiry, strike, IV surface snapshot e disponibilità.
- Futures: contract roll e mapping continuo devono essere point-in-time, non retroattivi.
- Cross-asset: sincronizzare timezone/sessioni; gestire stale data e mercati chiusi.
- Execution: costi e impatto dipendono da strumento, size, orario e liquidità.

La validazione misura contributo incrementale rispetto a baseline price-only/technical-only, con ablation, out-of-sample, walk-forward, stress costi e test per regime. La complessità è giustificata solo se migliora stabilmente expectancy netta, drawdown e robustezza, non solo win rate.

## 10. Fonti Library consultate in questa tranche

| Source ID | Fonte | Pagine PDF | Evidenza usata | Stato |
|---|---|---:|---|---|
| SRC-MKT-01 | Gianluca Defendi, L'analisi tecnica e i mercati finanziari (Hoepli, 2017), Library ID libfile_604036d8ff1081919103de6398a79ed5 | 293–299; 332–337 | Volume/OI, COT, risk-on/off e intermarket | Estratti page-level; review completa e verifica empirica non completate |
| SRC-MKT-02 | I consigli dei grandi trader — Le strategie operative degli investitori, Library ID libfile_d421bcc6bc28819186c4b224d94eca4a | 263–266 | Categorie COT, Commercial/Swap Dealer, Large Speculator, spread e limiti sui futures finanziari | Estratti page-level; autore/edizione e review completa da completare |
| SRC-EXEC-01 | Advanced Techniques in Day Trading: A Practical Guide to High Probability, Library ID libfile_e14bc7b1880c81919d10e94502718539 | Pagine non fissate | VWAP come execution benchmark e qualità del fill | Estratto semantico preliminare; fonte equity intraday, non generalizzabile a XAUUSD/NQ CFD |

### 10.1 Lettura critica delle fonti

Defendi (pp.293–299) presenta regole interpretative su volume/OI e una tassonomia COT semplificata. I consigli dei grandi trader (pp.263–266) specifica che i Commercial includono produttori, trasformatori, grossisti/utilizzatori e Swap Dealer che possono coprire esposizioni OTC; distingue Large Speculators e segnala la minore chiarezza interpretativa del COT su futures finanziari. Queste descrizioni non vanno fuse in una tassonomia universale: il sistema deve usare report type e categorie ufficiali del singolo mercato.

Il testo VWAP spiega il suo impiego come benchmark di execution e qualità del fill. È un caso d'uso, non prova che ogni interazione con VWAP rappresenti ordini istituzionali né che la stessa logica sia trasferibile senza adattamento da azioni a futures, spot OTC o CFD.

## 11. Decisioni e non-decisioni

Decisioni:
1. Istituzionale significa modellare partecipanti, vincoli, microstruttura, inventario, hedging, execution, positioning e flussi cross-asset; non aggiungere etichette “smart money”.
2. Dato grezzo, misura derivata, inferenza e narrativa restano separati.
3. COT, OI, volume, options OI, VWAP e order flow hanno semantiche e ritardi diversi.
4. La MIE dichiara il livello dati disponibile e riduce la portata delle conclusioni.
5. XAUUSD/Nasdaq CFD sono mappati a benchmark distinti senza fingere equivalenza.

Non-decisioni:
- Nessun provider dati scelto.
- Nessuna disponibilità di L2/L3/options flow assunta.
- Nessuna formula universale di dealer gamma o institutional flow adottata.
- Nessuna strategia o edge dichiarato.
- Nessun adapter/runtime autorizzato.
- Nessun test eseguito.

## 12. Capability e fonti ufficiali

La matrice di capacità effettive MT5/broker e dei benchmark esterni è in [docs/25_DATA_CAPABILITY_MATRIX_MT5_BROKER_INSTITUTIONAL.md](25_DATA_CAPABILITY_MATRIX_MT5_BROKER_INSTITUTIONAL.md). MetaQuotes espone in Python anche `market_book_add/get`, ma la presenza dell'API non prova la disponibilità o copertura del DOM del broker. La CFTC distingue Disaggregated e TFF; il COT non va ridotto a Commercial vs Noncommercial.

## 13. Prossimi passi
1. Auditare le fonti istituzionali/microstructure in Library su order book, market impact, execution e dealer inventory.
2. Verificare COT ufficiale: report type, categorie per mercato, publication calendar, historical vintages e mapping GC/NQ.
3. Formalizzare il data-source capability matrix per feed MT5/CFD e fonti esterne.
4. Integrare le lenti istituzionali nella Reference Map e nel contratto docs/17 senza chiudere artificialmente il gate pre-adapter.
5. Confrontare il valore incrementale di ciascuna lente in validazione separata prima di qualsiasi uso operativo.

## 14. Approfondimento microstruttura ed execution

Il framework operativo di microstruttura, misure di liquidità, order flow, limiti VPIN, execution algorithms, execution quality ledger, capability L0–L6 e validazione è sviluppato in [docs/26_MICROSTRUCTURE_AND_INSTITUTIONAL_EXECUTION_RESEARCH.md](26_MICROSTRUCTURE_AND_INSTITUTIONAL_EXECUTION_RESEARCH.md). La distinzione essenziale è tra struttura dell'asta/prezzo e meccanica di negoziazione. Non inferire absorption o intenzione istituzionale da sole candele OHLC.

## 15. Dealer positioning, opzioni e price discovery

Per dealer inventory, opzioni, gamma hedging, FX internalisation, auction mechanics e price discovery cross-market si applica [docs/27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md](27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md). OI per strike/expiry non identifica il lato dealer né le coperture aggregate; GEX/DEX/gamma flip sono stime model-based a meno di dati participant-classified diretti. Le aste e NOII sono specifiche di venue e richiedono feed e schedule verificati.

## 16. Auction/value framework

Per la lettura dell'asta continua, TPO/Market Profile e Volume Profile consultare [docs/29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md](29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md). Distinguere tempo a prezzo, volume a prezzo, order book/microstructure e call auction formale. Responsive/initiative sono interpretazioni contestuali, non identificazione di partecipanti o mandati istituzionali.

## 17. Financial plumbing e balance-sheet constraints

Aggiungere a market structure istituzionale la capacità di funding/intermediazione: riserve distribuite, repo, collateral, dealer balance sheet, Treasury issuance, MMF e vincoli di fine trimestre. Distinguere policy stance, balance sheet policy e implementation. Framework e fonti in [docs/30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md](30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md).
