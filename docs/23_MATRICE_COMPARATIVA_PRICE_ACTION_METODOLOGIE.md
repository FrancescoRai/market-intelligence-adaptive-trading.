# 23 — Matrice comparativa Price Action, Wyckoff, ICT/SMC e CRT

Versione: 0.1 — 23 novembre 2026  
Stato: **MATRICE SOURCE-BACKED PRELIMINARE — confronto documentale, non validazione empirica**  
Dipendenze: docs/19, docs/20, docs/21, docs/22 e docs/17.

---

## 1. Scopo e confini

Questo documento confronta il significato metodologico attribuito a eventi e geometrie di mercato che possono apparire simili in Price Action, Wyckoff, ICT/SMC e CRT.

La matrice non crea una teoria unificata e non sceglie una metodologia vincente. Serve a:
1. individuare primitive e osservazioni realmente condivisibili;
2. preservare definizioni, sequenze e prerequisiti specifici di ogni fonte;
3. esplicitare quando due concetti sono simili soltanto nella geometria;
4. indicare quali dati mancano per formulare una lettura;
5. preparare le schede metodologiche e il futuro Methodology Router;
6. impedire che un evento generico venga rinominato automaticamente come setup di più scuole.

Le conclusioni restano attribuite alle fonti elencate. Non dimostrano che una metodologia sia profittevole, né che le spiegazioni causali proposte dagli autori siano fatti direttamente osservati.

## 2. Fonti effettivamente considerate

| Source ID | Documento | Pagine / sezioni utilizzate | Perimetro della lettura |
|---|---|---|---|
| SRC-PA-01 | How To Trade Price Action — Galen Woods | PDF pp.114–134 (libro pp.105–125); estratti precedenti pp.17, 120–122, 131 | Bias, struttura, S/R, swing, congestione, livelli psicologici/calcolati, role reversal, HTF, canali |
| SRC-PA-02 | G. Defendi — L'analisi tecnica e i mercati finanziari | PDF pp.101–129 | S/R statici/dinamici, volumi sui test, trendline/canali, breakout e pullback |
| SRC-PA-03 | Steve Nison — Japanese Candlestick Charting Techniques (file Library `ultimatecandlestickbible.pdf`) | pagine stampate 185–193 e 201–207; pagina PDF da confermare | Trendline, S/R, test, change of polarity e ruolo di volume/open interest |
| SRC-WYK-01 | The Wyckoff Methodology in Depth — Rubén Villahermosa Chaves | PDF pp.24–35, 37–44; estratti ulteriori pp.225–226, 232–238 | Onde, pivot, S/R, linea-asse, trendline, canali, range neutrale, schematics e varianti |
| SRC-WYK-02 | Il metodo di Richard Wyckoff (1873–1934) | PDF pp.8–11 | Varianti delle fasi, Phase C, eventi classici mancanti, requisiti di conferma |
| SRC-ICT-01 | Ict .pdf | Glossario iniziale; paginazione da confermare | Terminologia ICT preliminare; non sufficiente a congelare regole operative |
| SRC-SMC-01 | Smart Money Concept 4.0 Pro — Luis Risueno Gomez | PDF pp.152–165, 177–178, 208–209 | Varianti OB, breaker, primary impulse OB, micro-range OB, imbalance e POI |
| SRC-SMC-02 | 9 Smart Money Concepts That Every Trader Must Know | Sezione Order Block; pagine da fissare | Estratto semantico preliminare |
| SRC-CRT-01 | Basic of CRT | PDF pp.57–72 | Variante CRT Timon, requisito temporale, HTF POI/liquidità e sottotipi |
| Pine sources | AMD, TrendSurfer Pro, Contrarian Level Strength PRO | Matrice docs/13 e contratto docs/17 | Implementazioni sorgente specifiche; non fonti universali delle metodologie |

**Limite:** non sono ancora completate la lettura di Murphy, dei testi generali di analisi tecnica, di tutti i PDF ICT/SMC/CRT, dei testi Supply & Demand e delle restanti fonti del corpus. Le righe prive di pagine puntuali restano provvisorie.

## 3. Distinzione fondamentale: quattro livelli di comparazione

La comparazione deve avvenire separando:

1. **Geometria:** prezzi, punti, bande, zone, swing, range e relazioni spaziali.
2. **Evento osservabile:** touch, penetrazione, close oltre, reclaim, espansione, retest e mancata prosecuzione.
3. **Interpretazione metodologica:** Spring, UTAD, liquidity raid, OB, CRT purge, acceptance o altre etichette attribuite.
4. **Ipotesi causale/narrativa:** accumulazione, ordini istituzionali, stop run intenzionale, assorbimento o altra spiegazione non direttamente provata dalla sola geometria.

Una corrispondenza al livello 1 o 2 non prova equivalenza al livello 3. Un'interpretazione al livello 3 non dimostra automaticamente la narrativa causale del livello 4.

## 4. Matrice comparativa delle reference e dei range

| Oggetto / fenomeno | Price Action | Wyckoff | ICT / SMC | CRT | Trattamento MIE |
|---|---|---|---|---|---|
| Supporto / resistenza | Aree originate da swing, congestione e altri riferimenti; non necessariamente linee puntuali (SRC-PA-01, PDF pp.123–131, libro pp.114–122); livelli statici e dinamici da trendline (SRC-PA-02, pp.101–103); Nison definisce le trendline da almeno due reaction lows/highs e collega la forza della linea a test riusciti, volume e durata (SRC-PA-03, pp.185–193) | Pivot, support/resistance, linea-asse e confini del trading range (SRC-WYK-01, pp.25–35) | Interazione con liquidity references, PD Arrays e POI; definizioni dipendenti dall'autore | Range candle e HTF POI possono delimitare l'area di lavoro (SRC-CRT-01, pp.57–63) | Geometria/reference comune; identità e semantica separate |
| Swing high / low | Turning points e riferimenti S/R; distinguere major/minor | Punti di origine per trendline, canali e struttura delle onde | Possono definire internal/external structure o liquidity pools secondo la variante | Possono contribuire alla selezione della range candle o dell'HTF reference | Pivot con conferma e available_at; ruoli metodologici distinti |
| Congestione | Area in cui si è sviluppato interesse; S/R come zona (SRC-PA-01, PDF pp.124–125 (libro pp.115–116)) | Trading range che può essere neutrale, accumulation, distribution o altra variante (SRC-WYK-01, pp.33–35) | Può entrare nella costruzione di dealing range o micro-range OB secondo la fonte | Il range della candela o una sequenza di candele è reference specifica del modello | Range primitive condivisa; classificazione non automatica |
| Livello calcolato | Moving average e Fibonacci ancorato a swing maggiori (SRC-PA-01, PDF pp.126–127 (libro pp.117–118)) | Non assimilare automaticamente un benchmark calcolato a un evento Wyckoff | Premium/discount, equilibrium e midpoint dipendono dal dealing range selezionato | Midpoint del range e DOL secondo la variante | Benchmark/calculated reference con formula, anchor e versione |
| Livelli psicologici | Round numbers e 52-week high/low (SRC-PA-01, PDF p.126, libro p.117) | Le fonti consultate non ne stabiliscono equivalenza con eventi Wyckoff | Possono coincidere con liquidity references senza diventare per questo PD Array | Possono coincidere con un range edge, ma non definiscono da soli CRT | Reference indipendente, non conferma metodologica |
| Livelli HTF proiettati su LTF | Selezione HTF per evitare sovraccarico del grafico (SRC-PA-01, PDF pp.128–129 (libro pp.119–120)) | Contesto delle strutture e delle fasi su più scale | HTF liquidity/PD Array è prerequisito di alcune varianti | HTF liquidity/POI è requisito della variante CRT esaminata | Mapping che conserva ID originario, timeframe e causal availability |
| Trendline / canali | Geometria dinamica; canali per trend, reversal, range e breakout (SRC-PA-01, PDF pp.132–134 (libro pp.123–125)) | Trendline e canali costruiti da pivot; versioni e anchor vanno conservati (SRC-WYK-01, pp.26–31) | Non sono automaticamente OB, PD Array o MSS | Non costituiscono di per sé CRT | Geometria versionata; break non equivale a reversal |
| Volume / Profile | Woods lo tratta come contesto; Defendi descrive profili di volume durante test S/R e breakout (SRC-PA-02, pp.103–114); Nison considera volume e open interest nel valutare la forza dei test/change of polarity (SRC-PA-03, pp.185–193, 201–207). Sono criteri attribuiti alle fonti, non aggressor flow osservato | Effort vs Result, climax, test e VPOC/VWAP secondo le fonti Wyckoff | Delta/imbalance richiedono dati coerenti con la metrica; tick volume non basta | La variante CRT esaminata enfatizza tempo, range e HTF POI; requisito volume non stabilito | Feature con provenance e qualità; unavailable se il feed non supporta la misura |

## 5. Matrice comparativa degli eventi e delle sequenze

| Evento grezzo condivisibile | Price Action | Wyckoff | ICT / SMC | CRT | Vincolo di interpretazione |
|---|---|---|---|---|---|
| Avvicinamento / touch di un livello | Test di un'area S/R | Test di support/resistance o di un confine di range | Mitigation/touch di una zona solo se la policy della fonte lo prevede | Interazione con HTF POI o range edge | Il touch è un fatto geometrico; non prova rejection, mitigation o setup |
| Wick oltre un estremo | Breach o false breakout potenziale | Possibile Spring/UT solo nel contesto e nella sequenza appropriati | Possibile sweep/raid di liquidità secondo la variante | Possibile purge di un estremo del range | Il wick da solo non identifica nessuna delle quattro interpretazioni |
| Close oltre un livello | Breakout candidate | Può contribuire a SOS/SOW o a un evento di range, secondo il contesto | Può partecipare a displacement/MSS/BOS secondo la definizione adottata | La variante CRT consultata impone un vincolo specifico al body close della seconda candela rispetto al range | Registrare close e policy; non tradurre automaticamente in acceptance o displacement |
| Rientro nel range / reclaim | False break/reclaim; possibile role reversal da verificare | Possibile rientro dopo Spring/UT, non sufficiente da solo a classificare la fase | Reclaim dopo liquidity raid; significato dipendente dalla sequenza | Re-entry dopo purge, secondo la variante | Conservare ordine temporale, lato sweepato, close/wick e tempo trascorso |
| Retest di un livello rotto | Conferma o fallimento del role reversal | Retest della linea-asse o del confine, con lettura di hold/failure | Mitigation/retest di OB o livello secondo la definizione | Retest non è requisito universale confermato per tutti i CRT | Evento separato da break e reclaim; policy source-specific |
| Espansione / impulso | Impulse leg e market bias | SOS/SOW, Effort vs Result e progressione di fase quando supportati | Displacement e impulso che può qualificare FVG/OB secondo la fonte | Espansione verso un DOL ipotizzato | Misurare ampiezza/velocità; interpretare solo con i prerequisiti |
| Mancata prosecuzione | Failed breakout, exhaustion o rejection candidate | Test fallito, assorbimento o evento di schematic solo se supportato | OB fallito/breaker secondo una specifica definizione SMC | Setup non confermato o variante fallita | Non riciclare ogni fallimento come breaker o inversione |
| Sequenza multi-evento | Bias + livello + pattern + gestione del rischio | Fasi A–E ed eventi ordinati, con varianti | Sequenza di liquidity, displacement, structure shift e PD Array secondo autore | Range candle → purge/rejection → condizione temporale → possibile espansione | Le state machine restano separate e versionate |

## 6. Confronto specifico delle definizioni

### 6.1 Price Action — support/resistance e market context

Evidenze consultate in SRC-PA-01:

- S/R è descritto come area, anche quando viene rappresentato graficamente con una linea per comodità (PDF p.124; libro p.115).
- Le fonti di costruzione includono swing high/low, congestione, numeri psicologici, moving average e Fibonacci (PDF pp.124–127; libro pp.115–118).
- Il role reversal descrive il possibile cambio di ruolo dopo una rottura; il livello HTF può essere riportato sul timeframe operativo mantenendo la sua origine (PDF p.128; libro p.119).
- Il market bias è distinto dal singolo pattern. La fonte attribuisce maggiore peso al contesto, alla struttura multi-timeframe, agli swing, alle trendline, alle aree S/R e al volume disponibile (PDF pp.114–117; libro pp.105–108).
- S/R può essere usato per contesto, filtro, entry, target e stop, ma non deve confondere il bias principale della strategia (PDF pp.129–131; libro pp.120–122).
- I canali hanno usi differenti in trend, reversal, range e breakout; la fonte richiede contesto HTF e rejection per alcune letture di reversal (PDF pp.132–134; libro pp.123–125).

**Conseguenza MIE:** la Price Action non è un detector di candlestick isolato. Richiede una mappa del contesto e dei riferimenti, e deve conservare separati bias, pattern, trigger e gestione del rischio.

### 6.3 SRC-PA-03 — Steve Nison: trendline, S/R e change of polarity

Fonte identificata dal testo interno come *Japanese Candlestick Charting Techniques* di Steve Nison (1991), file Library `ultimatecandlestickbible.pdf`. Le pagine stampate sono identificabili nell'estrazione; la corrispondenza con la numerazione PDF deve ancora essere verificata.

Evidenze:
- **pp.185–193:** una trendline di supporto ascendente collega almeno due reaction lows; una trendline di resistenza discendente collega almeno due reaction highs. La fonte collega la forza di una linea al numero di test riusciti, al volume osservato durante ciascun test e al tempo per cui la linea è rimasta in vigore.
- **pp.201–207:** il principio di change of polarity descrive il possibile passaggio di una vecchia resistenza a supporto e viceversa. Nison collega la forza del cambio di polarità al numero di test precedenti e al volume e/o open interest osservato sui test.
- **pp.205–207:** la spiegazione comportamentale proposta per supporto→resistenza è che compratori rimasti intrappolati possano usare il ritorno al prezzo di carico per uscire; è una spiegazione dell'autore, non un fatto direttamente osservabile dal solo grafico.

**Conseguenze MIE:**
1. La geometria delle trendline deve conservare i pivot anchor e la regola minima di costruzione della fonte, senza trasformare due punti in una conferma di trend universale.
2. La qualità del riferimento può includere numero di test, volume e durata come feature separate; non aggregarle in uno score arbitrario.
3. Volume e open interest devono conservare feed, contratto, sessione, unità e disponibilità temporale. Open interest non è intercambiabile con volume e non è sempre disponibile intraday.
4. Il change of polarity è una transizione di lifecycle da verificare con interazioni successive, non un semplice flip automatico al primo break.
5. La narrativa dei trader intrappolati resta una possibile spiegazione, non un attributo certo della reference.

Stato: SOURCE_EXTRACTED_PARTIALLY; paginazione PDF, figure e confronto con le altre fonti ancora da completare.

### 6.4 Wyckoff — trading range, eventi e progressione

Evidenze consultate:

- SRC-WYK-01 pp.25–31: S/R da pivot, linea-asse, trendline e canali; un break non è sufficiente da solo a provare un reversal.
- SRC-WYK-01 pp.33–35: il trading range può essere neutrale; non ogni lateralità è accumulation o distribution.
- SRC-WYK-01 pp.37–44: gli schematics sono modelli ideali e flessibili; esistono varianti e casi senza Spring/shake classico.
- SRC-WYK-02 pp.8–11: alcune fasi possono non mostrare tutti gli eventi classici; l'assenza di un evento non esclude sempre una variante, ma richiede prudenza e prove successive.

**Conseguenza MIE:** Wyckoff deve essere rappresentato come processo e ipotesi progressiva sul range, non come classificatore statico di una figura. Lo stato NEUTRAL/UNCLASSIFIED e PARTIALLY_APPLICABLE è necessario. Le fasi e gli eventi non possono essere completati retroattivamente senza conservare quando ciascuna evidenza è diventata disponibile.

### 6.5 ICT / SMC — concetti attribuiti, non glossario universale

Evidenze consultate:

- SRC-SMC-01 pp.152–165 distingue OB classico, breaker block, primary impulse OB e micro-range OB; la fonte descrive criteri di validazione e mitigazione diversi.
- SRC-SMC-01 pp.177–178 tratta OB e imbalance/FVG in contesti differenti e propone combinazioni che non devono essere considerate automaticamente indipendenti.
- SRC-SMC-01 pp.208–209 descrive POI come categoria composita che può includere OB, FVG/imbalance, liquidity references e congestion zones.
- SRC-ICT-01 è per ora un glossario iniziale; non basta a congelare le definizioni operative ICT.

**Conseguenza MIE:** POI è una collection/classificazione di reference e zone, non un detector atomico. OB, breaker, mitigation block, FVG, BPR e MSS devono avere definizioni e versioni attribuite. Le narrative sugli ordini istituzionali restano claim dell'autore finché non esiste un dato diretto idoneo.

### 6.6 CRT — range reference e tempo

Evidenze consultate in SRC-CRT-01 pp.57–72:

- La variante esaminata combina una range candle, HTF liquidity/PD Array, purge di un estremo, rejection e un elemento temporale.
- Per la specifica variante descritta, la seconda candela non dovrebbe body-close oltre il range candle.
- La fonte elenca cinque sottotipi: 3 Candle Classic, 2 Candle Aggressive, Multiple Candle, Inside Bar e 3rd Candle Purge & Revert (p.72).
- La stessa fonte dichiara che CRT non si forma sempre con la stessa struttura a tre candele (p.71).
- Il Draw on Liquidity è una destinazione ipotizzata dalla fonte, non un esito garantito.

**Conseguenza MIE:** non esiste, sulla base di questa fonte, un unico detector CRT a tre candele. Ogni sottotipo richiede una scheda e una state machine specifiche. Le regole della seconda candela non vanno generalizzate agli altri autori o sottotipi.

### 6.2 SRC-PA-02 — G. Defendi: S/R, volume, breakout e pullback

Lettura diretta PDF pp.101–129:

- **pp.101–103:** la fonte distingue livelli statici e dinamici; trendline costruite da massimi decrescenti o minimi crescenti funzionano da resistenze/supporti dinamici. Una rottura di un'area statica può accompagnarsi a un'accelerazione.
- **pp.103–106:** il volume durante la formazione di un minimo/massimo e il test di S/R viene usato per distinguere una pausa dovuta a riduzione della pressione opposta da una reazione accompagnata da maggiore pressione nella direzione del rimbalzo. La fonte distingue quindi la geometria del pivot dalla lettura volumetrica che gli attribuisce significato.
- **pp.106–115:** il test di supporto/resistenza viene analizzato combinando ampiezza/durata del movimento, pattern e indicatori, e comportamento dei volumi. La fonte descrive quattro possibili sviluppi volumetrici per i test di resistenza e quattro per quelli di supporto.
- **pp.115–124:** trendline e return line definiscono canali; la fonte attribuisce funzioni differenti alla rottura della trendline principale e alla rottura della return line, inclusa una possibile inversione o accelerazione. L'ampiezza del canale può essere proiettata come target teorico.
- **pp.124–127:** la fonte descrive il breakout statico anche attraverso la possibile chiusura in stop-loss delle posizioni dalla parte sbagliata e l'ingresso di trend follower.
- **pp.127–129:** il pullback è il ritorno del prezzo verso la precedente area S/R rotta; il vecchio supporto può diventare resistenza e la vecchia resistenza supporto.

**Conseguenze MIE:**

1. Aggiungere al confronto PA la distinzione tra S/R statici e dinamici e tra geometria e contesto volumetrico.
2. Il volume può arricchire l'interpretazione del test, ma non trasforma il volume bar in prova diretta di aggressor side, apertura/chiusura di posizioni o identità degli operatori.
3. Le otto casistiche volumetriche della fonte devono restare attribuite a Defendi; non vanno elevate a regola universale senza confronto e validazione.
4. Breakout, stop cascade ipotizzata e pullback sono fasi distinte. La spiegazione basata su stop-loss e nuovi ingressi è una narrativa dell'autore, non un evento direttamente osservato da OHLC e volume aggregato.
5. Il role reversal richiede una sequenza temporale: livello originario → break → eventuale pullback/test → comportamento successivo. Non si cambia ruolo al primo attraversamento senza policy.
6. Il canale deve conservare trendline principale, return line, pivot anchor e versione geometrica.

## 7. Primitive condivise e semantiche che devono restare separate

### 7.1 Primitive candidate riutilizzabili

- Pivot/swing con origin_time e available_at.
- Point level e zone con bounds, fonte e formula.
- Range con high/low, midpoint, periodo e stato.
- Price-reference interaction: touch, overlap, penetration, close beyond, close back inside.
- Break/reclaim/retest come eventi distinti.
- Impulse/displacement measurement, senza assegnare subito una causa.
- Volatility/range expansion e relative volume solo se il feed lo consente.
- Session/timeframe mapping con calendario e timezone espliciti.
- Relationship graph tra eventi, reference e metodologie.

### 7.2 Interpretazioni non intercambiabili

| Termine | Non deve essere assunto equivalente a |
|---|---|
| False breakout / reclaim | Spring, liquidity raid, Turtle Soup o CRT purge |
| Spring / Upthrust | Qualsiasi wick oltre un pivot |
| Liquidity sweep | Spring Wyckoff o conferma CRT |
| Order Block | Qualsiasi congestione, base candle o zona S/R |
| Breaker block | Qualsiasi livello rotto e ritestato |
| POI | Singolo detector geometrico |
| Dealing range | Qualsiasi rettangolo laterale |
| CRT range candle | Qualsiasi candela con range ampio |
| Acceptance | Un singolo close oltre un livello |
| Displacement | Qualsiasi candela grande |
| VWAP / POC / VAH / VAL | Supporti/resistenze statici o tra loro equivalenti |

## 8. Contratto comune dell'evento, interpretazioni separate

Ogni evento grezzo dovrebbe contenere almeno:

- event_id, event_type, schema_version;
- instrument_id, venue, feed_id, timeframe;
- event_time, available_at, observed_at;
- bar_ids o trade IDs utilizzati;
- reference_ids coinvolti;
- geometria osservata: wick/body/close, penetration, range overlap;
- policy/versione usata per il calcolo;
- granularità e qualità dei dati;
- ambiguity_flags;
- dependency_group_ids.

L'interpretazione metodologica è un oggetto separato e contiene:

- methodology_id, autore/fonte e versione;
- applicability_status;
- prerequisiti verificati e mancanti;
- sequenza richiesta e sequenza osservata;
- evidenze favorevoli e contrarie;
- alternative concorrenti;
- invalidazione e timeout;
- confidence type, senza probabilità inventate;
- dipendenze da eventi e reference originarie.

Stati minimi del Router:

- APPLICABLE;
- PARTIALLY_APPLICABLE;
- NOT_APPLICABLE;
- INSUFFICIENT_DATA;
- CONFLICTING_DEFINITIONS;
- UNVALIDATED.

Il Router non usa majority vote. Può restituire più interpretazioni concorrenti, una sola interpretazione supportata o nessuna.

## 9. Regole anti-double-counting

1. Un wick oltre un minimo è un solo evento osservato, anche se più framework lo interpretano.
2. Il medesimo swing proiettato su più timeframe mantiene il legame con la reference originaria.
3. Un OB e un FVG derivati dallo stesso impulso condividono dependency/correlation group.
4. Un POI composito non aggiunge una nuova evidenza oltre ai suoi membri.
5. Più livelli costruiti dalla stessa serie o dallo stesso anchor non diventano conferme indipendenti.
6. Una successiva etichetta metodologica non riscrive il dato grezzo né lo duplica.
7. Il livello di accordo tra metodologie non equivale a probabilità statistica di successo.

## 10. Lacune e attività successive

### Price Action / S&R
- Completare il confronto con Murphy, Defendi, Nison, Ross e gli altri testi tecnici candidati.
- Verificare tutte le varianti di swing, trend, market structure, zone e pattern presenti nel corpus.
- Formalizzare regole candidate per touch, reaction, role reversal, decay e selezione dei livelli senza inventare soglie.
- Separare evidenza descrittiva e utilità predittiva.

### Wyckoff
- Completare pagine e schematics, effort/result, cause/effect e casi studio.
- Confrontare le versioni/parti potenzialmente duplicate.
- Mappare varianti e condizioni in cui gli eventi classici possono mancare.

### ICT / SMC
- Fissare pagine e definizioni per ogni PD Array, MSS/BOS/CHoCH, liquidity event, OB/BB/MB, FVG/iFVG/BPR e dealing range.
- Confrontare gli autori senza unificare acronimi per somiglianza.
- Verificare le definizioni con dati disponibili e non con narrative causali.

### CRT
- Leggere gli altri PDF CRT e costruire una matrice delle varianti.
- Fissare per ogni variante range selection, candle count, time window, purge side, reclaim policy, DOL e invalidazione.
- Non generalizzare la variante SRC-CRT-01.

### Reference Map / dati
- Formalizzare VWAP, anchored VWAP e Profile per feed, sessione, formula e volume basis.
- Identificare provider e limiti per futures, opzioni, open interest e positioning.
- Verificare mapping CFD/futures e disponibilità point-in-time.

## 11. Decisioni e gate

- [x] Distinguere geometria, evento, interpretazione e narrativa causale.
- [x] Integrare il primo confronto Price Action/Wyckoff/ICT-SMC/CRT con pagine disponibili.
- [x] Conservare le differenze tra range, break, reclaim, sweep, Spring, OB e CRT purge.
- [x] Definire primitive condivisibili e semantiche non equivalenti.
- [ ] Completare le fonti primarie e le pagine ancora TBD.
- [ ] Review delle schede metodologiche con controesempi e varianti.
- [ ] Approvazione del contratto Reference Registry e Methodology Router.
- [ ] Definizione dei test dopo la review documentale.

**Nessuna modifica runtime o adapter in questa milestone. Nessun test scritto o eseguito. Nessuna conclusione di redditività.**

## 8. Lente istituzionale: relazione con le metodologie grafiche

La prospettiva istituzionale non costituisce una nuova etichetta da sovrapporre a ogni pattern. È un piano di analisi distinto che può contestualizzare le stesse osservazioni:

| Osservazione tecnica | Lettura istituzionale possibile | Dati necessari | Cosa non si può concludere dal solo grafico |
|---|---|---|---|
| Break di un massimo/minimo | Attivazione di ordini, esecuzione, stop/trigger e ricerca liquidità | Trade/quote, depth, venue, aggressor classification | Che sia stato uno stop hunt deliberato o un raid istituzionale |
| Aumento volume | Maggiore attività/turnover | Exchange volume e contratto/feed | Quale categoria abbia comprato o venduto |
| Prezzo e OI in aumento | Crescita dei contratti aperti aggregati | OI per contratto e timestamp | Che “i nuovi long” dominino: ogni contratto ha una controparte |
| Interazione VWAP | Benchmark di prezzo medio e possibile riferimento di execution | Volume affidabile, sessione, benchmark | Che un dealer stia difendendo VWAP |
| Concentrazione OI opzioni a strike | Concentrazione di contratti aperti | OI, trade classification, dealer/customer attribution, Greeks | Segno dealer gamma o gamma wall certa |
| Estremo COT | Posizionamento aggregato secondo categorie del report | Report type, category, as-of e release time | Direzione intraday o intenzione univoca degli istituzionali |
| Oro e Nasdaq divergono | Possibile regime/canale intermarket | Serie sincronizzate, yields, USD, volatilità e contesto | Una causalità permanente o un segnale immediato |

La matrice resta quindi a quattro livelli: geometria → evento → interpretazione metodologica → ipotesi su partecipanti/causalità. Le evidenze istituzionali hanno un proprio livello di provenienza e non aumentano automaticamente il numero di conferme indipendenti.
