# Dealer positioning, opzioni, auction e price discovery

**Stato:** ricerca documentale; non implementato e non validato per trading.  
**Mercati target:** XAUUSD e Nasdaq-100, mantenendo distinti CFD, spot OTC, futures, ETF e opzioni.  
**Relazioni:** docs/17, docs/24, docs/25 e docs/26.

## 1. Perché questa famiglia è distinta

La MIE deve comprendere come il rischio viene creato, trasferito, coperto e negoziato, ma senza attribuire intenzioni non osservabili.

- **Positioning:** esposizioni detenute da categorie di partecipanti, se osservabili o stimabili.
- **Hedging:** transazioni che riducono o trasformano un rischio; possono avvenire su strumenti e venue diversi da quelli in cui il rischio è nato.
- **Price discovery:** processo con cui informazioni e intenzioni di acquisto/vendita si riflettono nei prezzi.
- **Auction mechanics:** regole specifiche con cui una venue raccoglie e abbina ordini in una fase d'asta.

Non chiamare “dealer positioning” un profilo costruito soltanto da OI aggregato, né “hedging flow” una reazione del prezzo vicino a uno strike.

## 2. Dealer, liquidity provider e market maker

La tassonomia distingue dealer/intermediary, market maker formalmente designato, liquidity provider, HFT, end-user/customer, clearing member e prime broker. Questi ruoli non sono sinonimi. Uno stesso gruppo può distribuire il rischio tra desk e affiliate, internalizzare flussi cliente o coprire su altre venue e strumenti.

Il BIS, analizzando la Triennial Survey 2025, descrive FX spot e gran parte dei derivati FX come OTC, decentralizzati e frammentati; segnala una forte internalizzazione dei flussi cliente da parte dei dealer. Durante la turbolenza di aprile 2025, i dealer hanno gestito una quota significativa dei flussi tramite internalizzazione e capital markets intragruppo.

Conseguenze:
- il DOM MT5 non è una vista consolidata del mercato spot FX/metalli;
- l'attività visibile su una venue può non includere matching bilaterale o internalizzato;
- volume e prezzo su una piattaforma non ricostruiscono l'inventory globale;
- un flusso lordo non equivale al rischio netto del dealer o del gruppo.

La ricerca FCA su HFT e dealer banks FX rileva ruoli diversi: gli HFT contribuiscono al price discovery anche tramite quote updates, mentre i dealer contribuiscono anche tramite trade che incorporano informazione privata. Le reazioni a volatilità e adverse selection differiscono. Sono risultati riferiti al campione studiato, non leggi universali per ogni mercato.

## 3. Opzioni: dati e semantica

Campi richiesti, ove disponibili:
- underlying, contract, venue, currency, multiplier e settlement;
- expiry, last trading time, strike, call/put;
- bid/ask, quote timestamp, trade price/time/size;
- volume giornaliero e open interest con as-of/release timestamp;
- implied volatility e surface snapshot;
- delta, gamma, vega, theta, vanna e charm con modello/versione;
- contract adjustments, data source, coverage e licensing.

Volume conta i contratti scambiati nel periodo; OI conta i contratti ancora aperti secondo le regole del mercato/clearing. Ogni contratto aperto ha una controparte: l'OI aggregato non fornisce da solo il lato netto di una specifica classe di partecipanti.

### 3.1 OI non identifica il dealer side

OI per strike/scadenza non dice:
- quale parte sia dealer e quale customer;
- se il dealer sia long o short l'opzione;
- se l'esposizione sia compensata da altre opzioni;
- se sia coperta con futures, ETF, cash, OTC o altri strumenti;
- se il dealer gestisca l'esposizione per market making, facilitazione o conto proprio.

Una formula GEX che assegna segni alle call/put secondo convenzioni è quindi una **stima model-based**. Il segno dipende dalle assunzioni di ownership/side e dalla copertura non osservata. Call wall, put wall e gamma flip non sono livelli ufficiali di ordini o supporti/resistenze garantiti.

### 3.2 Livelli di attribuzione positioning

| Livello | Input | Output consentito |
|---|---|---|
| P0 | OI aggregato call/put | Distribuzione di contratti aperti; nessuna dealer direction |
| P1 | OI + IV + Greeks + multiplier | Sensibilità teorica della catena; positioning non attribuito |
| P2 | Trade-level options flow con aggressor/open-close stimati | Stima condizionata dei flussi, con incertezza |
| P3 | Dataset participant-classified/open-close affidabile | Stima per gruppi osservati, con copertura dichiarata |
| P4 | Inventory/dealer position data diretto e autorizzato | Posizione osservata nel perimetro del provider, non necessariamente consolidata |

Non promuovere P0/P1 a P3 tramite un'etichetta o una formula. Registrare provider, metodologia, copertura, lag, aggiornamento e incertezza.

## 4. Gamma e hedging: meccanismi condizionali

Gamma misura la variazione del delta rispetto al prezzo del sottostante. Se un dealer mantiene un'esposizione delta-hedged, una variazione del delta può indurre aggiustamenti sull'hedge. Direzione ed entità dipendono però dal segno dell'inventory, dalla copertura esistente, dal modello, dalla volatilità, dal tempo, dal portafoglio complessivo e dagli strumenti alternativi.

- **Long gamma dealer (ipotesi):** l'hedge delta può tendere a vendere dopo rialzi e comprare dopo ribassi, a parità delle altre condizioni.
- **Short gamma dealer (ipotesi):** l'hedge delta può tendere a comprare dopo rialzi e vendere dopo ribassi, sempre condizionatamente.
- **Vanna/charm:** possono modificare l'hedge per variazioni di IV e passaggio del tempo, anche senza movimento del sottostante.
- **Cross-hedging:** il dealer può coprire su futures, ETF, cash, opzioni correlate o OTC; il flusso può non comparire nel book del sottostante analizzato.

Questi sono meccanismi condizionali, non previsioni deterministiche. Cboe ha pubblicato un'analisi specifica su SPX 0DTE che non trova, nel campione studiato, un'esposizione gamma market maker dominante rispetto alla liquidità dei futures S&P; l'analisi stessa avverte che altre scadenze e strumenti correlati possono compensare l'esposizione. Non trasferire il risultato a NQ, XAU o altri periodi.

Le opzioni prossime alla scadenza possono avere gamma elevata vicino at-the-money, ma il loro impatto dipende da OI/volume per strike e expiry, inventory side, open/close, distanza dal prezzo, IV, orario, settlement, cross-hedging e flussi concorrenti. Il solo volume 0DTE non dimostra dealer short gamma né impatto dominante.

## 5. GEX/DEX: model card obbligatoria

Ogni provider o calcolo interno deve dichiarare:
- formula e unità;
- assunzione dealer/customer side per call e put;
- sorgente OI/volume e timestamp;
- trattamento opzioni su futures vs ETF/indice;
- multiplier e conversione dell'underlying;
- expiries incluse/escluse e trattamento 0DTE;
- Greeks model e IV surface;
- netting tra strike, scadenze e prodotti correlati;
- assunzioni delta hedge e cross-hedge;
- aggiornamento intraday e sensitivity ad assunzioni alternative.

Ogni output deve separare:
1. **Observed:** OI, volume, quote, IV e trade pubblicati.
2. **Derived:** Greeks e GEX calcolati.
3. **Assumed:** dealer side, hedge ratio e coperture.
4. **Inferred:** possibile pressione di hedging condizionata alle assunzioni.
5. **Unknown:** inventory non osservata e coperture fuori perimetro.

Se il segno cambia sotto assunzioni ragionevoli, mostrare scenari alternativi. Senza lineage e incertezza, classificare UNVALIDATED o INSUFFICIENT_DATA.

## 6. Price discovery: futures, OTC e venue

Nei futures exchange-traded il prezzo emerge dall'interazione degli ordini sulla specifica venue/contratto. Il feed pubblico del book non implica che sia MBO completo: un book MBP aggrega quantità per livello; la profondità può essere limitata; implied liquidity e ordini non visibili possono incidere. Front month e deferred hanno liquidità, scadenze e basis differenti.

Per spot FX/metalli OTC il prezzo si forma attraverso dealer e venue frammentate. Un CFD aggiunge la costruzione specifica del broker (feed, markup, sessioni, roll, spread, pricing e risk controls). Non esiste equivalenza automatica tra:
- XAUUSD CFD e COMEX GC;
- DOM broker e book COMEX;
- tick volume CFD e volume exchange;
- spread broker e spread interdealer;
- NQ futures e Nasdaq CFD/cash index.

Il sistema può testare quale mercato guida l'informazione per strumento e orizzonte: GC/MGC rispetto a XAUUSD, NQ/MNQ rispetto a QQQ/cash index, opzioni rispetto a futures, USD/yields rispetto a gold. Lead-lag, cross-correlation, information share e basis dynamics richiedono sincronizzazione e requisiti econometrici; correlazione non prova causalità né stabilità.

## 7. Auction mechanics e session state

Le aste di apertura/chiusura sono eventi specifici della venue, non semplici session open sul grafico.

Nasdaq Opening/Closing Cross:
- raccoglie ordini on-open/on-close e li abbina a un unico prezzo d'asta;
- dissemina imbalance e prezzi indicativi secondo calendario e regole;
- NOII è un feed specifico e richiede accesso/abbonamento;
- l'imbalance va letto con paired shares, imbalance shares, indicative prices, reference price, side e timestamp.

NOII non è disponibile automaticamente tramite CFD o generico feed MT5. Tempi e regole vanno versionati.

Per futures, cash equities e OTC, session open/close, settlement, fixing e auction sono concetti distinti. La MIE deve mantenere uno stato sessione con venue/product, fase, schedule version, timezone/DST, cut-off, disponibilità indicative price/imbalance, halt/resume/limit state, source timestamp e availability timestamp.

## 8. Data contract e Router

Ogni observation deve includere:
- instrument_id, underlying_id, venue_id e contract_id;
- participant_scope (aggregate/public, dealer-classified, customer-classified, own execution, unknown);
- data_type (OI, option trade, IV, Greeks, NOII, auction imbalance, futures book, OTC quote);
- event_time, published_at, available_at, timezone, as_of_date e staleness;
- provider, licenza, revision e methodology version;
- observed/derived/assumed/inferred/unknown;
- confidence, uncertainty, coverage, dependency_group e lineage.

Point-in-time: non usare OI, COT, NOII o dati revisionati prima della loro effettiva disponibilità.

Il Router deve verificare underlying, option root, multiplier, venue, expiry, settlement, latenza, livello P0–P4, qualità IV/Greeks, copertura cross-hedging, auction phase, feed subscription e point-in-time integrity.

Output ammessi:
- OBSERVED_POSITIONING;
- MODEL_ESTIMATED_POSITIONING;
- POTENTIAL_HEDGING_SCENARIO;
- AUCTION_IMBALANCE_OBSERVED;
- PRICE_DISCOVERY_HYPOTHESIS;
- INSUFFICIENT_DATA / PARTIALLY_APPLICABLE / UNVALIDATED / NOT_APPLICABLE.

Mai trasformare GEX in “dealer sono long/short gamma” senza indicare modello e assunzioni.

## 9. Anti-double-counting

- OI, GEX e gamma flip dalla stessa catena condividono la sorgente.
- GEX, DEX, vanna e charm possono essere trasformazioni delle stesse posizioni ipotizzate.
- 0DTE volume e option flow non sono conferme indipendenti se derivano dagli stessi trade.
- NQ, QQQ, Nasdaq cash e opzioni su QQQ/NDX sono esposizioni collegate.
- NOII, auction imbalance e indicative price sono campi correlati dello stesso processo.
- GC, spot XAUUSD e CFD sono mercati collegati ma non identici.
- Dealer inventory e customer flow possono essere internalizzati o compensati; non sommare flussi lordi come rischio netto.

## 10. Validazione futura (non eseguita)

Per GEX/hedging:
1. benchmark contro dati indipendenti con side/participant classification;
2. misurare sensibilità alle assunzioni dealer-side;
3. confrontare OI EOD, trade-level flow e inventory dove disponibili;
4. includere cross-hedging su futures/ETF/altre scadenze;
5. valutare per expiry, DTE, moneyness, sessione, volatilità e regime;
6. testare contributo incrementale su volatilità, reversal/trend e liquidità;
7. usare dati point-in-time;
8. riportare risultati nulli e casi di fallimento.

Per auction/price discovery:
1. usare dati ufficiali venue e schedule version;
2. ricostruire indicative price/imbalance nel tempo;
3. confrontare auction e continuous book;
4. misurare price impact, volatilità, concentrazione volumi e post-auction behavior;
5. sincronizzare venue e strumenti collegati;
6. validare giorni normali, macro, expiry, rebalance e stress.

Nessuna validazione empirica è stata eseguita in questa tranche.

## 11. Fonti consultate

- BIS, FX execution landscape, Triennial Survey 2025: https://www.bis.org/publications/qr-202512/fx-trade-execution-landscape-through-prism-2025-bis-triennial-survey
- BIS, Global FX markets when hedging takes centre stage: https://www.bis.org/publications/qr-202512/global-fx-markets-when-hedging-takes-centre-stage
- BIS, Non-visible trading and FX liquidity conditions April 2025: https://www.bis.org/publications/qr-202512/non-visible-trading-and-fx-liquidity-conditions-april-2025
- FCA, HFTs and dealer banks: liquidity and price discovery in FX trading, OP63: https://www.fca.org.uk/publications/occasional-papers/op-63-hfts-dealer-banks-liquidity-fx-trading
- Cboe, Evaluating the Market Impact of SPX 0DTE Options: https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0dte-options/
- Harris & Shafer, The determinants of open interest in option markets, Financial Review (2022): https://doi.org/10.1111/fire.12287
- Nasdaq Trader, Opening and Closing Crosses: https://nasdaqtrader.com/Trader.aspx?id=OpenClose
- Nasdaq, Opening and Closing Crosses FAQ: https://www.nasdaqtrader.com/content/productsservices/trading/crosses/openclose_faqs.pdf
- CME Group, Price Discovery: https://www.cmegroup.com/education/courses/futures-trading-mechanics-and-regulation/price-discovery
- CME MDP 3.0, Central Limit Order Book: https://cmegroupclientsite.atlassian.net/wiki/spaces/EPICSANDBOX/pages/457640186/MDP%2B3.0%2B-%2BCentral%2BLimit%2BOrder%2BBook

Le fonti hanno perimetri differenti: BIS/FCA/CME/Nasdaq descrivono mercati e infrastrutture specifici; Cboe riporta un'analisi del proprio perimetro SPX 0DTE; la ricerca accademica su OI non prova automaticamente la direzione dealer. I modelli vendor GEX non sono fonti ufficiali di inventory globale.

## 12. Decisioni e non-decisioni

Decisioni:
- OI pubblico non attribuisce dealer side;
- GEX/DEX/gamma flip sono stime model-based salvo inventory attribuita;
- hedging flow è scenario condizionale;
- OTC FX/metalli e CFD hanno visibilità frammentata e broker-specific;
- auction imbalance è specifico della venue e richiede feed verificato;
- price discovery cross-market va stimata per prodotto e orizzonte;
- dati point-in-time e provenance-bound.

Non-decisioni:
- nessun provider options scelto;
- nessun dealer positioning feed verificato;
- nessuna disponibilità NOII/auction feed assunta;
- nessuna soglia GEX/gamma flip operativa;
- nessuna strategia o edge dichiarato;
- nessun adapter/runtime, test, CI/Actions, ordine o deployment autorizzato.

## 13. Collegamento: COT, capital flows e funding transmission

Per interpretare il COT oltre le letture tradizionali e distinguere positioning, flussi, funding, leverage e trasmissione intermarket, applicare [docs/28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md](28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md). COT è snapshot settimanale lagged; OI non identifica motivazione o direzione economica; short futures può essere gamba di basis/hedge.

## 14. Auction Market Theory vs venue call auctions

Per Market Profile/TPO, Volume Profile, value migration, acceptance/rejection e Initial Balance, vedere [docs/29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md](29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md). Mantenere distinto il continuous auction model dalle aste ufficiali Nasdaq Opening/Closing Cross e NOII. NOII riguarda ordini eleggibili sul Nasdaq Market Center e non è una misura del book consolidato né del futures NQ.

## 15. Options expiry, exercise e hedging dynamics

Per expiry taxonomy, AM/PM, settlement, exercise/assignment, pin risk, cross-expiry netting, Greeks e hedging condizionale, applicare [docs/30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md](30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md). OI non rivela dealer side; gamma exposure è model-estimated salvo inventory osservata. Nessuna regola universale di pinning o amplificazione.
