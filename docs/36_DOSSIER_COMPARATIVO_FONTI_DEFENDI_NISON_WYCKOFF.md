# 36 — Dossier comparativo iniziale: Defendi, Nison e Wyckoff

Data: 23 novembre 2026  
Stato: **INITIAL_PAGE_REVIEW — fonti recuperate dalla Library; lettura parziale; nessuna validazione empirica**

## 1. Fonti e provenienza

| Source | Titolo/file | Autore | Library ID | Versione/pagine | Stato |
|---|---|---|---|---|---|
| SRC-DEF-001 (ID dossier locale, da riconciliare con docs/33) | G. Defendi - L'analisi tecnica e i mercati finanziari.pdf | Gianluca Defendi | libfile_604036d8ff1081919103de6398a79ed5 | PDF, 477 pagine | pp.2–18 lette |
| SRC-NIS-001 (ID dossier locale, da riconciliare con docs/33) | ultimatecandlestickbible.pdf — titolo interno Japanese Candlestick Charting Techniques | Steve Nison | libfile_80534675c3f88191bc91b758f0a46a8d | PDF, 316 pagine | pp.1–18 lette; estrazione pagina 15 non restituita nella tranche |
| SRC-WYK-001 (ID dossier locale, da riconciliare con docs/33) | the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.pdf | Rubén Villahermosa Chaves | libfile_5f7404cdf660819180a208173e981f35 | PDF, 248 pagine | pp.2–18 lette |

Gli identificativi SRC-DEF-001, SRC-NIS-001 e SRC-WYK-001 sono alias provvisori del dossier, non Source ID canonici. Prima di inserirli nel Source Registry occorre assegnare ID stabili secondo docs/33 e verificare eventuali record già esistenti. Non è stata fatta deduplicazione binaria o hash.

## 2. Defendi — prima lettura (PDF pp.2–18)

### Metadati e struttura
Il front matter identifica Gianluca Defendi, editore Ulrico Hoepli, copyright 2017, ISBN ebook 978-88-203-8012-0 (pp.2–3). L'indice (pp.5–11) mostra una copertura che va oltre la sola chart analysis: Dow Theory, rappresentazioni grafiche, trendline/S&R/volumi, chart patterns, oscillatori, market breadth, VIX, volume e open interest, COT, short interest, margin debt, sentiment, trading-system evaluation, intermarket, macroeconomia, materie prime, Forex, ordini e futures.

L'introduzione dell'autore (pp.14–15) dichiara che il volume vuole presentare i principi fondamentali e gli strumenti di analisi tecnica; segnala che un volume successivo sarebbe stato dedicato alla costruzione di strategie operative di breve termine. Cita esplicitamente come argomenti successivi il ciclo dei mercati, fasi di trend e accumulazione/distribuzione, uso congiunto di prezzi e indicatori e Market/Volume Profile. Questo limite editoriale va mantenuto: l'indice non equivale a review delle sezioni né a una strategia completa.

### Prima evidenza metodologica
A p.17 la fonte distingue analisi fondamentale, random walk theory e analisi tecnica; quest'ultima viene suddivisa in analisi grafica, quantitativa e volumetrica (pp.17–18). È una tassonomia utile per il nostro sistema: le tre viste devono restare componenti distinguibili e poi essere integrate nel contesto, non fuse in un unico score.

La prefazione (pp.12–13) richiama shock esogeni, algoritmi, flussi finanziari, QE e importanza dell'intermarket; è un inquadramento editoriale, non evidenza empirica sui singoli meccanismi.

### Implicazioni per il progetto
- Defendi è un candidato ponte tra PA classica, indicatori, market breadth, positioning/sentiment e macro/intermarket.
- Le sezioni su COT, OI, VIX, flussi e margin debt richiedono review specifica e confronto con fonti primarie; non assumere che indicatori aggregati identifichino il posizionamento o le intenzioni di singoli partecipanti.
- Le sezioni su trading-system evaluation (efficienza, robustezza, significatività) sono candidate per il protocollo di validazione, ma vanno lette e confrontate con letteratura statistica indipendente.
- Il contenuto su futures, Forex e ordini è utile per la data/execution capability matrix, ma i dettagli vanno verificati per venue e contratto.

## 3. Nison — prima lettura (PDF pp.1–18)

Il titolo interno è *Japanese Candlestick Charting Techniques: A Contemporary Guide to the Ancient Investment Techniques of the Far East*, autore Steve Nison, New York Institute of Finance. Il copyright indicato è 1991 (front matter, PDF pp.1–6). Nelle pagine introduttive (PDF pp.16–18) Nison descrive il proprio percorso di ricerca: fonti giapponesi tradotte, confronto con praticanti e studio ripetuto di materiale storico. Questo è rilevante per la provenienza delle definizioni, ma non sostituisce la verifica di ciascun pattern.

La review successiva dovrà estrarre le definizioni originali dei pattern (body, shadow, gap, contesto, conferma) e confrontarle con le versioni divulgative moderne. Non presumere che ogni denominazione usata da PA retail abbia definizione uniforme o equivalenza con un bar pattern occidentale. Il testo letto in questa tranche non è sufficiente per attribuire a Nison specifiche regole operative o edge.

## 4. Villahermosa Chaves — prima lettura Wyckoff (PDF pp.2–18)

Il PDF identifica autore Rubén Villahermosa Chaves, copyright 2019 (pp.2–3), e presenta otto parti: dinamica dei mercati, metodo Wyckoff, tre leggi fondamentali, processi di accumulazione/distribuzione, eventi, fasi, trading e case studies (pp.4–8).

Le pagine 12–13 descrivono il prezzo come sequenza di onde di dimensioni/durate diverse, annidate su gradi temporali differenti. La fonte propone di confrontare durata, velocità e ampiezza delle onde per valutare forza/debolezza relativa. Le pp.14–16 presentano il ciclo trend/range e accumulazione, uptrend, distribuzione, downtrend; distinguono inoltre reaccumulation e redistribution e sottolineano che timeframe differenti possono trovarsi in fasi differenti. Le pp.17–18 definiscono trend attraverso impulsi e reazioni e distinguono trend bullish, bearish e laterale tramite progressione di massimi/minimi.

### Limite epistemico importante
L'autore usa una narrativa di operatori professionali che accumulano stock, verificano la disponibilità di offerta/domanda e guidano il prezzo lungo il path of least resistance. Questa è una cornice interpretativa della metodologia, non osservazione diretta di inventory, identità, intenzione o ordini. Nel nostro sistema va attribuita come SOURCE_CLAIM/HYPOTHESIS; per sostenere meccanismi reali servono dati di flusso, venue, inventory/positioning o evidenze indipendenti.

## 5. Prima matrice di confronto — non equivalenza

| Dominio | Galen Woods / PA | Defendi | Nison | Wyckoff/Villahermosa | Implicazione |
|---|---|---|---|---|---|
| Price representation | OHLC, body, wick, range | grafici lineari/bar/candlestick e volumetrici da approfondire | candlestick giapponesi come oggetto specialistico | prezzo come onde annidate | primitive condivise, semantiche e unità da conservare |
| Structure | swing, HH/HL, LH/LL, S/R | Dow/trend/S&R da approfondire | non ancora letto nel dettaglio | onde, trend e trading range | swing non equivale automaticamente a fase Wyckoff |
| Candlestick | pattern geometrici con contesto | capitolo dedicato da studiare | fonte specialistica primaria per terminologia candlestick moderna | eventi Wyckoff non sono candlestick patterns | stessa barra può avere descrizioni diverse, non evidenze indipendenti |
| Volume | complemento e VSA da testare | analisi volumetrica, OI/COT e breadth nell'indice | da studiare | legge effort/result e supply/demand da approfondire | volume source e mercato sono essenziali |
| Accumulation/distribution | non identificabile da un singolo pattern | indice annuncia cicli e intermarket | fuori dal focus iniziale letto | strutture e fasi centrali | richiede sequenza, contesto e conferme; non basta un sweep |
| Macro/intermarket | fuori dal focus primario | inclusi nell'architettura del libro | non centrale | non equivalente al plumbing istituzionale moderno | integrare con fonti macro/istituzionali indipendenti |

## 6. Mapping architetturale provvisorio

- OBSERVED: OHLC, volume solo se feed e unità sono identificati; prezzi e timestamps.
- DERIVED: range/body/shadows, swing e wave measures secondo regole versionate.
- SOURCE_CLAIM: definizioni e regole specifiche degli autori.
- INFERRED: trend, range, accumulation/distribution phase, market bias.
- HYPOTHESIS: “professional accumulation”, trapped traders, operator intent, supply absorption quando non supportati da dati diretti.
- UNKNOWN/DATA_GAP: feed volume non comparabile, futures/CFD non equivalenti, mancanza di positioning o trade classification.

Ogni metodo deve specificare mercato, strumento, timeframe, sessione, feed, definizione, regola di conferma, invalidazione e limiti di trasferibilità. Nessun punteggio aggregato deve sommare più volte OHLC, wick, pattern e interpretazioni derivate dalla stessa barra.

## 7. Gap e prossime letture

1. Defendi: proseguire cap.1 e cap.2 su Dow, grafici, S/R, volume e trend; poi cap.5 su breadth, VIX, OI, COT e sentiment; cap.6 su statistica/robustezza; cap.7 intermarket/macro.
2. Nison: leggere le sezioni pattern e le regole di conferma, con page map precisa; confrontare le definizioni con la tassonomia Galen Woods.
3. Wyckoff: leggere capitoli su trading ranges, strutture, tre leggi, accumulation/distribution, eventi e fasi; distinguere schema ideale da riconoscimento flessibile nel mercato reale.
4. Recuperare altre fonti primarie di Wyckoff e documentazione ICT/SMC/CRT, senza attribuire equivalenze.
5. Aggiornare docs/33 con Source ID canonici solo dopo controllo di duplicati e campi obbligatori.
6. Nessun pattern o metodo qui descritto è validato su XAUUSD CFD, GC, NQ o Nasdaq CFD; nessun edge è dimostrato.

## 8. Changelog

- 2026-11-23: recuperate e lette prime pagine di tre fonti Library; creato dossier iniziale comparativo. Defendi pp.2–18; Nison pp.1–18 (pagina 15 non restituita nell'estrazione); Villahermosa pp.2–18. Nessuna review integrale, nessuna deduplicazione binaria, nessuna validazione empirica.


## 9. Seconda tranche di lettura — Defendi, Nison, Villahermosa/Wyckoff

Data: 2026-11-23. Review page-level parziale, non validazione empirica.

### 9.1 Defendi — PDF pp.19–45

Defendi presenta il prezzo come risultato dell'interazione tra domanda/offerta, trend e cambiamenti di forza relativa; elenca investitori istituzionali, fondi pensione/assicurazioni, hedge fund e privati (pp.19–20). Discute catalizzatori come earnings, broker research, rotture di supporti/resistenze, macro releases, tassi, geopolitica e relazioni tra mercati (pp.21–23).

La fonte espone i tre presupposti classici dell'analisi tecnica e i sei principi Dow: prezzi/indici, tre gradi di trend, fasi del trend primario, conferma tra indici, volume e trend persistence (pp.24–37). Gli orizzonti temporali classici vengono dichiarati da riadattare al comportamento moderno dei mercati (p.28), avvertenza utile per non codificare durate rigide universali. La conferma tra indici viene collegata a breadth/divergenza settoriale (p.34).

La regola esposta è che il volume dovrebbe espandersi nella direzione del trend primario e contrarsi nelle correzioni (pp.34–36). È un claim da testare su mercato, sessione, feed e strumento specifici; non va trasferito da azioni con volume consolidato a tick volume CFD. La rappresentazione di accumulazione/distribuzione a p.36 è una lettura ciclica basata su prezzo/volume e sentiment, non prova diretta di inventory istituzionale.

Il testo introduce Elliott 5+3, gerarchia delle onde, regole di invalidazione e proporzioni Fibonacci (pp.38–45). Queste regole sono esposte a discrezionalità nella selezione del grado e degli anchor: un'eventuale formalizzazione deve specificare swing confirmation, wave degree, regole di conteggio e invalidazione, oltre a misurare l'accordo tra annotatori. Non assegnare un conteggio Elliott dopo aver osservato l'outcome.

### 9.2 Nison — PDF pp.19–40

Nison afferma che le candlestick usano gli stessi dati OHLC dei bar chart, ma offrono un diverso linguaggio visivo. Le figure illustrate sono esempi rappresentativi, non template rigidi. Nison riconosce esplicitamente soggettività e definizioni discordanti tra fonti (pp.20–22), incluso il caso Dark Cloud Cover. La soglia di conferma (intraday penetration vs close oltre il livello) può dipendere dalla filosofia operativa; il sistema deve trasformare ogni variante in una definizione parametrica esplicita.

Nison avverte che i segnali candlestick non forniscono target di prezzo, devono essere contestualizzati con l'azione precedente e con altre evidenze, e non sono infallibili (p.23). Conferma la separazione pattern/setup/strategy già adottata nel dossier Galen Woods.

Il real body è open-close; le shadows indicano gli estremi high/low; corpo nero/bianco indica close sotto/sopra open (pp.36–37). Spinning tops e doji sono descritti attraverso la dimensione del body (p.37). Nison attribuisce particolare importanza a open e close e discute il loro contesto di sessione (pp.38–39). Non assumere però che open e close siano sempre comparabili tra sessioni, soprattutto su strumenti 24h, CFD, futures con pause e aggregazioni diverse.

A p.40 Nison precisa che “reversal pattern” è un nome potenzialmente fuorviante: il segnale può indicare che il trend precedente sta cambiando, ma non prova che si invertirà. Il trend può fermarsi, lateralizzare, riprendere o invertirsi. Questa distinzione va incorporata nei possibili outcome del Forecast Ledger.

### 9.3 Villahermosa Chaves — PDF pp.19–45

La fonte costruisce trendline da pivot e canali da linee parallele; discute overbought/oversold lines, linee invertite e convergenti. Avverte che una rottura della trendline da sola non è conclusiva: va interpretata secondo modalità e condizioni della rottura (pp.26–32). Il metodo di costruzione delle linee resta in parte discrezionale; la formalizzazione dovrà conservare pivot anchors, algoritmo, slope, offset, timeframe e revisioni.

Le trading ranges (pp.33–35) possono essere di accumulazione, distribuzione o semplice equilibrio senza campagna identificabile. Questo terzo caso è essenziale: il Router deve poter restituire RANGE_UNCLASSIFIED / INSUFFICIENT_EVIDENCE, invece di forzare una narrativa di accumulazione/distribuzione. L'affermazione che la durata del range sia proporzionale al movimento successivo (cause/effect) è un claim metodologico da sottoporre a test, non una legge da assumere.

Villahermosa presenta schemi ideali di accumulazione e distribuzione ma precisa che le strutture reali non sono identiche e che gli schemi non si manifestano sempre nella stessa forma (p.37). Elenca eventi e fasi: PS/SC/AR/ST, UA, Spring, LPS, TSO, SOS/JAC, BU/BUEC; nel lato distributivo PSY/BC/AR/ST, UT, UTAD, SOW, LPSY (pp.38–44). Presenta anche varianti in cui il test di fase C non raggiunge l'estremo del range (pp.41, 44–45).

Il testo attribuisce a grandi operatori l'assorbimento, la distribuzione e il controllo della liquidità (pp.38, 41–44). Senza dati su posizioni, flussi o ordini attribuibili, tali affermazioni sono SOURCE_CLAIM/HYPOTHESIS. Un Spring è una classificazione Wyckoff di una sequenza contestuale, non sinonimo automatico di wick sotto un minimo o di ICT liquidity sweep.

## 10. Sintesi comparativa aggiornata

| Tema | Evidenza dalle fonti | Regola per Market Intelligence |
|---|---|---|
| OHLC/candlestick | Nison specifica body e shadows; Galen Woods distingue geometrie e pattern | una sola base dati; pattern e misure derivate non sono evidenze indipendenti |
| Trend multi-timeframe | Dow/Defendi e Wyckoff/Villahermosa trattano gradi/onde annidate | timeframe e swing degree espliciti; nessuna durata rigida universale |
| Volume | Defendi/Dow propone conferma del trend; Wyckoff usa effort/result | feed e unità obbligatori; tick volume CFD non equivale a exchange volume |
| Reversal | Nison dice che può significare stop, range, ripresa o inversione | outcome multi-classe, non etichetta binaria reversal=reverse |
| Accumulation/distribution | Dow/Defendi e Wyckoff offrono letture cicliche | classificazione contestuale, alternativa neutrale e stato incerto obbligatori |
| Spring/UTAD | Eventi Wyckoff richiedono range, fase e test | non equivalgono a wick breach o sweep generico |
| Trendline/channel | costruzione da pivot con discrezionalità e possibili break falsi | provenance degli anchor e algoritmo di costruzione versionati |
| Pattern definitions | Nison riconosce definizioni variabili e soggettive | definizioni versionate e varianti separate; mai un nome privo di parametri |
| Operator intent | narrative di professionali, forti/deboli, absorption e campaign | claim attribuito, non OBSERVED senza dati diretti |

## 11. Regole di design da riportare in docs/17 e docs/20–23

1. Pattern reversal produce POTENTIAL_TREND_CHANGE, non TREND_REVERSED; conferma strutturale successiva è un evento distinto.
2. Wyckoff Router deve prevedere RANGE_UNCLASSIFIED / INSUFFICIENT_EVIDENCE oltre a accumulation/distribution/reaccumulation/redistribution.
3. Un evento Wyckoff richiede contesto e sequenza: range boundary, prior trend, phase hypothesis, test/response e successiva conferma; non basta una wick.
4. Candlestick definitions devono essere versionate per fonte e variante (es. Dark Cloud Cover open threshold, close confirmation).
5. Ogni trendline/channel deve mantenere anchors, timeframe, fitting rule, slope, parallel offset, creation time e revision history.
6. Volume confirmation è valutabile solo quando source, venue, session, unit, aggregation e instrument mapping sono noti.
7. Elliott/Fibonacci restano metodologia separata, con wave degree/anchor selection e invalidation espliciti; non usarli per forzare una lettura.
8. Nessuna di queste fonti dimostra edge netto su XAUUSD/GC o Nasdaq/NQ.

## 12. Stato della review

- Defendi: review PDF pp.2–45; ancora incompleta (477 pagine).
- Nison: review PDF pp.1–40, con pp.15 non restituite nella prima estrazione; ancora incompleta (316 pagine).
- Villahermosa/Wyckoff: review PDF pp.2–45; ancora incompleta (248 pagine).
- Visual review delle figure: non sistematica.
- Nessuna validazione empirica, nessun test e nessuna prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 13. Changelog

- 2026-11-23: seconda tranche page-level; Defendi pp.19–45, Nison pp.19–40, Villahermosa pp.19–45. Aggiornate sintesi, limiti epistemici e regole di design.


## 14. Terza tranche page-level — Defendi, Nison e Wyckoff (23 novembre 2026)

### 14.1 Defendi — PDF pp.46–70

Le pp.46–48 presentano Gann: rapporti prezzo/tempo, angoli 1x1 e multipli, divisioni frazionarie, Square/Hexagon e finestre temporali. Sono descritte come tecniche per stimare livelli e possibili finestre di inversione. Per la Market Intelligence non vanno convertite in supporti/resistenze “oggettivi” senza parametri di scala: un angolo grafico dipende dalla normalizzazione degli assi, dal tick, dalla compressione temporale e dalla scelta dell'anchor. Un eventuale detector deve versionare unità prezzo/tempo, scala, anchor, calendario e regole di reset; l'output resta un livello/tempo derivato e non una previsione causale.

Le pp.49–55 distinguono movimenti impulsivi e correttivi e illustrano ritracciamenti/proiezioni Fibonacci, AB=CD, Gartley e Three Drives. I rapporti sono livelli/relazioni geometriche candidate, non conferme autonome: più rapporti derivati dagli stessi swing non costituiscono evidenze indipendenti. Occorrono swing anchors confermati ex ante, tolleranze esplicite, timeframe, regole di invalidazione e registrazione del momento in cui il pattern diventa conoscibile. Le etichette armoniche non devono essere assegnate retrospettivamente scegliendo gli anchor più favorevoli.

Le pp.56–57 propongono un ciclo a sei fasi tramite prezzi, oscillatori e sentiment. La sequenza è una cornice interpretativa dell'autore, non una legge universale né un classificatore già validato. La pp.58–59 trasferisce analogie con le tre leggi di Newton (inerzia, impulso, azione/reazione) al mercato, compreso il collegamento tra volume e “forza”. Queste analogie non sono identità fisiche: prezzo non ha massa/forza nel senso newtoniano e volume aggregato non identifica da solo aggressore, intenzione o causalità. Trattare tali passaggi come SOURCE_CLAIM/HYPOTHESIS e testare separatamente le feature osservabili.

La p.60 apre il capitolo sulla costruzione dei grafici: da qui in avanti la review di questa tranche non copre ancora i capitoli successivi su rappresentazioni, trend, supporti/resistenze e volume. Non attribuire alle pp.46–70 una copertura completa di tali argomenti.

### 14.2 Nison — PDF pp.41–65

Le pp.41–50 sviluppano Hammer e Hanging Man. La stessa geometria (piccolo real body nella parte alta del range, lunga lower shadow) assume etichetta differente in funzione del trend precedente: Hammer dopo un downtrend, Hanging Man dopo un uptrend. Nison fornisce criteri dimensionali indicativi (lower shadow circa almeno doppia del body, upper shadow assente/corta), ma mostra esempi non perfetti e afferma che le linee guida non sono regole rigide. Perciò il detector deve conservare misure continue (body/range, lower/upper shadow, posizione del body), versione della definizione e soglie configurabili; non solo boolean pattern label.

Per Hanging Man Nison richiede particolare cautela e conferma successiva, per esempio apertura sotto il real body o successiva candela nera con close inferiore. La mancata conferma può lasciare intatto l'uptrend. Il testo mostra inoltre che il pattern può terminare il trend precedente con passaggio a sideways, senza inversione ribassista (pp.49–50). Questo rafforza gli outcome separati: trend continuation, deceleration, transition-to-range e reversal confermato.

Le pp.51–55 introducono Engulfing: due real body di colore opposto, secondo body che ingloba il precedente (non necessariamente le shadows), in un trend identificabile. La fonte ammette eccezioni quando il primo body è doji/quasi doji e tolleranza interpretativa nei casi prossimi ma non perfetti. I fattori contestuali proposti includono body relativo, durata/velocità del trend, volume sulla seconda candela e engulfing di più body. Questi fattori devono restare attributi separati e non sommati in uno score arbitrario; il volume è utilizzabile solo con feed, venue, unità e sessione noti. Le definizioni di Engulfing vanno versionate, con scelta esplicita tra engulfing del body e engulfing dell'intero range.

Le pagine lette ribadiscono che il pattern è segnale contestuale e probabilistico, non una prova di “controllo” da parte di bulls/bears né un ordine-flow osservato. I riferimenti dell'autore a buying/selling pressure sono interpretazioni della candela aggregata, non aggressor-side data.

### 14.3 Villahermosa Chaves — PDF pp.46–70

Le pp.46–53 discutono domanda/offerta e la distinzione tra ordini passivi (limit) e iniziativa/aggressione (marketable orders). Nella rappresentazione descritta, la liquidità passiva può assorbire/limitare il movimento, mentre l'esecuzione aggressiva contro la liquidità disponibile può consumare i livelli e spostare il prezzo; il ritiro di una delle due parti può inoltre facilitare lo spostamento anche senza grande iniziativa opposta. È una distinzione utile per il modello microstrutturale, ma la sua formalizzazione deve considerare venue e meccanismo di matching, cancellazioni/modifiche, hidden/iceberg liquidity, queue priority, internalizzazione e frammentazione. Un book snapshot non prova che la liquidità mostrata sia rimasta disponibile né che sia stata effettivamente assorbita. L'origine dell'ordine (retail, istituzionale, algoritmo) non è deducibile dal solo esito sul book.

Le pp.54–60 trattano la legge di causa-effetto: il range come possibile fase di preparazione e il Point & Figure count come strumento di stima del movimento successivo. La stessa fonte avverte che non tutti i range sono accumulazione/distribuzione (p.56), che le proiezioni possono non raggiungere l'obiettivo e che la costruzione P&F presenta scelte metodologiche soggettive (pp.57–59). Il sistema deve quindi consentire range neutrali, registrare box size/reversal amount/anchor/counting convention e generare più scenari di target con incertezza; non usare la durata del range come causa dimostrata di una specifica estensione.

Le pp.61–70 sviluppano effort/result: volume come effort e prezzo come result; armonia/divergenza su singola candela, movimento, onde e test di livelli; aumento relativo di volume su impulso e diminuzione su pullback come schema generale. La fonte associa volumi elevati a partecipazione professionale e possibili climax, ma tale attribuzione non è osservabile dal volume aggregato: classificare come SOURCE_CLAIM/HYPOTHESIS. Il volume rappresenta quantità scambiata, non lato netto né identità del partecipante; ogni confronto richiede stessa fonte, venue, unità, sessione, aggregazione e regime di liquidità. La divergenza effort/result può generare una feature descrittiva, ma non prova assorbimento, distribuzione o inversione. Anche il “lack of interest” va distinto da volume basso dovuto a orario, festività, feed incompleto o contrazione generale della partecipazione.

### 14.4 Regole aggiuntive per il sistema

1. Gann angles richiedono normalizzazione prezzo/tempo e scala esplicita; senza questa, non sono livelli confrontabili tra chart o strumenti.
2. Fibonacci, AB=CD, Gartley e Three Drives condividono spesso gli stessi swing: dependency group comune, niente doppio conteggio.
3. Pattern candlestick devono produrre feature geometriche continue + label versionata + contesto del trend; conferma successiva è evento separato.
4. Hammer/Hanging Man e Engulfing non sono segnali direzionali autonomi; conservare definizione, tolleranza, trend context e conferma.
5. Order book, trade prints e volume aggregato sono fonti differenti. Passive liquidity, aggressive execution e liquidity withdrawal sono eventi distinti; non inferire identità/intento.
6. Wyckoff effort/result è un framework interpretativo: la feature osservabile è relazione prezzo-volume normalizzata, non “smart money participation”.
7. Cause/effect e Point & Figure target sono ipotesi/proiezioni da valutare out-of-sample; la variabilità di box size e count convention va inclusa nel robustness test.
8. Per XAUUSD/Nasdaq CFD non trasferire automaticamente risultati da azioni o futures: serve mapping esplicito verso XAUUSD/GC e Nasdaq CFD/NQ, con differenze di feed e sessione.

## 15. Stato aggiornato della review

- Defendi: PDF pp.2–70/477 lette nelle tranche documentate; ancora incompleta. La review delle pp.60–70 non copre il capitolo grafici oltre la sua apertura.
- Nison: PDF pp.1–65/316 lette nelle tranche documentate; ancora incompleta.
- Villahermosa/Wyckoff: PDF pp.2–70/248 lette nelle tranche documentate; ancora incompleta.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 16. Changelog

- 2026-11-23: terza tranche page-level; Defendi pp.46–70, Nison pp.41–65, Villahermosa/Wyckoff pp.46–70. Aggiunte regole su Gann/Fibonacci/armonici, Hammer/Hanging Man/Engulfing, ordini passivi/aggressivi, cause/effect ed effort/result.


## 17. Quarta tranche page-level — Defendi, Nison e Wyckoff (23 novembre 2026)

### 17.1 Defendi — PDF pp.71–90

Le pp.71–76 descrivono la costruzione dei grafici daily, intraday e multi-day, nonché la candlestick come rappresentazione OHLC. Un timeframe non è soltanto un'etichetta: definisce l'intervallo di aggregazione, il confine di sessione, la regola per open/close e la quantità di volume aggregata. Per confrontare strumenti e provider occorre conservare timezone, session template, calendario, intervallo, timestamp di apertura/chiusura, regola per barre incomplete e trattamento dei gap. Il daily equity close non è intercambiabile con la chiusura di una sessione futures o con una barra CFD costruita dal broker.

Le pp.76–82 classificano le candele in base a real body, shadows, proporzioni e posizione del body; trattano long/short lines, doji (long-legged, gravestone, dragonfly, four-priced), Hammer, Shooting Star, Bullish/Bearish Engulfing. Queste definizioni non coincidono sempre con Nison: Defendi descrive l'Hammer come body piccolo in alto e lower shadow almeno doppia; Nison distingue Hammer/Hanging Man in base al trend e richiede conferma particolarmente per Hanging Man. Il sistema deve conservare definizioni source-specific, feature geometriche continue e contesto, senza fondere le varianti in un'unica etichetta universale. Le interpretazioni di pressione rialzista/ribassista restano inferenze da OHLC, non aggressor-side.

Le pp.83–86 introducono Point & Figure (P&F): il tempo viene escluso e il grafico dipende da box size e reversal amount/box count. La scelta di tali parametri dipende da prezzo/volatilità e cambia la sequenza dei segnali; tre-box reversal è un esempio convenzionale, non un default universale. P&F può produrre trend, breakout, reversal, supporti/resistenze e target, ma queste rappresentazioni derivano dalla stessa serie di prezzi: non vanno conteggiate come evidenze indipendenti dal chart OHLC. Registrare algoritmo, box scaling (assoluto, percentuale o volatility-based), reversal count, input price (close/high-low), sessione e timestamp di conoscibilità.

Le pp.87–90 introducono Kagi, basato sul prezzo di chiusura del timeframe e su reversal amount assoluto o percentuale; spessore Yang/Yin e inflection line rappresentano cambiamenti secondo le regole della costruzione. La soglia di inversione deve essere dichiarata e testata per sensibilità. La p.90 apre Heikin Ashi, una trasformazione OHLC derivata che non mostra i prezzi canonici di apertura/chiusura/high/low nei punti originari. Le sue barre sono sintetiche e smussate: non usare i valori Heikin Ashi come prezzi eseguibili, livelli di stop o fill; mantenere sempre la serie OHLC raw come fonte di verità per execution e risk.

### 17.2 Nison — PDF pp.66–85

Le pp.67–81 sviluppano Stars, Morning Star, Evening Star, Doji Stars, Evening/Morning Doji Star e Abandoned Baby. Il concetto base è un piccolo real body separato dal precedente real body (con varianti quando il gap è raro o il mercato apre vicino alla chiusura precedente). Morning/Evening Star sono sequenze a tre candele: impulso iniziale, stella di indecisione, candela di conferma che penetra nel corpo della prima. Nison sottolinea che il secondo gap non è sempre necessario, soprattutto nei mercati azionari, e che le definizioni possono richiedere adattamenti tra equity e futures. Doji Star richiede conferma nella sessione successiva; un gap nella direzione del trend precedente può invalidare l'ipotesi. Abandoned Baby richiede gap/shadow separation su entrambi i lati ed è descritto come raro.

Le pp.82–85 trattano Shooting Star e introducono l'Inverted Hammer. Shooting Star: piccolo body verso il fondo del range e upper shadow lunga; il gap rispetto al real body precedente è ideale ma non sempre necessario. La stessa geometria dopo un downtrend può essere Inverted Hammer, non Shooting Star: ancora una volta il contesto cambia l'etichetta. Nison porta esempi di pattern non ideali che possono assumere significato se coincidono con un precedente massimo/resistenza o con ripetuti tentativi falliti, ma pattern simili nel mezzo di un range possono essere irrilevanti. Non generalizzare i casi illustrati come regole causali.

Regole per il sistema: conservare gap tra real bodies e gap tra shadows come misure distinte; definire la sessione di riferimento; gestire mercati senza gap regolari; distinguere warning, confirmation e invalidation; classificare i pattern in base a trend/range context. L'eventuale coincidenza con S/R è confluence descrittiva, non prova indipendente se entrambi i detector dipendono dagli stessi OHLC/swing. Non contare la stessa candela sia come Star, Doji Star e Abandoned Baby senza dependency grouping.

### 17.3 Villahermosa Chaves — PDF pp.71–90

Le pp.72–76 presentano la narrativa di accumulazione: range dopo downtrend, trasferimento di stock da weak a strong hands, assorbimento, Spring, test della supply e caratteristiche come riduzione di volume/volatilità, rialzi più ampi e massimi/minimi crescenti verso il breakout. L'autore attribuisce a operatori professionali intenzioni, controllo e manovre per generare controparte. Queste affermazioni sono SOURCE_CLAIM/HYPOTHESIS, non fatti osservati dal solo prezzo-volume. La fonte stessa precisa che lo Spring non è obbligatorio e che la struttura può iniziare senza terminal shake (p.74): un detector non deve richiedere una sweep per classificare ogni accumulazione.

Le pp.77–79 descrivono reaccumulation come pausa dopo arresto di un uptrend e sottolineano la difficoltà di distinguerla dalla distribution, entrambe possibili dopo un rialzo. Questo è un problema di classificazione sequenziale: il contesto precedente, la risposta ai test e gli eventi successivi contano; l'etichetta può rimanere UNKNOWN/AMBIGUOUS finché non arriva evidenza discriminante. Le pp.80–85 presentano distribution dopo uptrend, Upthrust, test della domanda, volume/volatilità relativamente elevati, discese più ampie e progressione di lower highs/lows. Anche qui le descrizioni di posizionamento professionale e manipolazione vanno conservate come interpretazione attribuita, non osservazione.

Le pp.86–88 descrivono redistribution come range che segue un downtrend e precede la sua continuazione, con volatilità persistente e possibile aggiunta/riduzione di posizioni short nella narrativa dell'autore. Le pp.89–90 introducono la sezione eventi e una lista iniziale: Preliminary Stop, Climax e Reaction. Villahermosa invita esplicitamente a non applicare gli eventi con eccessiva rigidità e a osservare la loro logica in modo flessibile. La flessibilità non deve però diventare discrezionalità non auditabile: il sistema deve registrare criteri, alternative, eventi mancanti, confidenza epistemica e motivi di classificazione.

### 17.4 Implicazioni architetturali aggiuntive

1. Ogni barra deve avere un contratto temporale: provider/venue, timezone, session template, interval, boundary, incomplete-bar policy e provenance del volume.
2. Le rappresentazioni OHLC, P&F, Kagi e Heikin Ashi sono trasformazioni della stessa price stream; mantenere dependency lineage e non contarle come voti indipendenti.
3. P&F/Kagi richiedono parametri di reversal e box versionati; eseguire sensitivity analysis e mantenere l'OHLC raw per prezzi di esecuzione.
4. Heikin Ashi è una vista derivata e smussata, non un feed eseguibile né una fonte di prezzo per il Risk Engine.
5. Candlestick labels vanno versionate per fonte/variante, sessione e regole gap; separare geometria, contesto, warning, confirmation e invalidation.
6. Wyckoff classification non deve richiedere Spring/Upthrust obbligatori; reaccumulation/distribution e redistribution/accumulation possono restare ambigue.
7. Le narrazioni su strong/weak hands, professional control e manipulation restano SOURCE_CLAIM/HYPOTHESIS salvo dati indipendenti su inventory/flows/orders.
8. Un evento preliminare o climax non equivale a inversione confermata: la struttura e la risposta successiva devono essere registrate separatamente.

## 18. Stato aggiornato della review

- Defendi: PDF pp.2–90/477 lette nelle tranche documentate; ancora incompleta. Heikin Ashi è soltanto introdotto a p.90.
- Nison: PDF pp.1–85/316 lette nelle tranche documentate; ancora incompleta.
- Villahermosa/Wyckoff: PDF pp.2–90/248 lette nelle tranche documentate; ancora incompleta.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 19. Changelog

- 2026-11-23: quarta tranche page-level; Defendi pp.71–90, Nison pp.66–85, Villahermosa/Wyckoff pp.71–90. Aggiunte regole su timeframe/session bars, P&F/Kagi/Heikin Ashi, Stars/Doji Stars/Shooting Star e classificazione Wyckoff ambigua.


## 20. Quinta tranche page-level — Defendi, Nison e Wyckoff (23 novembre 2026)

### 20.1 Defendi — PDF pp.91–110

Le pp.91–93 completano la costruzione Heikin Ashi: HA Open è ricorsiva rispetto al body precedente; HA Close è la media OHLC; HA High/Low derivano da high/low raw e dai valori HA open/close. La dipendenza seriale smussa le variazioni e può mantenere il colore durante correzioni. Le letture di trend persistence sono caratteristiche della trasformazione, non prova di pressione aggressiva o controllo dei compratori/venditori. Mantenere raw OHLC, derived HA OHLC, formula/versione, seed iniziale e warm-up separati.

Le pp.93–103 definiscono trend tramite sequenze di swing highs/lows crescenti, decrescenti o sostanzialmente coincidenti; trendline ascendenti uniscono minimi crescenti, discendenti massimi decrescenti, range boundaries massimi/minimi simili. La fonte suggerisce due punti per tracciare una trendline e un terzo test per confermarne validità. Per il sistema ciò non deve diventare una regola universale: swing confirmation, pivot algorithm, anchor selection, tolleranza, fitting method, timeframe e numero di contatti sono parametri distinti. La rottura di una trendline è un evento geometrico, non da sola inversione strutturale.

Le pp.103–110 iniziano il rapporto supporti/resistenze-volume. Defendi distingue livelli statici e dinamici e propone scenari differenti in base a volume in salita/discesa e reazione al livello. Tuttavia interpreta spesso volume elevato come nuovi long/short e volume ridotto come chiusure di posizioni: tali identità e motivazioni non sono deducibili dal volume aggregato. Registrare volume relativo, feed, unità, venue, sessione, comparabilità e relazione con range/close; mantenere le spiegazioni su apertura/chiusura posizioni come ipotesi. Il volume può indicare partecipazione/attività, non da solo il lato netto o l'intento.

### 20.2 Nison — PDF pp.86–105

Le pp.87–89 approfondiscono Inverted Hammer: geometria simile a Shooting Star, ma label bullish solo nel contesto successivo a un downtrend; Nison richiede verifica nella sessione seguente (open sopra il body o candela bianca con prezzi più alti). La motivazione proposta include possibile short covering, ma il pattern non osserva direttamente le posizioni short né dimostra la causalità. Separare pattern candidate, confirmation e outcome.

Le pp.90–98 introducono Harami e Harami Cross. Harami: body relativamente piccolo contenuto nel precedente body lungo; le shadows possono estendersi fuori dal body precedente. Non equivale all'Inside Day, che confronta high/low completi. Nison lo descrive soprattutto come freno/pausa del trend, non necessariamente inversione: può produrre congestione e il trend può riprendere. Harami Cross sostituisce il secondo piccolo body con un doji; Nison lo considera più rilevante, ma riconosce soggettività nella definizione di “small”. L'eventuale breakout oltre il range/estremi è conferma separata.

Le pp.99–104 trattano Tweezers Tops/Bottoms: due o più candele con massimi/minimi corrispondenti, su sessioni vicine o consecutive. La tolleranza per “matching” deve essere espressa in tick/percentuale/volatilità e la granularità temporale dichiarata. Nison li considera generalmente non decisivi da soli, più significativi dopo movimenti estesi o con altre configurazioni; gli esempi mostrano sovrapposizioni con Harami, Hammer, Engulfing, Piercing e S/R. Queste sovrapposizioni devono essere dependency-linked, non sommate come segnali indipendenti. La rilevanza di un retest varia anche con timeframe (daily vs weekly/monthly).

Le pp.105 iniziano Belt-Hold Lines: bullish belt hold apre vicino al minimo e sale; bearish apre vicino al massimo e scende. La label dipende dal contesto di prezzo alto/basso e dalla geometria open-to-extreme; proseguire la review oltre p.105 nella tranche successiva.

### 20.3 Villahermosa Chaves — PDF pp.91–110

Le pp.91–100 sviluppano Preliminary Stop, Preliminary Support (PS) e Preliminary Supply (PSY). La fonte descrive PS/PSY come primo tentativo di arrestare il trend e precisa che può manifestarsi come più barre con range stretto e volume costante, o singola barra con volume elevato/wick; non richiede necessariamente una barra climatica. I primi tentativi sono potenziali e la label definitiva viene confermata solo quando la sequenza di Phase A si completa. La distinzione tra “potential PS” e PS confermato è importante: l'evento deve avere status lifecycle, non un'etichetta retroattiva senza timestamp.

Le pp.101–110 trattano Climax, Selling Climax (SC) e Buying Climax (BC). Il climax può manifestarsi con range ampio/volume elevato, più barre con volume elevato e costante, oppure wick e partecipazione; la conferma dipende dalla reazione automatica e dal Secondary Test successivi. L'autore ammette anche “exhaustion” con volume normale/basso e propone un'etichetta funzionale alternativa, osservando la differenza rispetto alla definizione originale. Il sistema deve quindi distinguere climax candidate, climax confirmed e exhaustion hypothesis, preservando la variante tassonomica. Un climax non è automaticamente il minimo/massimo finale: possono seguire ulteriori test in Phase B o Spring/UTAD in Phase C.

La fonte attribuisce il flusso di controparte e il climax a professional traders e weak/strong hands. Tali attribuzioni restano SOURCE_CLAIM/HYPOTHESIS; volume e wick non identificano chi abbia comprato/venduto, inventory, stop execution o motivazione. Inoltre l'autore riconosce che PS/PSY può essere assente o combinarsi funzionalmente col climax e invita a non forzare lo schema.

### 20.4 Implicazioni architetturali aggiuntive

1. Heikin Ashi deve mantenere lineage ricorsiva, formula/versione e raw OHLC; mai usare prezzi HA come fill o livelli eseguibili.
2. Trendline e swing devono avere anchor, pivot confirmation time, fitting rule, tolleranza e lifecycle; break non equivale a trend reversal.
3. Static/dynamic S/R sono zone/reference con origine e timeframe; il volume è una dimensione separata e non rivela da solo nuove aperture, chiusure o aggressor identity.
4. Harami non è Inside Day; Harami Cross, Tweezers e Belt-Hold hanno definizioni e contesti versionati. La coincidenza con altri pattern/SR non crea automaticamente evidenza indipendente.
5. Pattern Wyckoff hanno stati candidate/potential/confirmed e timestamp di conferma; PS/PSY/SC/BC possono mancare, sovrapporsi o essere reinterpretati come exhaustion secondo una variante dichiarata.
6. La conferma di Phase A richiede sequenza e test successivi; climax candidate non è automaticamente terminal high/low.
7. Tutte le interpretazioni su professional participation, strong/weak hands e stop-driven liquidity restano claim attribuiti o ipotesi, salvo misure indipendenti.

## 21. Stato aggiornato della review

- Defendi: PDF pp.2–110/477 lette nelle tranche documentate; ancora incompleta.
- Nison: PDF pp.1–105/316 lette nelle tranche documentate; ancora incompleta.
- Villahermosa/Wyckoff: PDF pp.2–110/248 lette nelle tranche documentate; ancora incompleta.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 22. Changelog

- 2026-11-23: quinta tranche page-level; Defendi pp.91–110, Nison pp.86–105, Villahermosa/Wyckoff pp.91–110. Aggiunte regole su Heikin Ashi ricorsivo, trendline/SR/volume, Harami/Tweezers/Belt-Hold e lifecycle Wyckoff PS/PSY/SC/BC.


## 23. Sesta tranche page-level — Defendi, Nison e Wyckoff (23 novembre 2026)

### 23.1 Defendi — PDF pp.111–130

Le pp.111–115 completano gli scenari volume-price sui test di supporto e la costruzione dei canali. La fonte associa variazioni di volume a ipotesi su pressione, chiusura short, nuove posizioni long e assorbimento; tali attribuzioni non sono osservabili dal solo volume aggregato. Gli scenari vanno codificati come combinazioni misurabili di direzione/range/volume relativo e risposta al livello, lasciando le motivazioni come ipotesi. I canali derivano da trendline primaria e return line parallela; entrambe necessitano di anchor/pivot, fitting e revisione versionati.

Le pp.116–124 descrivono strategie trend-following sui ritracciamenti verso i bordi del canale, rottura della trendline principale, accelerazione oltre return line e proiezione del target pari all'ampiezza del canale. Sono ipotesi operative della fonte, non regole da assumere valide: breakout, acceleration e target devono essere eventi distinti, con parametri, invalidazione e test OOS. Un target geometrico non è un prezzo atteso certo.

Le pp.124–127 spiegano breakout statici come possibile accelerazione dovuta a stop di posizioni contrarie e ingresso trend-following. È una narrativa plausibile ma non deducibile dal solo superamento del livello: senza order-level/account positioning non si conoscono stop, inventory o partecipanti. Rilevare separatamente boundary breach, close beyond, displacement, range/volume response, follow-through e retest. La causal story su stop-loss/short squeeze resta SOURCE_CLAIM/HYPOTHESIS.

Le pp.127–130 descrivono pullback e role reversal: supporto ceduto che può diventare resistenza e resistenza superata che può diventare supporto. Il sistema deve conservare l'identità del reference originario e creare un nuovo stato/lifecycle (broken, retest candidate, role-reversed confirmed, invalidated), non cancellare o riscrivere la storia del livello. Il retest non è obbligatorio né garantito.

### 23.2 Nison — PDF pp.106–125

Le pp.106–108 completano Belt-Hold: lunghezza del body, rarità/recenza e close oltre il livello della candela precedente sono considerati dalla fonte per valutare la configurazione. Codificare open-near-extreme, body/range, shadow, contesto e follow-through come feature distinte; la forza attribuita dall'autore è da verificare.

Le pp.109–112 introducono Upside-Gap Two Crows e Mat-Hold. La prima è una configurazione di reversal in uptrend con gap fra real bodies e due candele nere; la seconda è una variante di continuazione che richiede una successiva candela di conferma secondo le condizioni descritte. Sono pattern rari e la definizione deve preservare la distinzione body-gap vs session-gap, numero di barre e condizione di conferma.

Le pp.112–113 descrivono Three Black Crows: tre candele ribassiste consecutive, close vicino ai minimi e aperture entro il real body precedente; la fonte la contestualizza dopo un advance maturo o a prezzi elevati. La variante Identical Three Crows è più restrittiva e rara. Misurare le geometrie e il contesto senza assumere un esito futuro.

Le pp.114–117 descrivono Counterattack Lines: candele opposte con close uguale o quasi uguale, precedute da apertura fortemente nella direzione del trend e successivo ritorno al close precedente. La fonte le considera meno forti di Piercing/Dark Cloud perché non penetrano altrettanto nel body precedente. Il testo esplicita un punto cruciale: un reversal indicator può segnalare la fine del trend precedente senza produrre inversione direzionale; può seguire una fase laterale.

Le pp.118–123 iniziano Three Mountains/Three Rivers e Three Buddha/inverted Three Buddha, analoghi rispettivamente a triple top/bottom e head-and-shoulders. L'autore riconosce definizioni differenti: tre tentativi di nuovi massimi/minimi oppure test ripetuti di una stessa fascia. La conferma dei Three Rivers richiede close sopra i picchi intermedi. La pluralità di definizioni va conservata in profili versionati, non risolta con una singola geometria universale. Non assumere che il numero tre abbia significato statistico intrinseco.

### 23.3 Villahermosa Chaves — PDF pp.111–130

Le pp.111–116 completano Automatic Rally (AR) e Automatic Reaction (AR nel contesto distributivo; mantenere namespace non ambiguo, ad esempio AUTOMATIC_RALLY vs AUTOMATIC_REACTION). La fonte considera l'ampiezza della reazione rispetto ai movimenti precedenti, progressiva contrazione di range e volume, e il punto finale della reazione per delimitare il range: Automatic Rally definisce il limite alto dopo Selling Climax, Automatic Reaction il limite basso dopo Buying Climax. Non sono regole meccaniche: l'autore ammette giudizio e assenza di soglie fisse. La reazione può aiutare a riconoscere retrospettivamente il climax autentico e il change of character; il timestamp di conferma va conservato.

Le pp.117–120 descrivono AR e Automatic Reaction e propongono spiegazioni quali exhaustion of supply/demand, short/long covering e ingresso di nuovi partecipanti. Sono ipotesi causali dell'autore, non facts osservabili da OHLCV. Il motore deve registrare prezzo, range, volume normalizzato e sequenza; non inferire posizioni chiuse o nuove posizioni senza dati di inventory/flow indipendenti.

Le pp.121–125 trattano Secondary Test (ST), quarto evento e conclusione della Phase A. La fonte privilegia contrazione di range e volume rispetto al climax, ma non impone necessariamente che il test resti oltre l'estremo del climax. La posizione del test all'interno del range fornisce contesto, non classificazione definitiva. Una volta iniziata Phase B, ulteriori test possono verificarsi su entrambi gli estremi; finché il range non rompe, accumulation/distribution può rimanere ambigua. Il sistema deve poter etichettare ST in Phase B senza forzare UA/UT/SOW/mSOW prima della conferma direzionale.

Le pp.126–130 descrivono test sul bordo superiore/inferiore, UA/UT, ST as SOW/mSOW e test generici. La stessa azione può ricevere label diverse in base all'ipotesi di accumulation/reaccumulation vs distribution/redistribution, ma l'autore riconosce che l'etichetta corretta si conosce solo dopo la risoluzione del range. Il sistema deve distinguere action geometry da event classification, conservare l'ipotesi corrente e permettere UNKNOWN/AMBIGUOUS. Il test dopo Spring/Upthrust (Phase C) e il test dopo breakout (Phase D) sono contesti diversi e non vanno confusi.

### 23.4 Implicazioni architetturali aggiuntive

1. Canali: trendline primaria e return line devono essere oggetti geometrici distinti, con anchor, parallel offset, timeframe, fitting rule, lifecycle e invalidazione.
2. Breakout: separare breach, close acceptance, displacement, follow-through, acceleration e pullback. Non inferire stop cascade o short squeeze senza dati diretti.
3. Role reversal: conservare reference lineage e stati storici; un livello rotto può diventare candidato a ruolo opposto solo dopo retest/risposta, non automaticamente.
4. Candlestick patterns: Belt-Hold, Upside-Gap Two Crows, Mat-Hold, Three Black Crows, Counterattack, Three Mountains/Rivers e Buddha hanno profili definitori versionati e dipendenze condivise con gli stessi OHLC/swing.
5. Tre montagne/fiumi: consentire definizioni alternative (three pushes vs repeated tests), senza attribuire valore intrinseco al numero tre.
6. Wyckoff AR/Automatic Reaction hanno namespace distinti; misura della reazione e contrazione range/volume sono feature, non regole meccaniche universali.
7. ST Phase A e test Phase B/C/D hanno contesto e funzione distinti. Prima della risoluzione del range mantenere label ambigue e ipotesi concorrenti.
8. Tutte le narrazioni su covering, professional traders, absorption e inventory restano claim/ipotesi senza flussi o posizionamento osservabili.

## 24. Stato aggiornato della review

- Defendi: PDF pp.2–130/477 lette nelle tranche documentate; ancora incompleta.
- Nison: PDF pp.1–125/316 lette nelle tranche documentate; ancora incompleta.
- Villahermosa/Wyckoff: PDF pp.2–130/248 lette nelle tranche documentate; ancora incompleta.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 25. Changelog

- 2026-11-23: sesta tranche page-level; Defendi pp.111–130, Nison pp.106–125, Villahermosa/Wyckoff pp.111–130. Aggiunti breakout/pullback/role reversal, pattern Nison di reversal/continuation e sequenza Wyckoff AR/AR/ST/Phase B.


## 26. Settima tranche page-level — Defendi, Nison e Wyckoff (23 novembre 2026)

### 26.1 Defendi — PDF pp.131–150

Le pp.131–136 distinguono gap e lap: gap-up/down richiede separazione fra range giornalieri consecutivi (high/low precedente vs low/high corrente), mentre lap descrive la distanza fra close precedente e open successivo senza necessariamente lasciare un vuoto fra gli estremi delle sessioni. Defendi distingue breakaway, runaway e exhaustion gap. Queste categorie dipendono dal contesto e dall'evoluzione successiva, non solo dalla barra di apertura: un exhaustion gap è in parte una classificazione ex post. La nozione di gap deve includere strumento, venue, session template, calendario, corporate actions (per azioni), continuous vs session trading, overnight, timezone e feed. Nei mercati 24/5/24/7 o CFD sintetici il gap daily può essere artefatto del boundary scelto; distinguere session gap, discontinuity del feed e true no-trade interval.

Le pp.137–143 introducono figure grafiche di continuazione/inversione e Head & Shoulders. La variante bottom usa due spalle e una testa, neckline fra i massimi intermedi, higher low della spalla destra e successivo break della neckline; la variante top è speculare. La fonte associa volumi a punti specifici e propone target pari alla distanza testa-neckline proiettata dal breakout. Per il sistema: pattern candidate richiede swing/pivot identificati e ordinati, neckline (orizzontale o inclinata) con metodo di fitting, tolerance, timeframe e confirmation time. Break della neckline, break dello swing intermedio e nuova sequenza di swing sono eventi distinti. Target è projection, non forecast certo. Le interpretazioni di accumulo/distribuzione e posizioni degli operatori sono ipotesi.

Le pp.144–146 descrivono Cup & Handle, con rounded cup, handle, higher low e breakout sopra il bordo/resistenza della tazza. La geometria è sensibile alla durata, profondità, simmetria e tolleranza; la fonte non stabilisce parametri universali. La label deve essere source-specific e i parametri sottoposti a sensitivity analysis. La conferma è il breakout, non la semplice forma arrotondata.

Le pp.147–150 introducono doppi/tripli massimi/minimi: estremi approssimativamente coincidenti, reazione intermedia e completamento solo con superamento/rottura del livello intermedio (neckline). Le tolleranze di uguaglianza degli estremi devono essere definite in tick, percentuale o volatilità normalizzata e non devono essere scelte dopo aver visto il risultato.

### 26.2 Nison — PDF pp.126–145

Questa tranche prosegue le formazioni di continuazione del capitolo 7. Le finestre (windows/gaps) sono trattate come pattern di continuazione e supporto/resistenza: la direzione del gap è bullish/bearish nel contesto descritto, ma il gap non va confuso con un imbalance ICT/FVG o con un vuoto di liquidità intraday. Nison discute rising/falling windows e loro funzione durante il trend; le successive finestre possono agire come supporto/resistenza. La review va considerata page-level testuale e non visual audit delle figure.

Le pagine lette includono inoltre Gapping Side-by-side White Lines in uptrend/downtrend e altre configurazioni di continuazione. Le definizioni dipendono da colore, gap tra corpi, apertura/chiusura e direzione del trend. La stessa geometria in un trend diverso può avere lettura diversa. Conservare definizione, contesto, gap-type, session calendar e conferma separati; non generalizzare le etichette giapponesi a gap di strumenti senza sessione comparabile.

### 26.3 Villahermosa Chaves — PDF pp.131–150

Le pp.131–133 completano test di trend, No Demand/No Supply e distinguono il test generico VSA dal Secondary Test Wyckoff: l'azione può essere simile (contrazione range/volume) ma la funzione strutturale è diversa. No Demand/No Supply richiede definizioni specifiche di candela, volume e confronto con le barre precedenti; i confronti “due barre precedenti” sono convenzioni source-specific e vanno versionati, non assunti universali.

Le pp.134–142 introducono Shaking/Shakeout e i criteri per potenziale Spring/UTAD. L'autore afferma che lo shake avviene dopo stop del trend e costruzione di una causa/Phase B; descrive un break dell'area di liquidità che rientra nel range e distingue forme a una candela, più candele o struttura minore multi-timeframe. Il sistema deve distinguere penetration, reclaim, durata fuori range, displacement e microstructure response. La classificazione Spring/UTAD richiede, secondo la definizione rigorosa dell'autore, che lo shake origin(i) il successivo breakout direzionale del range; una wick che rientra senza successiva risoluzione non basta. Questa è una definizione source-specific e non deve essere fusa con ogni sweep ICT/SMC o stop run.

L'autore propone narrative di grandi operatori che assorbono ordini, espellono breakout traders e accumulano posizioni. Sono SOURCE_CLAIM/HYPOTHESIS: il matching di un ordine non rivela l'identità o il motivo delle controparti. Il fatto che ogni trade abbia buyer e seller non dimostra che un gruppo specifico stia assorbendo un altro.

Le pp.143–149 distinguono Spring/Terminal Shakeout, tre intensità e Ordinary Shakeout. La classificazione dipende da profondità, volume e range: Terminal Shakeout è più profondo/volume elevato; Spring moderato; Spring #3 è lieve, con volume e range in diminuzione. L'autore richiede test successivo per alcune varianti, mentre Spring #3 è eccezione; il test di qualità è caratterizzato da contrazione range/volume e tenuta sopra il livello del Spring. L'Ordinary Shakeout avviene durante reaccumulation in uptrend, non nella struttura classica di accumulazione post-downtrend: location e prior trend sono quindi parte della definizione.

Le pp.150 iniziano Upthrust After Distribution (UTAD), definito come shock rialzista in Phase C di distribution/redistribution. La classificazione dipende dal contesto di distribuzione precedente e dall'esito successivo; non basta un massimo marginale o una wick sopra il range.

### 26.4 Implicazioni architetturali aggiuntive

1. Gap engine: separare session gap, lap, overnight discontinuity, feed gap e FVG/imbalance intraday; ogni gap richiede calendario/session boundary e source provenance.
2. Gap class (breakaway/runaway/exhaustion) è una hypothesis classification che richiede contesto e outcome successivo; non label determinata da singola candela.
3. Head & Shoulders, Cup & Handle e double/triple tops/bottoms richiedono swing graph, neckline/threshold fitting, tolerance versionata, completion event e target projection separata.
4. Nison windows e Gapping Side-by-side sono pattern di continuazione source-specific; non equivalgono automaticamente a ICT FVG o a liquidità non eseguita.
5. VSA No Demand/No Supply e Wyckoff Secondary Test condividono alcune feature ma non la funzione metodologica; mantenere method namespace e context.
6. Spring/UTAD non sono sinonimi di wick sweep: distinguere shake candidate, reclaim, test e successivo range breakout; applicare la definizione scelta e conservarne la fonte.
7. Ordinary Shakeout richiede contesto reaccumulation/uptrend; non classificarlo come Spring classico post-downtrend.
8. Volume, wick e trade matching non identificano professional actors, stop orders o inventory.

## 27. Stato aggiornato della review

- Defendi: PDF pp.2–150/477 lette nelle tranche documentate; ancora incompleta.
- Nison: PDF pp.1–145/316 lette nelle tranche documentate; ancora incompleta.
- Villahermosa/Wyckoff: PDF pp.2–150/248 lette nelle tranche documentate; ancora incompleta.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 28. Changelog

- 2026-11-23: settima tranche page-level; Defendi pp.131–150, Nison pp.126–145, Villahermosa/Wyckoff pp.131–150. Aggiunti gap/lap, H&S/Cup&Handle/doppi-tripli, windows Nison, VSA tests e Shakeout/Spring/UTAD.


## 29. Ottava tranche page-level — Defendi, Nison e Wyckoff (23 novembre 2026)

### 29.1 Defendi — PDF pp.151–170

Le pp.151–157 completano doppi/tripli minimi e massimi. La fonte descrive una sequenza di perfezionamento: primo estremo, reazione intermedia, secondo test, rottura di trendline/neckline, eventuale pullback e role reversal. La figura è completata dalla rottura del livello intermedio, non dal semplice doppio test. I volumi e gli oscillatori sono attributi contestuali; i target sono proiezioni geometriche. Il sistema deve registrare swing, tolleranza tra estremi, distanza/durata della reazione, neckline e completion event senza fissare a posteriori i parametri.

Le pp.158–163 introducono Diamond Top, Three Peaks and Dome House e spike top/bottom. Diamond combina espansione e successiva contrazione del range/volatilità prima della rottura; Three Peaks and Dome House è una struttura complessa e fortemente discrezionale (28 punti nella versione didattica citata); spike descrive reversal rapido e ampio, talvolta associato a news. Le spiegazioni su panic selling, short squeeze, liquidazioni e notizie sono ipotesi causali, non inferibili dal solo shape. Il pattern Three Peaks and Dome House va classificato come bassa formalizzabilità finché non si definiscono punti, tolleranze, ordine e invalidazione.

Le pp.163–164 presentano Taylor Cycle e Three Drives. La “regola del tre” è una famiglia di ipotesi/analogie, non una periodicità da assumere; Three Drives usa swing e proporzioni prezzo-tempo, talvolta Fibonacci e divergenze. Richiede anchors confermati, rapporto fra drive, tempo, tolleranze e test robusti contro alternative casuali.

Le pp.165–170 iniziano triangoli e wedge. Triangoli simmetrici/ascendenti/discendenti sono costruiti da trendline convergenti o da un lato piatto; la fonte suggerisce contrazione di range/volatilità e spesso volume, breakout verso circa 2/3 dell'apice. Non adottare 2/3 come legge: è un'euristica da testare. La direzione del breakout non è garantita dal trend precedente; volumi contrari al trend durante la compressione possono essere un warning, non prova di inversione. Wedge è un triangolo irregolare con pendenze differenti e durata potenzialmente più lunga; le soglie di convergenza e durata devono essere esplicite.

### 29.2 Nison — PDF pp.146–165

Le pagine proseguono la trattazione delle windows e delle continuation formations, con enfasi sul contesto di trend e sul comportamento dei gap. Una window (gap) può fungere da supporto/resistenza secondo la direzione, ma la sua persistenza e il suo significato dipendono da sessione e mercato. Le figure di Gapping Side-by-side White Lines distinguono trend ascendente/discendente e la disposizione dei corpi rispetto alla window. Per il sistema, la semantica resta distinta da FVG/imbalance intraday e da un liquidity void: sono definizioni grafiche di barre/sessioni.

La parte finale della tranche entra nel capitolo sui Doji: doji dopo una lunga candela bianca e dopo un advance esteso viene presentato da Nison come possibile avvertimento che il trend rialzista stia terminando; gli esempi mostrano anche passaggio da uptrend a congestione, non necessariamente reversal. Long-legged Doji e Rickshaw Man sono varianti geometriche con shadows estese. La forma deve essere misurata con body/range e shadows, mentre il contesto (trend antecedente, estensione, conferma successiva) resta campo separato. Non inferire indecisione/controllo come fatto psicologico direttamente osservato.

### 29.3 Villahermosa Chaves — PDF pp.151–170

Le pp.151–153 completano minor UTAD, test post-UTAD, Terminal Upthrust e Ordinary Upthrust. Il test post-UTAD non è obbligatorio, ma se presente deve mostrare minore entusiasmo (range/volume ridotti) e non contraddire il reclaim del livello; un test che resta sopra il massimo UTAD o con volume elevato richiede cautela. Terminal Upthrust può avere penetrazione/volume molto elevati; Ordinary Upthrust si sviluppa durante downtrend senza lunga preparazione. Distinguere questi eventi da wick/sweep generici.

Le pp.154–160 definiscono Breakout e secondo Change of Character: l'autore distingue impulso e successivo pullback, e afferma che il breakout da solo è potenziale, non opportunità; la conferma richiede test. Un breakout può verificarsi anche senza aumento marcato di volume se la liquidità opposta disponibile è ridotta (ipotesi della fonte). Gli indizi includono permanenza fuori range, distanza, espansione range/volume nell'impulso e contrazione nel test. Questi sono criteri source-specific da tradurre in feature misurabili e da validare, non leggi universali.

Le pp.161–166 trattano SOS, mSOS, SOS Bar, SOW, mSOW e SOW Bar. SOS/SOW maggiori richiedono rottura del range e origine in Phase C; le versioni minori non rompono la struttura. Le barre SOS/SOW sono descritte tramite range ampio, close vicino all'estremo e volume in aumento (o gap), ma non dimostrano acquisti/vendite istituzionali. La label di evento maggiore deve attendere struttura e conferma; la singola barra è soltanto feature/trigger candidato.

Le pp.167–170 introducono Confirmation (evento 7): breakout rimane potential finché il test non conferma; bullish JAC/SOS è seguito da LPS/BUEC, bearish SOW/FTI da LPSY. Il test dovrebbe essere correttivo, stretto e con volume/range inferiori all'impulso; se rientra nel range o presenta forte volume/range contrario, l'ipotesi di breakout perde supporto e può trattarsi di shake. La conferma è un evento distinto e temporalmente successivo: non retrodatare l'informazione né usare il test futuro per segnali ex ante.

### 29.4 Implicazioni architetturali aggiuntive

1. Double/triple top-bottom: completamento solo su break del livello intermedio/neckline; test ripetuti non sono reversal confermato.
2. Diamond, Three Peaks/Dome House, spike e Three Drives hanno formalizzabilità diversa; attribuire confidence di definizione, non forza predittiva arbitraria.
3. Triangoli/wedge: convergenza, anchors, durata, volatility compression, apex e breakout sono misure separate; 2/3 dell'apice è euristica source-specific.
4. Nison windows restano gap di sessione/barre, non FVG o liquidity void per definizione; doji dopo advance può precedere congestione e richiede follow-through per qualificare l'esito.
5. Wyckoff breakout/SOS/SOW maggiori richiedono break strutturale; minor SOS/SOW non rompono il range. Le singole SOS/SOW bars non dimostrano institutional flow.
6. Confirmation test è un evento futuro rispetto al breakout; conservare event time e knowledge/availability time per evitare look-ahead.
7. Un breakout senza volume eccezionale non è automaticamente invalido; la spiegazione “poca offerta/domanda residua” resta ipotesi se non osserviamo il book/flow.

## 30. Stato aggiornato della review

- Defendi: PDF pp.2–170/477 lette nelle tranche documentate; ancora incompleta.
- Nison: PDF pp.1–165/316 lette nelle tranche documentate; ancora incompleta.
- Villahermosa/Wyckoff: PDF pp.2–170/248 lette nelle tranche documentate; ancora incompleta.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 31. Changelog

- 2026-11-23: ottava tranche page-level; Defendi pp.151–170, Nison pp.146–165, Villahermosa/Wyckoff pp.151–170. Aggiunti double/triple, diamond/spike/three drives, triangoli/wedge, doji/window e Wyckoff breakout/confirmation.


## 32. Nona tranche page-level — Defendi, Nison e Wyckoff (23 novembre 2026)

### 32.1 Defendi — PDF pp.171–190

Le pp.171–176 completano flag, pennant e rettangoli. Flag/pennant sono pause dopo un impulso; rettangolo è range delimitato da due reference orizzontali. La fonte propone contrazione di volatilità e volume durante la pausa, con breakout nella direzione del trend precedente; aumento di volume dentro il range può suggerire accumulazione/distribuzione. Queste sono ipotesi da testare: volume basso non prova profit-taking o controllo di una parte; volume alto non prova accumulation/distribution. Separare impulso antecedente, geometria della pausa, range/volatility contraction, volume relativo, breakout e outcome.

Le pp.177–180 introducono oscillatori: overbought/oversold e divergenze. La fonte avverte che in trend forti l'oscillatore può restare in zona estrema mentre il prezzo continua; divergenza è warning e non inversione. L'inversione deve essere confermata dal prezzo con struttura di swing coerente. Per la MIE, ogni divergenza deve dichiarare algoritmo, input price, lookback, smoothing, pivot pairing, tolerance e timestamp di conferma; non contare RSI/MACD/Stochastic correlati come voti indipendenti senza misurare dipendenza.

Le pp.181–185 introducono Momentum/ROC, differenza assoluta e variazioni percentuali rispetto al prezzo di n periodi prima. Linea di equilibrio diversa secondo formula (0 o 100); appiattimento/crossing sono eventi distinti. L'interpretazione della fonte associa momentum a pressione/controllo dei compratori o venditori, ma un oscillatore derivato dal prezzo non misura direttamente aggressor flow o inventory. Divergenze e crossing sono trasformazioni dello stesso price series e devono appartenere a dependency group comune.

Le pp.186–190 introducono medie mobili semplici, ponderate ed esponenziali. SMA attribuisce peso uguale; WMA enfatizza dati recenti con pesi espliciti; EMA usa coefficiente 2/(n+1) e dipende dal valore precedente/seed. Conservare formula, input, period, timeframe, sessione, seed/warm-up e handling dati mancanti. Le medie mobili sono filtri/trasformazioni del prezzo, non nuove fonti di evidenza indipendenti. Non confrontare valori su timeframe o session template differenti senza mapping.

### 32.2 Nison — PDF pp.166–185

La tranche prosegue la sezione sui Doji e sul loro contesto, includendo Long-legged Doji/Rickshaw Man e letture dopo candele ampie. Nison considera un doji dopo una lunga candela bianca o un advance prolungato un possibile segnale di perdita di equilibrio, ma gli esempi comprendono congestione e prosecuzione prima di una conferma. Conservare geometria e contesto separati; la candela successiva e la struttura successiva sono eventi distinti. Le interpretazioni psicologiche dell'autore non sono misure dirette del posizionamento.

Nota di copertura: l'estrazione page-level della tranche è stata parzialmente troncata dal limite di output; non attribuire a queste pagine una review esaustiva di ogni figura o sottoparagrafo. Riprendere il testo mancante nella prossima tranche prima di considerare il capitolo coperto.

### 32.3 Villahermosa Chaves — PDF pp.171–190

Le pp.171–177 affrontano trigger d'ingresso, LPS e LPSY. L'autore riconosce esplicitamente la soggettività dell'approccio discrezionale e suggerisce di quantificare il trigger (pattern di barre, soglie, medie mobili, POC/VAH/VAL/VWAP, delta). Questa indicazione supporta il passaggio da narrative a feature misurabili, ma l'aggiunta di variabili non garantisce edge. Il documento ricorda data quality, spread/commissioni/swap, slippage, latency e ottimizzazione nel backtest. LPS può essere dopo Spring, dentro il range o dopo breakout; LPSY ha analoghe varianti in distribuzione. La stessa sigla quindi richiede subtype e contesto.

Le pp.178–183 definiscono le cinque fasi: A arresto trend, B costruzione causa, C test/shake, D trend dentro range e breakout/confirmation, E trend fuori range. Phase A raccoglie PS/PSY, climax, reaction e secondary test; Phase B include test ripetuti ai due estremi. La durata relativa B>A/C è proposta come guideline, non vincolo rigido; V-turn e strutture rapide sono eccezioni. Il router deve classificare la fase con evidenze sequenziali e poter restare incerto.

Le pp.184–185 descrivono Phase C come shake e test, Spring/Shakeout o UTAD. L'autore ammette shake che non raggiungono gli estremi del range e propone label minor/funzionali; ciò va mantenuto come variante della sua tassonomia, non confuso con la definizione più rigorosa discussa nelle pp.142–150. Le definizioni alternative devono essere versionate e la scelta del profilo metodologico dichiarata.

Le pp.186–188 definiscono Phase D con breakout e confirmation. Il breakout può fallire o trasformarsi in nuovo shake; occorre attendere il test. Il mercato può incontrare resistenza sul Creek/Ice, ritracciare dentro il range o tentare nuovamente. Non assumere un solo percorso deterministico.

Le pp.189–190 definiscono Phase E dopo conferma: trend fuori dal range, successione di impulsi e reazioni, SOS/SOW e LPS/LPSY. Il passaggio a Phase E dipende dalla conferma, non dal primo spike oltre il range. Le affermazioni su “absolute control” e professionisti posizionati sono narrative dell'autore, non fatti ricavabili dai soli prezzi.

### 32.4 Implicazioni architetturali aggiuntive

1. Flag/pennant/rectangle: separare impulso, pausa, volatilità/volume, breakout e successivo outcome; nessuna lettura automatica di profit-taking/accumulation.
2. Oscillatori: overbought/oversold non sono reversal; divergenza è warning. Conferma price structure è evento separato.
3. Momentum, ROC, RSI, MACD e medie mobili sono derivazioni del prezzo; dependency graph obbligatorio per evitare doppio conteggio.
4. SMA/WMA/EMA richiedono formula, input, timeframe/session, seed, warm-up e missing-data policy.
5. LPS/LPSY devono avere subtype (post-shake, in-range, post-breakout) e fase; non sono un singolo pattern generico.
6. Fasi A–E sono stati sequenziali, ma la durata non è rigida e le transizioni possono essere ambigue o fallire.
7. Esistono varianti source-specific per Spring/UTAD minor vs strict; non fondere definizioni incompatibili.
8. Phase D breakout non equivale a Phase E; il test di conferma è causalmente e temporalmente successivo.
9. Feature aggiuntive (VWAP, Profile, delta, MA, candle trigger) non dimostrano edge per accumulo di complessità; servono ablation e out-of-sample.

## 33. Stato aggiornato della review

- Defendi: PDF pp.2–190/477 lette nelle tranche documentate; ancora incompleta.
- Nison: PDF pp.1–185/316 lette nelle tranche documentate, ma pp.166–185 da completare per estrazione troncata; ancora incompleta.
- Villahermosa/Wyckoff: PDF pp.2–190/248 lette nelle tranche documentate; ancora incompleta.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 34. Changelog

- 2026-11-23: nona tranche page-level; Defendi pp.171–190, Nison pp.166–185 (estrazione parziale), Villahermosa/Wyckoff pp.171–190. Aggiunti pattern continuation, oscillatori/momentum/MA e fasi A–E/LPS/LPSY.


## 35. Decima tranche — Defendi pp.191–210, Nison pp.166–185, Villahermosa/Wyckoff pp.191–210

### 35.1 Defendi — PDF pp.191–210

Le pp.191–197 completano il confronto tra medie mobili: direzione e pendenza della media, relazione tra media veloce/lenta, distanza e convergenza, incrocio prezzo-media e funzione di supporto/resistenza dinamica o trailing stop. La fonte raccomanda conferma in chiusura e avverte implicitamente contro l'uso isolato del cambio di direzione. Per la MIE questi sono eventi distinti: slope/flattening, fast-slow ordering, crossover, close cross e retest; non condensarli in un unico segnale. Il fascio di medie (es. Guppy) descrive più orizzonti ma non moltiplica le fonti informative: tutte le linee derivano dalla stessa serie prezzi e vanno collegate nel dependency graph.

Le pp.198–200 esplicitano la relazione ciclica tra prezzo, momentum e medie: il momentum può girare prima del prezzo, mentre le medie reagiscono con ritardo. Questa è una descrizione interpretativa della dinamica, non garanzia predittiva. Il capitolo introduce RSI e la formula RSI = 100 − 100/(1+RS), dove RS confronta guadagni e perdite medi su una finestra. Prima di comparare implementazioni RSI occorre precisare metodo di smoothing (Wilder/RMA o variante), periodo, input, warm-up e trattamento dei casi senza perdite/guadagni.

Le pp.201–207 trattano periodo RSI, soglie convenzionali 70/30 e divergenze. L'autore avverte esplicitamente che in trend direzionali forti l'RSI può restare overbought/oversold e che tali condizioni non autorizzano da sole short/long contrarian. In range può aiutare a contestualizzare gli estremi; le divergenze sono segnali di possibile perdita di momentum, non prova di inversione. I pivot del prezzo e dell'oscillatore devono essere accoppiati con regole causali e timestamp di conferma, evitando pivot repaint/look-ahead.

Le pp.208–210 introducono MACD: Differential Line = EMA(12) − EMA(26); Signal Line = EMA(9) della Differential Line. La fonte interpreta il rapporto/crossover e l'allargamento/restringimento delle linee come trend/momentum. Specificare parametri, EMA seed, input, timeframe e sessione; MACD, RSI, momentum e MA condividono la stessa sorgente price-based. L'istogramma, se adottato, va formalizzato separatamente come MACD − Signal e non trattato come evidenza indipendente.

### 35.2 Nison — PDF pp.166–185 (revisione correttiva completata)

La rilettura in chunk più piccoli ha recuperato il testo delle pp.166–185: la precedente nota di estrazione parziale è superata per il testo estratto, pur restando non eseguita la visual review sistematica delle figure.

Le pp.166–175 completano il capitolo Doji: Long-legged Doji/Rickshaw Man, High-wave, Gravestone Doji, Doji come supporto/resistenza e Tri-star. Nison attribuisce maggiore peso al contesto dopo un rally e alla conferma/cluster con altri elementi (es. trendline, tweezer, harami); gravestone è una variante specifica del Doji, distinta dallo Shooting Star per la geometria del real body. I livelli generati da Doji sono zone candidate da sottoporre a lifecycle e retest, non livelli istituzionali osservati.

Le pp.176–180 raccolgono esempi combinati e l'autore dichiara che l'interpretazione dei pattern è soggettiva, con linee non ideali e varianti che possono essere lette diversamente. È un caveat metodologico importante: la MIE deve conservare definizione rigorosa, varianti permissive e confidence separati, senza retro-etichettare pattern a posteriori.

Le pp.182–185 introducono la “Rule of Multiple Technical Techniques”: Nison sostiene che la convergenza di più tecniche nella stessa area possa rafforzare una previsione, mostrando un esempio di zona oro 425–433 ricavata da Fibonacci retracement, measured move di doppio minimo, precedente massimo e conteggio Elliott. La fonte include anche una soglia di invalidazione esplicita (close oltre 433). La MIE deve acquisire l'aspetto utile — reference zone, rationale indipendenti, target e invalidation ex-ante — ma non assumere che quattro label costituiscano quattro prove statisticamente indipendenti: Fibonacci, pattern, Elliott e swing possono condividere anchors e dati. Registrare dependency groups, overlap e incremental value; la confluence è un'ipotesi da testare, non un moltiplicatore di probabilità.

### 35.3 Villahermosa Chaves — PDF pp.191–210

Le pp.191–197 presentano la gerarchia decisionale dell'autore: context (struttura più ampia e ciò che precede), structures (lettura supply/demand nel range) e trading areas. Il principio di operare in favore della struttura maggiore è una regola metodologica source-specific, da formalizzare come bias contestuale e non come divieto universale di controtrend. Le trading areas sono descritte come zone di attrazione della liquidità/counterparty per l'apertura e la chiusura di posizioni. La spiegazione secondo cui grandi operatori debbano portare il prezzo verso tali aree per liquidare inventory è una causal narrative dell'autore: non è dimostrata dal solo chart e richiederebbe dati su ordini, inventory e flussi.

Le pp.198–201 classificano le opportunità per Phase C, D ed E. In Phase C l'entry sullo shake offre potenziale R:R maggiore ma minore maturità strutturale; l'autore preferisce cautela su shake ad alto volume e un test successivo con range/volume in contrazione. L'entry LPS/LPSY può essere riconosciuta solo ex-post dopo la rottura, quindi non è sempre operabile in tempo reale. In Phase D distingue movimento interno al range, test e conferma; non confondere il punto di ingresso ottimale teorico con un evento osservabile senza ritardo.

Le pp.202–207 dettagliano entry Phase D ed E: significant SOS/SOW bar, minor structures, minor shakes, test del breakout, trend fuori range e ordinary shakeout/upthrust. La classificazione dipende dalla posizione rispetto alla struttura maggiore; la stessa geometria può avere significato diverso secondo la fase. La fase E può offrire maggiore conferma ma minore potenziale residuo. Non assumere che una barra SOS/SOW dimostri “professional interest” o identifichi chi ha negoziato.

Le pp.208–210 definiscono una significant bar con range relativamente ampio rispetto alle barre precedenti, volume elevato rispetto al range, close nella metà superiore/inferiore coerente con la direzione e close oltre un precedente livello di resistenza/supporto. L'autore interpreta tali condizioni come intent e presenza istituzionale. Per il sistema, le componenti vanno rese misurabili separatamente: range percentile/ATR, volume relativo con feed e sessione dichiarati, close location value, breach/close oltre reference, e follow-through successivo. “Intent” e “institutional presence” restano inferenze non osservate; non usare questa label come ground truth. Se si aggregano due barre per costruire una significant bar, dichiarare aggregazione, timeframe e timestamp di disponibilità.

### 35.4 Nuove regole e implicazioni per la MIE

1. Distinguere slope/flattening, fast-vs-slow ordering, crossover, close cross e retest delle medie; tutte le MA del medesimo feed appartengono a una famiglia derivata.
2. RSI richiede formula/smoothing, period, input, warm-up, soglie versionate e pivot pairing causale. Overbought/oversold e divergence non sono trigger di inversione autonomi.
3. MACD(12,26,9) è una configurazione source-specific; dichiarare EMA seed e formula di signal/histogram. RSI/MACD/ROC/MA non sono conferme indipendenti se derivano dagli stessi prezzi.
4. Candlestick Doji e cluster possono generare reference zones candidate; zone, lifecycle, retest e conferma restano entità distinte.
5. La “multiple techniques confluence” va corretta per dipendenza tra swing anchors, price series e trasformazioni; misurare contributo incrementale tramite ablation e OOS.
6. Wyckoff context/structure/trading area è una lente metodologica, non una causal explanation degli attori. Le fasi determinano il significato contestuale degli eventi.
7. Significant bar va scomposta in feature osservabili e soglie versionate; institutional intent/identity non sono inferibili automaticamente.
8. Entry Phase C/D/E deve conservare trade-off tra maturità della struttura, rischio di invalidazione e reward residuo; non convertire le preferenze dell'autore in probabilità senza test.

## 36. Stato cumulativo della review dopo la decima tranche

- Defendi: PDF pp.2–210/477 lette nelle tranche documentate; review incompleta.
- Nison: PDF pp.1–185/316 lette; la rilettura pp.166–185 ha recuperato il testo precedentemente troncato. Review ancora incompleta.
- Villahermosa/Wyckoff: PDF pp.2–210/248 lette; review incompleta.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 37. Changelog

- 2026-11-23: decima tranche page-level; Defendi pp.191–210, Nison pp.166–185 (rilettura correttiva completa), Villahermosa/Wyckoff pp.191–210. Aggiunti RSI/MACD/medie, confluence anti-double-counting, Doji/tri-star e framework context/structure/trading areas/significant bar.


## 38. Undicesima tranche — Defendi pp.211–220, Nison pp.186–195, Villahermosa/Wyckoff pp.211–220

### 38.1 Defendi — PDF pp.211–220

Le pp.211–216 completano gli usi del MACD: crossover Differential/Signal, divergenze, istogramma come differenza tra le due linee e sequenza divergenza → crossover → conferma della struttura prezzo. Questi passaggi vanno rappresentati come eventi distinti e temporalmente ordinati; la divergenza non è conferma, il crossover non è automaticamente inversione e la successiva struttura di massimi/minimi crescenti o decrescenti è un outcome separato. L'istogramma è una trasformazione delle stesse linee MACD, non un terzo indicatore indipendente.

Le pp..217–220 descrivono il comportamento ciclico del MACD, il ritorno sopra/sotto la linea zero e l'allargamento della distanza tra linee come conferme del trend. La narrativa dell'autore su compratori/venditori che assumono il controllo è un'interpretazione derivata dal prezzo, non aggressor flow o identità dei partecipanti. Va mantenuta la distinzione tra feature osservate (valori, slope, cross, distanza) e interpretazione.

### 38.2 Nison — PDF pp.186–195

Le pp.186–187 espongono la regola “the market is never wrong”: non anticipare il trend imponendo una view, adattare la posizione al comportamento effettivo e usare regole disciplinate. È una raccomandazione metodologica, non una prova che trend following sia superiore in ogni regime. Nison elenca inoltre regole su support/resistance, stop, opzioni, intraday, adattamento al mercato e reazione ai fondamentali; ciascuna richiede definizione operativa e test separato.

Le pp.188–194 approfondiscono la confluenza di pattern candlestick nella stessa area, con esempi di più segnali nella medesima fascia, retest, conversione supporto/resistenza e finestre/gap. Una singola candela può generare più label (ad esempio shooting star + harami + failure su un massimo): non sono tre osservazioni indipendenti. La MIE deve collegare label multiple alla stessa barra, allo stesso swing e alla stessa area reference; misurare il contributo incrementale della combinazione contro i componenti singoli.

La p.195 introduce l'uso delle trendline con candlestick e S/R. La trendline ascendente è costruita collegando reaction lows, quella discendente reaction highs; l'autore attribuisce importanza a numero di test, volume ai test e durata della linea. Tali variabili devono essere conservate separatamente, con algoritmo di anchor fitting e tolerance versionati. Il volume ai test deve essere normalizzato per sessione/ora e feed; il numero di tocchi non equivale automaticamente a forza o ordini resting.

### 38.3 Villahermosa Chaves — PDF pp.211–220

Le pp.211–213 completano la logica di reversal tramite rottura dell'ultima significant bar che rappresenta il controllo corrente: un significant bar opposto deve chiudere oltre l'estremo della barra precedente (sotto il low per reversal ribassista, sopra l'high per reversal rialzista). Per la MIE si tratta di un trigger source-specific da scomporre in reference bar, estremi, close breach, range/volume relativi e conferma successiva. Non equivale da solo a un regime reversal definitivo.

Le pp.212–214 affrontano position management e sizing: pianificare entry, stop e target prima dell'ingresso; dimensionare la posizione in funzione della distanza entry-stop e del budget di rischio. L'autore suggerisce un rischio massimo dell'1% e un rapporto R:R positivo. Questi valori sono raccomandazioni dell'autore, non parametri universali né default da importare nel Risk Engine. Il sistema dovrà calcolare il rischio monetario usando tick value, contract multiplier, currency conversion, commissioni, spread, slippage e gap risk reali del simbolo/feed; il sizing deve appartenere al Risk Engine deterministico e rispettare limiti configurati separatamente.

Le pp.215–216 descrivono trigger d'ingresso con significant bar e distinguono market, stop e limit orders. L'autore insiste sulla quantificazione del trigger e sul backtesting per confrontare le varianti. La tassonomia di ordine va precisata per venue/broker: “stop” e “limit” non descrivono da soli aggressività/esecuzione garantita; market order non garantisce prezzo, limit order non garantisce fill. Nessuna di queste pagine autorizza l'invio ordini nella fase documentale.

Le pp.217–220 dettagliano stop per shake, shake test, minor structure e breakout test, con invalidazione oltre l'estremo della struttura o della barra significativa. Viene introdotto il trailing stop. Per la MIE lo stop deve derivare dall'invalidation condition ex-ante, mentre la distanza è input del position sizing. Distinguere scenario invalidation, protective stop effettivamente accettato dal broker e rischio residuo in caso di gap/disconnessione. Il trailing stop è una policy di gestione distinta, con update frequency, monotonicity, trigger source e rischio di modifica/latency da specificare.

### 38.4 Nuove regole e implicazioni per la MIE

1. MACD line cross, zero-line cross, divergence, histogram change e price-structure confirmation sono eventi distinti; l'istogramma è derivato dalle linee MACD.
2. Più pattern sulla stessa candela/swing/area non costituiscono prove indipendenti; mantenere lineage e dependency groups.
3. Trendline richiede anchor selection, fit/tolerance, timeframe, test lifecycle e volume normalization; touch count non è un proxy diretto di resting liquidity.
4. La regola “market is never wrong” è una filosofia source-specific, da valutare per regime e non trasformare in dogma.
5. Risk percentage suggerita dall'autore (1%) e R:R positivo non sono default universali. Risk Engine usa configurazione esplicita e dati reali di contratto/costi.
6. Entry order, protective stop, target, invalidation e trailing policy sono oggetti distinti. La scelta market/stop/limit dipende da execution semantics e broker capability.
7. Il backtest deve includere fill probability, slippage, spread, commissioni, latency, gap e ordini non eseguiti; il solo R:R teorico non rappresenta l'aspettativa netta.

## 39. Stato cumulativo della review dopo l'undicesima tranche

- Defendi: PDF pp.2–220/477 lette nelle tranche documentate; review incompleta.
- Nison: PDF pp.1–195/316 lette; review incompleta.
- Villahermosa/Wyckoff: PDF pp.2–220/248 lette; review incompleta.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 40. Changelog

- 2026-11-23: undicesima tranche page-level; Defendi pp.211–220, Nison pp.186–195, Villahermosa/Wyckoff pp.211–220. Aggiunti MACD histogram/crossover, confluence candlestick e trendline, reversal significant-bar, position sizing, order semantics e stop/trailing policies.


## 41. Dodicesima tranche — Defendi pp.221–230, Nison pp.196–205, Villahermosa/Wyckoff pp.221–230

### 41.1 Defendi — PDF pp.221–230

Le pp.221–224 introducono lo Stochastic Oscillator, basato sulla posizione del close rispetto al massimo/minimo del lookback. La fonte descrive %K(5) = 100 × (C − L5)/(H5 − L5) e %D(3) come rapporto tra somme dei numeratori e denominatori delle ultime tre osservazioni; la formulazione va conservata esattamente come claim della fonte e confrontata con le convenzioni standard delle implementazioni (non correggerla implicitamente). Fast e Slow Stochastic hanno smoothing differenti: il contratto deve specificare lookback, smoothing di %K, periodo e formula di %D, input e gestione del denominatore nullo/missing data.

La fonte utilizza livelli 80/20, cross %K/%D e divergenze. Sono soglie e trigger source-specific, non confini universali. Le pp.225–228 esplicitano il rischio di segnali prematuri: in trend forti l'oscillatore può restare in estremo e i cross contrari possono indurre uscite anticipate o trade controtrend. L'autore propone di contestualizzare il segnale con direzione primaria (es. MACD), pullback e ripresa del prezzo. Questa combinazione è una strategia candidata da formalizzare, non prova che la confluenza migliori il risultato. MACD, RSI e Stochastic sono trasformazioni della stessa serie OHLC e non tre fonti indipendenti.

La p.230 avvia le Bollinger Bands e il tema della contrazione/espansione della volatilità dopo range stretti. La sola premessa introduttiva non basta a definire ancora squeeze, breakout o bande: proseguire nelle pagine successive prima di formalizzare parametri e regole.

### 41.2 Nison — PDF pp.196–205

Le pp.196–198 completano l'uso di candlestick con trendline e supporti/resistenze. Nison mostra linee di supporto/resistenza testate in più occasioni, candlestick di conferma e stop collocati oltre i minimi/massimi dei pattern o la trendline. I casi includono anche resistenze formate da più pattern e fallimenti di rally vicino alla stessa linea. Le geometrie e i livelli devono avere origine, anchor, tolerance e lifecycle espliciti; il pattern che coincide con la linea è un evento congiunto, non una conferma indipendente se entrambi dipendono dagli stessi prezzi.

Le pp.199–200 sono dedicate ai protective stops: collocazione al momento dell'ingresso, uscita se l'azione del prezzo contraddice o non conferma l'ipotesi e preservazione del capitale. È un principio di disciplina, ma la collocazione tecnica dello stop e la sua esecuzione effettiva sono diverse: gap, slippage, liquidità, broker e ordine condizionato possono produrre perdite superiori al livello nominale. Non assumere fill al prezzo di stop.

Le pp.201–203 descrivono trendline non standard: upward-sloping resistance line e downward-sloping support line, usate come aree di reazione/avviso. Una trendline può essere costruita su massimi crescenti o minimi decrescenti e non va limitata alle sole due geometrie più comuni. Le pagine introducono quindi springs e upthrusts in mercati laterali, attribuendoli alla tradizione Wyckoff. L'autore indica che i mercati trascorrono molto tempo in congestione, ma la percentuale del 70% è un'affermazione riportata, non un parametro universale.

Le pp.204–205 definiscono l'upthrust come penetrazione di una resistenza che non riesce a mantenersi e rientra sotto il vecchio massimo; lo spring è la penetrazione di un supporto seguita dal recupero sopra il vecchio minimo. L'autore propone target verso il lato opposto del trading range e stop oltre l'estremo della falsa rottura. Queste sono definizioni source-specific: distinguere penetration, close/reclaim, tempo fuori range, retest e follow-through; una wick isolata non basta. Il target opposto è una proiezione metodologica e va testato con fill/costi e condizioni di invalidazione. Non equiparare automaticamente questi pattern alla tassonomia Wyckoff stretta, ICT liquidity sweep o CRT.

### 41.3 Villahermosa Chaves — PDF pp.221–230

Le pp.221–223 trattano take-profit: possibile esaurimento/climax, completamento Phase A e segnali di arresto della struttura precedente. Sono trigger di riduzione/uscita proposti dall'autore; il successivo trend può riprendere nella direzione precedente, per cui l'uscita non prova un reversal. La regola temporale che richiede alla nuova struttura di svilupparsi sul timeframe in cui era stata identificata la precedente deve essere formalizzata come vincolo metodologico e non applicata senza definire timeframe e sincronizzazione.

Le pp.224–226 definiscono liquidity zones come precedenti swing high/low, estremi di eventi Wyckoff, livelli di Volume Profile (VPOC, HVN/LVN, VAH/VAL) e VWAP session/weekly/monthly. La fonte afferma che nei livelli di liquidità ci sono sempre molti ordini in attesa e che VPOC/VWAP hanno magnetismo o pending orders istituzionali: queste affermazioni non sono dimostrate dai dati aggregati del grafico. Un precedente massimo/minimo è un riferimento di prezzo; non rivela quantità, lato, tipo o persistenza degli ordini. Un VPOC misura volume storico eseguito per prezzo secondo un feed/algoritmo, non resting orders. VWAP è benchmark medio ponderato per volume e può essere usato per execution/analisi, ma non prova ordini pendenti o difesa istituzionale.

La stessa fonte riconosce che i livelli vanno aggiornati quando il mercato crea nuovi swing e che session, range e composite profile sono oggetti distinti. La MIE deve pertanto conservare profile type, session/calendar, feed, venue, price binning, volume type, timezone, calculation window e version; separare VPOC storico, naked VPOC, POC corrente, VWAP ancorato e VWAP di sessione. Non trasferire automaticamente livelli da futures centralizzati a CFD/spot o tra strumenti correlati.

Le pp.227–230 avviano i case studies e dichiarano che strutture reali non sono copie identiche degli schemi teorici; l'autore raccomanda dati di volume da mercato centralizzato. L'esempio S&P 500 illustra reaccumulation, climax/exhaustion, Phase A–E, test, minor/major SOS, LPS e interpretazione del breakout Phase E con volume in calo. Il calo del volume è interpretato dall'autore come possibile assenza di supply, ma non dimostra da solo assenza di venditori o domanda istituzionale: è un'ipotesi da testare con feed, order flow e contesto.

### 41.4 Nuove regole e implicazioni per la MIE

1. Stochastic Fast/Slow richiede formula completa, lookback, smoothing, soglie versionate, input, zero-range/missing-data policy. Conservare eventuali discrepanze tra formula stampata e implementazioni standard come source claim da riconciliare.
2. Overbought/oversold e cross %K/%D non sono inversioni automatiche; nei trend forti possono produrre segnali controtrend prematuri.
3. RSI/MACD/Stochastic/MA condividono la stessa sorgente OHLC; confluence e ablation devono tenere conto della dipendenza.
4. Bollinger Bands: non formalizzare squeeze/breakout finché non sono state lette le pagine successive e fissate formula, deviazione standard, finestra e input.
5. Trendline include geometrie non standard; trendline + candlestick + S/R sulla stessa area vanno trattati come evento composto con lineage, non tre conferme indipendenti.
6. Spring/Upthrust di Nison sono definizioni source-specific; distinguere dal Wyckoff strict e dalle tassonomie ICT/CRT. Penetration/reclaim/acceptance/retest restano eventi separati.
7. Precedenti swing high/low non sono ordini osservati. VPOC non è resting liquidity; VWAP non dimostra pending orders o difesa istituzionale.
8. Profile/VWAP data contract deve specificare feed, venue, session, volume type, window, binning, anchor, timezone e algorithm version; i livelli non sono trasferibili automaticamente tra CFD, spot e futures.
9. Take-profit basato su climax/Phase A o liquidity zones è una policy candidata, non regola universale. Uscita, riduzione, target e reversal classification sono stati distinti.
10. I case studies illustrano la metodologia ma non forniscono prova statistica; l'interpretazione di volume decrescente come assenza di supply è ipotesi da falsificare.

## 42. Stato cumulativo della review dopo la dodicesima tranche

- Defendi: PDF pp.2–230/477 lette nelle tranche documentate; review incompleta.
- Nison: PDF pp.1–205/316 lette; review incompleta.
- Villahermosa/Wyckoff: PDF pp.2–230/248 lette; review incompleta.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 43. Changelog

- 2026-11-23: dodicesima tranche page-level; Defendi pp.221–230, Nison pp.196–205, Villahermosa/Wyckoff pp.221–230. Aggiunti Stochastic Fast/Slow, trendline non standard, stop, Spring/Upthrust, take-profit, liquidity zones, Volume Profile/VPOC/VWAP e case-study caveats.


## 44. Tredicesima tranche — Defendi pp.231–240, Nison pp.206–215, Villahermosa/Wyckoff pp.231–240

### 44.1 Defendi — PDF pp.231–240

Le pp.231–236 completano le Bollinger Bands: media centrale (solitamente SMA 20) e bande a ±2 deviazioni standard; la fonte associa la compressione a bassa volatilità e possibile successiva accelerazione, e il contatto/“camminata” sulla banda esterna a trend direzionale. La MIE deve dichiarare media, finestra, deviazione (population/sample), moltiplicatore, input, timeframe e warm-up. Bandwidth e %B sono derivazioni delle stesse bande, non nuove fonti. “Squeeze anticipa breakout” è un'ipotesi condizionata da regime e orizzonte, non una previsione direzionale; la banda esterna può essere raggiunta e seguita da continuazione, non è automaticamente overbought/oversold.

La p.235 attribuisce l'accelerazione dopo compressione anche alla chiusura forzata degli short/long. Questa causalità non è osservabile da Bollinger Bands o OHLC: per affermare short squeeze/long liquidation servono dati di positioning, OI, liquidazioni o flussi; in assenza va classificata come ipotesi narrativa.

Le pp.236–240 introducono Directional Movement / DMI, con +DM/−DM, +DI/−DI e ADX. L'ADX è presentato come forza del trend senza direzione; +DI/−DI forniscono orientamento direzionale. La soglia 22 e i periodi 14 sono convenzioni dell'autore, non universali. Le regole di crossover richiedono anche ADX sopra soglia e crescente; il testo mostra soglie operative non perfettamente uniformi (22 per il caso long, 20 per lo short), quindi la MIE deve preservare la discrepanza e non normalizzare automaticamente. Formalizzare l'algoritmo esatto Wilder (true range, directional movement, smoothing, DX/ADX), seed e warm-up; evitare di trattare ADX e DI come indipendenti, perché condividono il medesimo calcolo.

### 44.2 Nison — PDF pp.206–215

Le pp.206–210 completano esempi di Spring/Upthrust con candlestick e introducono la metafora delle “scouting parties”: tentativi intraday oltre un livello, close che non riesce a mantenersi fuori e successivo rientro nel range. Nison descrive il close sopra resistenza per più giorni come “beachhead” e il mantenimento del livello come condizione di controllo. È una descrizione didattica del comportamento prezzo, non prova che grandi trader/commercial accounts/local abbiano effettivamente inviato ordini per sondare il mercato. Registrare solo penetration, close, durata fuori range, reclaim, retest e follow-through; l'identità/intenzione degli attori resta UNKNOWN senza dati diretti.

Le pp.211–215 trattano il Change of Polarity Principle: vecchia resistenza può diventare supporto e vecchio supporto può diventare resistenza. Nison attribuisce la potency al numero di test e al volume/open interest associato. La spiegazione comportamentale è che operatori entrati su un livello possono aggiungere, rientrare o uscire in pareggio quando il prezzo ritorna; è un'ipotesi plausibile sul comportamento aggregato, non prova delle posizioni individuali. La MIE deve mantenere livello originale, direzione, break event, close acceptance, retest, response e lifecycle. Volume e OI sono feature distinte: OI non è volume e non rivela direzione; confronti richiedono contratto, sessione e fonte coerenti. Il livello non deve essere invertito retroattivamente solo perché viene superato: la conversione è un nuovo stato che richiede evidenza successiva.

### 44.3 Villahermosa Chaves — PDF pp.231–240

Le pp.231–234 presentano casi GBP/USD ed EUR/USD. Il testo usa volume, Weis Waves e Volume Profile per interpretare exhaustion, absorption, loss of momentum, VPOC come supporto/resistenza e minor structures dentro quelle maggiori. Queste sono letture source-specific: il sistema deve registrare le misure sottostanti (volume relativo, wave direction/magnitude, VPOC e interazione, swing structure) separatamente dall'interpretazione di absorption o institutional buying/selling. Un VPOC che coincide con un pivot non dimostra ordini resting.

Le pp.235–236, caso Bitcoin, sono particolarmente importanti per la gestione dell'ambiguità: l'autore ammette che un test in Phase B potrebbe anche essere interpretato come Spring Phase C; la scelta dipende dal successivo sviluppo della struttura minore e dall'evento di breakout. La classificazione di Phase C può dunque restare incerta in tempo reale e deve essere versionata come ipotesi, con successiva risoluzione; non imporre label univoche anticipatamente. In Phase E, un nuovo momentum prezzo con volume inferiore viene letto come possibile perdita di partecipazione, ma l'autore precisa che non implica inversione immediata e che il contesto accumulativo maggiore continua a favorire il bias long fino a una struttura distributiva comparabile. È un esempio di gerarchia timeframe/regime e di cautela nel confondere warning con reversal.

Le pp.237–238, caso Inditex, combinano Buying Climax, Automatic Reaction, Weis Waves/CHoCH, UTAD, VPOC, gap e LPSY. Le attribuzioni di assenza di interesse, urgenza di uscire o aggressività dei venditori sono interpretazioni; il gap richiede session calendar e feed appropriato, e non va confuso con FVG intraday.

Le pp.239–240, caso Google, mostrano distribuzione → trend ribassista → accumulazione → trend rialzista e strutture minori inserite nel contesto maggiore. L'esempio sostiene il principio gerarchico ma non dimostra che i pattern siano replicabili o predittivi. Il sistema deve mantenere relazione parent/child tra range e sotto-strutture, timeframe, origine dei pivot e timestamp delle conferme; le letture minor/major restano candidate finché non si verifica l'esito.

### 44.4 Nuove regole e implicazioni per la MIE

1. Bollinger Bands: parametri completi (MA, lookback, std convention, multiplier, input, timeframe, warm-up); Bandwidth/%B sono trasformazioni derivate. Squeeze non fornisce direzione e non prova squeeze/liquidation di posizioni.
2. DMI/ADX: specificare Wilder smoothing, +DM/−DM, TR, DI, DX, ADX, seed/warm-up. ADX misura forza, non direzione; +DI/−DI direzione derivata. Soglie 20/22 sono source-specific e la discrepanza testuale va conservata.
3. “Scouting party”, “beachhead” e attori che sondano livelli sono narrative Nison; il sistema può rilevare price behavior, non identità/intento senza order-level evidence.
4. Change of polarity è lifecycle del reference: break, acceptance, retest e response; non mutare retroattivamente un livello. Test count, volume e OI restano separati.
5. OI non è volume e non è direzionale; OI/volume devono essere point-in-time, contract/session-specific.
6. Wyckoff Phase B vs C può essere ambiguo; mantenere candidate labels e risolvere con eventi successivi senza look-ahead.
7. Le sotto-strutture Wyckoff devono essere legate a parent structure, timeframe, pivot lineage e conferme; la gerarchia maggiore/minore è un contesto, non un voto indipendente.
8. Volume, Weis Waves, VPOC, gap e momentum price-volume vanno separati da inferenze come absorption, urgency, institutional interest e exhaustion.
9. Gap in case studies deve essere classificato con session calendar e data provenance; non equiparare gap sessionale a FVG.
10. Case studies non sono validazione: le interpretazioni vanno convertite in ipotesi falsificabili e confrontate OOS contro baseline.

## 45. Stato cumulativo della review dopo la tredicesima tranche

- Defendi: PDF pp.2–240/477 lette nelle tranche documentate; review incompleta.
- Nison: PDF pp.1–215/316 lette; review incompleta.
- Villahermosa/Wyckoff: PDF pp.2–240/248 lette; restano 8 pagine finali e review ancora da consolidare.
- Visual review sistematica delle figure: non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 46. Changelog

- 2026-11-23: tredicesima tranche page-level; Defendi pp.231–240, Nison pp.206–215, Villahermosa/Wyckoff pp.231–240. Aggiunti Bollinger Bands, DMI/ADX, Change of Polarity, scouting parties, gerarchia Wyckoff e ambiguità Phase B/C.


## 47. Quattordicesima tranche — Defendi pp.241–250, Nison pp.216–225, Villahermosa/Wyckoff pp.241–248

### 47.1 Defendi — PDF pp.241–250

Le pp.241–242 completano il DMI/ADX: l'autore descrive fasi con ADX sotto 22 come congestione e ADX in salita oltre 22 come possibile avvio di trend, con +DI/−DI a determinare la direzione. In queste pagine il testo aggiunge che i migliori segnali possono arrivare quando ADX è sotto 22 e inizia a salire, in apparente tensione con la regola di conferma sopra 22 esposta prima. La MIE deve conservare i due setup come condizioni distinte da testare, non fonderle in una regola arbitraria.

Le pp.243–248 trattano Parabolic SAR: trend-following con Extreme Point (PE) e Acceleration Factor (AF), formula ricorsiva SAR(next) = SAR(now) + AF × (EP − SAR(now)); valori iniziali 0,02 e massimo 0,20 sono indicazioni dell'autore. I parametri e le regole di reset/EP update, clamp rispetto ai massimi/minimi precedenti e reversal vanno fissati secondo una specifica canonica di implementazione. Il SAR è sempre posizionato long o short, quindi non è un classificatore neutrale di regime; la fonte lo propone soprattutto come trailing stop, non come entry autonomo, e avverte dei falsi segnali in laterale. Per la MIE, segnale SAR, posizione sintetica, stop teorico e ordine protettivo effettivo sono entità diverse.

Le pp.249–250 avviano il capitolo Market Breadth: partecipazione di titoli in rialzo/ribasso, volumi up/down, nuovi massimi/minimi a 52 settimane e quota di titoli sopra/sotto medie mobili. Introduce Advance-Decline Line cumulativa come somma della differenza Advances − Declines. Questo è un cambio di livello informativo: non è derivato solo dal prezzo dell'indice, ma richiede un universo azionario definito, constituent history point-in-time, corporate actions, session calendar e breadth feed. Non è direttamente disponibile per XAUUSD e Nasdaq CFD come singolo strumento; per Nasdaq serve chiarire universo (Nasdaq Composite, Nasdaq-100, exchange-listed, constituents point-in-time) e benchmark associato.

### 47.2 Nison — PDF pp.216–225

Le pp.216–218 completano esempi di Change of Polarity con candlestick e relative note. Il principio rimane source-specific: un livello convertito può essere una fascia e il suo valore dipende da ripetuti test e risposta successiva. Non imporre precisione puntuale se il mercato tratta una zona; definire zone width e price normalization, e mantenere il livello originale e la sua nuova funzione come stati/versioni collegate.

Le pp.219–224 introducono retracement levels con 50%, 38% e 62% (approssimazione di 38,2% e 61,8%), combinati con candlestick di conferma. Nison tratta il 50% come livello popolare e lo collega a più tradizioni; ciò non lo rende rapporto Fibonacci matematico né prova di efficacia. Ogni retracement richiede swing anchors, direzione, metodo di selezione, precisione/tolleranza, rapporto esatto vs arrotondato e timestamp in cui gli anchors sono conoscibili. Le confluence tra Fibonacci, vecchio S/R e candlestick possono condividere gli stessi swing e prezzi: dependency groups e ablation sono obbligatori. La stessa sezione mostra che livelli 50% di movimenti minori possono fallire e che il contesto di swing più ampio può essere più rilevante: la gerarchia multi-swing va conservata senza selezione retrospettiva.

La p.225 apre il capitolo Moving Averages: medie come trend-following e lagging, utili soprattutto in mercati direzionali. La pagina introduce SMA; proseguire la lettura per tipi, segnali e combinazioni. Nessuna regola operativa completa va dedotta dall'introduzione.

### 47.3 Villahermosa Chaves — PDF pp.241–248 (review testuale completata)

Le pp.241–242 presentano l'ultimo case study su AUD/USD M15 e sostengono la fractality della metodologia: strutture analoghe su timeframe diversi, strutture minori dentro campagne maggiori, eventi Phase A–E e lettura di contesto/strutture/trading areas. L'autore stesso riconosce che leggere correttamente in real time è difficile. La trasferibilità multi-timeframe non autorizza a copiare le stesse soglie o a trattare i campioni come indipendenti: stesso mercato, stessi swing e stessa price stream devono mantenere lineage; timeframe diversi sono viste correlate. La pendenza dei range come indicatore di forza/debolezza resta un'interpretazione da formalizzare e testare.

Le pp.243–244 contengono bibliografia: Al Brooks, Anna Coulling, Bruce Fraser, David Weis, Enrique Díaz Valdecantos, Gavin Holmes, Hank Pruden, Wyckoff Analytics e altre fonti. Questi riferimenti costituiscono piste per Source Registry e acquisizione legale, non contenuti già studiati o validati. Priorità di approfondimento dovranno essere assegnate tramite research gap e non per semplice presenza in bibliografia.

Le pp.245–248 contengono acknowledgements, profilo autore e presentazione del successivo *Wyckoff 2.0*, con Volume Profile, Order Flow e trading ecosystem. Non sono una trattazione tecnica completa di quei temi; il testo segnala però una fonte successiva potenzialmente rilevante da ricercare in accesso legale/open access. Non assumere di aver studiato il libro solo perché citato.

### 47.4 Nuove regole e implicazioni per la MIE

1. DMI/ADX: preservare setup alternativi (ADX in aumento sotto soglia vs sopra soglia) come ipotesi separate; non appianare contraddizioni della fonte.
2. Parabolic SAR: formula e parametri, EP/AF update, reset, clamp, reversal e warm-up devono essere specificati; sempre-long/short non equivale a market regime. Separare SAR line, stop teorico e broker protective order.
3. Market Breadth è un dominio di dati cross-sectional, non un indicatore price-only: universo, constituent history, survivorship, corporate actions, sessione e feed sono necessari. Non applicarlo impropriamente a XAUUSD spot/CFD.
4. Advance-Decline Line e breadth divergences sono derivazioni dell'universo di componenti; non confondere Nasdaq-100 con Nasdaq Composite o exchange-wide breadth.
5. Change of Polarity: livelli possono essere zone, non singoli tick; versionare zone width, test, break, acceptance e response.
6. Fibonacci retracement richiede swing anchors causali e versionati; 50% è rapporto convenzionale, non Fibonacci ratio. Confluence S/R + candlestick + Fibonacci non è indipendenza statistica.
7. Multi-timeframe/fractality: collegare gli stessi eventi/swing attraverso viste temporali; non contare timeframe multipli come conferme indipendenti.
8. Bibliografia Wyckoff finale genera research leads, non source evidence già acquisita. *Wyckoff 2.0* resta da acquisire/studiare, senza acquisti o abbonamenti automatici.

## 48. Stato cumulativo della review dopo la quattordicesima tranche

- Defendi: PDF pp.2–250/477 lette nelle tranche documentate; review incompleta.
- Nison: PDF pp.1–225/316 lette; review incompleta.
- Villahermosa/Wyckoff: PDF pp.2–248/248 lette testualmente; review testuale del volume completata. Visual review sistematica delle figure non eseguita; nessuna validazione empirica o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.
- Le letture page-level sono dossier di analisi, non certificazione della completezza di tutte le figure, tabelle e note del volume.

## 49. Changelog

- 2026-11-23: quattordicesima tranche page-level; Defendi pp.241–250, Nison pp.216–225, Villahermosa/Wyckoff pp.241–248. Completata la review testuale del volume Wyckoff; aggiunti Parabolic SAR, Market Breadth, Change of Polarity, retracement e bibliografia/research leads.


## 50. Quindicesima tranche — Defendi pp.251–260, Nison pp.226–235

### 50.1 Defendi — PDF pp.251–260

Le pp.251–254 approfondiscono Advance-Decline Line e Advance-Decline Ratio. La A/D Line è cumulativa: advances meno declines per sessione, ma universi diversi (NYSE, S&P 500, Nasdaq) producono linee diverse e non intercambiabili. Le divergenze tra indice e A/D Line possono indicare breadth deterioration/improvement, ma non anticipano deterministicamente un top/bottom. L'AD Ratio usa una media mobile del rapporto advances/declines: definire denominatore zero, universo, equal weighting, session calendar, constituent history e trattamento di IPO/delistings/sospensioni. Non confondere A/D Line (net issues cumulati) con ratio (rapporto normalizzato).

Le pp.254–258 introducono AD Volume Line, cumulativa della differenza tra volume dei titoli advancing e declining. È un aggregato di volume azionario cross-sectional e non equivale a futures delta, CVD o aggressor flow: dipende dalla definizione di up/down issue, dal mercato e dal volume source. La sua media mobile e i cross sono derivazioni della stessa linea. Per Nasdaq o S&P occorre specificare se il volume è consolidato, venue-specific, share volume o altro; confrontare solo serie coerenti.

Le pp.258–260 introducono New High–New Low: numero di titoli a nuovi massimi meno titoli a nuovi minimi su finestra tipicamente 12 mesi, giornaliera o settimanale. L'indicatore è sensibile alla definizione di lookback, universo, calendario, adjustment, inclusione di titoli nuovi e survivorship. La divergenza rispetto all'indice è una misura di partecipazione/dispersione, non prova di distribuzione/accumulazione istituzionale. Questi indicatori sono applicabili al Nasdaq solo se è chiaro se si parla di Nasdaq exchange breadth, Nasdaq Composite constituents o Nasdaq-100 constituents. Per il trading NQ/Nasdaq 100 la scelta dell'universo deve essere coerente con il benchmark e point-in-time.

### 50.2 Nison — PDF pp.226–235

Le pp.226–229 completano moving averages: SMA, weighted MA e EMA; la WMA usa pesi scelti dall'analista, la EMA incorpora tutte le osservazioni precedenti con pesi esponenzialmente decrescenti. MACD è presentato come differenza tra EMA 12 e 26 e signal EMA 9. Nison elenca prezzo vs MA, MA come support/resistance, envelopes, slope e dual MA systems. Tutte queste feature sono trasformazioni della stessa price series; MACD e MA crossover non sono fonti indipendenti. Definire input price, session/timeframe, warm-up, seed, missing data, smoothing, pesi e gestione dei corporate actions.

Le pp.230–233 descrivono differenza tra due medie mobili, cross (golden/dead cross), divergenza del differenziale e histogram. Un cross è un evento ritardato e non garantisce inversione; la contrazione del differenziale mentre il prezzo sale è un warning sul momentum relativo, non una previsione certa. L'autore precisa che overbought non dovrebbe automaticamente essere shortato: può risolversi lateralmente. Questo rafforza la necessità di distinguere warning, regime, trigger e trade decision.

Le pp.234–235 presentano MACD e candlestick come conferme combinate. La terminologia dell'estrazione presenta ambiguità tra signal line e linea MACD (la descrizione delle linee nel testo va verificata contro figure e formula canonica prima di codificare); non assumere nomenclatura invertita senza visual review. Le conferme candlestick e MACD possono derivare dagli stessi prezzi e sono quindi dipendenti.

### 50.3 Nuove regole e implicazioni per la MIE

1. Market Breadth richiede universi separati e point-in-time: NYSE, S&P 500, Nasdaq exchange, Nasdaq Composite e Nasdaq-100 non sono sinonimi.
2. A/D Line, A/D Ratio, A/D Volume Line e New High–New Low misurano dimensioni diverse; non combinarli in un unico score senza validazione.
3. A/D Volume Line non è CVD/delta di un singolo future: è aggregato cross-sectional di volume per advancing/declining issues.
4. Breadth divergence è warning di partecipazione, non prova di accumulazione/distribuzione istituzionale né top/bottom certo.
5. Market breadth su NQ va legato esplicitamente all'universo Nasdaq-100 o a un altro benchmark dichiarato; conservare constituent history e survivorship control.
6. MA/SMA/WMA/EMA/MACD/differential/histogram/cross condividono la stessa price series; lineage e ablation obbligatori.
7. Dual MA spread e cross sono eventi derivati, non segnali indipendenti. Overbought/oversold può risolversi lateralmente.
8. Prima di formalizzare MACD da Nison, visual review delle figure e verifica della nomenclatura signal/main line; non propagare un possibile refuso di estrazione.
9. Ogni indicatore richiede input, period, smoothing, seed, warm-up, session, timezone e missing-data policy.

## 51. Stato cumulativo della review dopo la quindicesima tranche

- Defendi: PDF pp.2–260/477 lette nelle tranche documentate; review incompleta.
- Nison: PDF pp.1–235/316 lette; review incompleta.
- Villahermosa/Wyckoff: PDF pp.2–248/248 lette testualmente; visual review sistematica non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Alias Source ID restano provvisori fino alla riconciliazione con docs/33.

## 52. Changelog

- 2026-11-23: quindicesima tranche page-level; Defendi pp.251–260, Nison pp.226–235. Aggiunti A/D Line, A/D Ratio, A/D Volume Line, New High–New Low, moving averages, MACD/differential e dipendenze.


## 53. Sedicesima tranche — Defendi pp.261–270, Nison pp.236–245

### 53.1 Defendi — PDF pp.261–270

Le pp.261–263 completano New High–New Low con medie mobili, serie separate New High/New Low e oscillatore normalizzato rispetto al numero di titoli nell'universo. La formula stampata e la terminologia vanno conservate come source claim; implementazione richiede chiarire se il denominatore è constituent count point-in-time, titoli attivi o altra base. Il testo poi introduce McClellan Oscillator: saldo advances-declines normalizzato per il totale advances+declines, trasformato nella differenza tra EMA 19 e EMA 39. La formula tipografica contiene un refuso/ambiguità testuale, da verificare contro la definizione canonica prima di codificare. I livelli ±70/±100 sono indicati per il contesto NYSE dell'autore, non soglie universali.

Le pp.264–266 descrivono interpretazione McClellan (zero line, trend, divergenze, zone estreme) e Summation Index, somma cumulata del McClellan. Quindi il Summation Index è matematicamente dipendente dal McClellan e dalla medesima breadth stream: non è una conferma indipendente. Le soglie indicate (es. ±1.000/±1.200) dipendono dalla scala, universo e metodologia di calcolo; non trasferire senza normalizzazione e test. Le letture estreme possono accompagnare trend forti e non implicano automaticamente inversione.

Le pp.268–269 introducono Hindenburg Omen: combinazione di nuovi massimi e nuovi minimi a 52 settimane, trend MA 10 settimane, McClellan negativo e condizione relativa New High/New Low. L'autore riporta associazioni storiche e rischio crash, ma il claim di anticipazione dei crash non è una probabilità calibrata né una prova di causalità. È un composite rule set molto sensibile a universo, soglie, finestra, survivorship, look-ahead, frequenza di segnale e base rate degli eventi. Richiede preregistrazione e test out-of-sample su definizione esplicita di crash; includere falsi positivi, lead-time distribution e performance condizionata al regime.

La p.270 introduce TRICK (non TRIN): differenza in tempo reale tra numero di titoli con uptick e downtick, cioè una misura di breadth intraday basata su tick direction. Non confonderla con TRIN/Arms Index, che è un indicatore distinto basato sul rapporto advances/declines e sul rapporto volume advancing/declining. Serve specifica esatta del feed, venue, tick rule, universo e timestamp; un semplice OHLCV o tick volume MT5 non ricostruisce questa metrica.

### 53.2 Nison — PDF pp.236–245

Le pp.236–240 introducono oscillatori e RSI. Nison evidenzia tre ruoli: divergenza, overbought/oversold e momentum; sottolinea che l'uso overbought/oversold è soprattutto contestuale a range e può fallire all'avvio di un trend forte. RSI è calcolato sui close e confronta guadagni/perdite medi; il testo cita periodi 9 e 14 e soglie 70/80 e 30/20, tutte scelte source-specific. Divergenza RSI può essere warning, ma non trigger autonomo; la combinazione con candele condivide la stessa price stream.

Le pp.241–245 descrivono Stochastic: %K confronta close con high-low range della finestra; fast %K, slow %K (MA a 3 periodi) e %D (ulteriore smoothing). I periodi 19/14/21 e soglie/cross sono convenzioni. La definizione precisa di smoothing, ordine dei calcoli e varianti Fast/Slow/Full deve essere versionata: diverse piattaforme non necessariamente usano la stessa implementazione. Divergenza e crossover %K/%D sono trasformazioni della stessa OHLC series e non conferme indipendenti. Nison nota inoltre che su futures valutari con sessioni/gap frequenti alcuni pattern candlestick risultano meno affidabili/meno frequenti: session construction e session gaps cambiano le feature.

L'ultima pagina della tranche avvia Momentum come differenza tra close corrente e close di N periodi prima; non è una nuova fonte dati, ma una trasformazione della price series. La trattazione continua nella tranche successiva.

### 53.3 Nuove regole e implicazioni per la MIE

1. McClellan e Summation Index devono condividere un dependency group; il secondo è cumulazione del primo, non conferma indipendente.
2. New High/Low, McClellan, Summation e Hindenburg Omen richiedono constituent universe point-in-time, corporate actions, delisted constituents, session calendar e denominatore dichiarato.
3. Le soglie storiche NYSE non sono trasferibili a Nasdaq-100 o altri universi senza studio e calibrazione separata.
4. Hindenburg Omen è ipotesi composita di warning, non crash predictor assunto valido; testare base rate, falsi positivi, lead time, stabilità e definizione di crash.
5. TRICK/UpTick-DownTick breadth non è TRIN/Arms Index. Distinguere nome, formula e feed.
6. RSI, Stochastic, %K/%D, momentum e candlestick sono tutti price-derived; non contare la loro confluence come indipendenza statistica.
7. Oscillatori overbought/oversold devono essere condizionati al regime: un trend emergente può restare estremo.
8. Specificare RSI smoothing/seed, Stochastic variant/smoothing, lookback, session, timezone, missing bars e close definition.
9. I gap overnight nei futures FX e la definizione della sessione incidono sulla forma candlestick; non assimilare automaticamente session gap a inefficienza intraday.

## 54. Stato cumulativo dopo la sedicesima tranche

- Defendi: PDF pp.2–270/477 lette nelle tranche documentate; review incompleta.
- Nison: PDF pp.1–245/316 lette; review incompleta.
- Villahermosa/Wyckoff: PDF pp.2–248/248 lette testualmente; visual review sistematica non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Gli ID canonici del corpus utente sono SRC-001…SRC-086 secondo docs/21 e la riconciliazione metadata-only di docs/34; verificare eventuali alias descrittivi solo dove il locator del singolo record resta ambiguo.

## 55. Changelog

- 2026-11-23: sedicesima tranche; Defendi pp.261–270, Nison pp.236–245. Aggiunti McClellan, Summation Index, Hindenburg Omen, TRICK vs TRIN, RSI, Stochastic e Momentum.


## 56. Diciassettesima tranche — Defendi pp.271–280, Nison pp.246–255

### 56.1 Defendi — PDF pp.271–280

Le pp.271–273 completano TRIN/Arms Index: rapporto Advance/Decline diviso per Up/Down Volume ratio. Valori sotto/sopra 1 indicano rispettivamente maggiore volume relativo sui titoli advancing/declining secondo la formula descritta. L'autore cita una media mobile a 10 periodi e soglie 0,90/1,20, ma queste soglie dipendono dall'universo e dalla metodologia; non vanno trasferite come costanti universali. TRIN è un breadth-volume ratio cross-sectional, non order flow aggressor di un singolo strumento.

Le pp.274–278 trattano Total, Equity e Index Put/Call Ratio, come rapporto tra volume put e call. Separare rigorosamente:
- Total Put/Call: universo aggregato definito dal provider;
- Equity Put/Call: opzioni su singole azioni;
- Index Put/Call: opzioni su indici.
Il volume put/call non rivela da solo apertura/chiusura, buyer/seller, trade initiation, delta, strike distribution, expiry, moneyness, spread/complex trades, customer/dealer side o finalità. La lettura “retail specula / istituzionali coprono” è una generalizzazione attribuita all'autore, non osservabile dal solo ratio. Put volume elevato non prova acquisto netto di protezione: può includere vendita put, closing, rolls, spread e market making. Le soglie 0,5, 0,7, 1,0–1,2 sono source-specific e sensibili a composizione, scadenze e mix di prodotto. Medie mobili riducono rumore ma non aggiungono indipendenza informativa.

Le pp.279–280 introducono market breadth basata sulla quota/numero di titoli sopra SMA 20/50/200 e soglie 80–85% / 15–20%. Sono misure cross-sectional di partecipazione e regime, non direttamente applicabili a XAUUSD; per Nasdaq serve un constituent universe point-in-time coerente (es. Nasdaq-100 se si analizza NQ). Le tre breadth line condividono la stessa price history dei componenti e le medie sono trasformazioni correlate; non contarle come tre conferme indipendenti.

### 56.2 Nison — PDF pp.246–255

Le pp.246–248 completano Momentum: differenza tra close corrente e close N periodi prima, zero-line, decelerazione e livelli estremi. La scala dipende da strumento, tick size, periodo e unità; livelli assoluti esemplificati per singoli futures storici non sono trasferibili. La nota distingue RSI (relative strength index) dalla relative strength equity vs benchmark: evitare ambiguità di nomenclatura. L'autore cita session-specific candles Tokyo/US per FX 24h: scelta della sessione modifica open/high/low/close e quindi pattern; registrare session template e timezone.

Le pp.249–251 aprono volume e open interest. Nison descrive volume come misura ausiliaria dell'intensità, ma avverte di ritardi di reporting, spread trading e distorsioni su singoli contract month; opzioni e arbitraggio possono incidere sui volumi futures. I casi candlestick-volume (test a basso volume, engulfing ad alto volume) sono esempi interpretativi source-specific, non regole causali universali.

Le pp.252–253 descrivono On-Balance Volume (OBV): volume aggiunto se close > close precedente, sottratto se close < precedente, invariato in caso di parità (specifica da fissare). OBV è una trasformazione cumulativa di volume e direzione close-to-close; non è aggressor delta, non identifica buyer/seller istituzionali e non osserva accumulazione reale. Divergenze OBV/prezzo sono feature candidate, dipendenti dal medesimo feed OHLCV.

Le pp.253–255 introducono Tick Volume™ come numero di trade per intervallo, non numero di contratti/azioni scambiati. Un conteggio di tick/trade non rivela size, aggressor side, venue coverage o quantità negoziata. È distinto da MT5 “tick volume” in alcuni feed broker, che può rappresentare conteggio di aggiornamenti quote/ticks e non necessariamente eseguiti: il significato va verificato per broker e simbolo. Non equiparare automaticamente trade count, quote update count, contract volume e exchange volume. Esempi di divergenza tra prezzo e tick count non costituiscono prova di pressione buy/sell.

### 56.3 Nuove regole e implicazioni per la MIE

1. TRIN deve essere definito con formula, universo, volume source, sessione e trattamento di zero advances/declines o zero volume. Distinto da TRICK e da futures delta.
2. Put/Call Ratio è volume-based sentiment/flow descriptor, non posizionamento netto né dealer gamma. Servono product taxonomy, exchange/provider, option class, expiry, timestamp, trade condition e revision policy.
3. Non inferire retail vs institutional, hedging vs speculation, buyer vs seller o direzione dal solo put/call volume. Attribuzione richiede dataset con participant/customer classification affidabile, quando disponibile.
4. Total, Equity e Index Put/Call non sono confrontabili senza universo e metodologia omogenei; le soglie storiche sono candidate features da validare, non regole.
5. Breadth sopra SMA20/50/200 richiede constituent membership point-in-time, corporate actions e survivorship control; per NQ preferire universo esplicito Nasdaq-100 se coerente con il target.
6. OBV è cumulative close-direction × volume; non è CVD/delta e non prova accumulazione/distribuzione.
7. Distinguere exchange volume, contract volume, trade count, quote/tick update count e MT5 tick volume specifico del broker.
8. Per futures, verificare timestamp di pubblicazione volume e dati per contract month; spread/roll/option arbitrage possono contaminare il dato.
9. Session template e timezone fanno parte del data contract delle candele, specialmente per FX/futures con sessioni multiple.

## 57. Stato cumulativo dopo la diciassettesima tranche

- Defendi: PDF pp.2–280/477 lette nelle tranche documentate; review incompleta.
- Nison: PDF pp.1–255/316 lette; review incompleta.
- Villahermosa/Wyckoff: PDF pp.2–248/248 lette testualmente; visual review sistematica non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Gli ID canonici del corpus utente sono SRC-001…SRC-086 secondo docs/21 e la riconciliazione metadata-only di docs/34; verificare eventuali alias descrittivi solo dove il locator del singolo record resta ambiguo.

## 58. Changelog

- 2026-11-23: diciassettesima tranche; Defendi pp.271–280, Nison pp.246–255. Aggiunti TRIN, Put/Call taxonomy, breadth sopra medie, Momentum, OBV, volume e tick volume.


## 59. Diciottesima tranche — Defendi pp.281–290, Nison pp.256–265

### 59.1 Defendi — PDF pp.281–290

Le pp.281–284 completano breadth sopra medie e Bullish Percent Index (BPI). Il BPI misura la quota di titoli dell'universo/settore che presentano un segnale bullish secondo Point & Figure. Non è percentuale di titoli semplicemente rialzisti nella sessione: dipende da P&F construction (box size, reversal, scaling, price input) e dal relativo universo. Soglie 70/30 sono euristiche source-specific, non universali. Il BPI è un derivato cross-sectional e P&F-based; necessita constituent history point-in-time e parametri P&F versionati.

Le pp.284–290 trattano VIX/VXN e struttura dei futures VIX. VIX spot è una misura di volatilità implicita derivata da opzioni SPX a circa 30 giorni secondo metodologia Cboe; VXN è legato alle opzioni Nasdaq-100. IV non è previsione direzionale e non equivale a volatilità storica/realized. VIX elevato può associarsi a stress e risk-off, ma l'inversa relazione VIX–equity non è stabile/lineare in tutte le code e regimi. Il rapporto VXV/VIX confronta volatilità implicita a 3 mesi e 1 mese; struttura per scadenza (term structure) contango/backwardation riguarda futures VIX, non semplicemente il rapporto spot IV. VIX spot, VIX futures e prodotti CFD non sono intercambiabili: i futures convergono al valore di settlement alla scadenza, ma nel frattempo riflettono aspettative sul valore futuro dell'indice, carry/term structure e rischio. Un future VIX long non equivale a una posizione short SPX, e roll yield/contango può dominare il risultato di un'esposizione mantenuta. I dettagli di settlement e metodologia sono dipendenti dal contratto e dalla versione delle regole Cboe.

### 59.2 Nison — PDF pp.256–265

Le pp.256–259 completano Open Interest (OI). L'OI è numero di contratti futures aperti/outstanding, contato una volta (non somma long+short), e non misura capitale netto entrato né direzione. Ogni contratto aperto ha un long e uno short; aumento OI segnala creazione netta di contratti, non prova che “nuovi long sono più aggressivi” o “nuovi short controllano”. Il prezzo insieme a OI può generare classificazioni descrittive, ma non identificare chi ha iniziato il trade, posizione dei dealer, motivazione, stop placement o “trapped traders”. OI alto a nuovi massimi non prova stop cascade; la narrazione del cascade in Nison è ipotesi/interpretazione, da separare dal dato osservato. Per futures, OI è pubblicato secondo calendario/contract-specific e può essere aggregato o per scadenza; roll, spreads e calendar spreads vanno gestiti.

Le pp.260–264 introducono Elliott Wave: ciclo cinque onde impulsive e tre correttive, Fibonacci projections/retracements e conteggio soggettivo. Nison riconosce esplicitamente la soggettività dei conteggi prima del completamento dell'onda. La MIE dovrà trattare Elliott come metodologia strutturale con definizioni/versioni, alternative wave counts, invalidation rules, confidence/calibration e timestamp causali. Non scegliere retroattivamente il conteggio che meglio si adatta al futuro; wave labels devono essere point-in-time e revision history conservata. Fibonacci ratios e swing anchors condivisi con altre metodologie devono essere dependency-linked; target teorico non è livello istituzionale osservato.

La p.265 avvia Market Profile®, descrivendo organizzazione in periodi di mezz'ora (TPO) con lettere, e concetti di price/time/volume e price probes. È un'introduzione parziale; la lettura prosegue. Distinguere Market Profile/TPO da Volume Profile e da call auction formale; il testo stesso rinvia a ulteriori strumenti e tipologie non trattati.

### 59.3 Nuove regole e implicazioni per la MIE

1. BPI è P&F-derived breadth, non semplice advancers ratio. Registrare box size, reversal, scaling, input e universo.
2. VIX/VXN spot, IV surface, realized volatility, futures term structure e VIX futures sono oggetti distinti. Non sintetizzarli in un unico “fear index”.
3. VIX/VXN non dà direzione; la relazione con equity è condizionale e può rompersi nelle code.
4. VIX futures hanno basis, term structure e roll yield; non sono equivalenti al VIX spot o a una posizione short sull'indice azionario.
5. OI non è direzionale e non identifica buyer aggressor, dealer inventory, nuovi long/short dominanti, stop o trapped traders.
6. Prezzo+OI produce contesto descrittivo; non trasformare la lettura convenzionale in causal inference senza dati trade-level/participant-side.
7. Elliott Wave è soggetto a conteggi concorrenti e revisione; richiede causal labeling, versioning, invalidation e audit delle revisioni.
8. Fibonacci projections e Elliott possono condividere swing anchors con altri pattern: dependency graph obbligatorio.
9. Market Profile introdotto qui è TPO/time-price; non confonderlo con Volume Profile, order book o asta formale.

## 60. Stato cumulativo dopo la diciottesima tranche

- Defendi: PDF pp.2–290/477 lette nelle tranche documentate; review incompleta.
- Nison: PDF pp.1–265/316 lette; review incompleta.
- Villahermosa/Wyckoff: PDF pp.2–248/248 lette testualmente; visual review sistematica non eseguita.
- Nessuna validazione empirica, backtest o prova di edge.
- Gli ID canonici del corpus utente sono SRC-001…SRC-086 secondo docs/21 e la riconciliazione metadata-only di docs/34; verificare eventuali alias descrittivi solo dove il locator del singolo record resta ambiguo.

## 61. Changelog

- 2026-11-23: diciottesima tranche; Defendi pp.281–290, Nison pp.256–265. Aggiunti BPI/P&F breadth, VIX/VXN e term structure, OI, Elliott Wave e avvio Market Profile.


## 62. Diciannovesima tranche — Defendi pp.291–310, Nison pp.266–275

### 62.1 Defendi — PDF pp.291–310

**VIX, rapporto S&P500/VIX e bande (pp.291–292)**

- Il rapporto S&P500/VIX è presentato dall'autore come indicatore descrittivo del clima di mercato (ottimismo, pessimismo, panic selling e compiacenza), senza soglie fisse di ipercomprato/ipervenduto.
- L'autore descrive un uso contrarian delle Bollinger Bands applicate al VIX, citando soglie storiche/esemplificative (area 17–18 e oltre 30) e distinguendo un superamento moderato della banda superiore da un'accelerazione molto estesa associata a stress.
- Queste soglie e letture sono affermazioni/euristiche source-specific, dipendenti dall'epoca, dalla metodologia VIX, dal regime e dalla finestra di calcolo. Non vanno codificate come regole universali né trasferite direttamente a VXN, volatilità implicita di singoli strumenti o CFD.

**Volume e Open Interest (pp.293–294)**

- Defendi propone una matrice qualitativa a quattro combinazioni: volume alto/basso e OI in aumento/diminuzione, interpretandole come conferma, divergenza o consolidamento.
- La matrice è una tassonomia descrittiva dell'autore, non consente da sola di identificare chi apre/chiude, buyer/seller aggressor, dealer inventory o direzione delle nuove posizioni. Ogni contratto aperto ha entrambe le controparti; l'OI aggregato non attribuisce l'intenzione.
- L'eventuale Herrick Payoff Index è citato come ulteriore indicatore basato su prezzo e OI; la sua definizione esatta, mercato di applicazione e formula devono essere verificati prima di formalizzare una feature.
- Separare volume exchange/contract, volume opzioni, tick volume broker e numero di aggiornamenti quote. Allineare scadenza, sessione, roll e timestamp di pubblicazione dell'OI.

**COT Report (pp.295–300)**

- La fonte descrive il COT settimanale, le categorie Commercial, Non-Commercial e Non-Reportable, le posizioni long/short, le variazioni settimanali, il net positioning e il COT Index normalizzato tra minimo e massimo storici.
- La spiegazione di Commercial come hedger/contrarian, Non-Commercial come trend follower e Non-Reportable come retail direzionale è una semplificazione interpretativa dell'autore. Non costituisce identificazione certa della motivazione o del singolo partecipante.
- COT va acquisito per report type e mercato corretti, distinguendo Legacy, Disaggregated e TFF; futures-only da futures-and-options combined; report date/as-of date da release timestamp; gross long, gross short, spreading, net, %OI e trader count. Le categorie sono classificazioni regolamentari/di report, non etichette psicologiche universali.
- Il COT Index dipende dalla finestra storica scelta, dal tipo di report, dalla categoria e dalla serie utilizzata. Va versionato e non interpretato come probabilità o trigger intraday.
- La fonte riporta esempi storici numerici e grafici: conservarli come case study storici, non come dati correnti né come prova di edge.

**Short Interest (pp.300–303)**

- Short Interest è riferito a titoli azionari/ETF con dati di short positions pubblicati secondo specifiche regole e frequenze; non è una misura equivalente di short positioning su futures, CFD o FX OTC.
- Il rapporto con il volume medio giornaliero (days-to-cover) aiuta a contestualizzare la dimensione relativa, ma non garantisce tempi o probabilità di squeeze.
- Uno short squeeze è uno scenario possibile quando il prezzo si muove contro posizioni short e induce coperture; l'aggregato short interest non rivela prezzi di carico, leva, stop, capacità di funding o intenzioni dei partecipanti.
- L'autore stesso segnala che futures, opzioni, ETF short e CFD possono spostare l'esposizione ribassista fuori dal mercato azionario cash: copertura incompleta del rischio direzionale complessivo.

**Margin Debt (pp.304–306)**

- Il Margin Debt misura il credito utilizzato per acquistare titoli azionari nel perimetro statistico della fonte; l'autore descrive un feedback pro-ciclico tra prezzi, collateral, disponibilità di credito e vendite forzate.
- Distinguere stock di credito, variazione del credito, collateral value, margin requirements, funding rates e forced liquidation effettivamente osservata. Una correlazione storica tra Margin Debt e indice non dimostra da sola causalità o timing predittivo.
- Il dato è tipicamente aggregato e con frequenza/ritardo incompatibili con l'uso come trigger intraday. Deve essere un contesto di leva e fragilità finanziaria, non un proxy diretto di flussi istituzionali.

**NAAIM e AAII (pp.307–310)**

- NAAIM Exposure Index: sondaggio settimanale di esposizione dichiarata dai gestori aderenti, con risposte che possono rappresentare esposizioni da short con leva a long con leva; la fonte menziona anche la dispersione/standard deviation delle risposte come misura di divergenza tra partecipanti.
- Le soglie 80/20 e la lettura contrarian sono euristiche dell'autore e devono essere validate su serie storiche point-in-time, con metodologia del sondaggio, copertura, composizione dei rispondenti, timestamp e revisioni.
- AAII: sondaggio settimanale tra associati/investitori individuali con quote bullish, bearish e neutral, variazione settimanale e medie storiche. È sentiment dichiarato, non posizione finanziaria effettiva né flusso eseguito.
- Non aggregare NAAIM, AAII, COT, Put/Call, Short Interest, Margin Debt e social sentiment in un unico sentiment score: universi, partecipanti, frequenze, unità e oggetti misurati sono diversi.
- Le ipotesi contrarian devono essere condizionate al regime e confrontate con trend persistence, squeeze, eventi macro e campioni fuori periodo.

### 62.2 Nison — PDF pp.266–275

**Market Profile / TPO e interazione con candlestick (pp.266–271)**

- Nison descrive periodi di mezz'ora rappresentati da lettere/TPO (Time-Price Opportunities), Initial Balance come prima ora, range extension oltre l'Initial Balance, price probe, extreme e confronto con la value area della sessione precedente.
- Il testo interpreta il tempo trascorso e il volume come componenti della value/acceptance e descrive la distinzione tra initiating buying/selling e responsive buying/selling in relazione alla precedente value area.
- Il capitolo usa esempi storici su bond e cotone per confrontare Market Profile e candlestick: la candela fornisce un warning, mentre il comportamento successivo di value area, volume, range extension e apertura successiva conferma o smentisce la lettura.
- Preservare la distinzione tra TPO/time-at-price e volume-at-price. La descrizione di Nison che associa il 70% del volume alla value area non deve diventare una formula implementativa senza chiarire se il profilo è costruito su TPO o volume, il metodo di distribuzione, la sessione e la convenzione di value area. Il contratto MIE deve dichiarare namespace, feed, algoritmo e sessione per POC/VAH/VAL.
- Acceptance/rejection non è deducibile da una singola wick o candela. Richiede permanenza, partecipazione/volume osservato quando disponibile, confronto con value precedente e successiva risposta del mercato. Se manca il feed volume appropriato, ridurre esplicitamente la forza della conclusione.
- Le etichette initiating/responsive sono interpretazioni del comportamento rispetto alla value area, non identificazione certa di istituzioni o aggressor.

**Opzioni e volatilità (pp.272–275)**

- Nison introduce i fattori di valutazione delle opzioni futures: strike, tempo a scadenza, prezzo del sottostante, volatilità e tasso a breve; distingue volatilità storica da implied volatility.
- L'IV è ricavata dal prezzo dell'opzione attraverso un modello e gli input rilevanti; rappresenta la volatilità implicita nei prezzi delle opzioni secondo il modello e le convenzioni adottate, non una previsione certa né una direzione.
- La fonte descrive esempi di utilizzo dei pattern candlestick per ipotizzare variazioni di volatilità; sono ipotesi metodologiche dell'autore, non segnali validati. Un pattern di prezzo non sostituisce la superficie IV, la term structure, skew, greche, eventi e liquidità delle opzioni.
- Distinguere realized/historical volatility, implied volatility, volatility forecast, volatility risk premium e prezzo dell'opzione. Registrare scadenza, strike, sottostante, timestamp, modello, tasso/dividendi/carry, convenzioni e qualità del mercato.
- Le strategie short volatility possono avere rischio di coda e perdite non lineari; questa sezione è conoscenza descrittiva, non autorizzazione a costruire o eseguire strategie in opzioni.

### 62.3 Implicazioni trasversali per la Market Intelligence

1. **Positioning non è flow:** COT, OI, Short Interest e Margin Debt descrivono stock/aggregati differenti; non rivelano automaticamente flussi intraday, aggressor o intenzione.
2. **Sentiment non è positioning:** NAAIM e AAII sono survey; Put/Call è volume/attività opzioni secondo universo; social sentiment è contenuto/attenzione. Devono restare namespace separati.
3. **Dealer/institutional attribution richiede prove:** nessuna categoria COT, OI o livello grafico autorizza a dichiarare cosa stiano facendo market maker o istituzioni.
4. **Volatility intelligence è multidimensionale:** VIX/VXN, IV per strike/scadenza, realized volatility, term structure e volatility risk premium non sono intercambiabili.
5. **Market Profile richiede data contract esplicito:** TPO, volume-at-price, session template, Initial Balance, range extension, value migration e prior value devono mantenere definizioni e feed.
6. **Causalità e vintage:** survey, COT, Short Interest e Margin Debt devono essere disponibili al sistema solo dal loro effettivo timestamp di pubblicazione; conservare revisioni e vintage.
7. **No universal thresholds:** soglie VIX, COT Index, NAAIM/AAII e value area restano source-specific fino a verifica e validazione su mercato, periodo e frequenza pertinenti.
8. **No double counting:** NAAIM, AAII, COT, OI, prezzo e volatilità possono essere correlati o descrivere aspetti diversi dello stesso regime; il dependency graph deve impedire conferme artificialmente indipendenti.

### 62.4 Stato cumulativo dopo la diciannovesima tranche

- Defendi: PDF pp.2–310/477 lette nelle tranche documentate; review testuale ancora incompleta.
- Nison: PDF pp.1–275/316 lette; review testuale ancora incompleta.
- Villahermosa/Wyckoff: PDF pp.2–248/248 lette testualmente; visual review sistematica ancora da completare.
- La visual review delle figure 5.32–5.44, 17.1–17.3 e 18.1 non è ancora stata condotta in modo sistematico. Le pagine testuali non sostituiscono la verifica visuale di grafici e tabelle.
- Nessuna validazione empirica, backtest o prova di edge.
- Nessun runtime/adapter, test/CI/Actions, ordine o deployment. Gate docs/17 aperto.

## 63. Changelog

- 2026-11-23: diciannovesima tranche; Defendi pp.291–310 (VIX ratio/Bollinger, volume/OI, COT, Short Interest, Margin Debt, NAAIM, AAII); Nison pp.266–275 (Market Profile/TPO, value/acceptance, initiating/responsive activity, opzioni e IV).
