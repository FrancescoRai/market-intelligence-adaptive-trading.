# 20 — Price Action e Reference Map: specifica funzionale approfondita

Versione: 0.1 — 23 novembre 2026  
Stato: **SPECIFICA FUNZIONALE INIZIALE — definizioni e varianti da confrontare con il corpus e con le fonti dei framework**  
Dipendenze: docs/19 Catalogo metodologie; docs/17 Contratto MIE; docs/11 Blueprint; docs/14 Operating Intelligence.

---

## 1. Obiettivo

Costruire una rappresentazione multi-timeframe e point-in-time di livelli, zone, range e benchmark che consenta al sistema di rispondere:

- Quali riferimenti di prezzo esistono e da dove derivano?
- Quali erano già conoscibili in quel momento?
- Quali sono stati avvicinati, toccati, attraversati, respinti, accettati, mitigati o invalidati?
- Quali riferimenti sono vicini, sovrapposti o in confluenza?
- Quali appartengono alla price action osservata e quali a una specifica metodologia?
- Quali sono statici, dinamici, temporanei, aggiornabili o dipendenti da un feed?
- Quali riferimenti sono effettivamente disponibili per XAUUSD e Nasdaq CFD e quali richiedono futures, opzioni o dati volumetrici non presenti?

La Reference Map è una base comune per Price Action, Wyckoff, ICT/SMC, CRT, IPDA, Auction Market Theory, VWAP e le metodologie che saranno formalizzate. Non è una strategia di ingresso e non attribuisce automaticamente significato direzionale a un livello.

## 2. Principi inderogabili

1. Un livello non è un fatto universale: è una reference costruita da una regola o da una fonte.
2. Il prezzo esatto può essere un punto, una banda o una zona; non convertire una zona in linea senza dichiarare la trasformazione.
3. Origin time e available time sono distinti. Un pivot storico diventa conoscibile soltanto dopo la conferma richiesta.
4. I livelli derivati da fonti differenti restano entità distinte anche quando coincidono.
5. Confluence è prossimità/relazione, non prova indipendente né garanzia di reazione.
6. La reazione del prezzo va registrata prima di interpretarla con una metodologia.
7. Un livello può essere superato e poi recuperato; non cancellare la sequenza storica.
8. Il concetto di “istituzionale” non deve essere assegnato senza una fonte/benchmark verificabile.
9. Dati CFD, tick volume e feed sintetici non diventano futures exchange volume per rinomina.
10. Tutte le formule e le policy hanno versione, parametri e configurazione snapshot.

## 3. Classi canoniche di riferimento

### 3.1 PointLevel

Un riferimento con prezzo singolo, ad esempio:
- prior day high/low/close;
- prior week/month high/low/close;
- daily/weekly/monthly open;
- confirmed swing high/low;
- round number;
- futures settlement;
- prezzo di un evento o anchor esplicito.

Campi:
- `reference_id`;
- `instrument_id`, `venue`, `feed_id`;
- `reference_type`, `methodology_id` opzionale;
- `price`, `price_unit`, `tick_size`;
- `origin_time`, `available_at`, `observed_at`;
- `source_period_start/end`;
- `timeframe`, `session_id`, `timezone`;
- `formula_id/version`, `config_hash`;
- `lifecycle_state`, `invalidation_rule`;
- `source_record_ids`, `provenance`.

### 3.2 ZoneReference

Un'area delimitata da lower/upper, come supply/demand, OB, FVG, profile node o zona S/R:
- `zone_id`, `lower_price`, `upper_price`, `midpoint`;
- metodo di costruzione e definizione/versione;
- source candles, event IDs e pivot IDs;
- origin/available/observed time;
- lifecycle: candidate, active, touched, partially_mitigated, mitigated, invalidated, expired;
- regola di touch (wick/body/close/overlap) e invalidazione;
- eventuale direzione metodologica, distinta dalla geometria.

### 3.3 RangeReference

Un intervallo con estremi e ciclo di vita:
- dealing range;
- session range;
- overnight range;
- opening range / initial balance;
- accumulation/distribution candidate range;
- prior period range;
- CRT reference candle range.

Campi: range_id, high/low, midpoint, width, source period, anchor, timeframe, session, formula, origin_time, available_at, update sequence, state, termination/invalidation.

Il range deve distinguere:
- range in formazione (developing);
- range completato;
- range selezionato da una metodologia;
- range storico non più attivo.

### 3.4 BenchmarkReference

Misure dinamiche o derivate da una serie:
- VWAP;
- anchored VWAP;
- VWAP bands;
- POC/VAH/VAL developing o completed;
- moving average benchmark, se usato esplicitamente come reference;
- futures basis/settlement reference.

Conserva serie/versione e non soltanto l'ultimo valore. Il benchmark può variare nel tempo e richiede reset/anchor/session policy.

### 3.5 ClusterReference

Raggruppa più reference vicine o sovrapposte:
- membri originali immutati;
- criterio di clustering/versione;
- tolleranza in tick, ATR o unità assoluta;
- timestamp da cui il cluster è conoscibile;
- ampiezza, centro e dispersione;
- correlation/dependency groups.

Il cluster è una vista aggregata, non un nuovo livello indipendente. Non fondere identità, provenienza o lifecycle dei membri.

## 4. Tassonomia dei livelli da costruire

### 4.1 Price Action e swing references

- swing high/low confermati;
- internal/external swing secondo regola esplicita;
- horizontal support/resistance;
- role reversal support↔resistance;
- trendline e canali con punti di ancoraggio;
- range boundaries e midrange;
- equal highs/lows e cluster di pivot;
- breakout/retest references;
- gap high/low e livelli di apertura.

Per ogni livello: metodo di selezione, pivot confirmation, numero di tocchi/reazioni, distanza e tolleranza, timeframe, decay/expiry, invalidazione, tie-break e gestione di livelli sovrapposti. Non usare il numero di tocchi come misura universale di forza: una regola deve dichiarare se conta wick, close, interazioni distinte o sessioni diverse.

### 4.2 Period references

- PDH/PDL/PDC;
- PWH/PWL/PWC;
- PMH/PML/PMC;
- prior year high/low/close, se utile all'orizzonte;
- daily/weekly/monthly open;
- prior settlement e futures session references.

Definire calendar template, timezone, cut-off, sessioni, festività, rollover, feed e gestione delle barre mancanti. Per CFD, il “daily high/low” dipende dal broker e dall'orario server: non assumere che coincida con il futures cash/regular session.

### 4.3 Session references

- Asia/Tokyo, London, New York e relative varianti;
- overnight high/low;
- session open, high, low, close;
- session midpoint;
- kill-zone range e time-window range attribuiti a framework specifici;
- session overlap;
- cash open, futures open, regular trading hours ed electronic session.

Le sessioni non sono etichette universali: configurare per strumento, venue, provider, timezone IANA e calendario. Conservare le definizioni legacy degli indicatori separatamente dalle sessioni standard.

### 4.4 Opening Range e Initial Balance

Definire distintamente:
- Opening Range (OR): intervallo iniziale secondo finestra scelta;
- Initial Balance (IB): intervallo temporale definito dalla metodologia/venue;
- opening drive e breakout/retest;
- estensioni del range e livelli derivati.

Campi: market calendar, start/end, source bars, completion time, range high/low, width, extensions formula, available_at. Non assumere che OR e IB siano sinonimi né che le finestre siano uguali per XAUUSD CFD, futures Nasdaq e cash index.

### 4.5 VWAP

Tipi:
- session VWAP;
- daily/weekly/monthly VWAP;
- anchored VWAP da swing, high/low, news/event, breakout o timestamp esplicito;
- rolling VWAP;
- bands/deviazioni.

Contratto:
- formula e tipo di prezzo (close, typical, altro);
- volume source e volume field;
- anchor/reset time;
- session calendar e timezone;
- trattamento di volume zero/mancante;
- band method (standard deviation, multipliers, altro);
- warm-up e disponibilità;
- provider/feed e qualità.

VWAP da tick volume MT5 su CFD è un benchmark costruito su quel feed, non necessariamente equivalente a VWAP futures. L'ancoraggio manuale deve avere autore, timestamp e motivazione; non può essere retrodatato dopo aver visto il risultato.

### 4.6 Volume Profile e Market Profile

Separare:
- Volume Profile: volume distribuito per prezzo;
- TPO/Market Profile: tempo/attività distribuita per prezzo secondo regola;
- session profile;
- daily/weekly/monthly/composite profile;
- developing e completed profile;
- POC, VAH, VAL, HVN, LVN, single prints, excess e poor highs/lows.

Contratto:
- sorgente volume e granularità (trade, tick, bar volume, proxy);
- price bin/tick aggregation;
- session template e timezone;
- value area algorithm e percentuale;
- POC tie-break;
- handling of gaps/empty bins;
- developing profile update;
- complete timestamp;
- coverage/missing bars;
- provider e licenza.

Non produrre un Volume Profile “istituzionale” da OHLC senza volume per prezzo. Se si usa tick volume o ricostruzione da barre, etichettare il metodo come proxy e non equipararlo a dati trade-level.

### 4.7 Livelli derivati da futures, opzioni e positioning

Possibili categorie:
- futures settlement, prior RTH high/low, overnight references;
- futures volume profile e open interest;
- options implied volatility, gamma exposure, call/put concentration, zero-gamma;
- COT positioning e variazioni;
- ETF flows e holdings.

Requisiti: provider identificato, timestamp e ritardo, metodologia di calcolo, copertura strike/expiry/contract, unità, revisioni e disponibilità storica. Non inferire gamma walls da semplici livelli di prezzo; non usare COT settimanale come segnale intraday. Se non esiste fonte accessibile, la reference è unavailable.

## 5. Interazioni prezzo-reference: osservazione atomica

Per ogni barra e reference attiva, registrare le geometrie osservabili senza ancora attribuire una metodologia:
- distance_to_level;
- wick_touch;
- body_intersection;
- range_overlap;
- penetration_above/below;
- close_above/below;
- close_back_inside;
- same_bar_reclaim;
- previous_close_break_then_reentry;
- gap_through;
- retest_candidate;
- range expansion after interaction.

Per zone:
- touch_any_boundary;
- enter_zone;
- traverse_partial;
- traverse_full;
- close_inside;
- close_beyond_far_boundary;
- partial_mitigation;
- full_mitigation, solo secondo policy.

Ogni interazione contiene reference_id, bar_id, instrument/feed, timeframe, event_time, available_at, OHLC, formula/policy version, observed geometry e ambiguity flags.

OHLC non rivela l'ordine intrabar. Se high e low attraversano più livelli nella stessa barra e la sequenza cambia l'interpretazione, l'evento deve essere ambiguo finché non esistono dati granulari.

## 6. Stati e lifecycle

Non usare un singolo stato per tutte le reference. Definire lifecycle per classe.

### Point level
- CREATED/AVAILABLE;
- APPROACHED (solo se una policy di distanza è configurata);
- TESTED;
- REJECTED candidate;
- CLOSED_BEYOND;
- SWEPT/RECLAIMED candidate;
- ACCEPTED candidate, solo secondo policy multi-evento;
- INVALIDATED/EXPIRED.

### Zone
- CANDIDATE;
- ACTIVE;
- TOUCHED;
- PARTIALLY_MITIGATED;
- FULLY_MITIGATED;
- INVALIDATED;
- EXPIRED.

### Range
- FORMING;
- COMPLETED;
- ACTIVE_AS_REFERENCE;
- BROKEN;
- RECLAIMED;
- INVALIDATED/EXPIRED.

### Benchmark
- INITIALIZING;
- ACTIVE;
- STALE;
- UNAVAILABLE;
- COMPLETED/RESET.

Le transizioni sono eventi immutabili. Una nuova informazione non riscrive lo stato storico: aggiunge una transizione e conserva la precedente.

## 7. Supporto/resistenza: forza e qualità senza score arbitrario

Non creare subito un “strength score” universale. Separare le dimensioni osservabili:
- origine e metodo del livello;
- timeframe e numero di timeframe che lo referenziano;
- età e recency;
- numero di interazioni distinte e distanza temporale tra esse;
- tipo di interazione (wick/body/close);
- profondità della penetrazione;
- reazione successiva e distanza percorsa;
- velocità/volatilità di arrivo;
- contesto trend/range e regime;
- volume/auction evidence disponibile;
- confluenze con benchmark indipendenti;
- numero di livelli correlati che condividono la stessa sorgente;
- invalidazioni precedenti e decay.

Ogni dimensione resta separata. Un eventuale modello composito richiederà definizione, training/validation, out-of-sample e confronto con baseline. La vicinanza di quattro livelli generati dalla stessa serie non equivale a quattro conferme.

## 8. Confluence map e conflitti

Il sistema può visualizzare cluster quali:
- PDH vicino a session high;
- swing high vicino a equal highs;
- VWAP/anchored VWAP vicino a POC;
- range boundary vicino a un PD Array;
- prior week level vicino a un options-derived level.

Ma deve mostrare:
- distanze normalizzate e assolute;
- membri e provenienza;
- indipendenza/dipendenza;
- feed e timestamp;
- timeframe;
- qualità dati;
- conflitti tra definizioni;
- livelli contrari nelle vicinanze.

Un cluster non è automaticamente una zona di ingresso. Può essere area di osservazione, target, invalidazione, equilibrio o conflitto.

## 9. Output della Reference Map per Market Intelligence

Per ogni strumento/orizzonte:
1. livelli principali sopra e sotto il prezzo;
2. riferimenti period/session più vicini;
3. zone e range attivi;
4. VWAP e profile references disponibili;
5. cluster/confluenze e relativa dipendenza;
6. livelli già toccati, respinti, rotti, recuperati o invalidati;
7. reazioni storiche e analoghi, con caveat;
8. prossimi livelli/aree che potrebbero attrarre il prezzo;
9. riferimenti mancanti per assenza dati;
10. scenari alternativi e condizioni che cambiano il quadro.

L'output distingue fatto osservato, feature derivata e interpretazione metodologica. Nessun livello determina da solo direzione o trade.

## 10. Requisiti specifici XAUUSD e Nasdaq CFD

### XAUUSD
Verificare separatamente:
- definizione del giorno broker e timezone;
- sessioni Asia/London/New York e rollover;
- feed CFD e spread;
- disponibilità di futures Gold (GC) come riferimento esterno, con basis e orari;
- differenze tra spot/CFD e futures per VWAP, volume profile e settlement;
- eventi macro e USD/real yields che condizionano i riferimenti.

### Nasdaq
Identificare il simbolo effettivo del broker e distinguere:
- CFD Nasdaq 100;
- futures NQ/MNQ;
- cash index/NDX;
- ETF proxy quando pertinente.

Non trasferire automaticamente livelli futures al CFD senza basis, contract rollover, session mapping e timestamp. Per VWAP/Profile privilegiare il feed che rappresenta la venue su cui la metrica è definita; mostrare il riferimento cross-market come tale.

## 11. Domande di ricerca da risolvere prima dell'implementazione

1. Quali definizioni di support/resistance e zone compaiono nel corpus e quali sono in conflitto?
2. Quali fonti distinguono swing, internal/external liquidity e role reversal?
3. Quali criteri di touch/mitigation/acceptance sono specifici di ciascuna metodologia?
4. Quali session template sono rilevanti per gli strumenti e per le fonti?
5. Quali VWAP anchors hanno regole riproducibili e quali sono discretionary?
6. Quali provider gratuiti/low-cost danno volume futures, profile o opzioni con storico e licenze adeguati?
7. Quali dati del broker MT5 sono effettivamente tick_volume o real_volume per ogni simbolo?
8. Come confrontare livelli futures con CFD e misurare basis/rollover?
9. Come misurare il valore informativo incrementale di una reference rispetto al semplice prezzo/struttura?
10. Quali livelli hanno validità intraday, daily, weekly o macro e come scadono?
11. Come evitare survivorship e look-ahead quando si selezionano swing e anchor storici?
12. Quali output servono al briefing e quali al Router di opportunità?

## 12. Sequenza di completamento

1. Estrarre dai documenti 00–10 e dagli 86 PDF tutte le definizioni di livelli, zone, range, VWAP, profile e S/R.
2. Costruire una matrice fonte→definizione→variante→prerequisiti→invalidazione.
3. Confrontare definizioni classiche Price Action, Wyckoff, ICT/SMC, CRT, IPDA e Auction Market Theory.
4. Definire schema Reference Registry e ID/lifecycle.
5. Specificare session/calendar mapping per XAUUSD e Nasdaq CFD, con riferimenti futures separati.
6. Specificare VWAP e Profile per tipo di feed disponibile.
7. Preparare fixture e test per causalità, overlap, DST, incomplete sessions, developing/completed profiles, anchor point-in-time e confluenze.
8. Solo dopo la review del contratto, pianificare l'implementazione incrementale.

## 13. Stato

- Specifica funzionale Reference Map: prima stesura completata.
- Inventario verificato del corpus: non completato.
- Definizioni Price Action/S&R per fonte: non completate.
- VWAP/Volume Profile parity e provider: non verificati.
- Reference Registry runtime: non implementato.
- Test di questa specifica: non scritti e non eseguiti.
- Nessuna modifica runtime o adapter autorizzata.


## Collegamento alle fonti effettivamente consultate

La prima estrazione source-backed di Price Action, support/resistance, Wyckoff, VWAP/VPOC, ICT/SMC e CRT è registrata in [docs/22_ANALISI_FONTI_PRICE_ACTION_WYCKOFF_ICT_CRT.md](22_ANALISI_FONTI_PRICE_ACTION_WYCKOFF_ICT_CRT.md). L'inventario completo dei file candidati è in docs/21. Le definizioni del presente documento restano contratti di dominio da verificare contro tutte le fonti; non sono ancora schede metodologiche complete né implementazioni.


## Matrice comparativa delle interpretazioni

La matrice cross-methodology iniziale è in [docs/23_MATRICE_COMPARATIVA_PRICE_ACTION_METODOLOGIE.md](23_MATRICE_COMPARATIVA_PRICE_ACTION_METODOLOGIE.md). La Reference Map fornisce la geometria e gli eventi condivisibili; la matrice conserva le interpretazioni Price Action, Wyckoff, ICT/SMC e CRT come oggetti separati e attribuiti alle fonti.


## Integrazione source-backed — Nison e Defendi

Le prime evidenze comparative sono registrate in docs/22 §17–18 e nella matrice docs/23.

- Defendi distingue S/R statici e dinamici e analizza volume durante formazione/test, breakout, canali e pullback. Le sue inferenze sul comportamento delle posizioni restano interpretazioni attribuite.
- Nison descrive trendline da almeno due reaction lows/highs e collega la forza della linea a test riusciti, volume e durata; per il change of polarity considera numero di test e volume/open interest.

**Conseguenza per la Reference Map:** mantenere distinti i campi osservabili (pivot anchor, touch/test count, durata, volume, OI, break, retest) senza convertirli automaticamente in un unico Strength Score. Volume e OI richiedono provenance, feed, contratto, unità e available_at. Il cambio di ruolo deve essere una transizione versionata e non un flip al primo attraversamento.

Questa integrazione è documentale e source-specific; non autorizza ancora un algoritmo universale di qualità dei livelli o un adapter runtime.

## Estensione: Institutional Reference & Benchmark Map

La Reference Map deve ospitare, come classi distinte e versionate, anche:
- futures contract references: contract month, expiry, settlement, prior settlement, roll window, calendar spreads e basis;
- options references: expiry, strike, call/put OI e volume, IV/skew/term structure e Greeks, sempre con provider, timestamp e modello;
- execution benchmarks: session VWAP, anchored VWAP, TWAP/arrival price e benchmark di implementation shortfall, distinti dalle semplici reference direzionali;
- liquidity/microstructure references: bid/ask, spread, depth per livello, imbalance, replenishment e resilienza, solo con feed adeguato;
- positioning references: COT gross/net/change/spread/%OI con report type, as-of date e publication time;
- macro/intermarket references: yields, real yields, USD, equity futures, volatility e cross-asset series con sincronizzazione point-in-time.

Queste reference non vanno confuse con livelli S/R. Una VWAP è un benchmark derivato da transazioni; un settlement è un riferimento contrattuale; una gamma stimata è un output modellato; un COT è un report ritardato. Devono avere type, source, venue/contract, unit, formula/model version, origin/as-of/available time, quality e lifecycle appropriati.

Per XAUUSD e Nasdaq CFD la mappa conserva il CFD broker e i benchmark spot/futures/options separati. Nessun prezzo futures o dato opzioni viene trasferito sul CFD senza mapping esplicito, basis, sessione e conversioni documentate.

## Auction / Value Reference Map

Aggiungere namespace distinti: TPO_POC/TPO_VAH/TPO_VAL e VOLUME_POC/VOLUME_VAH/VOLUME_VAL; session/composite/weekly/monthly; Initial Balance; HVN/LVN; single prints/excess tails; VWAP/anchored VWAP separati. Ogni reference deve contenere session calendar, feed semantics, algorithm version, availability timestamp, parent profile, lifecycle e test history. Non chiamare exchange volume il tick volume CFD. Dettagli in [docs/29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md](29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md).


## Stato implementativo VWAP — 24 novembre 2026

Aggiunto `src/market_intelligence/vwap.py`:
- Session VWAP con session windows esplicite, timezone IANA e sessioni overnight.
- Anchored VWAP con anchor_id e bar-open timestamp espliciti.
- Price basis close/typical/HL2/OHLC4.
- Volume source/type obbligatori e feed-aware; tick volume CFD resta BROKER_TICK_VOLUME, non exchange volume.
- Point-in-time: solo barre completate, available_at al successivo bar open e derived_at distinto.

`analyze-features --sessions-config` integra Session VWAP nel Market State e nell'Evidence Graph. Market State 0.10.0; Evidence Graph 0.3.0. Test scritti ma NON ESEGUITI.

Non ancora implementati: anchored VWAP via CLI/config, VWAP bands, weekly/monthly reset, Volume Profile, TPO/Market Profile, POC/VAH/VAL/HVN/LVN. Non inferire questi livelli dal solo VWAP.
