# Auction Market Theory, Market Profile & Value Migration

**Stato:** framework documentale e ipotesi di ricerca; nessuna validazione operativa  
**Mercati prioritari:** GC/MGC e XAUUSD; NQ/MNQ, Nasdaq-100 cash e QQQ mantenuti distinti  
**Dipendenze:** docs/17, docs/19, docs/20, docs/24–28

## 1. Scopo e confini concettuali

Auction Market Theory (AMT) interpreta la formazione del prezzo come processo di ricerca e negoziazione tra domanda e offerta. Market Profile è una rappresentazione temporale della distribuzione di prezzo (TPO); Volume Profile rappresenta la distribuzione del volume per prezzo. Sono strumenti descrittivi e interpretativi, non una finestra diretta sull'identità o sulle intenzioni degli operatori.

La MIE deve separare:
1. **Market structure:** swing, trend, range, breakout, acceptance/rejection del prezzo.
2. **Auction/value structure:** distribuzione TPO e/o volume, balance, imbalance, value migration.
3. **Market microstructure:** quote, ordini, trade, aggressor side, depth, queue, matching e price impact.
4. **Venue auction mechanics:** call auction e cross formali, con regole e feed specifici.
5. **Interpretation:** ipotesi responsive/initiative, continuation, failed auction e scenario alternativo.

Un POC non è automaticamente supporto/resistenza; un breakout di VAH/VAL non dimostra acceptance; una wick non dimostra rejection; un profilo non rivela chi ha negoziato.

## 2. Due distribuzioni differenti: TPO e volume-at-price

### 2.1 TPO / Market Profile

TPO (Time-Price Opportunity) conta in quali intervalli temporali il mercato ha negoziato a un determinato livello o fascia di prezzo. Il conteggio dipende da:
- durata del bracket (es. 30 minuti, ma configurabile);
- session template e timezone;
- tick size / row size e regole di aggregazione;
- inclusione di overnight/pre-market/post-market;
- gestione di gap, halt, dati mancanti e sessioni abbreviate.

Un TPO count elevato significa che il prezzo è stato visitato in più periodi, non necessariamente che lì si sia scambiato il maggior volume.

### 2.2 Volume Profile

Volume-at-price aggrega i contratti/scambi eseguiti a ciascun livello di prezzo. Per futures exchange-traded, volume è conteggio dei contratti negoziati; non rivela da solo se gli operatori aprono o chiudono posizioni, né chi sia aggressore o direzionale. CME precisa che ogni contratto scambiato contribuisce al volume e che il volume non identifica se i trader stiano comprando/vendendo o aprendo/chiudendo posizioni.

Su CFD/spot OTC, se il provider espone tick volume, il profilo è broker/feed-specific e non può essere presentato come exchange traded volume. Non fondere volume exchange GC/NQ con tick volume XAUUSD/Nasdaq CFD senza etichette, normalizzazione e provenienza.

### 2.3 POC e Value Area: namespace separati

Ogni profilo deve emettere almeno:
- TPO_POC, TPO_VALUE_AREA_HIGH, TPO_VALUE_AREA_LOW;
- VOLUME_POC, VOLUME_VALUE_AREA_HIGH, VOLUME_VALUE_AREA_LOW.

Non usare POC/VAH/VAL senza specificare la metrica. Il POC è il bin con massimo TPO o volume secondo il profilo selezionato. La value area spesso usa il 70% come convenzione, ma il valore esatto dipende dall'algoritmo di espansione, dalla gestione dei pareggi e dalla distribuzione utilizzata. Il 70% non è una legge statistica universale né prova di fair value economico.

Salvare versione algoritmo, percentuale, tie-break, row size, tick rounding, session template e feed. La ricostruzione storica deve poter riprodurre esattamente il profilo.

## 3. Session architecture e comparabilità

Definire esplicitamente:
- exchange session / trading day;
- overnight e regular trading hours;
- sessione cash vs futures;
- timezone IANA e conversione DST;
- holiday, early close e halt;
- contract month e roll;
- session start/end e availability timestamp.

Per Nasdaq equities, la sessione regolare USA e le aste ufficiali di apertura/chiusura hanno regole specifiche; non trasferirle ai futures NQ né ai CFD. Per GC, distinguere sessioni Globex, pit/electronic reference e sessione del feed scelto. Per XAUUSD OTC/CFD, la sessione dipende dal broker e dal contratto.

Profili daily di strumenti con orari diversi non sono comparabili senza definire la finestra comune e la logica di session alignment. Un composite profile deve specificare l'intervallo temporale e se aggrega contratti continui o singoli expiry.

## 4. Balance, imbalance e auction state

### 4.1 Balance

Descrizione possibile: il mercato ruota in un intervallo e la distribuzione si concentra in una zona relativamente stabile. Evidenze candidate:
- overlap tra range e value area successive;
- POC che resta entro una banda;
- ridotta value migration;
- frequenti ritorni verso aree di alta partecipazione;
- volatilità realizzata e range normalizzati in contrazione o stabili.

Non definire balance da una singola candela o da un numero arbitrario di barre. Le soglie devono essere parametrizzate e validate per prodotto/timeframe.

### 4.2 Imbalance / directional auction

Descrizione possibile: il mercato esplora prezzi nuovi e la distribuzione/valore si sposta. Evidenze candidate:
- range extension fuori dall'Initial Balance;
- spostamento persistente del POC o della value area;
- ridotto overlap tra profili consecutivi;
- close/tempo/volume mantenuti fuori dal precedente valore;
- pullback che non recuperano il vecchio range.

Una singola estensione del range non prova trend day né nuovo valore. L'asta può estendersi e poi fallire.

### 4.3 Transizione e failed auction

Stati da distinguere:
- BALANCE;
- BALANCE_BREAK_ATTEMPT;
- ACCEPTANCE_OUTSIDE_PRIOR_VALUE;
- REJECTION_BACK_INTO_PRIOR_VALUE;
- VALUE_MIGRATION_UP;
- VALUE_MIGRATION_DOWN;
- ROTATION_WITHIN_VALUE;
- FAILED_AUCTION_CANDIDATE;
- UNRESOLVED;
- INSUFFICIENT_DATA.

FAILED_AUCTION_CANDIDATE richiede definizione esplicita di livello di riferimento, penetration, tempo/volume oltre livello, ritorno e finestra di osservazione. Non equivale a spring, upthrust, liquidity sweep o stop hunt.

## 5. Acceptance e rejection: definizione operativa

Non ridurre acceptance/rejection a un close sopra/sotto livello. Memorizzare componenti separate:
- penetration distance e normalizzazione per tick/ATR/volatilità;
- durata/tempo trascorso fuori dal livello o dalla value area;
- volume/TPO accumulato oltre il riferimento;
- numero di ritorni e rotazioni;
- close location e follow-through;
- retest e comportamento successivo;
- spread/depth/price impact, se feed adeguato;
- contesto di sessione e news/event risk.

Acceptance è uno stato probabilistico che richiede persistenza; rejection è un ritorno/abbandono del prezzo esplorato, non necessariamente un'inversione duratura. I criteri devono essere misurabili e testati per strumento e orizzonte. Non attribuire intenzioni a buyer/seller istituzionali.

## 6. Initial Balance e range extension

Initial Balance (IB) è una convenzione di sessione, spesso prima ora, non un intervallo naturale universale. La MIE deve:
- consentire IB duration configurabile (es. 30/60/90 minuti);
- distinguere IB futures, cash e broker session;
- memorizzare high/low, range width, volume/TPO e timestamp;
- normalizzare ampiezza per ATR/volatilità e session regime;
- registrare estensione sopra/sotto, ora, durata e successivo rientro;
- separare first extension, repeated extension e extension failure.

Non usare il superamento IB come segnale autonomo. Il suo valore dipende da overnight inventory, opening location rispetto a prior value, macro events, liquidity e regime.

## 7. Responsive e initiative activity

Responsive/initiative sono interpretazioni contestuali, non categorie osservate direttamente:
- **Responsive buying/selling:** attività interpretata come risposta a prezzi ritenuti relativamente convenienti rispetto a una value reference.
- **Initiative buying/selling:** attività interpretata come disponibilità ad accettare/eseguire a prezzi oltre la precedente area di valore.

Per evitare narrativa arbitraria, la MIE deve esporre l'osservazione che sostiene l'interpretazione: posizione rispetto alla prior value, aggressor flow se attendibile, volume, acceptance, range extension, follow-through. Senza order flow affidabile, usare INFERRED_RESPONSIVE o INFERRED_INITIATIVE, mai OBSERVED_INSTITUTIONAL_BUYING.

## 8. Tipi di giornata e forme del profilo

Classificazioni tradizionali (normal, normal variation, trend, double distribution, neutral, non-trend, P-shape, b-shape, D-shape) sono tassonomie descrittive. Non sono segnali universali e la nomenclatura varia tra fonti.

La MIE:
- conserva feature geometriche originali;
- permette più label candidate con confidence e source methodology;
- non deduce automaticamente short covering da profilo P o long liquidation da profilo b;
- non inferisce accumulazione/distribuzione Wyckoff da silhouette;
- valuta il contributo incrementale rispetto a range, volatility, trend e volume metrics semplici.

## 9. Composite, multi-session e reference lifecycle

Reference Map deve gestire:
- session POC e value area;
- prior session POC/VAH/VAL;
- naked/unretested POC;
- weekly/monthly/composite POC e value area;
- HVN/LVN e volume shelves;
- TPO single prints e excess tails;
- Initial Balance high/low;
- opening range;
- VWAP session/anchored/weekly/monthly come famiglia distinta.

Ogni reference:
- reference_id, instrument/contract/venue, metric namespace;
- source feed e algorithm version;
- start/end time, session calendar, timezone;
- derived_at e available_at;
- price zone/point, width e rounding;
- parent profile / anchor event;
- touch, penetration, acceptance/rejection e retest history;
- lifecycle status: developing, completed, tested, accepted-through, invalidated, stale;
- decay policy e reason.

Naked POC non è automaticamente un magnete. È un livello non ritestato secondo la definizione e la finestra specificata; il successivo ritorno può o non può avvenire. Testare la probabilità condizionata e il valore netto, senza assumere attrazione.

## 10. VWAP: benchmark distinto dal Market Profile

VWAP è media prezzo ponderata per volume nel periodo/anchor scelto. Non è un POC e non rappresenta automaticamente il fair value di mercato. Distinguere:
- session VWAP;
- anchored VWAP (anchor esplicito: event, swing, session start);
- weekly/monthly VWAP;
- VWAP bands e deviazioni;
- VWAP execution benchmark vs indicator VWAP.

VWAP execution benchmark misura il prezzo medio ponderato rispetto al volume durante la finestra di esecuzione. La presenza di ordini attorno al VWAP non è osservabile senza order data; il fatto che istituzioni lo usino come benchmark non prova che difendano quel livello.

## 11. Asta continua vs call auction / exchange cross

La continuous double auction/CLOB abbina ordini secondo regole di priorità e matching in modo continuo. Le call auctions raccolgono interesse e determinano un prezzo di clearing secondo algoritmi e regole della venue. Non sono lo stesso oggetto del Market Profile.

### Nasdaq Opening/Closing Cross

Per Nasdaq-listed equities:
- apertura: NOII viene disseminato prima dell'Opening Cross; la pagina Nasdaq indica inizio 9:25 ET e cross alle 9:30 ET;
- chiusura: NOII inizia 15:50 ET e il Closing Cross avviene alle 16:00 ET;
- i dati sono disponibili via subscription/TotalView/DataStore/distributor;
- NOII include reference/indicative prices, paired shares e imbalance; regole di clearing sono definite dal rulebook.
- i Cross Nasdaq usano interesse idoneo nel Nasdaq Market Center; non sono una vista consolidata di tutte le venue.

NOII su titoli componenti non è un indicatore diretto del Nasdaq-100 futures order flow. Non presumere disponibilità tramite MT5 CFD o che il feed NQ contenga NOII.

## 12. Mapping strumenti prioritari

### Gold

| Strumento | Profilo / volume | Cosa non inferire |
|---|---|---|
| COMEX GC | Exchange traded volume-at-price e TPO se costruiti su dati corretti | Non è volume XAUUSD OTC |
| COMEX MGC | Contratto distinto; verificare liquidity e roll | Non unire a GC senza conversione/normalizzazione |
| XAUUSD spot/CFD | Tick/quote e volume del provider se disponibile | Non chiamarlo COMEX volume |
| Gold ETF/options | Venue e strumenti separati | Non fondere il volume ETF con GC senza mapping |

### Nasdaq

| Strumento | Profilo / volume | Cosa non inferire |
|---|---|---|
| CME NQ/MNQ | Volume exchange del contratto e relativo expiry | Non è volume Nasdaq cash/QQQ |
| Nasdaq-100 cash index | Indice calcolato, non book centralizzato unico | Non trattarlo come un singolo titolo negoziato |
| QQQ | Volume ETF sulla propria venue/market structure | Non è volume NQ |
| Nasdaq-listed constituents | NOII e auction data per singolo titolo se feed autorizzato | Non aggregare a indice senza metodologia |
| Nasdaq CFD | Feed e tick volume broker-specific | Non è NOII né exchange volume |

## 13. Data contract minimo

Ogni profilo deve contenere:
- instrument_id, venue, contract_id, expiry, feed_id;
- profile_type: TPO / VOLUME_AT_PRICE / TICK_ACTIVITY / VWAP;
- session_id, calendar version, timezone, DST policy;
- period_start, period_end, available_at;
- price_increment, row_size, aggregation method;
- volume_semantics: exchange_contracts / shares / tick_count / unknown;
- TPO_count e volume come campi distinti;
- POC, VAH, VAL, percent, tie-break algorithm;
- source coverage, missing intervals, corrections;
- algorithm version, provenance e reproducibility hash.

Se i dati non soddisfano i requisiti, lo stato diventa UNAVAILABLE, LIMITED, BROKER_SPECIFIC, STALE o INSUFFICIENT_DATA; non si genera un profilo apparentemente preciso da dati incompleti.

## 14. Router AMT: output e conflitti

Output possibili:
- BALANCE_CANDIDATE;
- IMBALANCE_CANDIDATE;
- ACCEPTANCE_CANDIDATE;
- REJECTION_CANDIDATE;
- VALUE_MIGRATION_UP/DOWN;
- FAILED_AUCTION_CANDIDATE;
- RESPONSIVE_ACTIVITY_INFERRED;
- INITIATIVE_ACTIVITY_INFERRED;
- PROFILE_DATA_LIMITED;
- CONFLICTING_PROFILE_METRICS;
- INSUFFICIENT_DATA;
- NOT_APPLICABLE.

Il Router deve poter dire che TPO indica permanenza, mentre volume indica concentrazione altrove; oppure che prezzo è sopra prior value ma non si è ancora sviluppata acceptance. Questi non sono errori da mediare: sono dimensioni distinte da mostrare.

## 15. Anti-double-counting e dipendenze

- TPO POC e TPO VAH/VAL derivano dalla stessa distribuzione.
- Volume POC e volume VAH/VAL derivano dalla stessa distribuzione.
- Session/composite profiles possono includere gli stessi trade.
- HVN/LVN, POC, value area e volume shelves sono trasformazioni della stessa base volume-at-price.
- Initial Balance e opening range possono condividere gli stessi prezzi.
- VWAP e Volume Profile possono usare lo stesso feed volume.
- TPO e candle-time features condividono prezzo/tempo.
- P-shape/b-shape e short-covering/long-liquidation sono ipotesi correlate, non conferme indipendenti.
- Nasdaq NOII e order book/auction data possono rappresentare gli stessi ordini eleggibili.
- NQ, QQQ e constituent flows sono esposizioni collegate ma non identiche.

Ogni feature mantiene dependency_group, source_id, transformation_id, profile_id e lineage.

## 16. Ipotesi di ricerca XAUUSD/Nasdaq

| Ipotesi | Condizioni da misurare | Falsificazione / rischio |
|---|---|---|
| Value migration persistente precede trend continuation | ridotto overlap profili, POC/VA shift, acceptance, session regime | non migliora baseline trend/range; si inverte rapidamente |
| Failed auction dopo estensione IB anticipa rotazione | estensione, durata fuori range, rientro, volume, volatility | nessun vantaggio netto vs semplice failed breakout |
| Prior composite HVN/POC influenza rotazioni | feed comparabile, distanza normalizzata, regime | ritorni non superiori a livelli random/controllo |
| TPO/Volume divergence contiene informazione incrementale | entrambi i profili con feed affidabile | ridondanza dopo controlli per volume, volatility e range |
| Acceptance sopra prior value è più robusta con cross-market confirmation | per Gold: GC, USD, real yields; Nasdaq: NQ, breadth, yields, vol | la conferma non aumenta expectancy o peggiora costi |
| Auction imbalance NOII anticipa apertura/close constituent | NOII timestamp, paired/imbalance, near/far price, auction outcome | non trasferibile al NQ index; leakage o feed unavailable |

Ogni test deve essere pre-registrato con strumento, timeframe, session, lookback, metriche, baseline, costi e criteri di esclusione. Nessuna soglia ottimizzata sul test set.

## 17. Validazione futura (non eseguita)

- Reconstruct profiles da raw trade/tick con versioned session calendars.
- Confrontare TPO POC/VA con volume POC/VA; quantificare divergenze e stabilità.
- Sensitivity test su TPO bracket, row size, 68/70/ value area algorithm, session template e expiry roll.
- Point-in-time test per developing profile: non usare dati della sessione futura.
- Baseline: price range, ATR, prior highs/lows, VWAP, volume simple; misurare contributo incrementale.
- Out-of-sample per regime, strumento e session; walk-forward e cost stress.
- Evitare data snooping e multiple testing tra numerose forme di profilo.
- Misurare expectancy netta, PF, drawdown, tail loss, calibration, coverage e failure rate.
- Per NOII, usare solo dati subscription e regole storiche della venue; non inferire constituent auction da indice.

## 18. Fonti

- CME Group, What is Volume?: https://www.cmegroup.com/education/courses/introduction-to-futures/what-is-volume — definizione del volume futures e limite: non identifica buy/sell o open/close.
- Nasdaq Trader, Opening and Closing Crosses: https://nasdaqtrader.com/Trader.aspx?id=OpenClose — orari, eligibility, order types, NOII availability e subscription.
- Nasdaq Opening/Closing Cross FAQ: https://www.nasdaqtrader.com/content/productsservices/Trading/Crosses/openclose_faqs.pdf — cross price algorithm, paired/imbalance information e venue scope.
- Nasdaq Rulebook Equity 4: https://listingcenter.nasdaq.com/rulebook/nasdaq/rules/Nasdaq%20Equity%204 — definizioni formali di NOII, reference price, imbalance e indicative clearing prices.
- Biais, Glosten & Spatt (2005), Market microstructure: A survey of microfoundations, empirical results, and policy implications: https://doi.org/10.1016/j.finmar.2004.11.001 — price formation, liquidity, inventory, call auctions e market design.
- Madhavan (2000), Market microstructure: A survey: https://doi.org/10.1016/S1386-4181(00)00007-0 — price formation, transparency e trading protocols.
- Budish, Cramton & Shim (2015), The High-Frequency Trading Arms Race: https://doi.org/10.1093/qje/qjv027 — limiti del continuous-time serial processing e frequent batch auctions.
- Dalton et al., Markets in Profile: fonte didattica per TPO/value migration; non fonte normativa o evidenza causale.
- CBOT, A Six-Part Study Guide to Market Profile: fonte storica/didattica; verificare algoritmi e terminologia rispetto alla propria implementazione.
- Corpus Library: The Ultimate Candlestick Bible (sezione Market Profile); The Wyckoff Methodology in Depth (Volume Profile/VWAP); G. Defendi, L'analisi tecnica e i mercati finanziari.

## 19. Decisioni e non-decisioni

Decisioni:
- TPO e volume-at-price sono namespace distinti.
- POC/VAH/VAL devono dichiarare metrica, sessione, feed e algoritmo.
- 70% è convenzione configurabile, non legge universale.
- Acceptance/rejection sono stati misurabili e probabilistici, non una wick o un close.
- responsive/initiative sono interpretazioni, non osservazioni di identità istituzionale.
- continuous auction, call auction e Market Profile non sono sinonimi.
- NOII Nasdaq è venue-specific e non equivale a order flow NQ o CFD.

Non-decisioni:
- nessun profilo o soglia approvata come segnale;
- nessuna capability TPO/volume-at-price verificata nel broker;
- nessun feed NOII o trade-level scelto;
- nessuna strategia/edge dichiarato;
- nessun adapter/runtime, test, CI/Actions, ordine o deployment autorizzato.


## 20. Implementazione runtime iniziale — bar-volume proxy (24 novembre 2026)

È stato aggiunto `src/market_intelligence/volume_profile.py` con `build_session_bar_volume_profile()` e versione `bar-price-profile/0.1.0`. La funzione:
- richiede sessioni esplicite con timezone IANA, start/end, tick size e row size;
- usa solo barre completate dimostrabili tramite il timestamp di apertura della barra successiva;
- assegna il volume dichiarato di ciascuna barra a un solo prezzo rappresentativo configurabile (close, typical o HL2);
- calcola bin, activity/share, POC e value area con percentuale e tie-break espliciti;
- conserva feed, volume type, volume source, price basis, sessione, algoritmo, available_at e derived_at.

**Limite epistemico non negoziabile:** il namespace emesso è sempre `BAR_VOLUME_PROXY_AT_PRICE`, con `observation_basis=COMPLETED_BAR_VOLUME_ASSIGNED_TO_SINGLE_PRICE`. Non è trade-level Volume-at-Price, non ricostruisce la distribuzione intrabar e non è TPO/Market Profile. Con MT5 tick_volume è una proxy broker-specific di attività. Anche se in futuro l'input dichiara exchange volume, l'assegnazione a un singolo prezzo da OHLC resta una proxy.

Integrazione:
- `analyze-features --profile-config config/volume_profile.example.json --sessions-config <sessioni.json>`;
- output `bar_volume_profile.parquet`;
- Evidence Graph `BAR_PROFILE_BIN` e Market State 0.11.0;
- Evidence Graph 0.4.0 e MIE 0.5.0.

Non implementati: trade-level Volume-at-Price, TPO/Market Profile, composite/weekly/monthly profile, Initial Balance, HVN/LVN, profile lifecycle/retest, developing-profile history, acceptance/rejection e value migration. GAP-D01 resta aperto; questa tranche non dimostra comparabilità o valore predittivo. Test aggiunti ma NON ESEGUITI.

## 21. Implementazione TPO proxy da range OHLC — 24 novembre 2026

È disponibile `src/market_intelligence/tpo_profile.py`, funzione `build_session_bar_range_tpo()`, schema `bar-range-tpo/0.1.0`. È una prima rappresentazione temporale separata dal bar-volume proxy.

- Sessioni esplicite con timezone IANA e confini locali convertiti in UTC.
- Bracket temporali configurabili (default 30 minuti), tick size e row size distinti.
- Per ogni barra completata, i bin intersecati dal range [low, high] sono marcati una sola volta per bracket, anche se nello stesso bracket sono presenti più barre.
- Calcolo separato di TPO count/share, TPO POC, TPO VAH e TPO VAL, percentuale value area e tie-break deterministico.
- Filtraggio point-in-time con `available_at` derivato dall'apertura della barra successiva e `derived_at` esplicito.
- I nodi Evidence Graph sono `TPO_PROFILE_BIN`; namespace obbligatorio `BAR_RANGE_TPO_PROXY`.

**Limite epistemico:** l'OHLC non rivela il percorso dei trade all'interno della barra. La proxy assume che i livelli compresi tra low e high siano stati visitati; può quindi sovrastimare i prezzi effettivamente toccati, soprattutto con barre ampie o mercati discontinui. Le barre che attraversano un confine bracket sono rifiutate; l'ultima barra di sessione senza prova temporale della chiusura entro session_end è esclusa. Non chiamare questa serie TPO exchange-grade e non inferire acceptance/rejection, responsive/initiative o failed auction da questa sola misura.

CLI: `analyze-features --tpo-config config/tpo_profile.example.json --sessions-config <sessioni.json>`; output `bar_range_tpo.parquet`. Evidence Graph 0.5.0; Market State 0.12.0; MIE 0.6.0.

Non implementati: trade-level TPO, Initial Balance, single prints, poor highs/lows, excess, composite profiles, developing profile history, acceptance/rejection e value migration. GAP-D01 resta aperto e la proxy non ne soddisfa il criterio di chiusura. Test aggiunti ma NON ESEGUITI.

**Aggiornamento successivo:** la lista sopra descriveva lo stato alla tranche A-072. Il TPO proxy OHLC è stato aggiunto nella tranche A-073 (§21); resta non trade-level e non exchange-grade.

## 22. Initial Balance runtime — 24 novembre 2026

È disponibile `src/market_intelligence/initial_balance.py`, funzione `build_session_initial_balance()`, schema `initial-balance-ohlc/0.1.0`. Calcola IB High/Low/Mid/Range e range in tick su una finestra iniziale configurabile (default 60 minuti), con session template/timezone espliciti, bar interval e tick size espliciti.

La copertura è rigorosa: la durata IB deve essere divisibile per il timeframe barra; ogni apertura attesa deve essere presente e la chiusura della barra deve essere provata dal timestamp della successiva apertura attesa. Gli stati sono `DEVELOPING`, `COMPLETE`, `INSUFFICIENT_DATA`. Un gap o una barra mancante non viene colmato per interpolazione. La misura è una descrizione del range iniziale, non una previsione; non implica acceptance/rejection o direzione.

CLI: `analyze-features --initial-balance-config config/initial_balance.example.json --sessions-config <sessioni.json>`; output `initial_balance.parquet`; Evidence Graph `INITIAL_BALANCE`; Market State 0.13.0 / MIE 0.7.0; Evidence Graph 0.6.0.

Restano non implementati range extension e relative misure, acceptance/rejection, IB multi-sessione/composite e confronto incrementale OOS. Il tick size e il bar interval devono corrispondere al feed effettivo. Test aggiunti ma NON ESEGUITI.
