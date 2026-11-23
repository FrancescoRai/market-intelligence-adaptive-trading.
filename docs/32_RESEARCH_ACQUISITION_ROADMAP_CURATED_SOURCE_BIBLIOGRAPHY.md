# 32 — Research Acquisition Roadmap & Curated Source Bibliography

Versione: 0.1 — 23 novembre 2026  
Stato: **PIANO DI RICERCA E BIBLIOGRAFIA SEED — non equivale a corpus acquisito o studiato**  
Dipendenze: docs/05, docs/19, docs/21, docs/24–31.

## 1. Scopo

L'utente non deve essere responsabile di individuare o fornire libri e paper specialistici. Il progetto deve identificare autonomamente le lacune di conoscenza, cercare fonti affidabili e accessibili, valutarle, acquisirle legalmente quando possibile e trasformarle in conoscenza tracciabile.

La ricerca non deve massimizzare il numero di PDF. Deve massimizzare la copertura dei meccanismi e la qualità delle evidenze, evitando duplicati, testi superficiali, fonti promozionali e accumulo non verificato.

## 2. Principio: prima le domande, poi le fonti

Per ogni dominio:
1. definire quali decisioni o interpretazioni il sistema dovrà supportare;
2. elencare i concetti e i meccanismi necessari;
3. identificare dati e competenze richiesti;
4. individuare fonti primarie, accademiche e tecniche;
5. confrontare le fonti e cercare risultati contrari;
6. acquisire e revisionare solo ciò che colma una lacuna concreta.

Non partire da liste casuali dei “migliori libri di trading”. La bibliografia deve derivare dai requisiti della Market Intelligence.

## 3. Gerarchia delle fonti

Priorità orientativa, non punteggio automatico:
1. Fonti primarie ufficiali e documentazione di mercato: Federal Reserve, New York Fed, Treasury, BIS, CFTC, SEC, CME, exchange e clearing houses.
2. Ricerca accademica peer-reviewed e libri universitari specialistici.
3. Working papers di banche centrali, istituzioni e autori accademici, chiaramente etichettati come non peer-reviewed.
4. Documentazione tecnica dei provider, con metodologia e limiti espliciti.
5. Libri professionali e testi metodologici, utili soprattutto per definizioni, schematics, contesto e casi.
6. Materiali indipendenti/community, utilizzabili come fonti di ipotesi o varianti, non come prova autonoma.

La gerarchia dipende dalla domanda: per definire il contratto GC prevale CME; per una teoria Wyckoff può essere essenziale la fonte metodologica originale; per una stima di impatto empirico è preferibile uno studio con dati e metodologia trasparenti.

## 4. Programma di ricerca per dominio

### A. Price Action, struttura e livelli
**Obiettivo:** formalizzare supporti/resistenze, swing, trend, range, breakout/retest, candlestick e pattern classici senza ridurli a etichette vaghe.

**Prima fonte:** corpus utente (86 PDF), in particolare Murphy, Defendi, Nison, testi Price Action, Supply & Demand e Tradable Order Blocks già censiti.  
**Lacune da cercare:** evidenza empirica su support/resistance, definizioni replicabili, market structure e pattern recognition, bias retrospettivo, robustezza cross-asset.  
**Fonti aggiuntive da cercare:** letteratura accademica su support/resistance e technical analysis; testi universitari di empirical finance.  
**Deliverable:** matrice fonte→definizione→regola→prerequisito→controesempio→pagina; non una regola unica imposta dall'assistente.

### B. Wyckoff
**Obiettivo:** comprendere metodo, fasi, eventi, schematics, effort/result, volume spread e riconoscimento point-in-time.

**Prima fonte:** PDF Wyckoff forniti dall'utente, inclusi metodo classico e testi di Villahermosa già censiti.  
**Lacune:** provenienza storica dei concetti; varianti moderne; differenze tra schematics; riconoscimento senza look-ahead; evidenza empirica indipendente.  
**Fonti aggiuntive:** testi storici/autorevoli e ricerche su volume-price relationship e auction process.  
**Deliverable:** ontologia degli eventi e delle sequenze, varianti attribuite, casi positivi/negativi e regole di invalidazione.

### C. ICT, SMC, IPDA, CRT e PD Arrays
**Obiettivo:** preservare le definizioni di ogni autore e distinguere geometria osservabile da interpretazione metodologica.

**Prima fonte:** corpus utente (ICT, SMC, CRT, OB, Supply & Demand).  
**Lacune:** definizioni confliggenti, equivalenze solo apparenti, prerequisiti, timing, invalidazioni e trasferibilità ai target.  
**Fonti aggiuntive:** acquisire solo se colmano concetti non coperti o offrono controevidenza; evitare testi duplicati e marketing.  
**Deliverable:** glossario versionato, crosswalk delle definizioni, schede metodologiche, esempi/controesempi. Nessun concetto diventa “istituzionale” solo per il nome.

### D. Auction Market Theory, Market Profile, Volume Profile e VWAP
**Obiettivo:** distinguere TPO, volume-at-price, auction process, value migration, VWAP benchmark e interpretazioni responsive/initiative.

**Fonti già individuate:** documentazione CME per futures e volume; fonti metodologiche originali/riconosciute da verificare; letteratura accademica su price discovery e market microstructure.  
**Lacune:** algoritmo e feed dei profili, session templates, value area, comparabilità, limiti del tick volume CFD e test di acceptance/rejection.  
**Deliverable:** source map per definizione/algoritmo/dati; benchmark di implementazione e protocollo di validazione.

### E. Microstruttura e execution
**Obiettivo:** studiare come quote, ordini, trade, book, matching, dealer networks e vincoli di intermediazione producono liquidità, price impact e costi.

**Seed bibliografici già individuati:**
- Bessembinder, Spatt e Venkataraman, *A Survey of the Microstructure of Fixed-Income Markets* (2020), Journal of Financial and Quantitative Analysis. DOI: https://doi.org/10.1017/S0022109019000231
- BIS Working Paper 1138, *Dealer capacity and US Treasury market functionality* (2023): https://www.bis.org/publ/work1138.htm
- New York Fed Staff Report 1070, *Dealer Capacity and U.S. Treasury Market Functionality* (2023, revised): https://www.newyorkfed.org/research/staff_reports/sr1070
- CME e SEC: documentazione su market depth, execution e qualità di esecuzione da censire per specifica domanda.

**Lacune:** CLOB vs OTC, internalizzazione, quote/trade data, aggressor classification, resiliency, queue priority, slippage, market impact, TCA e trasferibilità FX/futures/CFD.  
**Deliverable:** glossario, data requirements, capability map e protocollo execution quality.

### F. Dealer positioning, opzioni, Greeks, gamma e expiry
**Obiettivo:** capire i contratti, le esposizioni, le sensibilità, i possibili flussi di copertura e i limiti nell'inferire il posizionamento dei dealer.

**Fonti ufficiali iniziali:**
- CME, Option Greeks: https://www.cmegroup.com/education/courses/option-greeks
- CME, Understanding Option Contract Details: https://www.cmegroup.com/education/courses/introduction-to-options/understanding-option-contract-details
- CME, What is Expiration Date: https://www.cmegroup.com/education/courses/introduction-to-options/what-is-expiration-date-expiry
- Documentazione specifica per ogni contratto/venue, da acquisire prima di modellare expiry e settlement.

**Lacune:** opzioni su futures vs equity/index vs ETF vs OTC; AM/PM settlement; exercise/assignment; open interest e limiti di ownership attribution; gamma/vanna/charm; netting cross-expiry/underlying; dealer inventory osservata vs stimata; studi 0DTE contraddittori.  
**Deliverable:** contract registry, taxonomy expiry, model assumption register, opzioni data capability matrix e review delle evidenze pro/contro.

### G. Fed, Treasury, repo, collateral e financial plumbing
**Obiettivo:** comprendere la trasmissione tra politica monetaria, bilancio Fed, riserve, TGA, ON RRP, repo, collateral, MMF, emissioni Treasury e capacità dealer.

**Fonti ufficiali seed già reperite:**
- Federal Reserve, *Treasury Issuance and Dealer Balance Sheets* (30 Oct 2026): https://www.federalreserve.gov/econres/notes/feds-notes/treasury-issuance-and-dealer-balance-sheets-20261030.html
- Federal Reserve, *Repo Markets and the Fed’s Balance Sheet: Implications for Monetary Policy Implementation* (26 Aug 2026): https://www.federalreserve.gov/econres/notes/feds-notes/repo-markets-and-the-feds-balance-sheet-implications-for-monetary-policy-implementation-20260826.html
- Federal Reserve, *Dealer Balance Sheet Constraints Evidence from Dealer-Level Data across Repo Market Segments* (23 Sep 2024): https://www.federalreserve.gov/econres/notes/feds-notes/dealer-balance-sheet-constraints-evidence-from-dealer-level-data-across-repo-market-segments-20240923.html
- Federal Reserve, *The Ins and Outs of Collateral Re-use* (21 Dec 2018): https://www.federalreserve.gov/econres/notes/feds-notes/ins-and-outs-of-collateral-re-use-20181221.html
- New York Fed Staff Report 1070 (dealer capacity): https://www.newyorkfed.org/research/staff_reports/sr1070

**Lacune:** integrare documenti operativi Fed, repo segments, Treasury auction lifecycle, primary dealer statistics, collateral specialness, basis trades, MMF, quarter-end effects e dati point-in-time.  
**Deliverable:** causal graph con ogni link classificato per evidenza, timing, confounders e falsificazione.

### H. Positioning, COT, ETF e capital flows
**Obiettivo:** interpretare correttamente posizionamento, stock/flow, leverage e coperture senza attribuire intenzioni non osservabili.

**Fonti ufficiali iniziali:**
- CFTC, Commitments of Traders e metodologia: https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm
- CME COT tool e spiegazioni: https://www.cmegroup.com/tools-information/quikstrike/commitment-of-traders.html
- Documentazione CFTC per report type, categorie, soglie e revisioni.

**Lacune:** report Legacy vs Disaggregated vs TFF; futures-only vs futures-and-options combined; ritardi e revisioni; trader counts; ETF creation/redemption vs AUM changes; official flows; futures basis e hedging.  
**Deliverable:** COT point-in-time schema, flow taxonomy, coverage e limitations register.

### I. Macro, intermarket e forecasting
**Obiettivo:** comprendere i canali condizionali tra inflazione, crescita, policy, real yields, USD, energia, oro, equity index e volatilità.

**Fonti da censire:** Fed, ECB, BIS, IMF, Treasury, BLS, BEA, Eurostat, CFTC; letteratura accademica su asset pricing, monetary transmission e cross-asset spillovers.  
**Lacune:** consenso e surprise, revisioni, release timestamp, real-time vintages, regime dependence, causal identification e historical analog pitfalls.  
**Deliverable:** macro event registry, point-in-time dataset map, conditional relationship models e forecast ledger.

## 5. Bibliografia seed: stato e limiti

La lista sopra è una prima selezione di fonti identificate e pertinenti. Non significa che tutti i documenti siano stati scaricati, acquisiti nel repository, letti integralmente o approvati come verità. Ogni elemento dovrà ricevere source_id, metadati, URL, data accesso, hash quando acquisito, stato estrazione/review e note sui limiti.

Distinguere sempre:
- fonte ufficiale descrittiva;
- studio empirico con campione e metodologia;
- working paper/preprint;
- manuale/education provider;
- testo metodologico/autoriale;
- fonte commerciale o promozionale.

Non confondere autorità istituzionale con causalità dimostrata: anche uno studio ufficiale ha un campione, una domanda, un metodo e limiti.

## 6. Priorità di acquisizione

**P0 — fondamenta trasversali**
- market microstructure e market design;
- fixed-income/Treasury/repo;
- options contract mechanics e Greeks;
- source/data provenance e point-in-time;
- metodologia di ricerca empirica e bias di backtest.

**P1 — target XAUUSD e Nasdaq**
- GC/MGC e NQ/MNQ contract mechanics e price discovery;
- opzioni effettivamente rilevanti per i target e i relativi sottostanti;
- COT per i mercati pertinenti;
- USD, real yields, Treasury curve, volatility e macro calendar;
- broker CFD mapping e limiti feed.

**P2 — metodologia tecnica**
- studio completo dei PDF utente;
- formalizzazione comparata PA/S&R, Wyckoff, ICT/SMC/IPDA, CRT, AMT/Profile e VWAP;
- controesempi e ricerca indipendente di efficacia.

**P3 — approfondimenti**
- ETF/index rebalances, CTA/vol-control/risk parity, structured products, cross-currency basis, dealer internalisation, collateral re-use, margin procyclicality e altre aree scoperte dalla ricerca.

## 7. Regole di acquisizione e copyright

- Preferire open access, repository istituzionali, pagine ufficiali e documenti pubblici.
- Non cercare o distribuire copie pirata di libri protetti.
- Se un testo è paywalled, registrare citazione/abstract e cercare una versione legittima open access, working paper, capitolo autorizzato o fonte equivalente.
- Non memorizzare full text protetto senza autorizzazione; conservare metadati, note, citazioni limitate e knowledge records conformi.
- Non chiedere all'utente di acquistare o caricare un testo finché non è dimostrato che è indispensabile e non esiste alternativa adeguata.
- Non acquistare servizi, abbonamenti o dataset a pagamento senza approvazione esplicita.

## 8. Research Gap Register

Ogni lacuna deve contenere: gap_id, domanda, dominio, decisione del sistema che dipende dalla risposta, priorità, fonti candidate, dati richiesti, stato, responsabile, criteri di chiusura e dipendenze.

Stati: OPEN, SOURCES_IDENTIFIED, SOURCES_ACQUIRED, REVIEW_IN_PROGRESS, EVIDENCE_MAPPED, CLOSED_WITH_EVIDENCE, CLOSED_NO_PUBLIC_EVIDENCE, BLOCKED_BY_ACCESS.

Una lacuna non si chiude perché abbiamo trovato un titolo o un abstract. Si chiude quando la domanda è stata trattata con evidenze sufficienti oppure quando è documentato che non esiste evidenza pubblica adeguata.

## 9. Cosa deve fare il sistema durante la ricerca

Il Research Agent deve:
- partire da un gap esplicito;
- cercare prima fonti primarie e revisioni della letteratura;
- verificare autore, data, venue, DOI, versione e stato peer review;
- estrarre risultati, campione, metodo, assunzioni, limiti e conflitti;
- cercare evidenze che contraddicono la tesi;
- evitare duplicati e citazioni circolari;
- mantenere un registro delle query e delle decisioni di inclusione/esclusione;
- restituire un dossier con fonti e pagine, non una sintesi senza provenienza.

## 10. Prossimi deliverable documentali

1. Source Registry unificato per fonti utente, fonti web e pubblicazioni istituzionali.
2. Research Gap Register iniziale per tutti i domini A–I.
3. Studio page-level del corpus 86 PDF, con report di copertura e visual review.
4. Bibliografia istituzionale docs/24–30 con fonti primarie e accademiche, inclusi studi contrari.
5. Matrice meccanismi causali e ipotesi falsificabili XAUUSD/NQ.
6. Solo dopo la review documentale: decisioni su ingestion, storage, OCR, indexing e retrieval runtime.

## 11. Stato e vincoli

Questo documento è un piano e una bibliografia seed, non una dichiarazione di acquisizione o assimilazione. Nessun runtime/adapter, test/CI/Actions, backtest, ordine o deployment autorizzato da questa tranche. Gate pre-adapter docs/17 aperto.


## Collegamento operativo al registro

Il piano di ricerca è ora reso operativo da [docs/33 — Source Registry & Research Gap Register](33_SOURCE_REGISTRY_AND_RESEARCH_GAP_REGISTER.md). Docs/32 definisce la strategia e la gerarchia delle fonti; docs/33 assegna Source ID, stati distinti e 22 domande di ricerca A–I con priorità, dati e criteri di chiusura. Non duplicare il registro in questo documento: aggiornare docs/33 come fonte operativa e mantenere qui i principi di acquisizione.
