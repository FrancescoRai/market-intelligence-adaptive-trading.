# 22 — Prima analisi source-backed: Price Action, S/R, Wyckoff, ICT/SMC, CRT e Volume References

Versione: 0.1 — 23 novembre 2026  
Stato: **ESTRAZIONE PRELIMINARE DI FONTI — non è review completa del corpus né validazione quantitativa**  
Dipendenze: docs/19, docs/20, docs/21.

---

## 1. Scopo

Questo documento avvia la fase source-backed. A differenza della tassonomia docs/19 e del contratto di dominio docs/20, qui vengono registrate evidenze recuperate dai PDF effettivamente presenti nella Libreria, con documento e pagina. Le affermazioni restano attribuite all'autore: non diventano automaticamente fatti di mercato o regole operative del sistema.

## 2. Fonti consultate in questa tranche

| Source ID | Documento Library | Pagine recuperate | Dominio | Stato |
|---|---|---:|---|---|
| SRC-PA-01 | How To Trade Price Action.pdf | indice p.5; estratti pp.17, 120–122, 131; lettura diretta PDF pp.114–134 | Price Action, S/R, swing, trendline, canali, bias | Lettura page-level pp.114–134; review completa del libro/corpus non eseguita |
| SRC-PA-02 | G. Defendi - L'analisi tecnica e i mercati finanziari.pdf | PDF pp.101–129 | S/R statici/dinamici, volume, trendline/canali, breakout e pullback | Lettura page-level parziale; review completa non eseguita |
| SRC-WYK-01 | the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.pdf — Rubén Villahermosa Chaves | PDF pp.12–18, 20–35, 37–44, 225–226, 232–238 | Onde, trend, S/R, range, Wyckoff phases/events, VPOC/VWAP, case studies | Estratto pagine; review selettiva |
| SRC-WYK-02 | IL METODO DI RICHARD WYCKOFF (1873-1934).pdf | pp.8–11 | Fasi accumulazione/distribuzione e trading range | Estratti semantici; review completa non eseguita |
| SRC-ICT-01 | Ict .pdf | glossario iniziale, pagina da confermare | Terminologia ICT | Glossario preliminare estratto |
| SRC-SMC-01 | Smart Money Concept, 4.0 Pro_ T - Luis Risueno Gomez.pdf | capitoli OB, imbalance, POI; pagine da fissare | SMC, OB, imbalance, POI | Estratti semantici; review completa non eseguita |
| SRC-SMC-02 | ilide_info_9_smart_money_concepts_that_every_trader_must_know_pr.pdf | sezione OB; pagine da fissare | SMC, OB | Estratto semantico |
| SRC-CRT-01 | ilide.info-basic-of-crt-pr_5e58289c87c5c836b6e5d5267637faa7.pdf | pagina 2 nel testo estratto | CRT | Estratto iniziale; varianti da confrontare |
| SRC-VOL-01 | the_wyckoff_methodology_in_depth_how_to_trade_financial_markets.pdf | PDF pp.225–226 | Volume Profile, VPOC, VWAP, HVN/LVN, VAH/VAL | Estratto selettivo |

Le pagine indicate sono pagine del PDF quando specificato. Dove l'estrazione semantica non ha ancora restituito la pagina esatta, il campo resta TBD. Nessuna pagina mancante viene inventata.

## 3. Price Action e support/resistance — confronto preliminare

### 3.1 SRC-PA-01 — How To Trade Price Action

Estratti:
- Il testo presenta swing pivot points come base per proiettare supporti e resistenze.
- Le trendline collegano swing pivots: in trend rialzista pivot lows; in trend ribassista pivot highs.
- Una parallela può generare un canale e aree dinamiche di support/resistance.
- Il libro collega setup price-action a pattern e aree di supporto/resistenza.
- Nel capitolo 8 (indice PDF p.5, pagine libro 114–122) tratta identificazione e uso dei livelli; l'estratto p.120 raccomanda di evitare un grafico sovraccarico di livelli.
- Il capitolo su market bias (pagine libro 105–109) considera timeframe superiori, struttura swing, trendline, support/resistance e volume come input di contesto; il testo avverte che il bias è difficile da valutare in tempo reale e che la lettura retrospettiva può essere ingannevole.
- Per i rettangoli, l'estratto libro p.91 descrive breakout e pullback/role reversal della linea rotta, con volume in aumento come conferma proposta dall'autore.

Interpretazione per MIE:
1. Support/resistance deve essere rappresentata come area/reference con origine, non come linea magica.
2. Swing pivots sono una possibile fonte di livello, non l'unica.
3. Trendline e canali richiedono ancoraggi e policy di aggiornamento.
4. Il bias di mercato è un contesto separato dal trigger.
5. Breakout e role reversal sono sequenze, non una singola close.
6. Il numero di linee non deve diventare il numero di conferme.

Limiti: gli estratti non forniscono ancora una specifica completa per clustering, tolleranze, touch distinti, decay, invalidazione e qualità statistica dei livelli.

### 3.2 SRC-WYK-01 — Wyckoff in Depth: linee e range

Pagine PDF 20–31:
- Il testo propone di confrontare speed, projection e depth delle onde correnti con quelle precedenti per leggere forza/debolezza; non cerca valori assoluti isolati.
- Le linee sono usate per delimitare range e angolo del trend.
- A p.24 il testo attribuisce maggiore validità analitica a una linea con più tocchi, ma avverte di non disegnare linee indiscriminatamente.
- A p.25 descrive una linea orizzontale che connette almeno due minimi come supporto e almeno due massimi come resistenza; definisce inoltre una linea-asse che può svolgere entrambi i ruoli e descrive il cambio di ruolo dopo la rottura.
- A pp.26–31 tratta trendline, canali, linee invertite e linee convergenti; il testo avverte che un breakout della trendline da solo non è conclusivo e va letto in base a come avviene e al contesto.
- A pp.33–35 descrive i trading range come equilibrio relativo tra domanda e offerta, ma afferma che non tutti i range sono accumulazione/distribuzione: alcuni sono semplicemente neutri.

Conseguenze architetturali:
- Un support/resistance candidate può nascere da almeno due pivot secondo questa fonte, ma il sistema deve conservare la definizione come variante attribuita.
- Role reversal richiede stato e sequenza; non è un flip automatico al primo superamento.
- Trendline break non equivale a reversal confermato.
- Range classification deve ammettere NEUTRAL/UNCLASSIFIED oltre a accumulation/distribution.
- Confrontare onde per velocità/proiezione/profondità produce misure quantitative separate; non comprimere tutto in un singolo trend score.

### 3.3 Confluenze e differenze

SRC-PA-01 e SRC-WYK-01 condividono swing pivots, support/resistance, trendline e canali. Non sono però equivalenti:
- la fonte Price Action usa swing pivots per costruire livelli e contestualizzare setup;
- la fonte Wyckoff collega le linee a supply/demand, onde, range e processi di accumulazione/distribuzione;
- la fonte Wyckoff esplicita anche la linea-asse e il suo ruolo alternato;
- la classificazione di un range come accumulazione/distribuzione richiede ulteriore evidenza e sequenza, non solo lateralità.

Le primitive geometriche possono essere condivise; le interpretazioni restano separate.

## 4. Wyckoff — schematics, fasi ed eventi

### 4.1 SRC-WYK-01 — struttura e cautela contro schemi rigidi

Pagine PDF 37–44:
- La fonte afferma che strutture identiche non sono realistiche e che gli schematics sono modelli ideali, non pattern fissi.
- Gli elementi relativamente stabili sono eventi e fasi, ma il loro ordine e la loro presenza possono variare.
- La fonte presenta due varianti di accumulazione e due di distribuzione.
- Accumulation range: Creek come resistenza della struttura; PS, SC, AR, ST, eventi di test/shake, SOS/JAC, LPS e BU/BUEC in una sequenza possibile.
- Distribution range: Ice come supporto della struttura; PSY, BC, AR, ST, UT/UTAD, SOW, LPSY e varianti.
- Una variante di accumulazione può non produrre un classico spring; la fonte segnala che questo rende la lettura più incerta.
- Le fasi B–E possono contenere strutture minori annidate.

### 4.2 SRC-WYK-02 — fonte classica/italiana

Gli estratti pp.8–11 descrivono:
- Phase A come arresto del trend precedente, con PS/SC/AR/ST nella variante illustrata;
- Phase B come costruzione della causa e range con domanda/offerta più bilanciate;
- support/resistance che contengono il prezzo e aiutano a leggere i test;
- Phase C come test, che può avvenire con rottura dei supporti e recupero oppure con varianti senza un classico spring;
- Phase E come uscita dal trading range e sviluppo del trend;
- distribuzione come sequenza speculare ma non necessariamente identica.

Questa fonte e SRC-WYK-01 devono essere confrontate pagina per pagina. Non assumere che nomenclatura, fasi e criteri coincidano perfettamente.

### 4.3 Scheda metodologica provvisoria WYCKOFF_RANGE

- Purpose: interpretare il passaggio tra trend, balance/range e possibile nuova fase direzionale.
- Inputs: swing/range boundaries, onde, ampiezza, durata, volume (se affidabile), reazioni e sequenza eventi.
- Preconditions: range definibile e contesto precedente noto; per distinguere accumulation/distribution serve contesto multi-timeframe.
- Sequence: stopping action → range development/cause → test/shake candidate → strength/weakness evidence → breakout/confirmation.
- Trigger: dipende dalla specifica variante e dalla fase; non definire un trigger universale.
- Invalidation: range failure, mancata conferma, ripresa del trend precedente o evento contrario secondo la fonte.
- Alternatives: neutral range, reaccumulation, redistribution, accumulation/distribution, incomplete structure.
- Failure modes: hindsight labeling, schematics rigidi, volume non comparabile, nested ranges, fasi mancanti o riordinate.
- Status: SOURCE_EXTRACTED_PARTIALLY; NOT_IMPLEMENTED; UNVALIDATED.

### 4.4 Causalità e look-ahead

La fase A–E può essere molto più chiara retrospettivamente che in tempo reale. Il sistema deve registrare:
- quando una fase era soltanto candidata;
- quali eventi erano effettivamente disponibili;
- quando una successiva evidenza ha aumentato o ridotto l'ipotesi;
- quando la classificazione è stata invalidata o rivista.

Non assegnare Phase C o Phase D su una barra storica se il riconoscimento dipende da un SOS/LPS successivo non ancora disponibile. Le revisioni sono nuovi assessment, non riscritture del ledger.

## 5. Volume references: VPOC, VWAP e Profile

### 5.1 SRC-VOL-01 — pp.225–226

La fonte distingue:
- profili session, range e composite;
- VPOC come livello con massimo volume del profilo;
- VPOC di sessioni precedenti, corrente e “naked” non ancora ritestati;
- VWAP come media ponderata per volume del periodo selezionato;
- session VWAP per uso intraday e weekly/monthly VWAP come riferimenti di orizzonte maggiore;
- HVN/LVN e VAH/VAL come ulteriori livelli;
- confluence di LPSY, SOW bar e VPOC/VWAP in un caso di studio.

La fonte associa al VWAP e ai VPOC una funzione di riferimento/magnetismo. Questa è un'affermazione interpretativa dell'autore: il sistema deve testarla e non codificarla come legge universale né assumere che esistano ordini pendenti identificabili sul livello.

### 5.2 Contratto MIE

- VPOC/POC deve dichiarare se deriva da Volume Profile o TPO/Market Profile.
- “Naked VPOC” è uno stato metodologico che richiede definizione di test/touch e periodo; non è un tipo universale di POC.
- VWAP deve conservare periodo, sessione, anchor, price basis, volume basis e formula.
- Session, weekly e monthly VWAP sono istanze diverse.
- HVN/LVN e VAH/VAL dipendono da binning, value-area algorithm e fonte volume.
- La confluenza Wyckoff LPSY + SOW + VPOC/VWAP è un'interpretazione composta collegata a reference/event IDs, non tre segnali indipendenti.

### 5.3 Limite feed

Il corpus parla di volume e strumenti volumetrici, ma il feed MT5 CFD non va assunto equivalente al volume centralizzato futures. In assenza di trade-level/futures data:
- usare un'etichetta proxy;
- non chiamare il risultato exchange profile;
- non inventare delta/footprint/order flow;
- dichiarare la fonte e il volume type per ogni benchmark.

## 6. ICT/SMC — glossario e definizioni concorrenti

### 6.1 SRC-ICT-01 — Ict .pdf

Il glossario iniziale include, tra gli altri:
- MSS, BOS;
- FVG, BISI, SIBI, VI;
- STH/STL, ITH/ITL, LTH/LTL;
- OB, BB, MB;
- BSL/SSL, EQH/EQL;
- PDH/PDL, PWH/PWL;
- CE, MTH, SMT, IOF, DOL, POI;
- PO3, AMD, OTE, MOP;
- London/NY kill zones e timeframe abbreviations.

Questo è un dizionario di acronimi, non una definizione operativa completa. Ogni termine deve essere espanso in una scheda con fonte, prerequisiti, formula/geometry, sequence, trigger e invalidation. Le abbreviazioni possono avere significati differenti tra autori.

### 6.2 SRC-SMC-01 — Smart Money Concept 4.0 Pro

Gli estratti recuperati descrivono:
- OB come zona collegata a una base/range e a un movimento impulsivo successivo;
- imbalance come gap/spazio tra candele di una sequenza a tre candele;
- OB con imbalance e non mitigato come combinazione considerata più forte dall'autore;
- POI come categoria che può includere OB, FVG, massimi/minimi di liquidità e zone di congestione.

La fonte attribuisce questi fenomeni all'attività di Smart Money/istituzionale. Il sistema deve separare:
1. geometria osservabile (candele, gap, range, zona);
2. regola SMC dell'autore;
3. spiegazione causale proposta dall'autore (ordini istituzionali);
4. evidenza effettiva disponibile sul mercato.

Non inferire la presenza di ordini istituzionali da un OB geometrico.

### 6.3 Discrepanza importante da preservare

Le definizioni FVG/imbalance in SMC-01, nel glossario ICT-01, nell'AMD Pine e nel TrendSurfer BPR non sono automaticamente equivalenti. Anche all'interno di SMC-01 la descrizione dell'OB e dell'imbalance va confrontata con altri testi. Mantenere predicate IDs e methodology versions distinte; la primitive geometrica comune non deve cancellare le regole di ciascuna fonte.

## 7. CRT — prima definizione source-backed

### 7.1 SRC-CRT-01 — Basic of CRT

L'estratto iniziale presenta CRT come modello di reversal costruito su una struttura di tre candele, combinato con PO3 e Turtle Soup/HTF POI. La fonte enfatizza l'interazione tra tempo e prezzo per individuare il reversal e colloca il modello presso liquidità o PD Array di timeframe superiore.

Questa è una variante specifica attribuita al documento. Non basta per definire CRT in modo universale.

### 7.2 Domande aperte CRT

- Quale candela/range è la reference e come viene selezionata?
- Quale timeframe è il riferimento e quali sono i rapporti HTF/LTF?
- Quale lato deve essere sweepato?
- È richiesto un reclaim close o basta wick re-entry?
- Qual è la finestra temporale ammessa?
- Come si definiscono TBS/Turtle Soup e POI?
- Quali sono target, invalidazione e varianti?
- Quali differenze emergono dagli altri tre PDF CRT presenti in Library?

Stato: SOURCE_EXTRACTED_PARTIALLY; definizione/versione non congelata; adapter non implementato.

## 8. Matrice cross-source preliminare

| Concetto | PA classica | Wyckoff | ICT/SMC | CRT | Decisione MIE |
|---|---|---|---|---|---|
| Support/resistance | Pivot e aree | Supply/demand, range boundaries, Creek/Ice | Spesso POI/liq references | HTF range/POI contestuale | Reference geometrica comune; interpretazioni distinte |
| Role reversal | Breakout e pullback | Linea-asse e cambio ruolo | Reclaim/mitigation secondo variante | Sweep/re-entry secondo modello | Sequenza event-based, policy per fonte |
| Trading range | Congestion/rectangle | Accumulation/distribution/reaccumulation/redistribution o neutral | Dealing range/premium-discount | Candle/range reference | Range primitive comune; label metodologica separata |
| Sweep | False break/reclaim | Spring/UT come eventi possibili | Liquidity raid/sweep | TBS/range sweep | Interazione raw unica, adapter diversi |
| OB/zone | Congestion/base/area | Range/event context | OB/BB/MB con varianti | POI se la fonte lo prevede | Zone geometry comune, definizione versionata |
| Volume | Volume/relative volume | Effort vs Result, climax, tests | Delta/imbalance solo con dati adeguati | Dipende dalla variante | Feed-aware, niente proxy spacciati per order flow |
| VPOC/VWAP | Benchmark/volume reference | Riferimenti per struttura e confluence | PD/volume context in alcune varianti | Da verificare | Benchmark indipendenti con formula/feed |
| Time | TF e sessione | Onde/fasi e multi-timeframe | Kill zones/time models | Tempo come componente del reversal | Temporal contract esplicito |

## 9. Decisioni architetturali che emergono

1. **Reference Registry precede i setup.** Non si può confrontare S/R, Creek/Ice, PDH, VWAP, VPOC e CRT range se ogni adapter crea le proprie linee senza identità comune.
2. **Primitive geometry non significa equivalenza semantica.** Due fonti possono usare la stessa geometria per concetti diversi.
3. **Wyckoff è un processo, non un pattern statico.** Servono state machines, nested ranges e ipotesi progressive.
4. **Range neutral deve essere uno stato valido.** Non ogni lateralità è accumulazione o distribuzione.
5. **Role reversal deve essere sequenziale.** Break, acceptance, retest e hold/failure devono essere eventi distinti.
6. **VWAP/Profile sono domini autonomi.** Necessitano di feed e formule verificabili; non sono soltanto linee aggiuntive.
7. **ICT/SMC/CRT richiedono versioni attribuite.** Glossari e nomi non sono sufficienti per implementare.
8. **Institutional claims devono essere testabili o marcati come narrative.** Un prezzo/OB non prova ordini di banche o fondi.
9. **Il Router deve poter mantenere più letture o nessuna.** Non deve forzare il mercato dentro uno schema.
10. **L'analisi tecnica non esaurisce il sistema.** Questa tranche è una parte del KME e si integra con macro/intermarket, research, social sentiment e Forecast Ledger già richiesti.

## 10. Lacune e prossime fonti

- Completare lettura di How To Trade Price Action pp.114–133 e mappare tutte le definizioni S/R, livelli e pattern.
- Completare Wyckoff in Depth: strutture, eventi, fasi, leggi supply/demand, cause/effect, effort/result e case studies pp.37–238.
- Confrontare SRC-WYK-02 con SRC-WYK-01 e con i due PDF di schematiche potenzialmente duplicati.
- Leggere i capitoli completi di ICT/SMC, fissando pagine e versioni per ogni concetto.
- Analizzare tutti e quattro i PDF CRT e costruire una tabella delle varianti.
- Verificare i documenti Murphy, Supply & Demand, Tradable Order Blocks e Market Maker Secrets.
- Identificare nel corpus altre metodologie non elencate; la discovery non si ferma ai nomi attuali.
- Completare hash, page count e deduplica dei 86 PDF secondo docs/21.

## 11. Stato

- Source inventory: 86 candidati registrati in docs/21; hash/page count completi non ancora calcolati.
- Price Action/S&R: prima estrazione da due fonti; non review completa.
- Wyckoff: prima estrazione da due fonti; non review completa.
- Volume references: prima estrazione VPOC/VWAP/Profile da una fonte; formule/provider da verificare.
- ICT/SMC: glossario e alcuni estratti; definizioni operative non complete.
- CRT: una variante iniziale; confronto multi-fonte non completato.
- Reference Registry: specificato in docs/20, non implementato.
- Runtime/adapters: nessuna modifica.
- Test: nessun test di questa analisi eseguito.

**Regola:** ogni affermazione resta attribuita alla fonte finché non è stata formalizzata, confrontata con controesempi e validata sul mercato/dato appropriato.


## 12. Integrazione page-level — Price Action e Wyckoff classico

### 12.1 SRC-PA-01 — pagine PDF 126–134 (pagine libro 117–125)

La lettura diretta delle pagine ha aggiunto dettagli che non erano nel primo estratto:

- **p.126 / libro p.117:** round numbers e 52-week high/low sono presentati come riferimenti psicologici; le medie mobili sono presentate come support/resistance calcolati, soprattutto in trend.
- **p.127 / libro p.118:** Fibonacci retracement è un metodo calcolato da major swings; la fonte elenca 23.6%, 38.2%, 50%, 61.8% e 100%. Il sistema deve conservare swing anchor e formula, non creare livelli senza origine.
- **p.128 / libro p.119:** support/resistance flipping; dopo un break il livello può cambiare ruolo. La stessa fonte suggerisce di identificare livelli HTF e riportarli sul timeframe operativo.
- **p.129 / libro p.120:** evitare di sovraccaricare il grafico con decine di livelli; i livelli maggiori vanno selezionati e contestualizzati.
- **p.130 / libro p.121:** la fonte distingue il bias della strategia dall'analisi S/R: i livelli possono filtrare o integrare il bias, ma non devono confonderlo.
- **p.131 / libro p.122:** support/resistance possono essere target e stop; high/low della sessione precedente sono riferimenti intraday.
- **pp.132–134 / libro pp.123–125:** canali costruiti con trendline e parallele; la fonte distingue uso trend, reversal e range. Il breakout di un canale ripido è presentato come possibile eccesso, ma richiede rejection e contesto HTF; il canale orizzontale può essere usato per leggere il range.

Nuove famiglie di reference da includere nel registry:
- PSYCHOLOGICAL_LEVEL (round/half figure e 52-week extremes);
- CALCULATED_LEVEL (moving average, Fibonacci projection/retracement);
- HTF_REFERENCE_PROJECTION (reference originaria HTF con mapping al LTF);
- PRIOR_SESSION_EXTREME;
- CHANNEL_BOUNDARY (trendline + parallel line, anchor IDs e formula).

Queste famiglie non devono essere fuse: round number, moving average, Fibonacci e prior session low hanno natura e provenienza diverse.

### 12.2 SRC-WYK-01 — pagine PDF 24–35 e 37–44, lettura diretta

Conferme e precisazioni:
- p.24: la fonte compara speed, projection e depth delle onde e mette in guardia dal disegnare linee su ogni micro-movimento.
- p.25: support/resistance da almeno due lows/highs e linea-asse con role changes.
- pp.26–27: trendline da due o più punti; in uptrend unisce rising lows, in downtrend falling highs. Un break da solo non dimostra reversal: conta come e in quali condizioni avviene.
- pp.28–31: canali, linee invertite e convergenti sono varianti geometriche; i canali possono essere ridefiniti, ma il sistema deve conservare la versione storica e gli anchor points.
- pp.33–35: un trading range rappresenta equilibrio relativo; la fonte riconosce esplicitamente range senza interesse definito oltre a accumulation/distribution.
- pp.37–44: schematics sono modelli ideali e flessibili; sono presentate varianti di accumulazione e distribuzione, inclusi casi senza shake/spring classico.

### 12.3 SRC-WYK-02 — pagine PDF 8–11, lettura diretta

La fonte italiana aggiunge importanti varianti:
- accumulazione Phase A può non mostrare una grande espansione drammatica di range/volume;
- reaccumulation può non avere PS/SC/ST classici;
- Phase C può presentare uno sweep sotto supporto e rapido rientro, ma la fonte dice di attendere prove sufficienti prima di classificare il range come accumulation;
- Phase D descrive SOS con espansione di prezzo/volume e LPS con minore ampiezza e volume in diminuzione;
- distribuzione/redistribution presenta varianti analoghe, non una semplice immagine speculare obbligatoria.

La fonte conferma che l'assenza di un evento classico non esclude sempre il modello, ma riduce la confidenza interpretativa. Nel MIE questo deve essere espresso come variante/assessment parziale, non come pattern che il detector forza a completare.

## 13. Matrice aggiornata — nuove classi reference

| Classe | Fonte/evidenza | Input necessari | Stato MIE |
|---|---|---|---|
| Round/psychological levels | SRC-PA-01 p.126 | instrument tick/scale, increments, timestamp | Candidate, formula da definire per strumento |
| 52-week high/low | SRC-PA-01 p.126 | rolling 52-week window, calendar/session | Candidate |
| Moving-average S/R | SRC-PA-01 p.126 | MA formula, period, TF, source | Dynamic benchmark, non level statico |
| Fibonacci S/R | SRC-PA-01 p.127 | confirmed swing anchors, ratio/version | Calculated reference |
| HTF S/R projection | SRC-PA-01 p.128 | HTF reference ID, mapping and LTF context | Linked reference, non duplicato |
| Prior-session high/low | SRC-PA-01 p.131 | session calendar/timezone/feed | Period/session reference |
| Trend/channel boundary | SRC-PA-01 pp.132–134; SRC-WYK-01 pp.26–31 | pivot anchors, slope, parallel offset, version | Dynamic geometry |
| Wyckoff neutral range | SRC-WYK-01 pp.33–35 | range, prior trend, events, volume if available | Distinct from accumulation/distribution |
| Wyckoff variant without classic Spring | SRC-WYK-02 pp.9–10; SRC-WYK-01 pp.40–41 | sequence and context evidence | Variant-specific assessment |

## 14. Decisioni e test futuri derivati dalle fonti

1. Il Reference Registry deve distinguere point level, dynamic benchmark, calculated reference e methodology zone.
2. La proiezione HTF→LTF conserva l'ID del livello originario e una mapping relation; non genera una conferma indipendente.
3. Le trendline ricalcolate producono versioni/anchor changes point-in-time; non riscrivono il passato.
4. Un break trendline/canale deve produrre BREAK_CANDIDATE, non automatic REVERSAL.
5. Il sistema deve poter classificare range come NEUTRAL/UNCLASSIFIED e Wyckoff PARTIALLY_APPLICABLE.
6. Le varianti Wyckoff senza Spring/SC/ST classici restano possibili ma con requisiti e confidenza distinti secondo la fonte.
7. I test futuri devono includere round-number increments specifici per strumento, HTF projection causale, prior-session calendar, channel anchor revision, range neutral vs accumulation candidate e Wyckoff incomplete sequence.
8. Questi test vanno progettati dopo il contratto; non vengono implementati o eseguiti in questa tranche.


## 15. Approfondimento page-level — CRT e SMC Order Blocks

### 15.1 SRC-CRT-01 — Basic of CRT, PDF pp.57–72

La lettura diretta delle pagine 57–72 precisa la variante iniziale:

- **p.57:** la fonte descrive CRT come reversal model basato sull'anatomia di una struttura a tre candele, combinato con PO3 e Turtle Soup/HTF POI. Sostiene che il tempo, oltre al prezzo, è necessario per confermare il reversal; colloca il pattern presso HTF liquidity/HTF PD Array.
- **p.59:** selezione di HTF liquidity o PD Array; individuazione della range candle vicino/dentro HTF POI; la seconda candela dovrebbe manipolare uno dei due estremi del range. La fonte afferma che la seconda candela deve mostrare rejection dal POI e non deve chiudere con il body oltre la range candle.
- **pp.60–61:** esempi grafici distinti per purge bullish e bearish.
- **pp.62–63:** definizione del Draw on Liquidity (DOL) e relazione con la direzione del bias; nel caso bullish descritto, dopo purge del range low, il 50% del range è indicato come livello intermedio e il range high come primo DOL.
- **pp.66–67:** esempi di CRT bullish e bearish.
- **p.70:** introduce una parte dedicata a tempo e Turtle Soup.
- **p.71:** la fonte dichiara esplicitamente che CRT non si forma sempre con la stessa struttura a tre candele.
- **p.72:** elenca cinque sottotipi: 3 Candle CRT (Classic), 2 Candle CRT (Aggressive), Multiple Candle CRT (LP), Inside Bar CRT (HP), 3rd Candle Purge & Revert (Rare).

Decisioni MIE:
1. CRT non può essere implementata con un solo pattern fisso a tre candele.
2. Ogni sottotipo deve avere un methodology_id/version separato e una propria state machine.
3. Range candle, HTF POI/liquidity, purge candle, time window, body-close constraint e DOL sono input/condizioni esplicite.
4. La geometria del purge può condividere una primitive wick/close/reclaim, ma la sequenza e il vincolo temporale sono CRT-specifici.
5. Il DOL è una target hypothesis secondo la fonte, non un livello di destinazione garantito.
6. La seconda candela che non deve body-close oltre il range è una regola attribuita a questa variante, non universale a tutti i CRT.
7. La presenza di HTF POI e time confluence va registrata con IDs e available_at; non deve essere dedotta retroattivamente.

Scheda provvisoria CRT-3C-TIMON:
- Source: SRC-CRT-01, pp.57–72.
- Preconditions: HTF liquidity/PD Array identificato; range candle definita.
- Sequence: range candle → second candle purge/manipulation → rejection/body constraint → expansion verso opposing-side DOL.
- Time: elemento esplicito; policy precisa di session/time window ancora da estrarre.
- Variants: 3C classic; 2C aggressive; multiple candle; inside bar; third candle purge/revert.
- Invalidations: da completare con le pagine/figure e gli altri CRT PDF.
- Status: SOURCE_EXTRACTED_PARTIALLY; NOT_IMPLEMENTED; UNVALIDATED.

### 15.2 SRC-SMC-01 — Smart Money Concept 4.0 Pro, PDF pp.152–165

La lettura diretta precisa le varianti OB descritte dall'autore:
- **Bullish OB classico:** ultima candela ribassista prima di un forte movimento rialzista.
- **Bearish OB classico:** ultima candela rialzista prima di un forte movimento ribassista.
- **Breaker block (pp.156–157):** un OB che non produce la reazione attesa e viene superato con forza; la fonte interpreta il pullback sulla zona rotta come possibile continuazione nella direzione del break.
- **Primary impulse OB (pp.159–160):** la prima candela dell'impulso può essere selezionata come base in una variante specifica, anche se il colore/size non coincide con la regola dell'ultima candela opposta.
- **Micro-range OB (pp.161–162):** una compressione/range ristretto diventa zona OB secondo la fonte quando il prezzo ne esce con forza; sono indicati body ampio e/o volume crescente come conferma.
- **Validation (pp.164–165):** la fonte richiede imbalance/displacement successivo e assenza di mitigazione preventiva; una penetrazione completa/invalidazione della zona può far perdere validità all'OB.

Queste sono definizioni distinte, non quattro modi equivalenti di disegnare la stessa candela. Il runtime attuale non deve assumere che il suo detector OB coincida con una di esse.

### 15.3 SRC-SMC-01 — Imbalance/FVG e POI, PDF pp.177–178 e 208–209

- **pp.177–178:** l'autore separa l'uso degli OB in trend consolidati da quello degli imbalance/FVG in breakout/impulse; propone di combinare OB e imbalance come confluenza.
- **pp.208–209:** POI è una categoria composita che può includere OB, FVG/imbalance, massimi/minimi di liquidità e congestion zones; l'esempio unisce OB HTF, imbalance e conferma CHoCH su timeframe inferiore.

Decisioni MIE:
- POI non è un detector atomico: è una classificazione/collection di reference e zone.
- OB + FVG non sono due prove indipendenti se derivano dallo stesso impulso/base candles; collegare source IDs e correlation group.
- Breaker è un OB fallito che cambia interpretazione secondo questa fonte; il vecchio OB e il nuovo breaker mantengono relazione parent/derived.
- Micro-range OB richiede un range detector e un break/impulse event; non coincide con “ultima candela opposta”.
- Mitigation policy deve specificare wick/body/close, partial/full penetration, lifecycle e invalidazione.
- La narrativa “ordini istituzionali accumulati nel blocco” resta attribuita all'autore: OHLC non prova gli ordini reali.

## 16. Nuove varianti da aggiungere al catalogo operativo

| Methodology ID candidato | Fonte/pagine | Definizione distinta | Input chiave |
|---|---|---|---|
| CRT_3C_CLASSIC_TIMON | SRC-CRT-01 pp.57–67 | Range candle + second-candle purge/rejection + time/HTF POI | HTF POI, range candle, purge, time, DOL |
| CRT_2C_AGGRESSIVE_TIMON | SRC-CRT-01 p.72 | Variante a due candele | Da estrarre dalle pagine/figure specifiche |
| CRT_MULTI_CANDLE_LP_TIMON | SRC-CRT-01 p.72 | Variante multiple-candle | Da estrarre |
| CRT_INSIDE_BAR_HP_TIMON | SRC-CRT-01 p.72 | Variante inside-bar | Da estrarre |
| CRT_3RD_CANDLE_PURGE_REVERT_TIMON | SRC-CRT-01 p.72 | Purge/revert sulla terza candela | Da estrarre |
| SMC_OB_CLASSIC_GOMEZ | SRC-SMC-01 pp.152–155 | Ultima candela opposta prima dell'impulso | Candela base, impulso, bounds |
| SMC_BREAKER_GOMEZ | SRC-SMC-01 pp.156–158 | OB superato con forza e retest dal lato opposto | OB parent, break, pullback |
| SMC_PRIMARY_IMPULSE_OB_GOMEZ | SRC-SMC-01 pp.159–160 | Prima candela dell'impulso come base | Impulse sequence e candle selection |
| SMC_MICRO_RANGE_OB_GOMEZ | SRC-SMC-01 pp.161–162 | Micro-range seguito da break forte | Range, compression, break/displacement |
| SMC_OB_VALIDATION_GOMEZ | SRC-SMC-01 pp.164–165 | Imbalance + non-mitigated status | Impulse evidence, mitigation lifecycle |
| SMC_POI_COMPOSITE_GOMEZ | SRC-SMC-01 pp.208–209 | POI che raccoglie OB/FVG/liquidity/congestion | Reference/zone IDs e HTF/LTF |

Le voci sono candidate IDs per il catalogo e devono essere confrontate con gli altri PDF ICT/SMC/CRT prima di congelare i nomi canonici.


## Matrice comparativa cross-methodology

Il confronto iniziale tra le fonti consultate è stato separato in [docs/23_MATRICE_COMPARATIVA_PRICE_ACTION_METODOLOGIE.md](23_MATRICE_COMPARATIVA_PRICE_ACTION_METODOLOGIE.md). La matrice non sostituisce questa analisi source-backed: ne organizza le evidenze in termini di geometria, eventi, prerequisiti, sequenze e semantiche non equivalenti. Le lacune indicate in entrambi i documenti restano aperte.


## 17. Nuova fonte Price Action — SRC-PA-02 G. Defendi

Documento: G. Defendi, L'analisi tecnica e i mercati finanziari.pdf. Lettura diretta delle pagine PDF 101–129.

### 17.1 Supporti e resistenze statici/dinamici — pp.101–103

La fonte distingue aree statiche e dinamiche. Le trendline che uniscono massimi decrescenti o minimi crescenti funzionano rispettivamente come resistenza o supporto dinamico. Una rottura di un'area statica può essere seguita da accelerazione, ma la geometria del livello e la successiva interpretazione restano separate.

### 17.2 Volume durante la formazione e il test di S/R — pp.103–115

Defendi propone di osservare il volume quando si forma un minimo o un massimo e durante il successivo test:
- un pivot accompagnato da volumi ridotti può riflettere una temporanea riduzione della pressione nella direzione precedente, senza prova di una nuova pressione opposta;
- volumi elevati durante la formazione del pivot vengono interpretati dalla fonte come maggiore pressione nella direzione del rimbalzo;
- per il test di resistenza e supporto vengono descritte quattro casistiche volumetriche per lato, combinando il comportamento dei volumi durante l'avvicinamento e durante la reazione.

La fonte interpreta alcuni casi in termini di chiusura di posizioni long/short e apertura di nuove posizioni. Questa spiegazione va mantenuta come interpretazione dell'autore: volume aggregato e OHLC non identificano da soli aggressor side, apertura/chiusura o tipologia dell'operatore.

### 17.3 Trendline, canali e return line — pp.115–124

Il canale è costruito con trendline principale e return line parallela. La fonte distingue:
- uptrend: trendline principale sui minimi crescenti, return line sui massimi crescenti;
- downtrend: trendline principale sui massimi decrescenti, return line sui minimi decrescenti;
- rottura della trendline principale come possibile segnale di inversione;
- rottura della return line come possibile accelerazione del movimento in corso;
- proiezione dell'ampiezza del canale come target teorico.

Sono regole e letture attribuite alla fonte, non esiti garantiti.

### 17.4 Breakout e pullback — pp.124–129

La fonte descrive il breakout di un supporto/resistenza statico anche attraverso la possibile chiusura forzata in stop-loss delle posizioni dalla parte sbagliata e l'ingresso di nuovi trend follower. Il pullback è definito come ritorno verso la precedente zona di supporto/resistenza superata o ceduta: il vecchio supporto può diventare resistenza e la vecchia resistenza può diventare supporto.

La sequenza va scomposta in eventi distinti: livello disponibile → break → eventuale accelerazione → ritorno/test → hold o failure. Non assegnare role reversal al solo primo attraversamento.

### 17.5 Decisioni MIE derivate

1. La Reference Map deve distinguere S/R statici e dinamici, conservando pivot anchor e formula delle trendline.
2. La qualità del livello può includere misure volumetriche, ma il volume deve essere qualificato per feed e granularità.
3. Le otto casistiche di test volumetrico descritte da Defendi restano una variante source-specific, da confrontare con Wyckoff e Auction Market Theory.
4. Non inferire aggressor flow, posizioni long/short aperte o chiuse, né identità istituzionale dal solo volume aggregato.
5. Breakout, pullback e role reversal devono essere eventi separati con timestamp e lifecycle.
6. La rottura di trendline principale e return line deve restare distinta: la fonte attribuisce loro interpretazioni diverse.

Stato: SOURCE_EXTRACTED_PARTIALLY; confronto multi-fonte e validazione non completati.


## 18. Nuova fonte Price Action — SRC-PA-03 Steve Nison

Fonte identificata dal testo interno come *Japanese Candlestick Charting Techniques* di Steve Nison (1991), file Library ultimatecandlestickbible.pdf. La ricerca semantica ha restituito il testo dei capitoli con pagine stampate; la paginazione PDF e la review delle figure restano da verificare.

### 18.1 Trendline e S/R — pagine stampate 185–193

- La trendline di supporto ascendente collega almeno due reaction lows; quella di resistenza discendente collega almeno due reaction highs.
- La fonte collega la forza di una linea al numero di test riusciti, al volume presente durante i test e alla durata temporale della linea.
- I pattern candlestick possono aggiungere contesto alla reazione sul livello, ma non sostituiscono la geometria della reference.

### 18.2 Change of polarity — pagine stampate 201–207

Nison descrive il principio per cui una vecchia resistenza può diventare supporto e un vecchio supporto può diventare resistenza. La forza del cambio di polarità è collegata al numero di test precedenti e al volume e/o open interest osservato sui test. La fonte propone anche una spiegazione comportamentale basata su posizioni rimaste in perdita e potenziali uscite al ritorno del prezzo: questa resta una narrativa dell'autore, non un fatto dimostrato dal solo grafico.

### 18.3 Implicazioni per il sistema

1. Conservare pivot anchor e regola di costruzione delle trendline.
2. Registrare numero di test, volume e durata come feature separate; non combinarle in uno score arbitrario.
3. Volume e open interest devono conservare feed, contratto, sessione, unità e available_at; non sono intercambiabili.
4. Change of polarity è una transizione candidata del lifecycle che richiede osservazioni successive, non un flip automatico al primo break.
5. Separare l'osservazione del test dalla narrativa sui partecipanti intrappolati.

Stato: SOURCE_EXTRACTED_PARTIALLY; PDF page mapping, figure review e confronto multi-fonte ancora aperti.

## 19. Fonti istituzionali preliminari — COT, Open Interest e Intermarket

### 19.1 SRC-MKT-01 — G. Defendi, L'analisi tecnica e i mercati finanziari

Sono state lette direttamente le pagine PDF 293–299 e 332–337.

**PDF pp.293–294 — Volume e Open Interest**
- Defendi presenta quattro combinazioni di volume e OI: entrambi in aumento; volume alto/OI in calo; volume basso/OI in aumento; entrambi in calo.
- La fonte attribuisce a tali combinazioni interpretazioni su persistenza, chiusura di posizioni, consolidamento e possibili fasi di accumulazione/distribuzione.
- Per la MIE queste sono ipotesi source-specific, non una regola universale: OI aggregato non rivela da solo quale lato abbia iniziato una posizione né l'identità dei partecipanti. Un contratto aperto ha sempre un long e uno short.

**PDF pp.295–299 — COT**
- La fonte illustra il report settimanale e la distinzione tra categorie di operatori, posizioni long/short, net positioning e variazioni settimanali.
- Defendi descrive i Commercial soprattutto come hedger e i Non Commercial come operatori spesso trend-following; questa è una semplificazione didattica attribuita all'autore, non una classificazione universale dei flussi istituzionali.
- Per l'uso quantitativo vanno preservati report type, mercato, categoria ufficiale, as-of date, publication time, gross long/short, net, spread e OI. Il dato non è intraday e non può essere usato prima della pubblicazione.

**PDF pp.332–337 — Intermarket e risk-on/risk-off**
- La fonte propone una lettura dei flussi tra valute, azioni, obbligazioni e commodities e descrive regimi risk-on/risk-off.
- Le relazioni presentate sono esempi storici e contestuali. La MIE deve stimare stabilità, lead/lag e dipendenza dal regime, non codificare correlazioni permanenti.

### 19.2 SRC-MKT-02 — I consigli dei grandi trader, pp.263–266

La fonte precisa che nel COT la categoria Commercial può includere produttori, trasformatori, grossisti/utilizzatori e Swap Dealer che coprono esposizioni swap; distingue inoltre Large Speculators e Nonreportable. Evidenzia che l'interpretazione delle categorie sui futures finanziari può essere meno chiara rispetto alle commodities fisiche e che le posizioni spread devono essere considerate.

**Decisione MIE:** non usare la dicotomia “Commercial = istituzionale informato / Noncommercial = speculatore / Nonreportable = retail” come modello universale. Il mapping deve rispettare il report e il mercato.

### 19.3 SRC-EXEC-01 — VWAP come execution benchmark

L'estratto semantico di Advanced Techniques in Day Trading descrive VWAP come benchmark per valutare la qualità del prezzo medio di esecuzione di ordini rilevanti. Il caso descritto è equity intraday. Non prova che ogni test VWAP mostri la presenza di un dealer o di un grande ordine; la trasferibilità a futures, spot OTC e CFD resta da verificare.

### 19.4 Implicazioni architetturali

1. Separare volume, OI, posizioni COT, opzioni OI e aggressor flow.
2. Conservare data di riferimento e data di pubblicazione dei report ritardati.
3. Distinguere posizioni direzionali da hedge, spread, roll e trasferimenti di rischio.
4. Trattare le relazioni intermarket come condizionate dal regime e dall'orizzonte.
5. Non attribuire gamma dealer senza segno/attribution delle posizioni.
6. Trattare VWAP come benchmark di execution/volume, non come prova di intenzione istituzionale.

Stato: SOURCE_EXTRACTED_PARTIALLY; tassonomie e interpretazioni da confrontare con fonti ufficiali e testi di microstruttura.


## Integrazione source-backed SRC-024 — Galen Woods

La review parziale di `How To Trade Price Action.pdf` (PDF pp.2–50 e, da precedente tranche, pp.114–134) è documentata in [docs/35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md](35_DOSSIER_PRICE_ACTION_GALEN_WOODS.md). I contenuti rafforzano la necessità di separare primitive OHLC/swing/test da label di pattern e interpretazioni. La fonte descrive wick come buying/selling pressure e pin bar come possibile intrappolamento; nel sistema tali letture restano INFERRED/HYPOTHESIS, non OBSERVED. Review e validazione non complete.
