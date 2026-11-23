# Financial Plumbing, Fed Operations, Treasury Supply & Options Expiry Dynamics

**Stato:** ricerca documentale; framework di ipotesi, non segnali approvati  
**Focus:** meccanismi di trasmissione finanziaria, vincoli di bilancio, funding, options hedging e calendario delle scadenze  
**Mercati target:** XAUUSD/GC e Nasdaq-100/NQ, mantenendo distinti sottostanti, venue e contratti  
**Dipendenze:** docs/17, docs/24, docs/27, docs/28, docs/29

## 1. Perché questa famiglia è centrale

La MIE non deve limitarsi a descrivere dove il prezzo ha reagito. Deve tentare di spiegare quali vincoli, flussi e meccanismi possono aver modificato il prezzo, distinguendo sempre:
- osservazione diretta;
- misura derivata;
- inferenza economica;
- scenario ipotetico;
- narrazione non verificata.

Il sistema non deve presumere un singolo soggetto onnisciente che muove il mercato. I prezzi emergono da interazioni tra mandati eterogenei, vincoli di rischio, funding, liquidità, regole di mercato, hedging, flussi obbligati e aspettative.

La prospettiva non retail non significa sostituire la narrativa degli stop hunt con una narrativa dei dealer. Significa studiare i vincoli economici e la microstruttura che possono produrre movimenti anche senza intenzionalità coordinata.

## 2. Federal Reserve: distinguere policy stance, implementation e market plumbing

### 2.1 Tre livelli che non vanno confusi

1. **Policy stance:** target range, forward guidance, reazione a inflazione/lavoro/crescita e aspettative sul sentiero dei tassi.
2. **Balance sheet policy:** QE/QT, composizione e reinvestimenti del portafoglio SOMA, reserve management purchases.
3. **Monetary implementation / plumbing:** IORB, ON RRP, Standing Repo Facility, discount window, riserve, TGA, repo, foreign repo pool e distribuzione della liquidità.

Una variazione del bilancio Fed non è automaticamente uno shock direzionale per Nasdaq o oro. La trasmissione dipende da prezzi già incorporati, aspettative, collateral, distribuzione delle riserve, domanda di funding e capacità di intermediazione.

### 2.2 Variabili da osservare

- Federal funds target range e IORB;
- SOFR, TGCR/BGCR, EFFR e spread rispetto ai tassi amministrati;
- utilizzo SRF, ON RRP e discount window, quando disponibile;
- reserve balances e distribuzione tra banche;
- Treasury General Account (TGA);
- foreign repo pool;
- SOMA holdings, maturities, reinvestments e reserve management purchases;
- repo volumes, fails, specials e collateral composition;
- money market fund AUM e composizione (Treasury bills, repo, ON RRP);
- dealer Treasury holdings e financing demand;
- quarter-end/year-end balance sheet constraints;
- cross-currency basis e dollaro funding offshore.

Non sintetizzare queste variabili in un unico “liquidity score” arbitrario. Conservare livelli, variazioni, spread, scadenze e fonti separati; eventuali fattori compositi devono essere versionati e validati.

### 2.3 Risultato di ricerca da integrare

La nota Fed del 26 agosto 2026, *Repo Markets and the Fed’s Balance Sheet*, analizza dati giornalieri 2014–marzo 2026. Nel modello riportato, +100 miliardi di emissione netta di Treasury coupon è associata a circa +3,9 bp nello spread TGCR-IORB; +100 miliardi di bill issuance a circa +1,3 bp; +100 miliardi di net Treasury holdings dei primary dealer a circa +5,6 bp. La variazione aggregata reserves + ON RRP non risulta direttamente significativa nel modello per la variazione giornaliera del repo spread. Gli autori suggeriscono che comportamento di dealer e MMF e distribuzione della liquidità contano per l'allocazione effettiva del cash.

Queste stime sono campione/modello-specifiche e non implicano che ogni emissione produca lo stesso impatto o che repo spread predica direttamente XAU/NQ. La conclusione architetturale è più importante del coefficiente: la liquidità aggregata non coincide con liquidità disponibile per ogni intermediario, collateral e mercato.

### 2.4 Riserva, TGA, ON RRP e QT: causal chain

Una variazione di TGA o ON RRP può modificare la composizione delle passività Fed e le riserve bancarie. Ma il suo effetto sui mercati dipende da chi riceve/paga il cash, dalla capacità dei dealer, dalla domanda di collateral e dalla risposta di MMF e banche.

Catena candidata:
1. Treasury raccoglie cash tramite emissione o pagamenti fiscali;
2. TGA aumenta e riserve private possono diminuire, a parità delle altre componenti;
3. MMF, dealer e banche riallocano cash/collateral tra bill, repo e depositi;
4. repo rate, specials, financing cost e dealer inventory reagiscono;
5. cambia il costo marginale di leva/intermediazione;
6. alcuni partecipanti riducono posizioni o aumentano haircuts/margini;
7. l'impatto si propaga a Treasury, futures, swap, USD, equity e gold secondo esposizioni e regime.

Ogni passaggio è condizionale. Non assumere che un calo riserve equivalga sempre a stress: conta il livello rispetto alla domanda, la distribuzione, il collateral e gli strumenti di backstop.

### 2.5 Policy surprise vs plumbing surprise

La MIE deve distinguere:
- policy surprise: decisione o comunicazione FOMC diversa dalle aspettative;
- path surprise: repricing del sentiero futuro dei tassi;
- balance sheet surprise: cambiamento inatteso in QT/QE/RMP;
- implementation stress: repo/funding dislocato senza cambio della stance;
- collateral scarcity: specialness/fails/financing stress;
- distributional reserve stress: riserve aggregate ampie ma mal distribuite;
- fiscal supply shock: emissione/maturities/cash balance inattesi.

Questi shock possono avere segni diversi per Gold, Nasdaq e USD. Un calo dei rendimenti dovuto a easing benigno non equivale a un calo dovuto a flight-to-quality o funding stress.

## 3. Treasury supply, auctions e dealer intermediation

### 3.1 Calendario e variabili

Integrare:
- quarterly refunding statement;
- financing estimates;
- auction calendar e size per maturity;
- announcement, auction, when-issued trading e settlement;
- bid-to-cover, tails/throughs, indirect/direct/dealer allotments;
- primary dealer positions e holdings;
- Treasury buybacks e liquidity support;
- bill/coupon/TIPS/FRN/CMB supply;
- tax dates, TGA projections e seasonal cash flows;
- coupon maturity/redemption e reinvestment;
- Treasury futures CTD, conversion factor, basis, repo specialness e delivery basket.

Le statistiche d'asta vanno confrontate con distribuzioni storiche per maturity, regime e condizioni pre-asta. Bid-to-cover alto non significa automaticamente domanda finale forte; la composizione delle aggiudicazioni e il when-issued concession sono informazioni differenti.

### 3.2 Dealer balance sheet capacity

La Fed (30 ottobre 2026) documenta che i primary dealer assorbono una quota significativa ma variabile delle emissioni. Nel campione analizzato, i bilanci dealer aumentano in media di 21 centesimi per ogni dollaro di Treasury emesso nei giorni d'asta; circa due terzi dell'aumento deriva da maggiore domanda di financing dei clienti e il resto da inventory. L'effetto inventory tende a dissiparsi in 3–5 giorni, mentre la domanda di financing può lasciare un'impronta più persistente. L'emissione riduce lo spazio di intermediazione rispetto ai limiti interni di rischio.

Questa ricerca è una base per formulare ipotesi su capacità di intermediazione, non un segnale intraday per Nasdaq/Gold.

### 3.3 Aste come evento multi-fase

Non modellare l'asta solo all'orario di aggiudicazione:
- pre-announcement: aspettative di supply e posizionamento;
- announcement: repricing di size/maturity e concession;
- when-issued: price discovery e distribuzione della domanda;
- auction result: tail/through, bid composition e dealer take-up;
- settlement: funding, collateral e balance sheet;
- post-auction: distribution, hedging, unwind e liquidity recovery.

Il mercato può anticipare l'evento; la reazione dopo l'asta può riflettere posizioni già costruite. Separare event time da publication/availability time e non attribuire causalità a una semplice coincidenza temporale.

## 4. Opzioni: oltre open interest, gamma wall e max pain

### 4.1 Il contratto completo

Ogni dataset opzioni deve identificare:
- underlying esatto e venue;
- option root, multiplier, currency e contract style;
- call/put, strike, expiry e last trading time;
- AM/PM settlement e fixing reference;
- European/American exercise, cash/physical/futures delivery;
- exercise-by-exception, assignment e clearing process;
- adjusted contracts, corporate actions e contract changes;
- quote, trade, bid/ask, size, volume, OI, IV e Greeks;
- timestamp, source, correction e data quality.

Un'opzione su SPX, SPY, ES, NDX, QQQ, NQ, GC o GLD non è intercambiabile con le altre. Un expiry date senza expiry time e settlement convention è informazione incompleta.

### 4.2 OI non è dealer positioning

Open interest è stock aggregato di contratti aperti. Non dice:
- se il dealer sia long o short;
- quale lato abbia il cliente;
- se la posizione sia coperta altrove;
- se il contratto sia parte di spread, dispersion, calendar o hedge;
- se il dealer copra con futures, ETF, basket, altre opzioni o internal netting.

GEX derivato da OI richiede ipotesi sul lato dealer e sul segno della posizione; deve essere chiamato MODEL_ESTIMATED_POSITIONING, non OBSERVED_DEALER_GAMMA.

### 4.3 Greeks e hedge demand

Separare:
- delta: esposizione lineare al sottostante;
- gamma: variazione delta rispetto al prezzo;
- vega: sensibilità alla volatilità implicita;
- theta: decadimento temporale;
- rho: sensibilità ai tassi;
- vanna: sensibilità delta-volatility;
- charm: variazione delta rispetto al tempo;
- vomma/volga: sensibilità vega-volatility;
- skew/term structure e smile dynamics.

Il sistema deve calcolare scenari di hedge demand per shock di prezzo, volatilità e tempo, ma esporre model assumptions, units, multiplier, curve e cross-hedges. Non sommare Greeks di strumenti diversi senza conversione coerente.

### 4.4 Gamma non equivale a pinning o trend

In un modello semplificato:
- dealer net long gamma può richiedere hedging contrarian al movimento del sottostante, potenzialmente attenuando il movimento;
- dealer net short gamma può richiedere hedging pro-ciclico, potenzialmente amplificandolo.

Ma la conclusione dipende dal segno reale dell'inventory, dal netting tra scadenze, da hedges in altri strumenti, dalla dinamica di volatilità e dalla liquidità disponibile. Gamma exposure aggregata stimata da OI non identifica il flusso effettivo.

Non utilizzare:
- gamma flip come confine deterministico;
- max pain come target di prezzo;
- strike OI più alto come supporto/resistenza certo;
- expiry day come giornata necessariamente volatile;
- opzioni 0DTE come spiegazione universale dei movimenti.

### 4.5 Evidenze non univoche sulle 0DTE

Le fonti disponibili mostrano risultati differenti:
- Cboe (2025), su SPX 0DTE e dati proprietari, stima che i flussi net market-maker gamma hedge siano de minimis rispetto alla liquidità giornaliera nel campione e sottolinea il possibile netting con altre scadenze e strumenti.
- Uno studio accademico SSRN aggiornato nel 2026, su dati SPY 0DTE e futures ES 2016–2025, riporta evidenza coerente con hedging che attenua momentum e volatilità; è un working paper e va valutato con cautela.
- Un altro working paper SSRN 2026 su scadenze SPX segnala assenza di pinning nel campione moderno 2016–2025 e una relazione tra ATM OI elevato e range giornaliero più ampio. Non è ancora prova generale e non va trasferito ad altri sottostanti.

La MIE deve trattare questi risultati come ipotesi concorrenti da replicare, non scegliere la narrativa più suggestiva.

## 5. Expiration architecture: calendario, fixing, settlement e hedging

### 5.1 Expiry taxonomy

Costruire un calendario point-in-time per:
- daily/0DTE;
- weekly;
- monthly;
- quarterly;
- end-of-month;
- serial options;
- futures options;
- equity/index options;
- AM-settled vs PM-settled;
- cash-settled vs physically/futures-settled.

Le scadenze possono avere last trading time, fixing, exercise cutoff e settlement diversi. CME documenta che le opzioni AM e PM possono usare riferimenti di settlement differenti; per alcune opzioni su indici, il fixing AM deriva dai prezzi di apertura dei componenti e non dal close del future. La MIE deve modellare le regole per contratto.

### 5.2 Pin risk, exercise e assignment

Pin risk non è una previsione di attrazione verso lo strike. È il rischio operativo che il sottostante termini vicino allo strike, rendendo incerta l'esercitazione/assegnazione e la posizione risultante. Dipende da:
- exercise style e cutoff;
- automatic exercise thresholds;
- after-hours price movement;
- settlement reference;
- long/short option inventory;
- operational policies del broker/clearing member.

La MIE distingue price pinning hypothesis, expiry-related hedge flow e operational pin risk.

### 5.3 Expiry pressure map

Per ogni expiry:
- OI e volume per strike e scadenza;
- gamma/delta/vega model-based per shock;
- distanza spot/future dal strike, normalizzata per IV/realized vol;
- time-to-expiry e AM/PM;
- liquidity e spread per strike;
- underlying hedge instruments e basis;
- concentration e skew;
- expiry overlap con macro releases, auctions, index rebalances e rolls;
- settlement/last trade timestamp.

La mappa descrive potenziali zone di sensibilità, non livelli garantiti. La pressione di hedging va stimata solo quando è possibile inferire in modo difendibile l'inventory; altrimenti restare a livello di scenario.

## 6. Interazioni tra calendari: il vero evento è la sovrapposizione

Il sistema deve cercare sovrapposizioni tra:
- FOMC / Fed speakers / minutes;
- CPI, PCE, payrolls, Treasury auctions;
- Treasury refunding, tax dates, TGA rebuild/drawdown;
- options expiry e settlement;
- futures roll/first notice/last trade;
- index rebalance e ETF flows;
- quarter-end/year-end balance sheet;
- holidays, early close e liquidity gaps;
- corporate earnings e buybacks;
- geopolitical/policy shocks.

Esempio di ipotesi: un'asta Treasury importante vicino a expiry opzioni e quarter-end può combinare dealer inventory, financing demand, hedging e liquidity constraints. Non è automaticamente un setup direzionale; è un contesto in cui il sistema deve alzare l'attenzione su spread, depth, basis e volatilità e ridurre la fiducia nei livelli tecnici non confermati.

## 7. Meccanismi non-classici da studiare

Il sistema deve sviluppare una tassonomia di meccanismi, senza attribuirli automaticamente a ogni movimento:

1. **Balance-sheet capacity:** limiti interni, leverage exposure, supplementary leverage ratio, risk-weighted capital, inventory limits.
2. **Collateral scarcity / specialness:** un titolo può diventare speciale in repo; il costo del funding e la disponibilità di collateral possono dominare la view macro.
3. **Margin procyclicality:** aumento volatilità -> margini/haircuts più elevati -> riduzione posizioni -> impatto su liquidità e prezzi.
4. **Cross-margin / portfolio offsets:** posizioni economicamente compensate possono richiedere collateral diverso a seconda del clearing/prime broker.
5. **Benchmark/rebalancing flows:** pension funds, vol-control, risk parity, CTA, index rebalance, duration targets e month-end hedging.
6. **Dealer gamma/vega/vanna/charm:** flussi di copertura potenziali, condizionati da inventory e cross-hedging.
7. **Treasury supply/intermediation:** emissione, dealer take-up, when-issued, repo financing, buybacks e settlement.
8. **FX funding:** dollaro offshore, cross-currency basis, FIMA repo e swap lines.
9. **Volatility targeting/deleveraging:** riduzione meccanica di gross exposure quando aumenta la volatilità stimata.
10. **Options/structured product hedging:** autocallables, barriers, target redemption, dispersion e hedging di payoff non lineari; richiede dati specifici e non può essere dedotto dal solo spot.
11. **Corporate/sovereign flows:** buyback, reserve management, hedging di commodity e flussi fiscali.
12. **Market design:** auction imbalance, closing cross, settlement windows, expiry and roll mechanics.

## 8. Collegamento ai livelli tecnici e alle strutture classiche

Non eliminare l'analisi tecnica. Integrare le famiglie come layer diversi:

- **Supporti/resistenze, swing, trendline, range:** geometria e memoria dei prezzi.
- **Order Blocks:** zone candidate di origine/assorbimento del movimento secondo definizione source-specific; non prova di ordini istituzionali ancora presenti.
- **FVG/BPR/imbalance:** inefficienze geometriche/di percorso del prezzo; non prova di vuoto reale nel book.
- **Liquidity pools/sweep:** riferimenti a estremi e penetration; non prova di stop execution o caccia intenzionale.
- **Wyckoff:** schemi interpretativi di accumulazione/distribuzione e comportamento prezzo-volume; le fasi devono essere attribuite e falsificabili.
- **ICT/SMC/CRT/IPDA:** definizioni metodologiche separate, con condizioni di applicabilità e dipendenze.
- **AMT/Profile/VWAP:** valore, distribuzione, tempo/volume e benchmark.
- **Macro/funding/options:** vincoli e flussi che possono spiegare perché una struttura tecnica si attiva, fallisce o viene ignorata.

Un Order Block vicino a una strike concentration o a una prior value area non riceve automaticamente un punteggio maggiore: si verifica se le evidenze sono indipendenti o se descrivono lo stesso movimento.

## 9. MIE: causal graph e scenario engine

Per ogni episodio, costruire un grafo temporale:
- shock/evento osservato;
- canale di trasmissione ipotizzato;
- variabili intermedie;
- mercato/strumento colpito;
- reazione di prezzo/volatilità/liquidità;
- alternative e confounders;
- evidenze che confermano/smentiscono;
- lag plausibile e timestamp di disponibilità.

Esempio: Treasury supply surprise -> when-issued concession -> dealer inventory/financing demand -> repo/basis repricing -> Treasury yields/volatility -> USD/real rates -> Gold/Nasdaq. Ogni arco è un'ipotesi distinta, non una causalità già dimostrata.

Output possibili:
- OBSERVED_EVENT;
- OBSERVED_MARKET_RESPONSE;
- DERIVED_FUNDING_STRESS;
- MODEL_ESTIMATED_HEDGE_DEMAND;
- BALANCE_SHEET_CONSTRAINT_HYPOTHESIS;
- COLLATERAL_SCARCITY_CANDIDATE;
- EXPIRY_SENSITIVITY_WINDOW;
- CROSS_ASSET_TRANSMISSION_HYPOTHESIS;
- CONFLICTING_MECHANISMS;
- INSUFFICIENT_DATA.

## 10. XAUUSD e Nasdaq: mapping dei meccanismi

### XAUUSD / GC
- USD funding e cross-currency basis;
- real yields, breakevens e policy path;
- GC futures curve, basis, CTD/delivery, roll;
- gold options (GC/OG, OTC se disponibili) con expiry/settlement specifici;
- ETF gold flows e official-sector demand;
- COT Disaggregated, dealer/swap, producer/merchant e managed money;
- macro/geopolitics, reserve demand e collateral/liquidity shock.

Non presumere che ogni stress repo USA generi acquisti di oro: può produrre prima domanda di USD/cash e liquidazioni cross-asset.

### Nasdaq / NQ
- NQ/MNQ, QQQ, NDX e SPX come strumenti separati;
- options su NDX, NQ futures options, QQQ e constituent options;
- Treasury curve e real rates;
- index breadth, concentration e dispersion;
- VIX/VXN, skew e term structure;
- CTA/vol-control/risk parity e rebalancing proxies;
- Treasury auction/funding stress e dealer balance sheet;
- expiry, settlement, roll e index rebalance.

Non aggregare gamma/flow di SPX/ES, NDX/NQ e QQQ senza una mappa di sottostante, multiplier, delta-equivalent e hedge substitution. SPX 0DTE evidenza non è automaticamente evidenza NDX/NQ.

## 11. Anti-double-counting e confidence discipline

- Fed balance sheet, reserves, TGA e ON RRP sono componenti contabili collegate.
- Repo rates, dealer holdings e financing demand possono riflettere la stessa pressione.
- Treasury auction tail, when-issued concession e post-auction yield move sono fasi dello stesso evento.
- OI, GEX, gamma flip e strike concentration possono derivare dallo stesso dataset e assunzioni.
- Dealer gamma e futures hedge flow sono legati, non due conferme indipendenti.
- SPX/ES/SPY, NDX/NQ/QQQ e constituent options condividono esposizioni ma non sono identici.
- FOMC repricing, USD, yields e real yields sono canali correlati, non conferme autonome.
- Order Block, FVG, sweep e displacement possono derivare dalla stessa price impulse.
- Un calendario di eventi indica rischio/contesto, non direzione.

Confidence deve dipendere da qualità dati, osservabilità del meccanismo, coerenza temporale, identificazione del canale, alternative e stabilità storica; non dal numero di indicatori concordi.

## 12. Piano di ricerca e falsificazione (non eseguito)

- Event studies su FOMC, auctions, refunding, tax dates, TGA changes, quarter-end e expiry; separare eventi sovrapposti.
- Modelli point-in-time per repo/funding e dealer capacity; verificare stabilità e causal direction.
- Options expiry: confrontare giorni simili per volatility, weekday, macro calendar, liquidity e trend; isolare AM/PM, 0DTE e settlement mechanics.
- Replicare risultati 0DTE su SPX/ES prima di tentare generalizzazione a NDX/NQ; per Gold sviluppare test separati.
- Stimare hedge demand solo con inventory osservata o proxy con model card e sensitivity.
- Testare se opzioni/expiry aggiungono informazione oltre IV, realized volatility, price momentum, order flow e calendario.
- Testare se funding/auction variables aggiungono informazione oltre yields, USD e macro surprises.
- Valutare falsi positivi, coverage, calibration, net expectancy, PF, drawdown e tail risk.
- Purge/embargo per overlapping event windows; multiple-testing correction; walk-forward e untouched final test.
- Confrontare baseline tecnica semplice con baseline macro/intermarket e modello integrato; misurare valore incrementale di ogni famiglia.

## 13. Fonti

### Federal Reserve / New York Fed
- Fed, *Repo Markets and the Fed’s Balance Sheet* (26 Aug 2026): https://www.federalreserve.gov/econres/notes/feds-notes/repo-markets-and-the-feds-balance-sheet-implications-for-monetary-policy-implementation-20260826.html
- Fed, *Beyond Reserves: The Federal Reserve's Balance Sheet and the Repo Market* (June 2026): https://www.federalreserve.gov/econres/feds/beyond-reserves-the-federal-reserves-balance-sheet-and-the-repo-market.htm
- Fed, *Treasury Issuance and Dealer Balance Sheets* (30 Oct 2026): https://www.federalreserve.gov/econres/notes/feds-notes/treasury-issuance-and-dealer-balance-sheets-20261030.html
- NY Fed, Monetary Policy Implementation: https://www.newyorkfed.org/markets/domestic-market-operations/monetary-policy-implementation
- Fed, *The Central Bank Balance-Sheet Trilemma* (14 Jan 2026): https://www.federalreserve.gov/econres/notes/feds-notes/the-central-bank-balance-sheet-trilemma-20260114.html
- Fed, *Decomposing Hedge Funds’ U.S. Treasury Exposures* (22 Jun 2026): https://www.federalreserve.gov/econres/notes/feds-notes/decomposing-hedge-funds-u-s-treasury-exposures-20260622.html

### Treasury
- Treasury Quarterly Refunding: https://home.treasury.gov/policy-issues/financing-the-government/quarterly-refunding/
- Treasury Quarterly Refunding Process: https://home.treasury.gov/policy-issues/financing-the-government/quarterly-refunding/treasury-quarterly-refunding-process
- Treasury buybacks / schedule and current statements: https://home.treasury.gov/policy-issues/financing-the-government/quarterly-refunding/most-recent-quarterly-refunding-documents

### Options / expiry
- Cboe, *0DTE Index Options and Market Volatility: How Large is Their Impact?* (25 Jan 2025): https://cdn.cboe.com/resources/education/research_publications/gammasqueezes.pdf
- Cboe, *0DTEs Decoded: Positioning, Trends, and Market Impact* (2 May 2025): https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact/
- Adams et al., *Do S&P500 Options Increase Market Volatility? Evidence from 0DTEs* (working paper, revised July 2026): https://ssrn.com/abstract=5641974
- Elms, *From Pinning to Amplification: Evidence of a Regime Shift in S&P 500 Options Expiration Dynamics, 2016–2025* (working paper, 2026): https://ssrn.com/abstract=6564078
- CME, *Understanding AM/PM Expirations*: https://www.cmegroup.com/education/courses/introduction-to-options/understanding-am-pm-expirations
- CME, *What is Expiration Date?*: https://www.cmegroup.com/education/courses/introduction-to-options/what-is-expiration-date-expiry

Le fonti di Cboe sono importanti ma provider-authored e focalizzate su SPX; gli studi SSRN sono working papers e non vanno trattati come risultati peer-reviewed o universalmente validi.

## 14. Decisioni e non-decisioni

Decisioni:
- separare policy stance, balance sheet policy e monetary implementation;
- studiare liquidità come distribuzione/capacità di intermediazione, non solo aggregato;
- trattare Treasury supply, dealer balance sheet e repo come possibili canali di trasmissione;
- modellare expiry con contratto, fixing, AM/PM, exercise e settlement;
- OI non rivela dealer side; GEX resta model-estimated se non c'è inventory;
- gamma può attenuare o amplificare; nessuna regola universale di pinning;
- calendario di eventi e sovrapposizioni è contesto, non segnale direzionale;
- le strutture tecniche restano nel sistema come osservazioni/interpretazioni complementari.

Non-decisioni:
- nessun liquidity composite score approvato;
- nessuna gamma exposure provider verificata;
- nessun dataset dealer inventory, prime brokerage o structured products selezionato;
- nessuna causalità o edge dichiarato;
- nessun runtime/adapter, test, CI/Actions, ordine o deployment autorizzato.
