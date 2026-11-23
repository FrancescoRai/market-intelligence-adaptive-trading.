# Institutional positioning, capital flows e intermarket transmission

**Stato:** framework documentale e ipotesi di ricerca; nessuna implementazione o validazione operativa  
**Strumenti prioritari:** XAUUSD e Nasdaq-100, con mapping separato per futures, spot/CFD, ETF e opzioni  
**Dipendenze:** docs/17, docs/24–27

## 1. Scopo

Questo documento amplia la Market Intelligence oltre il sentiment e i pattern. Deve distinguere:
- **posizione:** stock di esposizioni aperte a una data;
- **flusso:** transazioni avvenute in un intervallo;
- **funding:** modalità e costo con cui la posizione è finanziata;
- **hedging:** copertura o trasformazione di un rischio;
- **liquidità:** capacità di eseguire senza impatto eccessivo;
- **trasmissione intermarket:** canali attraverso cui shock o variazioni di prezzo passano tra mercati.

Una posizione netta non è un flusso; un flusso non è necessariamente direzionale; un flusso direzionale non prova un nuovo investimento; una variazione del prezzo non identifica il partecipante che l'ha causata.

## 2. COT: fonte, categorie e limiti di interpretazione

### 2.1 Cosa osserva

La CFTC pubblica una fotografia del positioning del martedì, generalmente il venerdì alle 15:30 Eastern, salvo variazioni per festività e calendario. I dati riguardano mercati con almeno 20 trader sopra le soglie di reporting. Le posizioni sono fornite da reporting firms; la classificazione deriva dall'attività prevalente dichiarata nel Form 40 e sottoposta a revisione di ragionevolezza.

Report da non confondere:
- **Disaggregated COT:** mercati fisici/commodity, categorie Producer/Merchant/Processor/User, Swap Dealers, Managed Money, Other Reportables.
- **Traders in Financial Futures (TFF):** financial futures, categorie Dealer/Intermediary, Asset Manager/Institutional, Leveraged Funds, Other Reportables.
- **Legacy:** Commercial, Non-Commercial e Non-Reportable, aggregazioni più ampie.
- **Futures-only vs futures-and-options combined:** il combined converte le opzioni in futures-equivalent usando delta factors forniti dagli exchange; non è identico al solo futures.

Non mappare automaticamente “Commercial” a smart money, “Managed Money” a hedge fund direzionali o “Dealer” a market maker sempre neutrale.

### 2.2 Le categorie descrivono il business prevalente, non la motivazione del singolo trade

La CFTC precisa che non conosce le ragioni specifiche delle posizioni dei trader. Un Producer/Merchant può riportare tutte le posizioni su quella commodity anche quando una parte è speculativa; un dealer può compensare il rischio tra clienti e mercati; un leveraged fund può usare posizioni outright o arbitraggio.

Le note TFF descrivono Dealer/Intermediary come sell-side che spesso gestisce matched books o compensa rischio tra mercati/clienti. Leveraged Funds include hedge funds e CTA, ma anche strategie outright e arbitraggio. Asset Manager/Institutional include fondi pensione, assicurazioni, mutual funds e gestori istituzionali. La categoria non determina automaticamente bias direzionale.

### 2.3 Open interest e spreading

L'open interest totale long è uguale all'open interest totale short: ogni contratto aperto ha una controparte. Net position per categoria è una sintesi, non l'esposizione economica completa:
- spreading può rappresentare posizioni compensative su mesi/strumenti diversi;
- inter-market spreads non sono necessariamente catturati nella stessa metrica;
- futures/options combined usa delta-equivalent;
- una posizione lorda può essere coperta fuori dal contratto osservato.

Perciò il sistema conserva sempre gross long, gross short, spreading, net, change, %OI e trader count quando disponibili; non riduce tutto a una sola linea netta.

### 2.4 Limiti storici e point-in-time

La CFTC segnala che non mantiene una storia completa delle classificazioni individuali: per i dati storici Disaggregated, classificazioni recenti sono state applicate retrospettivamente. L'accuratezza della classificazione diminuisce quanto più si va indietro nel tempo. Il backtest deve conservare report date, release timestamp, vintage e revision policy.

Il dato COT non può essere utilizzato prima della pubblicazione. In un backtest, la data di riferimento del martedì non equivale alla disponibilità informativa del martedì. Default point-in-time: timestamp effettivo di release, con calendario storico delle eccezioni.

## 3. Metriche COT: candidate, non segnali

Per ogni categoria e contratto, calcolare separatamente:
- net contracts = long - short;
- net % OI = net / open interest;
- gross long % OI e gross short % OI;
- weekly delta long, short, spreading e net;
- percentile storico rolling su finestre dichiarate;
- z-score robusto o rank storico, se campione e distribuzione lo consentono;
- concentrazione top-4/top-8 quando il report long format lo consente;
- numero di traders e indicatori di soppressione/riservatezza;
- variazione OI totale e volume, mantenuti distinti.

Non usare soglie fisse universali (es. percentile 90 = inversione). Un percentile estremo può persistere per settimane o riflettere un hedge strutturale. Ogni extreme va interpretato rispetto a regime, trend, volatilità, stagione, scadenza, basis e contesto di copertura.

### 3.1 Posizionamento vs price action

Possibili stati descrittivi:
- build-up: net exposure cresce insieme a OI;
- reduction: net exposure si riduce;
- short-covering / long-liquidation: ipotesi compatibili con variazioni aggregate, non identificabili con certezza dai soli dati;
- crowding proxy: esposizione elevata rispetto alla propria storia;
- divergence: prezzo e positioning si muovono in direzioni differenti.

Non assegnare “long build-up” o “short covering” come fatto certo senza poter distinguere nuove aperture e chiusure a livello trade/participant. Le combinazioni prezzo/OI/volume sono ambigue perché ogni trade ha sia un compratore sia un venditore e l'OI varia secondo aperture/chiusure di entrambe le parti.

## 4. Dal positioning ai capital flows

COT non è un dataset completo di capital flows. Il sistema deve catalogare fonti e frequenze differenti:

| Fonte | Cosa misura | Frequenza/ritardo | Limite |
|---|---|---|---|
| COT | Posizioni per categoria in futures/opzioni reportabili | Settimanale, snapshot martedì pubblicato dopo | Non è trade-level né motivazione |
| Exchange OI/volume | Contratti aperti e scambiati | Giornaliero/intraday secondo feed | Non identifica partecipante |
| ETF/ETP flows | Creazioni/rimborsi o variazione shares/AUM | Giornaliera o periodica | Flussi e variazione AUM non sono identici; prezzo/FX incidono |
| Fund holdings | Esposizioni dichiarate | Periodica e ritardata | Snapshot, disclosure lag, derivati/short non sempre completi |
| Central bank gold data | Acquisti/vendite dichiarati o stimati | Mensile/trimestrale, spesso lag | Revisioni e differenze tra disclosure e stime |
| Futures basis/spreads | Relazione tra contratti e cash | Intraday/giornaliera | Carry, financing, delivery e roll |
| Repo/funding | Costo e disponibilità di finanziamento/collateral | Daily/intraday, accesso variabile | Dati frammentati e specifici del mercato |
| Prime brokerage/position data | Posizioni aggregate clienti o esposizioni | Provider-specific | Copertura parziale, metodologia e licenza |
| Dealer inventory | Rischio detenuto dal dealer | Raramente pubblico | Visibilità incompleta, netting e cross-hedging |

La MIE deve evitare di chiamare “inflow” un aumento del prezzo di un ETF o un aumento dell'AUM. Se il dato è una variazione di shares outstanding, specificarlo; se è una stima di flusso, dichiarare formula e limiti.

## 5. Funding, leverage e forced flow

La posizione va contestualizzata con:
- gross/net leverage, quando osservabile;
- repo borrowing, haircuts e rollover;
- futures initial/variation margin;
- collateral availability e concentration;
- funding spread e basis;
- dealer balance-sheet capacity;
- redemption/liquidity mismatch;
- volatility shock e margin procyclicality.

La ricerca Federal Reserve 2026 sul Treasury market mostra che l'esposizione hedge fund può includere strategie diverse: cash-futures basis, swap spread, curve trades, maturity-matched relative value e long-only. Una stima del basis trade combina Treasury holdings, short derivatives exposure e repo borrowing, ma gli autori dichiarano che è un'approssimazione e non un dato trade-level esatto. Il rapporto IMF 2026 sottolinea che il basis trade può supportare price discovery in condizioni normali e amplificare dislocazioni se funding/margini/dealer capacity si deteriorano.

Implicazioni per MIE:
- non etichettare ogni short futures come bearish directional;
- non trattare ogni aumento di OI come nuova scommessa direzionale;
- cercare la gamba cash, repo, basis e strumenti correlati quando disponibili;
- separare market-making, arbitraggio e direzionale;
- monitorare unwind risk come scenario condizionale, non previsione certa.

Il caso Treasury è un esempio concreto di come una posizione apparentemente short possa essere parte di una struttura long cash/short futures. Non trasferire automaticamente il meccanismo o le magnitudini a GC/NQ.

## 6. Intermarket intelligence: mappa di trasmissione

L'intermarket engine non deve applicare correlazioni fisse. Deve costruire una mappa di relazioni candidate, ciascuna con:
- variabile e strumento esatto;
- unità, frequenza, venue e timezone;
- event time e availability time;
- orizzonte (intraday, daily, weekly, monthly);
- relazione teorica e canale di trasmissione;
- segno atteso solo se condizionale e motivato;
- regime e condizioni in cui la relazione può cambiare;
- dati mancanti e proxy;
- evidenza statistica, intervallo di confidenza e stabilità;
- causalità non dimostrata, salvo disegno identificativo adeguato.

### 6.1 XAUUSD / Gold

Variabili candidate:
- DXY e componenti FX rilevanti;
- Treasury nominal yields e real yields (distinguere scadenza e fonte);
- breakeven inflation e inflation expectations;
- tassi reali attesi e policy expectations;
- futures GC/MGC, basis, curve e roll;
- ETF gold flows/shares outstanding;
- central-bank gold demand e official-sector data;
- COT Disaggregated (Managed Money, Swap Dealers, Producer/Merchant);
- options IV/skew/term structure;
- geopolitica e risk sentiment;
- funding/liquidity stress.

Canali:
- costo opportunità e tassi reali;
- USD translation/valuation;
- domanda di hedge e risk aversion;
- official-sector reserve diversification;
- futures basis, carry e roll;
- positioning/crowding e potenziale unwind.

Non assumere che USD e gold siano sempre inversamente correlati, né che real yields spieghino ogni movimento. In stress, domanda di liquidità USD, collateral calls, geopolitica o flussi di copertura possono dominare altri canali.

### 6.2 Nasdaq-100

Variabili candidate:
- NQ/MNQ futures, QQQ e cash index;
- Treasury nominal/real yields per scadenze rilevanti;
- policy expectations e real rate path;
- equity volatility (VIX e misure Nasdaq-specific quando disponibili);
- credit spreads e funding conditions;
- breadth, advance/decline, equal-weight vs cap-weight;
- concentrazione dei mega-cap e dispersion;
- earnings/revisions, buybacks e corporate flows se disponibili;
- options IV/skew/term structure e dealer positioning model-based;
- COT TFF su futures finanziari, con mapping contrattuale corretto.

Canali:
- discount rate e duration delle equity growth;
- earning expectations e cash-flow revisions;
- liquidity/funding e risk appetite;
- index concentration e flows passivi;
- volatility targeting/CTA e systematic de-risking;
- options hedging e dealer inventory, se stimati con evidenza adeguata.

Non ridurre Nasdaq a “yields su = Nasdaq giù”. Il mercato può salire con rendimenti in aumento se earnings/crescita superano il repricing del tasso di sconto; può scendere con yields in calo se il calo riflette shock di crescita o risk aversion.

### 6.3 Cross-asset e canali sistemici

Monitorare, dove rilevante:
- USD funding e cross-currency basis;
- Treasury curve, repo, swap spreads e collateral;
- equity/credit volatility e spreads;
- energy/industrial commodities;
- FX carry e funding currencies;
- gold/safe-haven demand;
- global liquidity e central bank balance sheets;
- dealer intermediation capacity e leverage.

Un funding shock può generare vendite di asset normalmente decorrelati per reperire liquidità o coprire margini. Le correlazioni possono quindi convergere verso +1 durante stress, ma non è una legge universale: va misurato.

## 7. Regime-conditional relationship engine

Per ogni coppia di strumenti/variabili, calcolare e confrontare:
- rolling correlation e rank correlation;
- conditional correlation per regime;
- beta rolling e time-varying;
- lead-lag/cross-correlation con lag limitati e predefiniti;
- spread/basis e cointegration solo quando i requisiti sono soddisfatti;
- event study per macro release, policy, auctions e shock;
- dispersion e breadth;
- tail dependence / co-exceedance per stress;
- stability, confidence intervals e out-of-sample degradation.

Guardrail:
- nessuna correlazione calcolata sull'intero campione per simulare conoscenza storica;
- nessun lag scelto ex-post sul test set;
- evitare multiple testing su molte coppie/finestre;
- distinguere correlation, prediction e causality;
- includere revisioni e timestamp di pubblicazione;
- non interpolare dati macro/weekly come se fossero osservazioni intraday;
- non allineare feed con close/timezone differenti senza normalizzazione;
- usare benchmark e proxy con etichetta esplicita.

## 8. Regime e partecipanti: interpretazione non riduzionista

Il sistema può mantenere un contesto descrittivo multidimensionale:
- macro/policy: tightening, easing, neutral, transition, uncertain;
- growth/inflation: accelerating/decelerating, disinflation/reflation, stagflation risk;
- liquidity/funding: ample, tightening, stressed, unknown;
- volatility: low/normal/high/stressed, con misura dichiarata;
- positioning: crowded/neutral/uncrowded proxy, con fonte e confidence;
- market structure: trend, balance, transition;
- auction state: acceptance, rejection, value migration, incomplete data;
- execution/liquidity: tight/deep/resilient o thin/fragile, solo con feed idoneo.

Questi assi non vanno compressi in un unico regime label se le evidenze sono conflittuali. Il Router può restituire regimi misti o incerti.

## 9. Integrazione con Auction Market Theory e Profile

Il Market Profile e il Volume Profile forniscono una lente su tempo/prezzo/volume e acceptance. Il corpus Library descrive Initial Balance, range extension, TPO, value area e price probes; la MIE deve però distinguere:
- TPO/time-at-price da volume-at-price;
- value area calcolata su TPO da value area su volume;
- session profile, composite profile e anchored/range profile;
- POC/VPOC, HVN/LVN, VAH/VAL e naked POC;
- acceptance/rejection osservate da interpretazioni narrative.

Una value area 70% è convenzione di costruzione, non confine economico universale. L'algoritmo di distribuzione (row size, session template, volume type, tick aggregation, treatment of gaps) deve essere versionato. Su CFD tick volume produce un profilo broker-specific, non exchange volume.

I concetti “responsive” e “initiative” descrivono una lettura del comportamento rispetto al valore precedente; non identificano l'identità o il mandato dell'operatore. La migrazione del valore richiede una sequenza di profili comparabili e dati adeguati, non il semplice superamento di VAH/VAL.

## 10. Anti-double-counting

- COT net, COT percentile e COT extreme derivano dallo stesso dataset.
- COT futures-only e combined possono condividere posizioni futures e non sono due conferme indipendenti.
- OI, futures positioning e price/OI signals possono condividere la stessa fonte.
- ETF AUM change non è indipendente da price return e creations/redemptions.
- USD index, EURUSD e DXY components condividono esposizioni valutarie.
- Treasury nominal yields, real yields e breakevens sono matematicamente collegati.
- VIX, Nasdaq options IV e realized volatility condividono driver e talvolta sottostante.
- NQ, QQQ, Nasdaq cash e opzioni correlate sono esposizioni sovrapposte.
- GC, XAUUSD, gold ETF e options on gold condividono sottostante/driver.
- Market Profile TPO e Volume Profile possono derivare dalla stessa sessione ma misurano dimensioni differenti.

Ogni feature avrà source_id, dependency_group, transformation_id, timestamp, frequency, underlying/venue mapping e lineage.

## 11. Fonti e corpus

### Fonti ufficiali e ricerca
- CFTC, Commitments of Traders: https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
- CFTC, Explanatory Notes (OI, combined delta-equivalent): https://www.cftc.gov/MarketReports/CommitmentsofTraders/ExplanatoryNotes/index.htm
- CFTC, Disaggregated Explanatory Notes: https://www.cftc.gov/MarketReports/CommitmentsofTraders/DisaggregatedExplanatoryNotes/index.htm
- CFTC, TFF Explanatory Notes: https://www.cftc.gov/MarketReports/CommitmentsofTraders/TradersinFinancialFutures/index.htm
- Federal Reserve, Decomposing Hedge Funds’ U.S. Treasury Exposures (22 June 2026): https://www.federalreserve.gov/econres/notes/feds-notes/decomposing-hedge-funds-u-s-treasury-exposures-20260622.html
- Federal Reserve, Financial Stability Report May 2026: https://www.federalreserve.gov/publications/2026-may-financial-stability-report-leverage.htm
- IMF, Global Financial Stability Report October 2026, Chapter 2: https://www.imf.org/-/media/files/publications/gfsr/2026/october/english/ch2.pdf
- BIS CGFS Paper 71, Foreign currency funding risk and cross-border liquidity (12 March 2026): https://www.bis.org/publications/cgfs-paper-71-foreign-currency-funding-risk-and-cross-border-liquidity
- Nasdaq Trader, Opening/Closing Crosses and NOII: https://nasdaqtrader.com/Trader.aspx?id=OpenClose

### Fonti della Libreria del progetto
- G. Defendi, *L'analisi tecnica e i mercati finanziari*: sezioni su volume/OI/COT e classificazioni tradizionali. Da usare come fonte didattica storica; le categorie legacy e le generalizzazioni “Commercial contrarian / Non-Commercial trend-following” vanno confrontate con definizioni CFTC aggiornate.
- *The Ultimate Candlestick Bible*: sezione Market Profile su TPO, Initial Balance, range extension, acceptance/rejection e value area. Fonte didattica, non standard exchange.
- *The Wyckoff Methodology in Depth*: descrizioni di Volume Profile, VPOC, VWAP e strutture Wyckoff. Le affermazioni su ordini istituzionali al VWAP e “magnetism” vanno considerate interpretazioni dell'autore, non dati osservati.
- Documento di progetto su Operating Intelligence / Intermarket: DXY, nominal/real yields, policy expectations, macro, geopolitical risk e correlazioni dinamiche. Va preservato e integrato, non sostituito.

## 12. Validazione futura (non eseguita)

- COT: point-in-time, futures-only vs combined, category changes, historical classification backcast, spreads, release lag e seasonality.
- Positioning: confronto con prezzo, OI, volume, basis e funding; valutare crowding e unwind senza assumere causalità.
- Capital flows: separare flow, AUM, holdings e price effects.
- Intermarket: split temporali, rolling/conditional estimation, regime labels point-in-time, lead-lag predefinito, event studies, multiple testing correction e out-of-sample.
- AMT/Profile: confrontare TPO/volume profile e differenti session templates; misurare stabilità VA/POC e contributo incrementale rispetto a livelli prezzo semplici.
- Tutte le feature devono dimostrare valore incrementale netto rispetto a baseline e resistere a costi, slippage, feed differences e regime changes.

## 13. Decisioni e non-decisioni

Decisioni:
- posizioni, flussi, funding e hedging sono entità distinte;
- COT è positioning lagged, non live flow;
- classificazioni CFTC non determinano il motivo del singolo trade;
- net position non rappresenta esposizione economica completa;
- intermarket relations sono condizionali e point-in-time;
- Market Profile TPO e Volume Profile volume-at-price restano distinti;
- funding/leverage può creare flussi forzati e contagio cross-asset.

Non-decisioni:
- nessun provider flow/ETF/prime brokerage scelto;
- nessun dataset dealer inventory o funding proprietario verificato;
- nessuna relazione intermarket dichiarata stabile o causale;
- nessuna soglia COT extreme o regime approvata;
- nessun adapter/runtime, test, CI/Actions, ordine o deployment autorizzato.

## 14. Financial plumbing e Treasury intermediation

Integrare repo, TGA, ON RRP, SRF, reserves distribution, Treasury issuance, dealer balance-sheet capacity e collateral come canali condizionali, non come un singolo liquidity score. Per la causal chain e le fonti Fed/Treasury vedere [docs/30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md](30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md).
