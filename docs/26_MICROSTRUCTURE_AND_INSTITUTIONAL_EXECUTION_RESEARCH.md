# Microstruttura del mercato ed execution istituzionale

**Stato:** framework documentale source-backed; non implementato e non validato empiricamente  
**Ambito:** XAUUSD, Nasdaq-100 e benchmark correlati, con distinzione obbligatoria tra CFD, spot OTC, futures e opzioni  
**Relazioni:** docs/17, docs/24 e docs/25

## 1. Scopo e confine concettuale

Questo documento separa due livelli che spesso vengono confusi:

- **Market structure (struttura del prezzo/asta):** swing, trend, range, livelli, rotture, acceptance/rejection, value area e sviluppo dell'asta.
- **Market microstructure (meccanica di negoziazione):** quote, ordini, cancellazioni, trade, aggressor side, spread, queue priority, profondità, matching, latenza, price impact e resilienza della liquidità.

La prima può essere studiata anche con OHLC. La seconda richiede dati di quote, transazioni o book con granularità e semantica adeguate. Un pattern OHLC non dimostra da solo assorbimento, spoofing, replenishment, intenzione istituzionale o identità del partecipante.

La prospettiva istituzionale non è una categoria grafica: descrive mandati, vincoli, gestione inventory/risk, trasferimento di rischio e scelta di execution. Il sistema deve distinguere ciò che osserva da ciò che ipotizza sui partecipanti.

## 2. Tassonomia delle evidenze microstrutturali

| Famiglia | Misura/evento | Dati minimi | Limite interpretativo |
|---|---|---|---|
| Quote | best bid/ask, mid, quoted spread | quote sincronizzate e timestamp | Non descrive costi effettivi di un ordine di dimensione rilevante |
| Spread effettivo | distanza tra prezzo eseguito e mid pre-trade | trade + quote sincronizzate | Dipende dalla qualità della sincronizzazione e dalla venue |
| Depth | quantità disponibile per livello | L2 book con definizione venue/feed | Snapshot non rivela durata, priorità o ordini cancellati |
| Order flow | aggressor-side signed volume | trade prints e classificatore verificato | Tick rule/BVC possono classificare male; quote/trade condition sono importanti |
| Imbalance | differenza/rapporto tra quantità bid e ask | book L2 coerente, timestamp e livelli | È stato del book, non previsione direzionale né prova di pressione futura |
| Cancellation/replenishment | variazione quantità e ricostituzione | sequenza eventi order-level o feed adeguato | Con snapshot radi non si ricostruisce la sequenza reale |
| Absorption | flusso aggressivo elevato con risposta prezzo contenuta | trade aggressor affidabile + prezzi/quote | Non inferire da wick/volume aggregato; può essere liquidity replenishment o semplice equilibrio |
| Resiliency | velocità di recupero spread/depth dopo shock | sequenza quote/book/trade | Va definita la perturbazione e la finestra di recupero |
| Price impact | variazione prezzo condizionata al flusso/dimensione | trade signed, prezzi, volume e orizzonte | Non è costante; varia con volatilità, regime, venue e orario |
| Adverse selection | costo ex-post della liquidità fornita | quote/trade e markout a orizzonti definiti | Il markout non identifica automaticamente chi possedeva informazione |
| Auction mechanics | opening/closing auction, imbalance e uncross | dati specifici dell'asta/venue | Non trasferibile automaticamente a CFD/OTC |

Ogni misura deve avere: instrument_id, venue/feed, timestamp_event, timestamp_available, timezone, unità, frequenza, metodologia di calcolo, qualità, missingness, licenza e versione del classificatore.

## 3. Misure di liquidità: non ridurle al DOM

La liquidità è multidimensionale. La MIE deve almeno distinguere:

1. **Tightness:** spread quotato ed effettivo, commissioni e costi di accesso.
2. **Depth:** quantità disponibile a distanza dal mid e dimensione eseguibile per livelli.
3. **Immediacy:** tempo e probabilità di completare l'ordine.
4. **Resiliency:** recupero di quote/depth dopo un trade o uno shock.
5. **Price impact:** movimento di prezzo associato all'esecuzione di una quantità.
6. **Execution quality:** prezzo medio effettivo, fill rate, slippage, partial fills e opportunity cost.

La profondità visibile può diminuire mentre il mercato continua a eseguire volumi elevati; può inoltre essere cancellata prima dell'esecuzione. CME raccomanda di non usare il book depth isolatamente e di includere fill quality, price impact e distribuzione dei volumi. Il dato va contestualizzato per strumento, sessione e regime.

### 3.1 Metriche candidate

Le metriche seguenti sono candidati da definire e validare, non feature già approvate:

- Quoted spread: (Ask_t-Bid_t), anche normalizzato sul mid.
- Effective spread: (2s(P_{exec}-Mid_{pre})), con (s=+1) per buy e (-1) per sell.
- Realized spread/markout: confronto tra prezzo eseguito e mid successivo a orizzonti prefissati.
- Depth-at-distance: quantità aggregata entro bande di prezzo definite in tick o basis point.
- Order book imbalance: rapporto tra quantità bid/ask su livelli dichiarati; specificare pesi e profondità.
- Amihud-style illiquidity: rendimento assoluto rapportato al controvalore scambiato su intervalli coerenti.
- Kyle's lambda: coefficiente stimato tra variazione prezzo e signed order flow; richiede classificazione affidabile e regressione su finestre definite.
- Resiliency: tempo di recupero di spread/depth rispetto al baseline precedente allo shock.

Non confrontare direttamente metriche con unità, venue, frequenze o classificazioni differenti. Evitare soglie universali: normalizzare rispetto a distribuzioni condizionate per strumento, sessione, volatilità e regime, poi testare la stabilità out-of-sample.

## 4. Order flow e limiti di classificazione

Il sistema deve separare:
- trade osservato;
- aggressor side osservato o stimato;
- volume totale;
- delta/cumulative delta derivati;
- imbalance del book;
- inferenza di pressione o impatto.

Tick volume di un CFD non è volume exchange. Un delta costruito da tick rule o classificazione OHLC non equivale a trade aggressor certificato. Delta, CVD, footprint e volume imbalance possono condividere la stessa sorgente e lo stesso errore di classificazione: non contarli come conferme indipendenti.

La classificazione deve registrare algoritmo, feed, percentuale di trade classificati, ambiguità, quote staleness e trattamento dei trade fuori mercato/condizioni speciali. Se non si dispone di aggressor side affidabile, l'output deve degradare a proxy esplicitamente etichettata.

### 4.1 VPIN e indicatori di toxicity

VPIN e misure affini non devono essere assunti come rilevatori universali di informed flow o crisi di liquidità. La letteratura ha documentato che errori di classificazione Bulk Volume Classification possono produrre apparente capacità predittiva della volatilità; uno studio conclude che la specifica misura VPIN esaminata non è adatta a catturare order-flow toxicity o anticipare turbolenze.

Policy:
- catalogare VPIN come metodologia controversa/da replicare;
- distinguere volume clock, bucket construction e trade signing;
- confrontare con benchmark di classificazione basati su quote/trade;
- misurare falsi allarmi, lead time, stabilità per regime e valore incrementale;
- non utilizzare come trigger autonomo o blocco operativo senza evidenza indipendente.

## 5. Book imbalance, absorption e liquidity events

### 5.1 Imbalance

Un imbalance L2 è una fotografia o una serie temporale della quantità esposta sui lati bid/ask. Non significa che quella quantità verrà eseguita: ordini possono essere cancellati, modificati, nascosti o internalizzati. Il modello deve distinguere:
- imbalance statico;
- imbalance persistente;
- variazione netta dovuta a nuovi ordini;
- variazione dovuta a cancellazioni;
- esecuzione effettiva contro il book.

Se il feed fornisce solo snapshot, il sistema non può attribuire causalmente la variazione a inserimento, cancellazione o esecuzione.

### 5.2 Absorption

Definizione operativa da validare: flusso aggressivo unidirezionale osservato, significativo rispetto alla baseline condizionata, accompagnato da impatto prezzo contenuto e/o replenishment osservabile sul lato passivo. Occorrono:
- aggressor classification con qualità misurata;
- trade volume e prezzi;
- quote/book sequenziali;
- finestra temporale e livello di prezzo;
- controllo per volatilità, spread e sessione.

Senza questi dati, usare etichette più deboli come “reazione del prezzo a volume/tick activity” e non “istituzionale absorption”.

### 5.3 Liquidity vacuum e quote fade

Un rapido svuotamento del book o ampliamento dello spread può indicare riduzione della liquidità visualizzata, ma non dimostra una fuga coordinata di market maker. Distinguere riduzione depth, cancellazioni, spread widening, gap di quote, assenza di trade e slippage realizzato. Su OTC/CFD il fenomeno può essere specifico del broker.

## 6. Execution istituzionale: mandato prima dell'algoritmo

Un execution algorithm risponde a un mandato, non genera automaticamente un segnale direzionale. Prima di interpretare VWAP/TWAP/POV occorre conoscere:
- obiettivo: minimizzare costi, completare entro deadline, ridurre market impact, seguire benchmark o limitare rischio;
- urgenza e partecipazione massima;
- dimensione relativa alla liquidità;
- limiti prezzo, venue e istruzioni del cliente;
- rischio di non completamento e opportunity cost.

### 6.1 Famiglie di execution

| Algoritmo/benchmark | Funzione | Rischio/limite |
|---|---|---|
| VWAP | Distribuisce l'esecuzione rispetto al profilo volume atteso/realizzato | Dipende dalla qualità della previsione del volume e dal benchmark scelto |
| TWAP | Distribuisce quantità nel tempo | Ignora il profilo di liquidità e volume se usato ingenuamente |
| POV | Target di partecipazione al volume osservato | Può inseguire volume/volatilità e aumentare impatto |
| Implementation shortfall | Misura costo rispetto al decision/arrival price includendo componenti esplicite e implicite | Richiede timestamp e definizione precisa del decision price |
| Arrival price | Confronta esecuzione con prezzo all'arrivo dell'ordine | Sensibile a latenza e definizione del timestamp |
| Passive/limit execution | Cerca spread capture e minore impatto | Rischio non-fill, adverse selection e queue position |
| Aggressive/sweep | Prioritizza completamento immediato | Spread crossing, slippage e impatto |

Non dedurre che il prezzo “difenda VWAP” perché un istituzionale ha ordini lì. VWAP è un benchmark di esecuzione e un riferimento statistico del prezzo medio ponderato; la sua presenza non rivela il mandato, la posizione o la direzione del partecipante.

### 6.2 Execution quality ledger

Ogni ordine simulato o storico (non ordini reali in questa milestone) dovrà poter registrare:
- decision_time e arrival_time;
- decision_price e arrival_price;
- side, size, instrument/venue;
- schedule/urgency e benchmark;
- fills parziali, quantità, prezzo e timestamp;
- spread, commissioni, fees, slippage e market impact;
- opportunity cost del non eseguito;
- volatilità, volume e liquidità contestuali;
- costo totale in valuta e basis point;
- versione dell'algoritmo e parametri.

La metrica di valutazione non deve essere solo prezzo medio rispetto a VWAP: il benchmark deve corrispondere al mandato e il costo totale deve includere costi espliciti, impatto e mancato completamento.

## 7. Applicabilità per mercato: XAUUSD e Nasdaq

### XAUUSD
- Spot FX/metalli OTC e CFD broker: feed frammentati e dealer-specific; il book MT5 può rappresentare soltanto il broker o un liquidity pool specifico.
- COMEX GC/MGC: futures centralizzati con book e volume exchange, ma contratto, scadenza, roll, basis e orari sono distinti dal CFD.
- Options on futures/OTC: richiedono feed opzioni, expiry, strike, IV, Greeks e metodologia di aggregazione/attribuzione.
- Cross-asset: USD, rendimenti nominali/reali e altri benchmark sono contesto, non prova causale di flussi.

### Nasdaq-100
- Nasdaq-100 CFD/cash index, NQ/MNQ futures, QQQ e opzioni sono strumenti differenti.
- DOM NQ è book della specifica venue/contratto; non è il book del CFD o dell'indice cash.
- QQQ/options possono fornire segnali complementari ma richiedono sincronizzazione, mapping e controllo della dipendenza sottostante.
- ES, yields, USD e volatilità sono comparatori intermarket; la relazione deve essere stimata per orizzonte/regime.

## 8. Data capability e livelli di inferenza

La MIE deve dichiarare un livello massimo di inferenza per ogni feed:

- **L0 — OHLC/tick price:** struttura e reazione del prezzo; nessuna inferenza di aggressor flow.
- **L1 — broker quotes/tick volume:** spread/quote e attività broker-specific; non volume exchange.
- **L2 — venue L2 snapshots:** profondità esposta e imbalance snapshot; nessuna ricostruzione completa della coda.
- **L3 — sequenza order-level/MBO:** eventi ordine e priorità secondo la specifica feed; non identità/mandato del partecipante salvo dati espliciti e leciti.
- **L4 — trades + quotes sincronizzati:** aggressor classification più solida, effective spread e markout.
- **L5 — execution records:** qualità di esecuzione e costi realizzati del proprio flusso.
- **L6 — dati cross-venue/OTC e positioning:** solo se copertura, licenza, metodologia e timestamp sono dichiarati; non assumere visibilità completa del mercato.

L'etichetta L2/L3 non deve essere assegnata dal nome commerciale del prodotto. Va verificato il contenuto effettivo, la granularità, la copertura, la latenza e la storia disponibile. Collegamento operativo documentale: [docs/25](25_DATA_CAPABILITY_MATRIX_MT5_BROKER_INSTITUTIONAL.md).

## 9. Router: condizioni e output

Il Methodology Router valuta separatamente:
- instrument/venue match;
- feed capability;
- data quality e timestamp;
- sample adequacy;
- market regime;
- session/auction state;
- cost and execution relevance;
- empirical validation status.

Output consentiti:
- APPLICABLE;
- PARTIALLY_APPLICABLE;
- NOT_APPLICABLE;
- INSUFFICIENT_DATA;
- CONFLICTING_DEFINITIONS;
- UNVALIDATED.

Un metodo può essere applicabile come descrizione ma non come segnale predittivo. L'output deve specificare questa distinzione. Se la capability è insufficiente, il Router non deve sostituire il dato mancante con una narrativa o con un proxy non dichiarato.

## 10. Anti-double-counting e dipendenze

- Book imbalance, depth depletion e liquidity vacuum possono derivare dalla stessa sequenza di quote.
- Delta, CVD, footprint e volume imbalance possono derivare dagli stessi trade e dallo stesso classificatore.
- Effective spread, realized spread e markout condividono quote/trade e non sono evidenze indipendenti.
- VWAP, volume profile e volume-at-price possono condividere lo stesso feed e la stessa costruzione di volume.
- Kyle lambda e Amihud-style illiquidity possono condividere variazione prezzo/volume su finestre sovrapposte.
- Un segnale execution VWAP e una reazione tecnica al VWAP non provano due cause distinte.
- CME futures, ETF e CFD sullo stesso sottostante sono esposizioni collegate, non conferme indipendenti.

Ogni feature dovrà avere dependency_group, raw_source_ids, transformation_id, time_window e lineage.

## 11. Piano di validazione futura (non eseguito)

Prima di qualsiasi uso operativo:
1. definire benchmark e baseline semplici;
2. congelare definizioni, parametri e classificatori;
3. misurare qualità di timestamp, trade signing e missing data;
4. costruire split temporali sviluppo/validation/test finale;
5. eseguire walk-forward e test per sessione/regime/strumento;
6. includere spread, commissioni, slippage, market impact e non-fill;
7. valutare falsi positivi, stabilità, sensitivity e incremental value;
8. controllare multiple testing, data snooping e survivorship/look-ahead;
9. verificare che il segnale aggiunga valore rispetto a OHLC/volume baseline;
10. documentare limiti, risultati nulli e casi di fallimento.

Metriche: effective/realized spread, fill rate, implementation shortfall, markout per orizzonte, price impact per quantità, resiliency, slippage e costo totale. Per i segnali direzionali restano necessarie expectancy netta, PF, drawdown, risk of ruin e robustezza cross-regime. Nessuna metrica isolata prova un edge.

## 12. Fonti e letture

### Fonti istituzionali/ufficiali
- BIS, *The FX trade execution landscape through the prism of the 2025 BIS Triennial Survey*: https://www.bis.org/publications/qr-202512/fx-trade-execution-landscape-through-prism-2025-bis-triennial-survey
- BIS, *Global FX markets when hedging takes centre stage*: https://www.bis.org/publications/qr-202512/global-fx-markets-when-hedging-takes-centre-stage
- FCA, *The role of High Frequency Traders in FX markets*: https://www.fca.org.uk/publications/research-articles-fca-research/role-high-frequency-traders-fx-markets-0
- CME Group, *Assessing Measures of Order Flow Toxicity and Early Warning Signals*: https://www.cmegroup.com/education/articles-and-reports/assessing-liquidity
- CME Group, *Reassessing Liquidity: Beyond Order Book Depth* (2025): https://www.cmegroup.com/articles/2025/reassessing-liquidity-beyond-order-book-depth.html
- SEC, *Disclosure of Order Execution Information*, Release 34-99679: https://www.sec.gov/files/rules/final/2024/34-99679.pdf

### Ricerca accademica
- Ranaldo & Santucci de Magistris, *Liquidity in the global currency market*, Journal of Financial Economics (2022): https://doi.org/10.1016/j.jfineco.2022.09.004
- Andersen & Bondarenko, *Assessing Measures of Order Flow Toxicity and Early Warning Signals for Market Turbulence*, Review of Finance (2015): https://doi.org/10.1093/rof/rfu041

Le fonti hanno perimetri differenti: studi FX OTC non sono automaticamente trasferibili ai futures Nasdaq; analisi CME su ES non descrivono direttamente il CFD; documenti SEC relativi a equity execution non costituiscono regole universali per futures/CFD. La trasferibilità va dimostrata.

## 13. Decisioni e non-decisioni

Decisioni documentali:
- separare market structure da market microstructure;
- liquidità multidimensionale, non DOM-only;
- order flow richiede classificazione e provenance;
- execution algorithm subordinato al mandato e al benchmark;
- ogni conclusione è limitata dalla capability effettiva del feed;
- metriche correlate condividono dependency group.

Non-decisioni:
- nessun provider scelto;
- nessun feed L2/L3 dichiarato disponibile;
- nessuna formula universale per absorption, toxicity o institutional flow;
- nessuna soglia operativa approvata;
- nessuna strategia/edge dichiarato;
- nessun adapter/runtime, test, CI, ordine o deployment autorizzato.

## 14. Collegamento: dealer positioning, opzioni e price discovery

L'approfondimento specifico su inventory dealer, limiti OI, stima GEX/DEX, hedging condizionale, FX OTC/internalizzazione, futures price discovery e auction NOII è in [docs/27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md](27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md). Non inferire dealer-side da OI aggregato e non trattare il DOM CFD come book globale.

## 15. Collegamento: funding, positioning e flussi cross-asset

Per distinguere posizione, flusso, funding, hedging, leverage e intermarket transmission, applicare [docs/28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md](28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md). Funding e dealer capacity possono cambiare la resilienza della liquidità; non inferire forced flow senza dati su financing, margin, repo o deleveraging.

## 16. Confine tra continuous auction, profile e venue auction

Il Market Profile è una rappresentazione TPO della distribuzione temporale; il Volume Profile è volume-at-price; la call auction è un meccanismo formale di matching con regole di venue. Non confondere questi concetti con CLOB/DOM snapshots o con order flow. Per metric contract, NOII e mapping strumenti vedere [docs/29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md](29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md).
