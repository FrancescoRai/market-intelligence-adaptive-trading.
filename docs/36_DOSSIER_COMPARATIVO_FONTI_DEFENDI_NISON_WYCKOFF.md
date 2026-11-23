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
