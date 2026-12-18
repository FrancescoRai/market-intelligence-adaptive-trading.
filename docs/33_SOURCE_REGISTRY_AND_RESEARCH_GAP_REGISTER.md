# 33 — Source Registry & Research Gap Register

Versione: 0.1 — 23 novembre 2026  
Stato: **REGISTRO INIZIALE — identificazione parziale, acquisizione e review da verificare**  
Dipendenze: docs/31, docs/32, docs/17, docs/19, docs/21–30.

## 1. Scopo e regole di integrità

Questo documento trasforma la roadmap di ricerca in due registri operativi: identità/stato delle fonti e domande di ricerca che condizionano le decisioni della Market Intelligence.

Regole non negoziabili:
- una fonte citata o individuata non è automaticamente acquisita;
- una pagina web consultata non equivale a un documento archiviato e versionato;
- un PDF censito in docs/21 non è automaticamente estratto, revisionato o compreso;
- un claim di una fonte non diventa osservazione di mercato né causalità;
- una lacuna non si chiude per la sola presenza di una bibliografia;
- non inventare DOI, URL, pagine, hash, licenze o stati mancanti;
- conservare separati evidenza favorevole, contraria, limiti e trasferibilità a XAUUSD/NQ.

Il registro è volutamente conservativo: i record seed qui sotto attestano l'identificazione documentale già presente nelle note di ricerca; non attestano l'acquisizione locale, l'hash o la review integrale.

## 2. Identificativi e stati canonici delle fonti

### 2.1 Source ID

Formato stabile: `SRC-{DOMAIN}-{SHORTNAME}-{YEAR}-{SUFFIX}`.  
Il Source ID non incorpora il titolo completo né cambia se il file viene spostato. Una nuova edizione/versione riceve un nuovo record collegato a `supersedes` o `version_of`.

Domini: PA, WY, ICT, AMT, MICRO, OPTIONS, FUNDING, POSITIONING, MACRO, DATA.

### 2.2 Campi obbligatori

| Campo | Descrizione |
|---|---|
| source_id | Identificativo stabile |
| canonical_title | Titolo ufficiale, non titolo abbreviato inventato |
| author_org | Autore o ente responsabile |
| publication_date / version | Data e versione, se note |
| source_type | Primary, peer-reviewed, working paper, manual, dataset, provider methodology |
| domain_tags | Uno o più domini A–I |
| market_scope | Mercato/strumento/venue effettivamente studiato |
| canonical_locator | DOI, URL ufficiale, Library ID o percorso repository |
| access_status | OPEN, PAYWALLED, LOGIN_REQUIRED, UNKNOWN |
| acquisition_status | DISCOVERED, ACQUIRED, NOT_ACQUIRED, UNKNOWN |
| integrity_status | HASHED, NOT_HASHED, NOT_APPLICABLE, UNKNOWN |
| extraction_status | NOT_STARTED, EXTRACTED, PARTIAL, OCR_REQUIRED, UNREADABLE |
| review_status | NOT_REVIEWED, PAGE_REVIEWED, SEMANTIC_REVIEWED, VISUAL_REVIEW_REQUIRED, VERIFIED |
| evidence_role | Definizione, meccanismo, dati, metodologia, risultato empirico, controevidenza |
| limitations | Campione, periodo, assunzioni, venue, trasferibilità |
| relations | Duplicati, versioni, fonti citate, fonti contrarie |
| last_checked | Data dell'ultima verifica effettiva |

Valori sconosciuti restano `UNKNOWN`; non devono essere dedotti dal prestigio dell'ente o dalla presenza di un abstract.

### 2.3 Stati indipendenti

Acquisizione, integrità, estrazione e review sono dimensioni indipendenti. Non usare un singolo stato ambiguo “completato”.

- Acquisition: DISCOVERED / ACQUIRED / NOT_ACQUIRED / BLOCKED_BY_ACCESS.
- Integrity: HASHED / NOT_HASHED / UNKNOWN.
- Extraction: NOT_STARTED / EXTRACTED / PARTIAL / OCR_REQUIRED / UNREADABLE.
- Review: NOT_REVIEWED / PAGE_REVIEWED / SEMANTIC_REVIEWED / VISUAL_REVIEW_REQUIRED / VERIFIED.
- Lifecycle: ACTIVE / SUPERSEDED / WITHDRAWN / EXCLUDED.

`VERIFIED` indica soltanto che i controlli dichiarati su identità, copertura ed estrazione sono stati completati; non certifica la verità del contenuto o l'efficacia di una strategia.

## 3. Source Registry — seed iniziali

I riferimenti elencati sono identificati nelle ricerche e nei documenti precedenti. Locator canonico, versione esatta e stato di acquisizione devono essere verificati prima di promuovere il record oltre DISCOVERED.

| Source ID | Titolo / ente | Dominio | Tipo | Stato prudenziale | Nota |
|---|---|---|---|---|---|
| SRC-FUNDING-FED-REPO-2026-A | *Repo Markets and the Fed’s Balance Sheet: Implications for Monetary Policy Implementation* — Federal Reserve | G | Research note / staff research | DISCOVERED | Nota del 26 Aug 2026; risultati condizionati a campione e modello |
| SRC-FUNDING-FED-DEALER-2026-A | *Treasury Issuance and Dealer Balance Sheets* — Federal Reserve | G | Research note / staff research | DISCOVERED | 30 Oct 2026; distinguere financing client demand e inventory |
| SRC-FUNDING-FED-CONSTRAINT-2024-A | *Dealer Balance Sheet Constraints: Evidence from Dealer-Level Data across Repo Market Segments* — Federal Reserve | G | Research paper | DISCOVERED | 23 Sep 2024; verificare versione e campione |
| SRC-FUNDING-FED-COLLATERAL-2018-A | *The Ins and Outs of Collateral Re-use* — Federal Reserve | G | Research note | DISCOVERED | 21 Dec 2018; collateral reuse |
| SRC-FUNDING-BIS-DEALER-2023-A | BIS Working Paper 1138, *Dealer capacity and US Treasury market functionality* | G | Working paper | DISCOVERED | 26 Oct 2023; non confondere con peer review |
| SRC-FUNDING-NYFED-DEALER-2023-A | NY Fed Staff Report 1070, *Dealer Capacity and U.S. Treasury Market Functionality* | G | Staff report | DISCOVERED | Aug 2023, revised Oct 2023 |
| SRC-MICRO-FI-SURVEY-2020-A | Bessembinder, Spatt & Venkataraman, *A Survey of the Microstructure of Fixed-Income Markets* | E/G | Peer-reviewed survey | DISCOVERED | JFQA 2020; DOI riportato nella bibliografia seed docs/32 |
| SRC-OPTIONS-CME-CONTRACT-UNK-A | CME, *Understanding Option Contract Details* | F | Official technical education | DISCOVERED | Verificare pagina/versione e mercato coperto |
| SRC-OPTIONS-CME-EXPIRY-UNK-A | CME, *What is Expiration Date* | F | Official technical education | DISCOVERED | Integrare con specifiche contrattuali ufficiali |
| SRC-OPTIONS-CME-GREEKS-UNK-A | CME, *Option Greeks* | F | Official technical education | DISCOVERED | Materiale didattico; non fonte di inventory dealer |
| SRC-POSITION-CFTC-COT-UNK-A | CFTC, metodologia e classificazioni Commitments of Traders | H | Official CFTC Socrata API, dataset `72hh-3qpy` (Disaggregated Futures Only) and `gpe5-46if` (TFF Futures Only), methodology/explanatory notes | DISCOVERED | Runtime adapter verifies COMEX Gold `088691` and CME NASDAQ MINI `209742`; first-seen snapshots are available to current-time analysis. No exact per-row release timestamp/vintage backfill; category/contract semantics and proxy mapping remain disclosed; no direction or trader intent inferred. |
| SRC-TREASURY-DAILY-RATES-XML-2026-A | U.S. Treasury, Daily Treasury Interest Rate XML Feed | I/G | Official government data feed | DISCOVERED | Endpoint nominal/real daily yield curve; documentata copertura nominal dal 1990 e real dal 2003; release timestamp, vintage/revision history e licenza del feed specifico da verificare; first-seen snapshot non ricostruisce la pubblicazione storica |
| SRC-BLS-PUBLIC-DATA-API-V1-2026-A | U.S. Bureau of Labor Statistics, Public Data API v1 | I | Official government data API | DISCOVERED | Candidate per CPI-U all items SA (CUSR0000SA0) e total nonfarm SA (CES0000000001). API v1: max 25 query/day, 25 series/query, 10 anni/query; solo valori osservativi e footnotes, senza series metadata o vintage timestamp; documentato un giorno di lag pubblicazione→API. `available_at` resta first-seen retrieval; release timestamp non dedotto. Terms richiedono data di retrieval e disclaimer BLS. Endpoint/coverage/terms ancora da validare end-to-end prima di promuovere lo stato. |
| SRC-OPTIONS-CBOE-0DTE-UNK-A | Cboe, ricerca/studi 0DTE citati in docs/27 e docs/30 | F | Exchange research | DISCOVERED | Identificare ogni documento separatamente prima di citare risultati |
| SRC-OPTIONS-SSRN-0DTE-2026-A | Working paper SSRN 2026 su possibile volatility dampening SPX | F | Working paper | DISCOVERED | Identità/autori/versione da riconciliare; non peer-reviewed |
| SRC-OPTIONS-SSRN-PINNING-2026-A | Working paper SSRN su assenza di pinning nel campione 2016–25 | F | Working paper | DISCOVERED | Identità/autori/versione da riconciliare; non peer-reviewed |

### 3.1 Seed corpus tecnico degli 86 PDF

Il corpus è inventariato in docs/21, ma in questo registro non vengono creati 86 record fittizi senza riconciliare i singoli titoli, autori, edizioni e Library ID. Procedura:
1. importare riga per riga l'inventario di docs/21;
2. assegnare Source ID deterministico;
3. riconciliare duplicati e versioni;
4. collegare il Library ID e il percorso effettivo;
5. misurare pagine, estrazione, OCR e visual review;
6. assegnare gli stati reali per ciascuna fonte.

Fino a tale riconciliazione, lo stato aggregato del corpus è: **86 PDF censiti; acquisizione locale, integrità e review completa non dimostrate**.

## 4. Research Gap Register — priorità e criteri

Priorità:
- P0: necessaria per interpretare correttamente dati, meccanismi o limiti di osservabilità.
- P1: necessaria per applicazione credibile a XAUUSD/GC e Nasdaq/NQ.
- P2: importante per ampiezza metodologica e copertura del corpus.
- P3: approfondimento successivo, subordinato a dati e utilità incrementale.

Stati: OPEN, SOURCES_IDENTIFIED, SOURCES_ACQUIRED, REVIEW_IN_PROGRESS, EVIDENCE_MAPPED, CLOSED_WITH_EVIDENCE, CLOSED_NO_PUBLIC_EVIDENCE, BLOCKED_BY_ACCESS. Lo stato iniziale viene assegnato con prudenza.

| Gap ID | Dominio | Domanda di ricerca e decisione dipendente | Priorità | Fonti candidate | Dati necessari | Stato | Criterio di chiusura |
|---|---|---|---|---|---|---|---|
| GAP-A01 | A — PA/S&R | Quali definizioni operative distinguono swing, range, supporto/resistenza, break, reclaim, retest e acceptance? Determina primitive e Reference Map | P0 | Corpus 86 PDF; manuali exchange/market data; letteratura microstructure | OHLC point-in-time, tick/quote dove disponibili, sessione e feed | OPEN | Ontologia source-backed, definizioni concorrenti e regole misurabili |
| GAP-A02 | A — PA/S&R | Quale valore incrementale hanno livelli statici/dinamici rispetto a baseline price/volatility? | P1 | Studi empirici replicabili; corpus tecnico | OHLC, spread, costi, regime, timestamp | OPEN | Test out-of-sample con costi e controlli multiple testing |
| GAP-B01 | B — Wyckoff | Quali eventi e schematics sono definiti in modo coerente tra fonti e quali restano interpretazioni discrezionali? | P2 | 86 PDF; fonti Wyckoff primarie/secondarie identificabili | OHLCV con provenienza; visual examples | OPEN | Matrice definizioni/varianti, esempi e controesempi con pagina |
| GAP-B02 | B — Wyckoff | Effort/result, cause/effect e fasi di accumulazione/distribuzione sono formalizzabili senza hindsight? | P1 | Fonti Wyckoff; studi su volume/auction | OHLCV, sessioni, volume affidabile, regime | OPEN | Regole causali timestamp-safe e protocollo di falsificazione |
| GAP-C01 | C — ICT/SMC/IPDA/CRT | Come differiscono le definizioni source-specific di OB, FVG/BPR, breaker, mitigation, liquidity raid, dealing range e CRT? | P0 | 86 PDF; fonti originali degli autori quando accessibili | OHLC intrabar, timezone/sessione, feed | OPEN | Crosswalk per autore/versione; nessuna equivalenza implicita |
| GAP-C02 | C — ICT/SMC/IPDA/CRT | Quali pattern aggiungono informazione oltre la geometria PA condivisa e come evitare doppio conteggio? | P1 | Corpus tecnico; letteratura pattern/technical analysis | OHLC granulari, costi, baseline e dependency groups | OPEN | Incremental value test e ablation OOS |
| GAP-D01 | D — AMT/Profile/VWAP | Come standardizzare TPO, Volume Profile, POC/VAH/VAL, Initial Balance e value migration tra feed/sessioni? | P0 | CME/exchange specs; Dalton/CBOT presenti nel corpus; letteratura | Volume exchange o tick-volume esplicitamente qualificato; session templates | SOURCES_IDENTIFIED | Data contract, algoritmi/versioni e comparabilità dimostrata |
| GAP-D02 | D — AMT/Profile/VWAP | Acceptance/rejection e responsive/initiative behavior sono misurabili e aggiungono valore rispetto a break/retest? | P1 | Letteratura auction/microstructure; corpus AMT | Trade/quote o proxy dichiarate; tempo, volume/TPO | OPEN | Definizioni falsificabili e test incrementali |
| GAP-E01 | E — Microstructure/execution | Quali livelli di feed (OHLC, ticks, quotes, L2, MBO) servono per misurare spread, depth, imbalance, resiliency e impact? | P0 | Survey fixed-income microstructure; BIS/NY Fed; exchange specs | Feed reali, timestamp, venue, trade/quote flags | SOURCES_IDENTIFIED | Matrice capability provider e misure replicabili |
| GAP-E02 | E — Microstructure/execution | Quali proxy di order flow sono affidabili e quali sono ricostruzioni non identificabili? | P0 | Letteratura microstructure; documentazione feed | Trades, quotes, aggressor flags, depth e quality metadata | OPEN | Validazione contro ground truth o limiti espliciti |
| GAP-E03 | E — Execution | Quali benchmark e cost models misurano costo netto e implementabilità delle strategie? | P1 | Letteratura TCA/execution; venue methodology | Bid/ask, slippage, latency, commissioni, fill data | OPEN | Protocollo TCA e sensitivity/stress test |
| GAP-F01 | F — Options/dealer/expiry | Che cosa si può inferire da OI, volume, Greeks e chain senza conoscere lato/inventory del dealer? | P0 | CME specs/Greeks; Cboe; letteratura options market making | Chain point-in-time, contract specs, trades/quotes, expiry | SOURCES_IDENTIFIED | Limiti identificativi e classificazione OBSERVED/ESTIMATED |
| GAP-F02 | F — Options/dealer/expiry | Le stime GEX/DEX, gamma flip e hedge flows sono robuste a assunzioni di dealer side, netting e cross-hedging? | P1 | Cboe research; studi accademici, inclusi risultati contrari | OI/volume per strike/expiry, IV, underlying, dealer inventory se disponibile | OPEN | Repliche multi-model e sensitivity; nessun segnale senza robustness |
| GAP-F03 | F — Options/expiry | Quali differenze AM/PM, fixing, last trade, exercise, assignment e settlement influenzano ciascun contratto target? | P0 | CME/exchange rulebooks e contract specs | Calendari e specifiche aggiornate per contratto | SOURCES_IDENTIFIED | Contract registry versionato per ogni prodotto |
| GAP-G01 | G — Fed/Treasury/funding | Come interagiscono issuance, dealer balance sheet, repo, collateral, reserves, TGA, ON RRP e SRF? | P0 | Fed, NY Fed, BIS, Treasury | Serie ufficiali point-in-time, repo rates/volumes, issuance, holdings | SOURCES_IDENTIFIED | Causal map con campione, identificazione, confounders e controevidenze |
| GAP-G02 | G — Funding | Quando un funding/balance-sheet shock si trasmette a Treasury yields, USD, real yields, Gold e Nasdaq? | P1 | Fed/NY Fed/BIS; letteratura cross-asset | Serie macro/market sincronizzate, eventi e regimi | OPEN | Event studies e OOS per XAUUSD/GC e NQ separati |
| GAP-G03 | G — Treasury auctions | Quali fasi d'asta, tails, bid-to-cover, dealer take-down e settlement hanno contenuto informativo non ridondante? | P1 | Treasury auction data; primary dealer statistics; NY Fed | Auction results, when-issued, yields, dealer positions | OPEN | Definizioni ufficiali e test incremental con event windows |
| GAP-H01 | H — Positioning/COT/flows | Che cosa misurano davvero categorie COT, spreading, concentration e ritardo di pubblicazione? | P0 | CFTC COT methodology; CME | Report vintage, futures market, release timestamps | SOURCES_IDENTIFIED | Point-in-time pipeline e mapping categoria/contratto |
| GAP-H02 | H — Positioning/flows | Come distinguere positioning, flow, inventory e obbligo di ribilanciamento? | P1 | CFTC, ETF issuers, BIS, filings e letteratura | COT, ETF flows/holdings, OI, volume, funding | OPEN | Tassonomia osservato/stimato/inferito e test per mercato |
| GAP-H03 | H — Systematic flows | Quale evidenza sostiene CTA, vol-control, risk parity e rebalancing come flussi prevedibili? | P3 | Studi accademici, provider methodology pubbliche | Posizionamento/volatility target proxy, index weights, flows | OPEN | Replicabilità, limiti e valore incrementale dimostrati |
| GAP-I01 | I — Macro/intermarket | Quali relazioni USD, real yields, nominal yields, breakevens, rates, equities, volatility e Gold/Nasdaq sono condizionate dal regime? | P1 | Fed, BIS, FRED, letteratura macro-finance | Serie sincronizzate, vintage macro, regime labels | OPEN | Relazioni condizionali, stabilità e falsificazione |
| GAP-I02 | I — Macro/event risk | Come modellare surprise, revisioni, dispersione pre-evento e reazione cross-asset senza leakage? | P1 | Official release calendars/data; research forecasting | Consensus timestamped, actual, revisions, intraday market data | OPEN | Dataset point-in-time e protocollo event study |
| GAP-I03 | I — Historical analogues | Quando un analogo storico è comparabile e quali differenze invalidano il trasferimento? | P2 | Macro/market history; official data | Feature set predefinito e dati storici vintage | OPEN | Matching ex-ante, sensitivity e out-of-sample |

## 5. Priorità di esecuzione

Ordine iniziale:
1. GAP-A01, GAP-C01, GAP-D01: definizioni e namespace, perché le primitive tecniche devono essere comparabili.
2. GAP-E01/E02, GAP-F01/F03, GAP-G01, GAP-H01: osservabilità e limiti dei dati prima di formulare inferenze istituzionali.
3. GAP-A02, GAP-C02, GAP-D02, GAP-E03: misurare valore incrementale e costo netto.
4. GAP-F02, GAP-G02/G03, GAP-H02, GAP-I01/I02: meccanismi e trasmissione cross-asset.
5. GAP-B01/B02, GAP-H03, GAP-I03: completamento metodologico e approfondimenti.

L'ordine non riduce l'importanza di Wyckoff, ICT/SMC/CRT o Price Action. Impedisce che una metodologia venga formalizzata prima di aver definito i dati e la semantica necessaria a osservarla.

## 6. Workflow per ogni gap

Ogni dossier deve contenere:
1. domanda precisa e decisione architetturale/operativa dipendente;
2. definizioni concorrenti e confini del concetto;
3. fonti primarie, survey e studi empirici;
4. risultati favorevoli e contrari;
5. campione, periodo, unità di analisi, metodo e assunzioni;
6. data requirements e limiti di osservabilità;
7. mapping separato XAUUSD/GC e Nasdaq/NQ/NDX/QQQ/CFD;
8. ipotesi falsificabile, baseline, confounders e criteri di invalidazione;
9. stato del gap aggiornato solo dopo verifica;
10. citazioni pagina/figura/tabelle e versioni.

## 7. Collegamento alla Knowledge Base

Il Source Registry è il livello di identità e provenienza. I Knowledge Records di docs/31 sono unità atomiche di conoscenza estratte da una fonte. L'Evidence Ledger registra come un claim viene usato in una specifica analisi. Non confondere questi tre livelli.

Ogni Knowledge Record deve referenziare `source_id`, versione/hash quando disponibile e localizzatore preciso. Un gap può collegarsi a più fonti; una fonte può alimentare più gap. Una fonte contraria non viene esclusa perché contraddice una tesi.

## 8. Stato iniziale e limiti

- I seed istituzionali in §3 sono DISCOVERED, salvo verifica successiva esplicita; non si dichiara acquisizione/hash/review.
- Gli 86 PDF sono censiti in docs/21, ma il registro individuale va ancora riconciliato riga per riga.
- I gap sono OPEN salvo SOURCES_IDENTIFIED dove sono già presenti riferimenti identificati nei documenti di ricerca; questo stato non equivale a evidenza mappata.
- Non è stato dimostrato alcun edge o vantaggio statistico.
- Non sono autorizzati da questa tranche runtime/adapter, test, CI/Actions, backtest, ordini o deployment.
- Il gate pre-adapter docs/17 resta aperto.

## 9. Prossimi deliverable

1. Riconciliare tutti gli 86 record del corpus tecnico con Library ID e metadati.
2. Verificare i locator canonici e le versioni dei seed istituzionali.
3. Acquisire legalmente le fonti open access e calcolare hash/coverage.
4. Lavorare i gap P0 con dossier source-backed e controevidenze.
5. Costruire la matrice causale falsificabile per XAUUSD/GC e Nasdaq/NQ separatamente.
6. Solo dopo il gate documentale valutare ingestion/OCR/indexing/retrieval runtime.

## 10. Changelog

- 2026-11-23: prima versione; creati schema Source Registry, seed istituzionali conservativi e Research Gap Register A–I. Nessuna fonte dichiarata assimilata senza verifica.


## 11. Riconciliazione del corpus PDF

I Source ID canonici SRC-001…SRC-086 del corpus utente restano quelli assegnati in docs/21. La prima riconciliazione metadata-only (86 record, ID univoci e continui) è in [docs/34_RICONCILIAZIONE_CORPUS_86_PDF.md](34_RICONCILIAZIONE_CORPUS_86_PDF.md). Non creare ID paralleli per gli stessi file. I record istituzionali esterni mantengono gli ID descrittivi della sezione 3.


## 12. Prima review approfondita di fonte tecnica

SRC-024 è collegato al dossier source-backed [docs/35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md](35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md). La Library ha restituito versione 1, 143 pagine e il testo delle PDF pp.2–50 è stato revisionato; docs/21 già riportava pp.114–134 come lettura parziale precedente. Stato complessivo resta PARTIAL/PAGE_REVIEW, non VERIFIED o REVIEWED. Il dossier conserva definizioni e localizzatori, senza promuovere le interpretazioni dell'autore a fatti o edge.


### BLS Public Data API v1 — candidato actual CPI/Payroll (24 novembre 2026)

Fonti ufficiali esaminate:
- API v1 signatures: https://www.bls.gov/developers/api_signature.htm
- API FAQ e limiti v1/v2: https://www.bls.gov/developers/api_faqs.htm
- API features e lag: https://www.bls.gov/developers/api_features.htm
- Terms of Service: https://www.bls.gov/developers/termsOfService.htm
- CPI series ID codes: https://www.bls.gov/cpi/factsheets/cpi-series-ids.htm
- Total nonfarm series CES0000000001: https://www.bls.gov/opub/mlr/2023/article/job-openings-reach-record-highs-in-2022-as-the-labor-market-recovery-continues.htm

Il runtime implementa un allowlist iniziale di due serie, parser mensile, preservazione footnotes, skip esplicito della riga annual average M13, raw JSON + snapshot normalizzato con hash e deduplica dei record identici tra acquisizioni. Revisioni con valori diversi restano record first-seen distinti. Il loader filtra per as_of e verifica raw hash, schema, serie/unità, retrieval/availability, source record ID e observation identity.

Limiti noti: API v1 non restituisce release timestamp, vintage history o metadata completi; la documentazione segnala un giorno di ritardo tra pubblicazione e disponibilità via API. Il consenso di mercato non è fornito. Nessuna sorpresa macro o NFP headline consensus viene inventata. `--source-verified` resta gate manuale; Source Registry DISCOVERED; nessun download live eseguito.


### BLS runtime use — feature lineage

Le osservazioni BLS allowlisted alimentano ora tre calcoli derivati in bls_features.py: CPI SA m/m %, CPI SA y/y % e variazione m/m del livello total nonfarm (migliaia). Non sono surprise e non usano consensus. Ogni feature riferisce observation_version_id; il grafo distingue stable content identity e first-seen version identity per non collassare revisioni/reversioni. Il source status resta DISCOVERED finché non è eseguita la verifica end-to-end consentita e non sono valutati tutti gli aspetti di uso/licenza.

### Release calendar candidates — BLS and BEA (24 novembre 2026)

| Source ID | Provider | Candidate endpoint | Status | Known properties / gaps |
|---|---|---|---|---|
| SRC-BLS-RELEASE-SCHEDULE-HTML-2026-A | U.S. Bureau of Labor Statistics | https://www.bls.gov/schedule/news_release/cpi.htm ; https://www.bls.gov/schedule/news_release/empSit.htm ; https://www.bls.gov/schedule/news_release/bls.ics | DISCOVERED | Official CPI/Employment HTML pages and terms reviewed; page states Eastern Time and exposes release dates/times. Local allowlisted CPI fetch returned HTTP 403, so no snapshot is acquired. The BLS ICS feed is advertised as covering most national-office releases, but remains unparsed; DST/local-time field mapping and first-seen revision history need representative acquisition tests. |
| SRC-BEA-RELEASE-SCHEDULE-HTML-2026-A | U.S. Bureau of Economic Analysis | https://www.bea.gov/news/schedule/ | DISCOVERED | Schedule exposes date/time and release title for GDP and Personal Income and Outlays/PCE; individual release notices expose embargo timestamp with EDT/EST. Dynamic schedule revisions and timezone normalization need a dedicated snapshot parser. |

These are schedule sources, not actual-value or consensus providers. A scheduled release timestamp must remain distinct from first-seen schedule availability and actual publication timestamp. No event adapter has been implemented or fetched live yet. No consensus provider has been selected; median/mean/dispersion and historical forecast revisions remain an explicit research gap.

### CFTC COT futures-only positioning snapshots — scoped live adapter

The CFTC Public Reporting API is allowlisted for two explicit series: Disaggregated futures-only COMEX Gold (`72hh-3qpy`, contract code `088691`) and Traders in Financial Futures futures-only NASDAQ MINI (`gpe5-46if`, code `209742`). The distinctions matter: the first report carries Producer/Merchant, Swap Dealer, Managed Money, Other Reportables and Nonreportables; TFF uses Dealer, Asset Manager, Leveraged Money, Other Reportables and Nonreportables. The implementation preserves category counts and raw response bytes, verifies hashes and source schema, and stores each immutable response by payload SHA-256.

Live retrieval verified 1,071 weekly rows for each series on 18 December 2026; the latest provider report date returned was 14 December 2026. `available_at` is set to the MIATS retrieval time, not inferred from that report date. Therefore the imported history can inform analysis after retrieval but cannot be backcast into earlier replay cutoffs. The runtime exposes the latest 104 eligible records to XAUUSD/NAS100 local analysis with the futures proxy explicitly named. The CFTC reports aggregate positions and do not reveal participant intent, dealer inventory in the spot/CFD product, or a predictive trading rule. Registry remains `DISCOVERED`; exact release timestamp/revision coverage and longer-running freshness verification remain open.


### BLS release schedule adapter — scope and verification (24 novembre 2026)

Il runtime ora include `economic_calendar.py` per le sole pagine ufficiali BLS CPI (`cpi.htm`) ed Employment Situation (`empSit.htm`). La documentazione BLS di dissemination conferma che entrambi sono PFEI, programmati alle 08:30 Eastern Time; il codice converte `America/New_York` in UTC usando IANA ZoneInfo e conserva anche l'orario locale e il timezone identificativo. I due endpoint espongono reference month, release date e release time.

Il calendario online BLS è aggiornato quando necessario e contiene la maggior parte dei comunicati del national office; il feed ICS è documentato dal BLS, ma non è stato usato perché il contenuto `text/calendar` non è stato verificabile direttamente nell'ambiente di ricerca. L'adapter usa quindi le due pagine HTML esplicite, non un ICS non ispezionato.

Implementati parser allowlisted, raw HTML + snapshot normalizzato SHA-256, ricalcolo raw→normalized nel loader, cutoff as-of, versioni schedule first-seen e deduplica degli snapshot invariati. Una modifica di orario/data produce una nuova versione; una reversione successiva resta una nuova versione distinta. I timestamp pianificati non sono prova di pubblicazione: `actual_published_at=null` e `actual_release_verified=false`.

CLI `sync-bls-release-calendar --release-type CPI|EMPLOYMENT_SITUATION --source-verified` è bloccata senza conferma manuale. `analyze-macro` carica gli snapshot locali e rende disponibili le prossime release nella sezione `release_calendar` del macro context. Source Registry resta DISCOVERED fino alla verifica end-to-end autorizzata e alla review completa dei termini.

Fonti ufficiali:
- BLS CPI schedule: https://www.bls.gov/schedule/news_release/cpi.htm
- BLS Employment Situation schedule: https://www.bls.gov/schedule/news_release/empSit.htm
- BLS dissemination policy/timezone: https://www.bls.gov/about-bls/dissemination.htm
- BLS annual calendar and Eastern Time note: https://www.bls.gov/schedule/2026/

Il calendario BEA è ora implementato con parser ufficiale allowlisted, snapshot raw/normalizzato SHA-256, cutoff as-of e caricamento nel macro context/evidence graph. Il primo fetch live del 18 dicembre 2026 ha acquisito quattro eventi, conservando il tempo programmato separato da `available_at` (prima osservazione MIATS); gli eventi non sono marcati come pubblicati e la pagina può mostrare soltanto una finestra mobile. Il source registry resta `DISCOVERED` finché termini/copertura non sono formalmente revisionati e il monitoraggio di stabilità non è completato. Nessun provider consensus è stato selezionato.

CLI: `miat sync-bea-release-calendar --source-verified`; gli snapshot locali vengono letti da `analyze-macro` nella sezione `bea_release_calendar`, e gli eventi confluiscono nel grafo evidenze macro sotto lo stesso schema osservativo delle altre release pianificate. Il supervisore `runtime-scheduler --refresh-macro` esegue il sync con cooldown e retry selettivo; il ciclo locale riceve fino a 12 release prossime note al cutoff. Lo scheduler esclude ancora le pagine HTML BLS, che in questo ambiente possono rispondere HTTP 403.


### Macro publisher expansion — BEA and consensus provider evaluation (24 novembre 2026)

**BEA official schedule and releases — DISCOVERED / schedule adapter implemented**

The official BEA schedule exposes GDP estimates, Personal Income and Outlays (including PCE), trade and other national-accounts releases. Linked release pages include publisher-declared embargo statements such as `EMBARGOED UNTIL RELEASE AT 8:30 a.m. EDT, Thursday, October 29, 2026`, plus title, release stage and reference period. This supports a publisher-specific verifier that records the embargo-declared time separately from the system's first observation. It does not justify backdating `available_at` to the schedule or embargo time.

Candidate official pages:
- https://www.bea.gov/news/schedule
- https://www.bea.gov/news/schedule/full
- https://www.bea.gov/news/2026/personal-income-and-outlays-september-2026
- https://www.bea.gov/news/2026/gdp-advance-estimate-3rd-quarter-2026

**Federal Reserve FOMC materials — DISCOVERED / separate event class**

The FOMC calendar links statements, implementation notes, press conferences, SEP materials and minutes. Minutes are a distinct later publication (normally three weeks after the decision). They must not be represented as the original policy decision event. Official source: https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm

**Finance Calendar — candidate consensus/result provider; not selected**

Public documentation reviewed 24 November 2026:
- Free Developer: schedule-only, 10 requests/day and 100/month; no numerical consensus, actual or history.
- Starter: USD 4.99/month, 250 requests/day and 5,000/month; recorded figures, history and integration tools.
- Claimed forecast coverage: 60 headline measures across 10 economies; forecast blend updated hourly and frozen at release, with measure, unit, update time and source-family count.
- Publicly documented historical survey aggregates are separate from event-matched market consensus. They cannot be substituted for a pre-release event consensus.
- The source-edition archive has varying per-measure coverage and initial-print qualifications; the provider explicitly warns that current-vintage observations do not reconstruct original first prints or complete point-in-time availability.
- API launch date is 31 August 2026; operational history is short.

Terms allow internal/private use under applicable plan with attribution and publisher-source rights; Starter does not cover customer-facing apps. No account, API key, subscription or live request was created. Source status remains `DISCOVERED / EVALUATION_PENDING`.

References:
- https://www.financecalendar.com/api/
- https://www.financecalendar.com/api/reference/
- https://www.financecalendar.com/api/coverage/
- https://www.financecalendar.com/api/terms/

**Research gaps remain open:** independently verify live endpoint behavior, source-family definitions, exact event-matched consensus semantics, source rights by field, first-print/available-at coverage, revision behavior, freshness and service health before any adapter is enabled.

### Macro release page verification — runtime status update (24 novembre 2026)

Il repository ora contiene un verifier candidato per pagine ufficiali BLS/BEA (`release_verification.py`) e un comando gated `verify-macro-release`. Questo aggiorna lo stato di implementazione rispetto alla nota precedente: il parser/verifier di pagina e il collegamento al Macro Evidence Graph sono presenti, ma il BEA schedule adapter resta pending e il Source Registry non viene promosso automaticamente a VERIFIED. Nessuna acquisizione live è stata eseguita; endpoint, termini, licenza, copertura, semantica e comportamento reale restano da verificare.

Finance Calendar resta `DISCOVERED / EVALUATION_PENDING`; non è stato scelto un provider consensus. Il consensus ledger, le snapshot pre-release, il calcolo surprise e le revisioni comparabili restano aperti. La presenza di una pagina release verificata non fornisce il valore actual né il consenso.

**Esecuzione BEA live — 18 dicembre 2026:** da un record BEA RSS già presente nell’archivio è stato aperto il comunicato primario [Personal Income and Outlays, October 2026](https://www.bea.gov/news/2026/personal-income-and-outlays-october-2026). Il verifier ha trovato title/period e la dichiarazione BEA di embargo fino alle 08:30 EST del 25 novembre 2026; il sistema ha acquisito la pagina solo il 18 dicembre e ha conservato `actual_published_at=null`. L’identità del record RSS verso una versione locale del calendario resta `EXTERNAL_REFERENCE_UNVERIFIED`.

La tabella BEA è stata ispezionata e due celle numeriche esatte sono state inserite nell’actual ledger: PCE price index October m/m `0.3 PERCENT` e PCE price index excluding food and energy October m/m `0.3 PERCENT`, release stage `INITIAL`, `available_at` all’estrazione MIATS del 18 dicembre 12:38Z. La pagina corrente riporta una modifica al 9 dicembre e revisioni dei mesi precedenti; questo non ricostruisce un vintage originale al 25 novembre. L’estrazione non asserisce l’aggiustamento stagionale dalla sola cella. Nessun consensus è stato archiviato, dunque nessuna surprise è derivata. I record sono locali sotto `data/macro`; il Source Registry resta `DISCOVERED`.

Il packet completo include entrambi gli actual nel macro graph. Poiché il graph completo è più grande del budget di prompt dell’AI locale, il compattatore ora inoltra i record actual recenti e le prossime release in una sezione point-in-time ridotta ma citabile, mantenendo identificativo, misura, valore, periodo, fase, `available_at` e provenienza. Test del contesto sovradimensionato e prova live hanno verificato che i due PCE actual restano visibili nel limite 4.500 caratteri. Questa verifica attesta solo consegna del dato al prompt, non comprensione corretta o previsione.


## Aggiornamento runtime GAP-D01 — 24 novembre 2026

La prima implementazione `BAR_VOLUME_PROXY_AT_PRICE` è disponibile nel runtime, ma non soddisfa il criterio di chiusura GAP-D01. È una proxy da barre OHLC, con volume assegnato a un singolo prezzo rappresentativo; non ricostruisce trade-level volume-at-price, non implementa TPO e non dimostra comparabilità tra feed/sessioni. Lo stato del gap resta **SOURCES_IDENTIFIED**; la capability è parziale e non validata a runtime. Per la specifica implementativa vedere docs/29 §20 e A-072 in docs/03.

## Aggiornamento GAP-D01 — TPO proxy runtime (24 novembre 2026)

È stata aggiunta la capability parziale `BAR_RANGE_TPO_PROXY`, derivata da OHLC e bracket temporali. Non equivale a TPO da trade effettivi: l'intervallo low/high della barra è trattato come fascia visitata, senza osservazione del percorso intrabar. La capability è integrata nel Market State ma non validata a runtime. GAP-D01 rimane **SOURCES_IDENTIFIED**, aperto e non soddisfatto: restano da dimostrare feed trade-level, comparabilità, session templates ufficiali e algoritmi riproducibili. Vedere docs/29 §21 e A-073 in docs/03.

## Aggiornamento GAP-D01 — Initial Balance runtime (24 novembre 2026)

La capability `INITIAL_BALANCE_OHLC` calcola il range della finestra iniziale configurata e dichiara la copertura. La chiusura dello stato COMPLETE richiede tutte le barre attese e timestamp di disponibilità coerenti; i gap non vengono interpolati. Questo aggiunge una primitive operativa, ma non chiude GAP-D01: mancano range extension, acceptance/rejection, comparabilità tra feed/sessioni, dati trade-level e validazione incrementale.
