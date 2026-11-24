# 25 — Data Capability Matrix: MT5, Broker Feed & Institutional References

Versione: 0.1 — 23 novembre 2026  
Stato: **SPECIFICA DI VERIFICA — capacità MT5 documentate, disponibilità del broker non ancora verificata**  
Dipendenze: docs/17, docs/20, docs/24.

## 1. Scopo

Questo documento impedisce alla MIE di dichiarare una capacità di market intelligence senza averne verificato la fonte. Distingue:
- capacità esposte dalle API;
- dati effettivamente forniti dal broker/venue;
- qualità, copertura e semantica del feed;
- interpretazioni consentite;
- integrazioni esterne eventualmente necessarie.

La presenza di una funzione API non garantisce che il broker fornisca il dato, che lo storico sia completo o che il dato rappresenti il mercato consolidato.

## 2. MT5 Python: capacità API documentate

La documentazione ufficiale MetaQuotes espone, tra le altre, queste funzioni:
- `copy_rates_*`: barre OHLCV del terminale;
- `copy_ticks_*`: tick con timestamp, bid, ask, last, flags e campi volume ove presenti;
- `symbol_info`, `symbol_info_tick`: specifiche strumento e ultimo tick;
- `market_book_add`, `market_book_get`, `market_book_release`: sottoscrizione e lettura Market Depth;
- `symbols_get`: strumenti disponibili nel terminale.

Riferimenti ufficiali:
- Python Integration: https://www.mql5.com/en/docs/python_metatrader5
- copy_ticks_range: https://www.mql5.com/en/docs/python_metatrader5/mt5copyticksrange_py
- market_book_add: https://www.mql5.com/en/docs/python_metatrader5/mt5marketbookadd_py
- market_book_get: https://www.mql5.com/en/docs/python_metatrader5/mt5marketbookget_py

Nota temporale: la documentazione MetaQuotes indica timestamp bar/tick in UTC e richiede di gestire correttamente datetime UTC nelle richieste. La conversione per visualizzazione locale non deve alterare il timestamp canonico.

## 3. Matrice capacità e inferenze consentite

| Dominio | Possibile accesso MT5 | Dipendenza esterna | Inferenza consentita | Non consentito senza evidenza aggiuntiva |
|---|---|---|---|---|
| OHLC multi-timeframe | Sì, copy_rates | Broker history e limiti terminale | Struttura e statistiche prezzo sul feed broker | Equivalenza con prezzo exchange/spot consolidato |
| Bid/ask e spread | Sì, tick e symbol_info | Qualità/aggiornamento broker | Spread osservato sul feed specifico | Spread globale o costo eseguibile su altre venue |
| Tick history | Sì, copy_ticks_* | Retention e completezza broker | Sequenza di quote/trade disponibili | Completezza exchange o aggressor side certa |
| Tick volume | Spesso nei rates/tick, dipende dal simbolo | Specifica broker | Attività/quote-update proxy del feed | Volume exchange consolidato |
| Last/real volume | Solo se fornito per il prodotto | Exchange/vendor | Volume secondo definizione provider | Trasferirlo ad altro simbolo/venue senza mapping |
| Market Depth / DOM | API market_book_* presenti | Broker, simbolo, feed e permessi | Profondità visibile del book distribuito dal broker | LOB consolidato, tutti gli exchange, hidden liquidity, identità partecipanti |
| Order-by-order / MBO | Non stabilito dall'API standard citata | Feed MBO specializzato | Queue reconstruction solo con dati adeguati | Ricostruire queue priority dal semplice snapshot DOM |
| Aggressor flow / delta | Non garantito dal solo tick standard | Trade prints e aggressor flag/classification | Delta solo con classificazione documentata | Interpretare bid/ask quote update come trade aggressor |
| Open Interest | Non garantito per CFD; verificare per simbolo | Futures/exchange/vendor | OI aggregato del contratto corretto | Direzione netta del mercato o identità di chi apre/chiude |
| Futures curve / basis | Non garantito dal feed CFD | Dati futures multi-scadenza | Spread/basis sul contratto e timestamp specifici | Applicare direttamente il prezzo futures al CFD |
| Options chain / IV / Greeks | Non garantito | Options vendor/exchange | Metriche opzioni con modello e snapshot dichiarati | Dealer gamma certa da OI per strike |
| COT / positioning | No, non è un feed intraday MT5 | CFTC e dataset ufficiali | Posizionamento aggregato secondo report/category | Posizionamento intraday o identificazione trader |
| VWAP | Calcolabile se volume idoneo | Venue volume per benchmark affidabile | VWAP del feed/sessione dichiarati | VWAP istituzionale universale da tick volume CFD |
| Volume/Market Profile | Calcolabile su volume disponibile | Feed con volume significativo per il mercato scelto | Profile del dataset/venue specificati | Profile exchange da tick volume non equivalente |
| Macro/eventi | No, non tramite le sole API market data MT5 | Fonti macro ufficiali/vendor | Contesto point-in-time se release vintage disponibile | Usare revisioni future come dato storico noto |
| Execution quality | Dati parziali su ordini/deal del conto | Execution reports/broker statement | Slippage e fill del proprio account | Generalizzare la propria execution a tutto il mercato |

## 4. DOM MT5: capacità utile ma perimetro ristretto

La documentazione MetaQuotes conferma che `market_book_add(symbol)` sottoscrive gli eventi Market Depth e `market_book_get(symbol)` restituisce voci con tipo ordine, prezzo e volume. Questo è un importante canale da verificare sul nostro broker.

Tuttavia:
1. la funzione disponibile non prova che il simbolo supporti DOM;
2. il broker decide quali venue/liquidity providers e livelli inoltrare;
3. per CFD OTC il book può essere broker-specific, aggregato o sintetico;
4. snapshot depth non equivale a MBO, queue position o storico completo delle cancellazioni;
5. non rivela l'identità del partecipante né l'intento;
6. senza timestamp e frequenza di campionamento adeguati non consente di stimare resilienza e replenishment in modo robusto.

Esito predefinito: `BROKER_DOM_UNVERIFIED`. Non promuovere a exchange L2 finché non siano documentati simbolo, provider, venue coverage, depth levels, update semantics, timestamps, storico e permessi.

## 5. Mapping target

### 5.1 XAUUSD
Separare almeno:
- CFD XAUUSD del broker: simbolo, contract size, digits, tick size/value, trading sessions, spread, swap, execution mode;
- spot/metals reference del provider: definizione e venue/OTC source;
- COMEX GC e MGC: contratto, expiry, settlement, session, volume/OI, rollover;
- opzioni su futures/altre opzioni oro: scadenza, strike, IV, OI e data source;
- USD, Treasury nominal/reali e calendario macro.

CME descrive GC come contratto da 100 troy ounces e MGC da 10 troy ounces; sono prodotti distinti dal CFD spot del broker. Non trasferire tick, volume o livelli senza conversione e basis documentati.

### 5.2 Nasdaq
Separare almeno:
- CFD Nasdaq broker;
- Nasdaq-100 cash index;
- CME NQ e MNQ futures;
- QQQ ETF se usato come proxy separato;
- opzioni su NDX/QQQ/NQ, mantenendo sottostante e moltiplicatore;
- ES come benchmark cross-index, non come sostituto del Nasdaq;
- Treasury yields, USD, volatilità, breadth e calendario macro.

CME indica NQ come $20 × Nasdaq-100 Index e minimum tick 0.25 index points. Il CFD del broker resta un prodotto distinto. Specifiche e orari vanno letti dalla versione vigente del contratto e convertiti per calendario/DST.

## 6. COT: schema dati corretto

La CFTC distingue report differenti. Per commodity fisiche è disponibile il Disaggregated COT con Producer/Merchant/Processor/User, Swap Dealers, Managed Money e Other Reportables. Per financial futures il Traders in Financial Futures (TFF) distingue Dealer/Intermediary, Asset Manager/Institutional, Leveraged Funds, Other Reportables e Nonreportables. Il mapping deve usare mercato e report type corretti.

Campi minimi:
- report_type e futures_only / futures_options_combined;
- market_name, exchange, contract mapping;
- report_date_as_of;
- release_timestamp e source URL/version;
- category, gross_long, gross_short, spreading, net, change, percent_OI;
- total_OI e number_of_traders quando disponibile;
- unità e note di conversione delta-adjusted.

La CFTC spiega che il COT mostra l'OI riferito al martedì e tradizionalmente viene pubblicato il venerdì alle 15:30 ET; consultare il release schedule corrente perché festività e aggiornamenti possono modificare il calendario. Nel 2026 la CFTC ha annunciato un piano di passaggio a pubblicazione semi-settimanale entro fine anno per dati del lunedì pubblicati mercoledì e dati del mercoledì pubblicati venerdì; il comunicato menziona l'avvio sui mercati agricoli. Non generalizzare il nuovo schema ai TFF finanziari o ai metalli finché non vi sia conferma ufficiale per il report/mercato specifico.

Open interest CFTC: l'aggregato long è uguale all'aggregato short. Nei report combinati futures/options, le posizioni opzioni sono convertite in futures-equivalent con fattori delta forniti dagli exchange. Percent-of-OI e conteggi categorie vanno interpretati secondo le note CFTC.

Fonti ufficiali:
- COT reports e classificazioni: https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
- Explanatory notes: https://www.cftc.gov/MarketReports/CommitmentsofTraders/ExplanatoryNotes/index.htm
- TFF explanatory notes: https://www.cftc.gov/MarketReports/CommitmentsofTraders/TradersinFinancialFutures/index.htm
- Release schedule: https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm
- Annuncio semiweekly 2026: https://www.cftc.gov/PressRoom/PressReleases/9316-26

## 7. Capability verification checklist — da eseguire sul broker reale

Nessun esito è presunto. Registrare per ogni simbolo:
- [ ] broker legal entity e server/account type (senza credenziali);
- [ ] exact symbol name e contract specification;
- [ ] session calendar, timezone, DST, holidays e maintenance breaks;
- [ ] history range disponibile per ogni timeframe;
- [ ] tick history coverage, missing intervals, duplicate/out-of-order timestamps;
- [ ] tick fields effettivamente valorizzati (bid/ask/last/volume/flags);
- [ ] volume semantics: tick, real, exchange, broker aggregation;
- [ ] Market Depth subscription success/failure, number of levels, update frequency, timestamps;
- [ ] DOM venue/source and whether CFD OTC broker-specific;
- [ ] OI availability and contract mapping, if any;
- [ ] spread, commissions, swap, slippage and execution mode;
- [ ] reconnect/gap recovery and data quality monitoring;
- [ ] storage/retention and licensing constraints.

Ogni risultato deve essere un record riproducibile con timestamp, package/terminal version, broker server, symbol e output sanitizzato. Non conservare account number, password o token nel repository.

## 8. Stati canonici di capability

- `AVAILABLE_VERIFIED`: test documentale/tecnico ripetibile e qualità sufficiente per l'uso dichiarato.
- `AVAILABLE_LIMITED`: presente ma con coverage/semantica/retention limitata.
- `BROKER_DEPENDENT_UNVERIFIED`: API disponibile ma feed non ancora controllato.
- `EXTERNAL_PROVIDER_REQUIRED`: non fornito dal feed corrente.
- `NOT_AVAILABLE`: verificato come assente per il contesto corrente.
- `STALE_OR_INCOMPLETE`: dato presente ma non utilizzabile per decisione.
- `LICENSE_RESTRICTED`: disponibile solo con permessi/licenza non confermati.

Nessuna metodologia può essere `APPLICABLE` se il suo requisito dati obbligatorio non è soddisfatto. In tal caso il Router deve restituire `INSUFFICIENT_DATA` o `PARTIALLY_APPLICABLE`.

## 9. Priorità della verifica

1. Rilevare specifiche e qualità di XAUUSD e Nasdaq CFD dal terminale MT5 esistente.
2. Verificare ticks e DOM per ciascun simbolo, senza inviare ordini.
3. Mappare feed e simboli futures disponibili nel Market Watch, se presenti.
4. Verificare storico e timestamp, inclusi DST e buchi.
5. Valutare fonti CFTC/CME ufficiali e costi/licenze per benchmark esterni.
6. Solo dopo la capability audit, decidere quali moduli istituzionali possano essere realmente alimentati.

## 10. Fonti pubbliche consultate

- MetaQuotes, Python Integration reference: funzioni OHLC, tick, symbol info e Market Depth.
- MetaQuotes, copy_ticks_range: campi tick e gestione UTC.
- MetaQuotes, market_book_add / market_book_get: subscription e struttura Market Depth.
- CFTC, COT reports, Disaggregated e TFF explanatory notes: report types e categorie.
- CFTC, release schedule e comunicato 9316-26: calendario storico e piano di pubblicazione semi-settimanale.
- CME Group, Gold futures contract specifications: GC/MGC e caratteristiche prodotto.
- CME Group, E-mini Nasdaq-100 contract specifications: NQ e caratteristiche prodotto.

Questa matrice è una specifica documentale; non dichiara che il broker dell'utente fornisca già DOM, volume exchange, OI, options o futures.


## 11. Treasury daily yield-curve feed — first acquisition adapter

Fonte ufficiale identificata: U.S. Treasury, Daily Treasury Interest Rate XML Feed:
https://home.treasury.gov/treasury-daily-interest-rate-xml-feed

Endpoint documentato:
https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml

Chiavi feed:
- daily_treasury_yield_curve — nominal par yield curve, disponibile dal 1990 secondo la pagina ufficiale; include il campo BC_1_5MONTH aggiunto nel notice ufficiale del 18 febbraio 2025;
- Il campo Atom entry updated e il feed-level updated vengono conservati come raw metadata, ma non sono promossi a publication timestamp senza una definizione ufficiale della loro semantica.
- daily_treasury_real_yield_curve — real par yield curve, disponibile dal 2003 secondo la pagina ufficiale.

Il feed supporta query per anno e restituisce XML Atom/OData. Il primo adapter implementato è read-only e usa esclusivamente librerie standard Python. Non richiede MT5 né API key. I valori sono percentuali annue e le maturity restano serie distinte.

Limite temporale non negoziabile:
- il feed espone la data di osservazione, ma l'adapter non considera verificato un timestamp storico di pubblicazione;
- retrieved_at e available_at registrano il primo momento in cui il sistema ha osservato il dato;
- published_at resta null; non viene inferito un orario di release;
- i record sono utilizzabili soltanto da available_at in avanti; non ricostruiscono ciò che il mercato conosceva prima della prima acquisizione;
- il feed non fornisce in questo adapter una storia vintage/revision completa; ogni snapshot raw XML viene conservato per confronto futuro.

Stato Source Registry: DISCOVERED. L'implementazione del candidate adapter non equivale a verifica live di endpoint, licenza, completezza, revision policy o qualità. Per fail-closed, il comando rifiuta l'acquisizione finché non viene fornito --source-verified dopo la review manuale dei prerequisiti. Il comando e i test sono stati scritti ma non eseguiti. Nessun dato è dichiarato acquisito.


### Feature derivate consentite nella prima tranche

Il comando analyze-macro produce due calcoli descrittivi, senza interpretazione direzionale:
- 2s10s nominal slope in basis points;
- 10Y nominal-minus-real breakeven proxy in basis points.

Sono ammessi soltanto se le osservazioni hanno la stessa observation_date e sono entrambe disponibili al cutoff. Nessun forward-fill/interpolation. Il proxy breakeven non equivale a expected inflation pura. Non sono ancora disponibili curve futures, OIS, policy-rate expectations, USD/DXY, spreads creditizi o cross-asset correlation nel runtime.
