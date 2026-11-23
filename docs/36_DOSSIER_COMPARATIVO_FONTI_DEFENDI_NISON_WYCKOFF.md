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
