# BLUEPRINT OPERATIVO — MARKET INTELLIGENCE E INTEGRAZIONE DEI TRE INDICATORI

Versione: 1.1  
Data: 2026-11-24  
Stato: **indirizzo architetturale operativo — da implementare e validare**  
Mercati iniziali: XAUUSD e Nasdaq CFD  
Riferimento sorgente: `Sistema Istituzionale di Trading Oro-Nasdaq.pdf` (conversazione Gemini, 67 pagine)  
Repository: `FrancescoRai/market-intelligence-adaptive-trading.` — branch `main`

---

## 1. Perché esiste questo documento

Questo documento fissa il filo logico del sistema e prevale sulle implementazioni isolate quando si decide la responsabilità di un nuovo modulo.

Il progetto non deve diventare una collezione casuale di indicatori e detector. Deve ricostruire il mercato, riconoscere le sue fasi, comprendere il contesto, formulare scenari alternativi e valutare opportunità e rischio. I tre indicatori TradingView forniti nella conversazione Gemini sono **fonti di logiche e prospettive specialistiche**, non tre strategie da copiare e non tre votanti BUY/SELL.

Il codice attuale è una base tecnica parziale. Non dimostra ancora che il sistema possieda una visione completa del mercato né che sia profittevole.

## 2. Obiettivo decisionale del sistema

Per ogni strumento e orizzonte il sistema deve poter rispondere, con evidenze tracciabili:

1. In quale regime/fase si trova il mercato? Trend, range, compressione, espansione, transizione o stato non determinabile.
2. Qual è la struttura osservabile sui diversi timeframe? Quali swing, rotture, livelli e aree sono confermati?
3. Dove si concentra la liquidità potenziale e quali livelli sono stati raggiunti, respinti, attraversati, spazzati o invalidati?
4. Il mercato sta accumulando, manipolando, distribuendo, continuando un trend o cambiando comportamento? Quali evidenze sostengono o contraddicono l'interpretazione?
5. Quali contesti macro, intermarket, sessionali e storici possono spiegare o condizionare il movimento?
6. Quali scenari alternativi sono plausibili, quali condizioni li attivano e cosa li invalida?
7. Esiste un'opportunità operativa con vantaggio verificabile, oppure è meglio attendere/non operare?
8. Se esiste una posizione, quali evidenze suggeriscono mantenerla, ridurre, uscire o proteggere il profitto? Nessuna gestione deve essere dedotta da un singolo indicatore.

L'obiettivo economico è costruire un processo capace di identificare opportunità asimmetriche e proteggere il capitale. Non si promettono rendimenti né si definiscono obiettivi di profitto come risultati garantiti.

## 3. Ruolo dei tre indicatori

### 3.1 TrendSurfer Pro 8.6 — contesto di trend e gestione della continuazione

**Ruolo principale:** arricchire la lettura di regime/direzionalità e aiutare a distinguere trend persistente, pullback, perdita di spinta e possibile transizione.

Non deve generare ingressi ripetuti ogni volta che una condizione resta vera. Il suo contributo è soprattutto contestuale:

- **Trend state:** direzione, persistenza, forza/efficienza e stabilità, con timeframe e timestamp.
- **Trend quality:** convergenza o divergenza tra le sue misure (ad es. EMA750, VWAP, Butterworth, VIDYA, SuperTrend) senza assumere che siano tutte indipendenti.
- **Pullback vs reversal:** valutare se il ritracciamento conserva la struttura del trend oppure rompe condizioni che lo sostenevano.
- **Continuation opportunity:** segnalare una possibile finestra di continuazione solo quando pullback, struttura, liquidità e contesto sono coerenti; non equivale a un ordine.
- **Trade management evidence:** eventuale perdita di trend, rottura di struttura, cambio di regime o condizioni di trailing/uscita da sottoporre al Trade Management Engine.

**Cosa non deve fare:** imporre EMA750 o un filtro master come verità universale; sommare indicatori correlati come voti indipendenti; aprire una nuova posizione a ogni barra; autorizzare piramidazione automatica; confondere una condizione persistente con un nuovo evento.

Le uscite e il trailing non saranno una trascrizione automatica delle opzioni Pine. Il motore di gestione dovrà distinguere invalidazione strutturale, deterioramento del trend, target/liquidità raggiunta, rischio residuo e costi di esecuzione.

### 3.2 AMD — interpretazione della sequenza di fase

**Ruolo principale:** riconoscere una possibile sequenza temporale di accumulazione → manipolazione → distribuzione/espansione e collocare gli altri eventi di mercato all'interno di tale sequenza.

Il codice sorgente AMD include parametri per range di accumulazione (lunghezza e ampiezza ATR), finestra di ricerca della manipolazione, soglia FVG, modalità di ingresso alla formazione o al retest FVG, e impostazioni di trade management (ATR stop, RR, ecc.).

Nel nostro sistema questi elementi vanno separati:

- **Accumulation candidate:** range compresso rispetto a una misura di volatilità e con durata definita.
- **Manipulation candidate:** escursione oltre un estremo/riferimento del range, con caratteristiche di rientro o mancata accettazione da formalizzare dalla fonte.
- **Expansion/distribution candidate:** movimento successivo e relativo comportamento strutturale; non etichettare automaticamente ogni espansione come distribuzione.
- **Sequence state:** stato esplicito (ad es. NONE, ACCUMULATION_CANDIDATE, MANIPULATION_CANDIDATE, EXPANSION_CANDIDATE, INVALIDATED, COMPLETED) con transizioni, timeout e invalidazioni.
- **FVG relation:** FVG può essere una possibile evidenza/area di retest nella sequenza AMD, non la definizione di AMD né condizione universale per tutte le sue applicazioni.
- **Trade management:** i parametri SL/RR/BE/trailing presenti nell'indicatore sono ipotesi da isolare e validare, non regole automaticamente adottate.

AMD deve aggiungere contesto temporale e sequenziale, non produrre da solo BUY/SELL. Un range può essere semplice congestione; una rottura può essere breakout genuino; una manipolazione non è dimostrata dalla sola wick.

### 3.3 Contrarian Level Strength PRO v20 FIX — qualità dei livelli e reazione del prezzo

**Ruolo principale:** contribuire alla valutazione dei livelli/zone e della qualità della reazione del prezzo, soprattutto per setup contrarian, sweep, rejection e possibile inversione.

Dal codice riportato nella fonte emergono un sistema di livelli, strength score, sweep/reaction, filtri di contesto e una dashboard che espone una valutazione composta. La logica va scomposta prima di essere replicata.

Il sistema dovrà estrarre separatamente:

- identità e provenienza del livello;
- tipo di livello e timeframe di origine;
- distanza del prezzo e volatilità al momento dell'avvicinamento;
- numero e qualità delle interazioni precedenti;
- modalità di arrivo (impulso, compressione, gap, andamento lento);
- sweep/breach, close di rientro, accettazione o rottura;
- rejection/response successiva e tempo impiegato;
- eventuali conferme/contraddizioni di struttura, regime, sessione e intermarket;
- invalidazione e stato del livello (attivo, testato, respinto, sweep, rotto, scaduto).

Il punteggio originale dell'indicatore non sarà copiato come probabilità. Ogni componente del punteggio dovrà essere ricostruibile; la sua utilità predittiva sarà misurata fuori campione. Il livello non è “forte” solo perché un algoritmo gli assegna un numero alto.

**Uso atteso:** aiutare il sistema a capire se un'area merita attenzione, se la reazione è significativa e se un'ipotesi contrarian è sostenuta o smentita. Non deve contrastare automaticamente un trend forte senza evidenze di esaurimento/inversione.

## 4. Architettura logica unificata

La pipeline deve rispettare questo ordine:

1. **Data Foundation:** dati grezzi, specifiche broker/strumento, timestamp, qualità, sessioni e provenienza.
2. **Primitive measurements:** OHLC, volatilità, range, volume/tick volume correttamente qualificato, VWAP dove i dati lo consentono, indicatori matematici riutilizzabili.
3. **Primitive detectors:** swing, struttura, livelli, FVG, BPR, OB, sweep, rejection, compressione, breakout, gap, pattern e altri detector scoperti nei codici e nelle fonti.
4. **Methodology adapters:** interpretazioni composte TrendSurfer, AMD, Contrarian Level Strength e tutte le metodologie/casi studio estratti dai PDF. Gli adapter riutilizzano primitive condivise e non duplicano i calcoli.
5. **Market State & Context:** stato unificato multi-timeframe e point-in-time, con regime, trend, struttura, liquidità, fasi, sessioni, volatilità e contesto macro.
6. **Scenario Intelligence:** scenari rialzista, ribassista, laterale e transizione, con evidenze favorevoli/contrarie, livelli, trigger, invalidazione, orizzonte e dati mancanti.
7. **Opportunity Assessment:** valuta se una situazione merita monitoraggio, attesa, ricerca o una proposta di trade. Non è un voto degli indicatori.
8. **Risk & Trade Management:** controlli deterministici indipendenti; in questa fase nessuna esecuzione ordini.
9. **Research & Learning:** misura separatamente il valore di ogni detector, adapter, combinazione e decisione di gestione.

Nessun livello successivo può cancellare la provenienza o la distinzione tra dato, misura, rilevamento, interpretazione, ipotesi, scenario e decisione.

## 5. Contratto comune per ogni detector/evidenza

Ogni detector deve restituire un evento strutturato, non un semplice booleano:

- `event_id`, `detector_id`, `detector_version`, `event_type`;
- strumento, broker/source, timeframe e sessione quando pertinenti;
- `event_time`, `available_at`, `observed_at`;
- livelli/prezzi/zone e unità;
- direzione solo se definita dalla regola;
- stato e ciclo di vita (candidate, confirmed, active, tested, mitigated, invalidated, expired);
- prerequisiti e parametri effettivamente usati;
- evidenze di supporto e contrarie;
- condizioni di conferma e invalidazione;
- dipendenze da altri eventi;
- limiti, dati mancanti e qualità del dato;
- etichetta epistemica: MEASURED, DETECTED, INTERPRETED, HYPOTHESIS o VALIDATED.

Il contratto deve impedire look-ahead e repaint: un evento è disponibile soltanto quando tutti i dati necessari erano effettivamente noti. Ogni detector deve dichiarare se opera su barra chiusa o intrabar; la prima implementazione storica privilegia la causalità su barre chiuse.

## 6. Regole anti-duplicazione e anti-falsa-conferma

- Un calcolo condiviso (ATR, swing, VWAP, ecc.) ha una sola implementazione canonica, parametrizzata e versionata.
- Un medesimo dato usato da tre indicatori non diventa tre evidenze indipendenti.
- Le misure derivate dalla stessa famiglia (es. medie/trend filter) devono essere raggruppate per dipendenza.
- Un evento condiviso come FVG deve essere prodotto una volta e referenziato dagli adapter.
- I tre indicatori non votano e non devono raggiungere una maggioranza.
- Divergenze e conflitti sono conservati, non mediati in un punteggio opaco.
- I pesi e gli score sono ammessi solo se espliciti, spiegabili e successivamente validati; nessun numero presentato come probabilità senza calibrazione.

## 7. Regola speciale TrendSurfer: mantenere il trend senza overtrading

Il sistema deve modellare il trend come uno **stato persistente**, non come un segnale nuovo a ogni candela.

Un trend candidate può diventare trend confirmed secondo regole dichiarate. Finché lo stato resta valido, nuove barre aggiornano la qualità del trend ma non generano nuove entrate automaticamente.

Una nuova opportunità di continuazione richiede un nuovo ciclo identificabile, ad esempio:
- pullback o ritorno a una zona/struttura significativa;
- condizione di rischio definita e non eccessiva;
- nuova reazione/riattivazione confermata;
- assenza di posizione già esposta sullo stesso rischio, salvo futura regola di scaling approvata;
- limite di numero/frequenza e rischio aggregato controllato dal Risk Engine.

L'uscita può essere proposta per invalidazione, deterioramento persistente, target/liquidità raggiunta o regola di gestione validata. Il sistema deve distinguere “trend ancora attivo” da “nuovo ingresso disponibile”.

## 8. Regola speciale AMD: macchina a stati, non pattern singolo

AMD deve essere modellato come sequenza con transizioni causali. Ogni fase ha prerequisiti, timeout, invalidazioni e prove contrarie. Non è lecito retro-etichettare un range come accumulazione solo perché dopo il prezzo è salito: in un replay la classificazione deve usare soltanto ciò che era noto in quel momento.

Il FVG è una possibile componente della fase di espansione/retest, non il detector AMD stesso. La logica originale di ingresso al FVG deve essere conservata come variante sperimentale distinta.

## 9. Regola speciale Contrarian Level Strength: livello e reazione nel contesto

La forza di un livello è dinamica e dipende dal contesto. Il sistema deve distinguere:
- livello strutturale o sessionale;
- livello calcolato/derivato;
- zona metodologica;
- semplice massimo/minimo locale;
- reazione osservata;
- interpretazione contrarian.

Un livello può perdere validità, essere consumato da test ripetuti o diventare supporto/resistenza opposta dopo una rottura. Il lifecycle deve conservare gli eventi storici, non cancellarli.

## 10. Piano di implementazione ordinato

### Fase A — Baseline e scomposizione delle fonti
1. Conservare il codice Pine originale come fonte immutabile.
2. Scomporre tutti e tre i codici funzione per funzione e input per input.
3. Creare una matrice: funzione, calcolo, significato, dipendenze, repaint/look-ahead, output, ruolo nel sistema, modulo Python condiviso o adapter, test necessario.
4. Segnalare funzioni visuali/dashboard/statistiche di trading che non servono al motore di intelligence e funzioni operative che richiedono una validazione separata.
5. Confrontare i concetti con tutti gli 86 PDF pertinenti; il catalogo seed non limita la discovery.

### Fase B — Fondamenta condivise
6. Stabilizzare contratti evento e lifecycle.
7. Completare primitive condivise e integrazione nel Market State.
8. Aggiungere BPR, OB/Breaker, rejection, sweep/retest e altri detector solo dopo la mappatura sorgente.
9. Implementare AMD state machine e adapter Contrarian/TrendSurfer riutilizzando le primitive.
10. Integrare output versionati nel Market State e nella dashboard/CLI.

### Fase C — Valutazione e ricerca
11. Replay point-in-time e test anti-look-ahead/repaint.
12. Valutare ogni componente separatamente: frequenza, copertura, falsi positivi, latenza, stabilità per asset/timeframe/regime/sessione.
13. Valutare le combinazioni con ablation study: contributo marginale del componente rispetto alla baseline.
14. Misurare trade management e scaling separatamente dagli ingressi.
15. Validare out-of-sample, costi, spread, slippage e robustezza prima di qualsiasi impiego operativo.

### Fase D — Solo dopo evidenza
16. Scenario e opportunity assessment in shadow.
17. Paper/demo controllato dopo criteri di accettazione.
18. Qualsiasi autorizzazione live è una decisione umana separata e non è implicita nel completamento del codice.

## 11. Matrice sintetica dei ruoli

| Componente | Domanda primaria | Contributo | Non deve diventare |
|---|---|---|---|
| TrendSurfer Pro | Il trend è sano, in pullback o in deterioramento? | Regime/trend quality, continuation context, management evidence | Generatore di ingressi ripetuti |
| AMD | In quale fase della sequenza potremmo trovarci? | Sequenza accumulazione/manipolazione/espansione | Segnale basato soltanto su FVG |
| Contrarian Level Strength | Il livello e la reazione meritano attenzione? | Qualità contestuale del livello, sweep/rejection/contrarian evidence | Score opaco o inversione automatica |
| Primitive detectors | Quali eventi sono oggettivamente osservabili? | Eventi riutilizzabili e causali | Indicatori che decidono da soli |
| Scenario Engine | Quali evoluzioni condizionate sono plausibili? | Scenari e invalidazioni | Previsione certa |
| Research Engine | Il contributo crea valore misurabile? | Evidenza statistica e confronto | Conferma a posteriori |

## 12. Stato reale e limiti al 23 novembre 2026

Già presenti nel codice (non dichiarati validati):
- Data Foundation MT5 read-only, OHLC Parquet, SQLite e quality checks;
- feature OHLC/ATR/volatilità e swing causali;
- struttura HH/HL/LH/LL, BOS/CHoCH;
- regime euristico;
- livelli di periodo, liquidity pools e lifecycle iniziale;
- Market State snapshot;
- multi-timeframe context;
- session levels;
- prima lente geometrica IPDA;
- detector FVG standalone;
- ontologia seed e contratti KME;
- registry PDF singolo.

Ancora da integrare o completare:
- scansione/import batch dell'intero corpus PDF;
- estrazione semantica di tutti i concetti/casi studio, inclusi quelli non previsti nel seed;
- lettura e scomposizione completa dei tre Pine Script;
- detector BPR, OB/Breaker, rejection e gli altri rilevamenti emersi dai codici;
- AMD state machine;
- TrendSurfer adapter e stato trend/continuation;
- Contrarian level/reaction assessment;
- contratto comune eventi/lifecycle e integrazione completa nel Market State;
- macro/intermarket e scenario intelligence;
- research/backtest/replay completo.

I test presenti sono stati aggiunti ma **non eseguiti**. Nessuna verifica runtime sul PC dell'utente è stata dichiarata. Nessuna CI/Actions deve essere avviata. Nessun ordine deve essere inviato.

## 13. Regole permanenti per le prossime chat

- Prima di ogni implementazione, spiegare quale domanda di mercato risolve e in quale livello della pipeline appartiene.
- Non aggiungere un detector isolato senza definire input, output, causalità, lifecycle, dipendenze e integrazione.
- Non trasformare l'indicatore sorgente in una strategia monolitica.
- Non limitare la discovery ai concetti nominati dall'utente: estrarre autonomamente tutti i concetti, le regole, i casi studio, le limitazioni e le relazioni presenti nelle fonti.
- Non dichiarare un componente utile/profittevole prima della ricerca.
- Mantenere il focus sulla costruzione del sistema, non ripetere audit generali dei Markdown.
- Modifiche dirette su `main`; no PR, branch, merge, Actions o CI.
- Aggiornare Registro e Handoff a ogni milestone.
- Il presente blueprint è la bussola funzionale per evitare implementazioni randomiche; ogni decisione che lo modifica deve essere esplicita e registrata.


## Estensione prodotto — Operating Intelligence e Macro Surveillance

La visione del prodotto comprende sorveglianza continua dei mercati, briefing mattutini/settimanali, aggiornamenti intraday e analisi macroeconomica, monetaria, geopolitica, intermarket e degli eventi programmati. Questa funzione è parte integrante del Market Intelligence, non un modulo accessorio.

Specifiche funzionali complete: `docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md`.

La pipeline estesa comprende Source/Data Ingestion → Evidence & Provenance Store → Macro & Event Engine → Geopolitical/News Engine → Intermarket Engine → Market Intelligence → Historical Analog Engine → Scenario Intelligence → Opportunity Assessment → Risk Engine → Research/Calibration → Briefing & Alert Engine.

Il sistema deve produrre scenari condizionati per CPI, PCE, NFP, FOMC e altri eventi: consenso e snapshot pre-evento, componenti anticipatori, nowcast disponibili, scenari sopra/in linea/sotto le attese, possibili canali di trasmissione su rendimenti/USD/oro/Nasdaq e valutazione post-evento. Non deve trasformare una sorpresa macro in una direzione automatica, né dichiarare probabilità senza calibrazione.

Il briefing mattutino deve spiegare cosa è successo, cosa cambia, cosa è atteso, quali scenari sono attivi, quali evidenze li supportano/contraddicono, quali livelli e trigger monitorare e perché può essere corretto attendere. Ogni previsione deve essere salvata in un Forecast Ledger point-in-time e valutata senza modifiche retroattive.

L'AI sintetizza, formula ipotesi e cerca contraddizioni; i motori deterministici calcolano feature, eventi e rischio. Nessuna previsione è certa e nessuna funzione di analisi autorizza ordini. L'obiettivo è massimizzare accuratezza misurabile, non promettere il 100%.


## Intelligence sociale, confronto esterno e selezione adattiva delle metodologie

L'Intelligence Layer deve affiancare ai dati di mercato e macro una componente di **External Research & Crowd Intelligence**. Deve confrontare le proprie ipotesi con analisi pubbliche, studi, commenti di economisti, ricercatori e trader, non per seguire l'opinione prevalente ma per cercare conferme, obiezioni, spiegazioni alternative e segnali che il modello non ha considerato. Ogni fonte va valutata per autorevolezza, competenza sul tema, trasparenza metodologica, timestamp, conflitti d'interesse, tracciabilità dei dati e storico delle previsioni quando disponibile. Le opinioni non sono fatti e il consenso social non equivale a consenso di mercato.

Una componente separata di **Retail/Crowd Sentiment** può raccogliere, nei limiti delle API, dei termini d'uso e dei costi, contenuti da Reddit e altre community/social pertinenti. Finnhub è un candidato per dati finanziari, calendario, news e sentiment dove effettivamente disponibile; Reddit API e ulteriori provider social sono candidati da verificare. Non si assume che tutte le piattaforme offrano API gratuite, accesso completo o dati storici utilizzabili: prima di integrare una fonte vanno verificati endpoint, copertura per XAUUSD/Nasdaq, latenza, limiti, licenza, retention, costo e stabilità.

Il sentiment deve essere misurato per strumento/argomento, piattaforma, finestra temporale e popolazione campionata, distinguendo almeno volume di discussione, direzione, intensità, dispersione/disaccordo, variazione nel tempo e qualità/affidabilità del campione. Rilevare spam, bot, duplicati, campagne coordinate, sarcasmo, ticker ambigui e bias di selezione. Conservare campione, timestamp e metodo; mostrare copertura e confidenza del dato. Non fondere in un unico numero retail, analisti, flussi istituzionali e posizionamento futures.

L'uso contrarian del sentiment retail è un'ipotesi da testare, non una regola: sentiment estremamente sbilanciato può talvolta essere informativo, ma può anche accompagnare trend forti e prolungati. Non generare automaticamente il trade opposto. Cercare conferme indipendenti in prezzo/struttura, liquidità, volumi, OI, opzioni e catalizzatori; verificare se il sentiment anticipa, segue o è già incorporato nel prezzo. Non chiamare «accumulazione istituzionale» un movimento solo perché la community retail è sbilanciata dall'altra parte.

### Research debate e cross-examination

Per gli scenari principali, il sistema può avviare una ricerca esterna mirata: tesi prevalente, migliori argomenti contrari, analisi indipendenti, dati che mancano e divergenze tra fonti. Le fonti devono essere citate con data e collegamento, distinguendo ricerca accademica/istituzionale, analisi professionale e contenuti social. Non usare il numero di post o la popolarità di un autore come misura di verità. Le conclusioni esterne entrano nel dossier come evidenze con peso e limiti, non sovrascrivono i dati primari né il Forecast Ledger.

### Adaptive Methodology & Opportunity Router

Il sistema non deve scegliere una sola identità operativa giornaliera (per esempio «istituzionale», Wyckoff o CRT). Deve valutare il contesto e selezionare una o più metodologie candidate in base a regime, timeframe, volatilità, liquidità, sessione, catalizzatori e struttura osservata. Wyckoff, CRT, MSNR, IPDA/AMD, trend-following e approcci contrarian sono framework/adapter distinti da formalizzare e validare; nessuno ha priorità universale. Un contesto può supportare nello stesso giorno una lettura swing macro e un setup intraday CRT, purché orizzonti, trigger, invalidazioni e rischi siano separati e non si conti due volte la stessa evidenza.

Un Router centrale deve confrontare opportunità e strategie candidate, rilevare conflitti e correlazioni, applicare criteri di qualità e passare le proposte al solo Risk/Position Manager centrale. L'AI può proporre il framework più adatto e motivare perché altri non sono applicabili; non può inventare segnali, cambiare regole di rischio o aggirare i vincoli deterministici. Il sistema può concludere che nessun framework è adatto e restare in attesa.

### Vincolo di integrità dei dati social

Nelle analisi preliminari sono stati rilevati placeholder di sentiment retail (esempio fisso LONG 82%) e valori macro/news non alimentati da dati reali: tali valori non devono essere trattati come osservazioni. Ogni campo sentiment deve avere fonte, timestamp, metodo, copertura e stato (reale, stimato, mancante, placeholder). Placeholder e dati mancanti devono essere esclusi da score, forecast e decisioni. Anche proxy di order flow ricavati da OHLC/tick volume non devono essere presentati come aggressione bid/ask o flusso istituzionale reale.


## Contratto architetturale integrato — riferimento normativo

La visione descritta in questo Blueprint è collegata al contratto operativo in [docs/17_CONTRATTO_INTEGRAZIONE_MARKET_INTELLIGENCE.md](17_CONTRATTO_INTEGRAZIONE_MARKET_INTELLIGENCE.md). Il documento 17 esplicita la pipeline end-to-end, il ruolo dei tre Pine come adapter di evidenze (non voti BUY/SELL), il contratto point-in-time, la ricerca web e il confronto esterno, il social/crowd sentiment, il Router adattivo, la challenge delle ipotesi e il Forecast Ledger. Deve essere letto insieme alla specifica macro-surveillance in docs/14. L'audit dei sorgenti Pine resta un gate preliminare e non riduce né sostituisce questa visione di prodotto.


## Estensione del perimetro metodologico — catalogo completo

I tre Pine non definiscono il limite del sistema. La Market Intelligence deve poter studiare e confrontare Price Action, supporti/resistenze, Wyckoff, ICT/SMC/PD Arrays, CRT, IPDA, Auction Market Theory, Volume/Market Profile, VWAP, livelli istituzionali, order flow, microstruttura, modelli quantitativi, macro/intermarket e le ulteriori metodologie individuate negli 86 PDF.

Il catalogo, la tassonomia, le schede obbligatorie e la Reference Map sono specificati in [docs/19_CATALOGO_METODOLOGIE_E_REFERENCE_MAP.md](19_CATALOGO_METODOLOGIE_E_REFERENCE_MAP.md). Il sistema deve separare osservazioni, primitive, pattern e interpretazioni metodologiche; conservare le varianti delle fonti; valutare l'applicabilità di più framework; non sommare evidenze dipendenti; poter mantenere scenari concorrenti o non operare.

VWAP, Volume/Market Profile e livelli istituzionali sono domini di analisi autonomi da formalizzare con formula, sessione, anchor, fonte del volume e provenance. I livelli derivati da opzioni, futures, positioning o order book richiedono provider idonei e timestamp; non vanno simulati con dati CFD incompleti.

I test FVG/session/liquidity già scritti restano una tranche di qualità delle primitive presenti. Non definiscono la priorità né la completezza della roadmap metodologica.


## Source-backed domain work — corpus 86 PDF

Il catalogo e la Reference Map sono passati dalla sola tassonomia alla prima verifica su documenti reali. Consultare docs/21 per inventario e docs/22 per estratti con pagina e differenze preliminari tra Price Action, Wyckoff, ICT/SMC, CRT e Volume/VWAP.

La roadmap mantiene due linee parallele: (1) affidabilità tecnica delle primitive già presenti; (2) ampiezza e profondità della conoscenza metodologica, macro/intermarket e research. La prima non deve monopolizzare la seconda. I tre Pine restano fonti specialistiche di evidenze e non delimitano l'universo di conoscenza.


## Stato implementazione successivo — Evidence Graph, Evidence Bundles e Scenario Engine (24 novembre 2026)

Il runtime ha ora una prima implementazione nel codice (non ancora validata mediante esecuzione dei test) dei seguenti livelli:

1. Evidence Graph: nodi point-in-time e relazioni basate su riferimenti espliciti.
2. Evidence Bundles: dossier BULLISH/BEARISH che separano evidenze esplicitamente favorevoli, contrarie, neutrali e non classificabili. Non votano e non attribuiscono probabilità.
3. Scenario Engine dichiarativo: valuta condizioni trigger/invalidation fornite da configurazione e produce stati WAITING/WATCH/ACTIVE/INVALIDATED/INSUFFICIENT_DATA/NOT_CONFIGURED.

Questo è un primo scheletro runtime del flusso Evidence → Scenario, non una Market Intelligence completa. Mancano ancora i veri adapter metodologici source-backed, il contesto multi-timeframe unificato nel dossier, macro/intermarket/news, sentiment, analoghi storici, opportunity router, ricerca e calibrazione. Il campo horizon_minutes è per ora descrittivo: nessuna scadenza viene inventata senza una politica esplicita di inizio scenario.


### Multi-Timeframe Evidence Integration — unificazione dei dossier (24 novembre 2026)

- Aggiunta `merge_evidence_graphs()` in `evidence_graph.py`: unisce i grafi per timeframe mantenendo `timeframe` originale su ogni nodo, cutoffs sorgente e provenance.
- I nodi successivi al cutoff MTF vengono esclusi; gli archi sono mantenuti soltanto se entrambi gli estremi sono presenti. ID duplicati e mismatch di strumento/timeframe sono rifiutati.
- Il comando `analyze-mtf` è ora registrato nel CLI (prima esisteva la funzione ma non il subcommand nel parser). Legge i Market State dei timeframe richiesti, aggrega Evidence Graph e costruisce dossier BULLISH/BEARISH multi-timeframe.
- Nessun voto tra timeframe: l'allineamento resta descrittivo e i conflitti sono conservati. Le sorgenti prive di snapshot graph sono elencate separatamente; la copertura incompleta non viene trasformata in conferma.
- Test aggiunti per merge, cutoff, collisioni ID e wiring CLI, NON ESEGUITI.


### 24 novembre 2026 — Scenario Intelligence multi-timeframe collegata al runtime

Il comando analyze-mtf ora può valutare scenari configurati direttamente sul grafo Evidence unificato. Le condizioni sono legate a timeframe espliciti (ad esempio contesto D1 e trigger M15) e la copertura delle sorgenti è distinta per timeframe. Se manca un timeframe o una sorgente richiesta, lo scenario restituisce INSUFFICIENT_DATA; se una sorgente è disponibile ma non ha prodotto eventi, la condizione resta non soddisfatta e lo scenario può restare WAITING.

L'integrazione non combina i timeframe con un voto, non presume che il superiore prevalga sull'inferiore e non crea confluence o probabilità. I trigger configurati sono condizioni congiuntive; invalidazioni esplicite restano prioritarie. Il gate pre-adapter di docs/17 §32.4 resta aperto e non viene aggirato: questa tranche usa soltanto il grafo source-agnostic e configurazioni dichiarative, senza introdurre regole dei tre Pine.



---

## 2026-11-24 — Visione vincolante: Market Intelligence a 360° e sviluppo integrato

Questa sezione consolida la direzione di prodotto. È un riferimento operativo da leggere insieme a docs/14, docs/17, docs/19, docs/24–30, docs/31, docs/33 e docs/13–16. Non sostituisce tali documenti e non dichiara implementate le capacità ancora mancanti.

### 1. Missione effettiva

Il prodotto è una piattaforma di Market Intelligence e Adaptive Trading, non un bot che attende un pattern per generare BUY/SELL. Deve osservare il mercato su più orizzonti, ricostruire cosa è successo prima dell'avvio dell'analisi, identificare i driver in corso, formulare ipotesi alternative, cercare evidenze contrarie, valutare opportunità e non-opportunità e misurare nel tempo la qualità delle proprie letture.

L'obiettivo di ricerca è massimizzare robustezza e rendimento corretto per il rischio: expectancy netta, profit factor, stabilità fuori campione, contenimento del drawdown e capacità di adattarsi ai regimi. Il win rate va letto insieme a payoff medio, distribuzione degli R, costi, slippage, frequenza, esposizione e rischio di coda. Nessuna architettura può garantire profitti continui o un win rate prefissato. La crescita del capitale deve essere subordinata a evidenza replicabile, capacità/market impact e limiti di rischio.

### 2. Market Context Memory: partire dal passato, senza usare il futuro

Un avvio operativo in una data (es. 30 novembre) non deve limitare l'analisi ai dati da quella data in avanti. Prima della prima valutazione il sistema deve caricare e ricostruire lo storico disponibile precedente: settimane e mesi di contesto, sessioni complete, swing e livelli già conoscibili, trend/regimi, volatilità, range, liquidità, eventi macro, news e reazioni. La profondità storica è configurabile per dominio/strumento e deve dichiarare copertura e warm-up; nessuna finestra viene inventata se i dati non esistono.

Ogni snapshot storico è costruito con cutoff as_of e include solo record il cui available_at non supera quel cutoff. L'ora di origine grafica non equivale all'ora in cui una struttura è conoscibile: pivot, swing, FVG, livelli, calendari, notizie, dati macro e opzioni hanno regole di disponibilità proprie. Dati macro revisionati, calendari modificati e news corrette non possono essere retrodatati. Quando il sistema possiede solo un first-seen retrieval timestamp, quello è il limite inferiore di disponibilità noto.

La memoria mantiene distinti contesto strategico mensile/settimanale, contesto giornaliero e sessioni precedenti, struttura multi-timeframe, eventi/catalizzatori, ipotesi/scenari emessi, decisioni di operare/attendere/non operare e outcome osservati solo dopo la conclusione dell'orizzonte.

### 3. Lettura 360°: domini da integrare

1. **Price action e struttura:** OHLC, swing, HH/HL/LH/LL, BOS/CHoCH, range, breakout/reclaim, gap, livelli e interazioni.
2. **Liquidità e auction:** pool, sweep, accettazione/rifiuto, session levels, opening range, VWAP, Volume/Market Profile, futures basis e auction references quando feed e venue sono identificati.
3. **Volatilità e regime:** ATR e varianti documentate, realized volatility, compressione/espansione, momentum, trend persistence e transizioni.
4. **Macro e banche centrali:** Fed/FOMC, ECB e altre banche centrali pertinenti; CPI/PCE/PPI, NFP/lavoro, crescita, salari, tassi, Treasury nominali/reali, curva, USD, funding e condizioni finanziarie.
5. **Cina e ciclo globale:** dati cinesi, policy, credito, domanda industriale, commercio, valute e trasmissione verso materie prime, Gold e risk assets, con fonti e ritardi espliciti.
6. **Geopolitica e policy:** conflitti/escalation, tregue, sanzioni, dazi, elezioni e shock energetici/logistici. Separare evento verificato, dichiarazione, indiscrezione e interpretazione.
7. **Intermarket:** DXY, rendimenti, real yields, Gold, equity index, volatilità, energia, FX, futures e cross-asset. Le relazioni sono condizionali al regime e non provano causalità.
8. **Corporate/index drivers:** società e componenti che incidono materialmente sul Nasdaq/Nasdaq-100 (ad es. Nvidia, Tesla, Amazon e altri componenti rilevanti), earnings, guidance, capex, chip/AI, supply chain, corporate actions, pesi e breadth. L'universo dei componenti deve essere point-in-time per evitare survivorship bias; Nasdaq-100, Nasdaq Composite, Nasdaq-listed universe, QQQ e NQ non sono intercambiabili.
9. **Options/dealer/expiry:** scadenze, OI, volume, IV, skew, Greeks, gamma/vanna/charm, concentrazioni per strike/expiry, dealer hedging e possibili pinning/acceleration regimes. GEX/zero-gamma e dealer positioning sono stime dipendenti da assunzioni e dati: non inferire il segno dell'inventory dealer dal solo OI. Nessun feed/provider è assunto disponibile finché non verificato.
10. **Positioning e flussi:** COT per categoria/mercato e relativo ritardo, futures OI/volume, ETF flows, basis, funding e flussi documentati. Distinguere hedging, speculazione e posizioni non classificabili.
11. **Retail e crowd intelligence:** attenzione, sentiment, dispersione, velocità del cambiamento e qualità del campione da fonti accessibili e conformi. Retail sentiment non equivale a COT, dealer inventory o flussi istituzionali.
12. **Ricerca e analoghi storici:** eventi comparabili, regimi e meccanismi, non semplici somiglianze visive o selezione dei casi vincenti.

Ogni dominio espone source coverage, timestamp di pubblicazione/first-seen, licenza/costo, qualità, ritardo, limiti, missing data e stato epistemico. La mancanza di un feed diventa DATA_GAP/INSUFFICIENT_DATA, mai un placeholder.

### 4. Prospettive multiple: retail, istituzionale, trader esperto

- **Retail lens:** crowd attention/sentiment, comportamento visibile e possibili bias della community, con campione e copertura.
- **Institutional lens:** mandati, inventory/risk transfer, funding, hedging, execution, liquidity constraints, options/futures, COT e flussi osservabili. Le intenzioni di un partecipante non sono deducibili da una candela, da un OB o da un wick.
- **Experienced trader lens:** lettura sintetica di regime, livelli, timing, catalizzatori, rischio evento, invalidazione, payoff e possibilità di attendere.

Ogni lente dichiara dati usati, assunzioni, evidenze pro/contro e limiti. Le prospettive possono divergere; nessuna prevale per autorità retorica e non si applica majority voting.

### 5. Anticipazione di eventi e scenari pre-evento

Prima di CPI, PCE, NFP, FOMC/Fed, earnings rilevanti e altri catalizzatori il sistema prepara scenari condizionati: cosa è già prezzato, consensus/dispersion/revisions disponibili prima dell'evento, nowcast con storico di errore, componenti anticipatori, posizionamento, volatilità implicita e reazioni storiche comparabili. Separare previsione del dato, pricing, reazione iniziale, follow-through e reversal nei giorni successivi.

Il sistema può stimare distribuzioni o intervalli soltanto con dati point-in-time, metodo esplicito e calibrazione verificata. In assenza, presenta alternative qualitative e incertezza. Un CPI sopra consenso non implica automaticamente short Nasdaq o long USD: composizione, revisioni, pricing, funzione di reazione Fed e posizionamento possono cambiare la risposta.

### 6. Tre famiglie metodologiche: riuso selettivo, non copia

- **Contrarian Level Strength PRO v20 FIX:** qualità/provenienza del livello, distanza e direzione di arrivo, impulso/compressione, touch e lifecycle, rejection, break, fake break, sweep/reclaim, proxy OHLC-volume, divergenze confermate e contesto HTF. Lo score originale non è probabilità calibrata. L'Order Flow sorgente è una proxy OHLC-volume, non aggressor delta o assorbimento istituzionale.
- **AMD:** sequenza stateful di accumulation range → manipulation candidate → expansion/distribution candidate, con estremi e timestamp, finestra temporale, FVG qualificato, retest/mitigazione, invalidazione e timeout. Il FVG geometrico condiviso è una primitive, non l'intero AMD. La variante fedele al Pine e una variante strict-sequential restano distinte quando la prima candela FVG precede la manipolazione.
- **TrendSurfer Pro 8.6 / 8.67:** trend state/persistence, trend quality, pullback vs reversal, sweep, BPR, Order Block, rejection, sessioni, volatilità/volume, continuation e trade-management evidence. Titolo 8.6 e dashboard 8.67 restano una discrepanza da risolvere con la fonte. Filtri Master e segnali che riutilizzano EMA/VWAP/RSI/ATR non sono prove indipendenti.

La pipeline comune resta: primitive quantitative neutrali → detector causali → adapter metodologici versionati → Evidence Graph → Market State → scenari concorrenti → opportunity/no-trade assessment → Risk Engine separato → research/outcome. Gli adapter non duplicano calcoli condivisi, mantengono formula/versione/provenance/available_at e producono evidenze, non ordini. Le interpretazioni che condividono gli stessi input espongono dependency lineage per impedire doppio conteggio.

Il gate pre-adapter di docs/17 §32.4 resta vincolante: questa sezione non lo chiude e non autorizza adapter Pine. Lo sviluppo source-agnostic e i domini indipendenti possono avanzare.

### 7. Learning loop: analizzare anche ciò che non si è tradato

Ogni ciclo può registrare forecast/scenario pubblicato, scenario alternativo e argomenti contrari, setup candidato/scartato e motivo, decisione NO_TRADE/WAIT con condizioni che avrebbero cambiato la decisione, livello ritenuto valido e successiva interazione, ipotesi metodologica e stato di applicabilità, outcome dopo l'orizzonte e spiegazione ex post separata.

Il replay causale ricostruisce solo le informazioni disponibili al timestamp storico. L'outcome analysis usa il futuro esclusivamente dopo che la previsione/decisione è stata congelata e non riscrive la decisione ex ante. I casi includono falsi positivi, falsi negativi, occasioni mancate, no-trade corretti, dati insufficienti e strategie non applicabili. Non selezionare soltanto esempi che confermano il framework.

### 8. Day Trader Skill — riuso selettivo dell'audit esterno

Repository: https://github.com/Jakeschincariol/day-trader-skill (licenza MIT rilevata nell'audit statico precedente). È una raccolta di skill Claude-oriented con moduli scanner, news, entry, exit, time machine, risk, budget, broker, alerts, analyst e Pelosi tracker. È un repertorio di pattern e workflow, non un runtime compatibile da importare in blocco.

Possibili riusi dopo adattamento: scanner per universo/filtri/watchlist; news/analyst per filing e comunicati con provenance; entry/exit per checklist condizionali; risk/budget come materiale di review, non sostituzione del nostro Risk Engine; alerts per notifiche edge-triggered; time machine come spunto UI di ricerca, non algoritmo statistico da riutilizzare.

Limiti rilevati: orientamento US equities; orchestrazione specifica Claude Code; dipendenze da Yahoo Finance, SEC EDGAR, House Clerk e Alpaca MCP; workflow Alpaca non compatibile con il confine MT5 read-only. Il simulatore time machine campiona barre/slot casualmente e non preserva necessariamente sequenza, autocorrelazione, volatility clustering, regimi, news, spread, costi e slippage: i risultati non sono forecast né prova di edge. Il Risk Manager richiede review di freshness e contesto. Non copiare il repository né renderlo dipendenza architetturale; estrarre singoli algoritmi soltanto dopo review, adattamento provider-neutral e test point-in-time.

### 9. Stato reale e prossime tranche

| Dominio | Stato al 24-11-2026 | Nota |
|---|---|---|
| Data Foundation / MT5 read-only | Implementato iniziale | Non è execution; test non eseguiti |
| Feature, swing, struttura, livelli, regime | Implementato iniziale/parziale | Session/calendar e soglie hanno limiti espliciti |
| Evidence Graph / bundles / Scenario Engine MTF | Implementato iniziale | Configurazioni source-agnostic; nessuna calibrazione |
| Macro Treasury/BLS | Implementato parziale | Source Registry DISCOVERED; consenso/actual publication mancanti |
| News/geopolitica/corporate intelligence | Mancante nel runtime | Specifiche e fonti candidate presenti |
| Options/GEX/dealer positioning/intermarket | Mancante nel runtime | Non inferire senza feed e assunzioni verificabili |
| Knowledge corpus / KME | Parziale | Inventario e primi moduli; corpus non integralmente studiato |
| Adapter Contrarian/AMD/TrendSurfer | Bloccati dal gate | Audit e matrice non equivalgono a implementazione |
| Forecast/no-trade ledger | Prima slice implementata | JSON immutabile; non ancora collegato a CLI/Scenario Engine |
| Research/calibration/causal replay | Mancante/parziale | Non dichiarare edge o metriche validate |
| Risk/portfolio/execution | Mancante nel runtime attuale | MT5 resta read-only |

Ordine di sviluppo immediato:
1. integrare il Forecast & No-Trade Ledger con lo Scenario Engine e registrare snapshot immutabili;
2. estendere il Market History Context dalla prima aggregazione calendar daily/weekly/monthly a sessioni broker verificate, episodi storici e snapshot causali per eventi;
3. collegare il learning loop agli outcome senza alterare le decisioni originali;
4. completare l'audit funzione-per-funzione e il gate dei tre Pine, poi realizzare adapter incrementali;
5. estendere macro/event intelligence (BEA/PCE/FOMC/consensus/actual/revisions), news/geopolitica, corporate drivers Nasdaq, intermarket e options solo dopo verifica delle fonti;
6. costruire benchmark, replay causale, walk-forward e calibrazione; solo dopo valutare opportunity routing e successive fasi operative.

Il completamento tecnico di un modulo non equivale a validazione statistica o autorizzazione al trading.



### 24 novembre 2026 — Prima slice Market History Context collegata ad analyze-mtf

Aggiunto src/market_intelligence/market_history.py e collegato al comando analyze-mtf. Per ogni timeframe richiesto il modulo:
- seleziona esclusivamente barre chiuse dimostrabili al cutoff as_of (available_at = apertura della barra successiva);
- costruisce riepiloghi giornalieri, settimanali e mensili su una finestra lookback configurabile;
- conserva OHLC aggregato, numero barre, rendimento del periodo, range, regime e volatility ratio quando presenti;
- dichiara timezone e base di aggregazione; la base è un periodo di calendario, non una sessione broker;
- espone copertura e periodi in corso, senza inferire dati mancanti.

Nuovi parametri CLI: --history-days (default 90) e --history-timezone (default UTC). Il risultato viene incluso in multi_timeframe_context.json sotto historical_context. Questa slice permette di iniziare la lettura del contesto precedente alla data di avvio, se lo storico è stato acquisito e archiviato.

Limiti: non è ancora un motore di analoghi storici, non etichetta fasi Wyckoff/AMD, non interpreta sessioni/holiday del broker e non ricostruisce vintage macro/news/options non archiviate. Non sostituisce il replay causale di forecast e decisioni. Test scritti in tests/test_market_history.py ma NON ESEGUITI.


### 24 novembre 2026 — Forecast Ledger integrato nel flusso MTF

La pipeline analyze-mtf può ora, solo su opt-in, congelare le valutazioni dello Scenario Engine nel Forecast & No-Trade Ledger. Il bridge è src/market_intelligence/forecast_integration.py; la CLI espone --record-forecast-ledger. Il flag richiede scenari configurati con evaluation rule esplicita e rifiuta un cutoff --as-of manuale, per evitare di spacciare un replay storico per emissione live.

Ogni scenario ACTIVE produce un FORECAST condizionale; ogni stato non attivo produce un NO_TRADE specifico per scenario. Non si usa majority voting. Il record conserva regole originali, risultati trigger/invalidation, evidenze e available_at, cutoff, orizzonte, versioni e hash del contesto. Questo non autorizza ordini e non misura outcome: la prossima tranche è un outcome evaluator point-in-time che usa soltanto la regola congelata e i dati disponibili dopo la fine dell'orizzonte.


### 24 novembre 2026 — Outcome Evaluator: prima regola misurabile

Il Forecast Ledger ora dispone di una prima regola eseguibile e versionata: closed_bar_threshold. L'oggetto evaluation congela timeframe, close, operatore, soglia e policy di osservazione. Il comando evaluate-forecast seleziona l'ultima barra il cui close è provato disponibile entro la fine dell'orizzonte, grazie all'apertura della barra successiva.

L'assenza di una barra eleggibile produce INDETERMINATE, non un fallimento. CONDITION_MET/CONDITION_NOT_MET descrivono esclusivamente il confronto con la soglia congelata. Non sono giudizi sulla bontà della decisione NO_TRADE, sulla redditività o sull'edge. P&L, spread, slippage, costi e causal replay restano da implementare.


### 24 novembre 2026 — Causal Scenario Replay

È stata aggiunta una prima pipeline di replay causale per lo Scenario Engine, con CLI replay-scenarios. La timeline deriva dagli orari di disponibilità delle barre chiuse; a ogni cutoff vengono filtrate le evidenze con available_at e ricalcolati gli scenari, senza usare nodi futuri. I report includono hash degli input e sono immutabili.

Questo replay misura la sequenza degli stati dichiarativi (ACTIVE/WATCH/WAITING/INVALIDATED/INSUFFICIENT_DATA/NOT_CONFIGURED), non il P&L di una strategia. Non è un backtest e non dimostra edge. Il passo successivo è collegare gli stati del replay agli outcome misurati e costruire report di qualità, poi estendere il replay a snapshot macro/news/options storici point-in-time.


### 24 novembre 2026 — Forecast Quality Report descrittivo

Il comando forecast-report riassume i record immutabili e i relativi outcome, mantenendo separati FORECAST e NO_TRADE e raggruppando per scenario e regola di valutazione. Le frequenze osservate sono descrittive e non probabilità predittive; i casi indeterminati sono separati e non vengono trattati come errori. Nessuna metrica di redditività è calcolata. La fase successiva deve definire un execution simulator indipendente prima di produrre P&L, expectancy o profit factor.

### 24 novembre 2026 — Macro-aware Causal Scenario Replay

Il replay causale è stato esteso per ricostruire il Macro Evidence Graph Treasury/BLS a ogni cutoff storico della timeline tecnica. Gli snapshot macro vengono filtrati con first-seen `available_at`; le feature Treasury e BLS vengono ricalcolate al cutoff. Il report conserva hash, node IDs, coverage e latest features con dipendenze esplicite.

Il grafo macro resta separato dalle evidenze tecniche: non si applica majority voting, non si produce un bias direzionale e non si dichiara causalità. Il replay non può ricostruire publication timestamps o vintages non archiviate. Il calendario release BLS, actual publication, consensus/surprise e gli altri domini macro restano prossime tranche.

### 24 novembre 2026 — Prima Episodic Memory dal replay

Il Causal Replay conserva ora Evidence Bundles bullish/bearish e deriva episodi per sequenze contigue di stato dello Scenario Engine. Gli episodi collegano contesto tecnico/macro, dati disponibili, analisi trigger/invalidation, disaccordi e scenario. Gli ID sono deterministici e riferiti al replay sorgente.

La slice è dichiaratamente parziale: decisione, esito e revisione restano NOT_RECORDED/NOT_EVALUATED. Non si inferisce una decisione operativa da ACTIVE o WAITING. Il replay cutoff interval non viene chiamato valid time dell'evento. La prossima integrazione deve collegare forecast/no-trade, decisioni esplicite e outcome, poi costruire retrieval storico per dimensioni verificabili.

### 24 novembre 2026 — BLS Release Calendar point-in-time nel replay

Il replay include ora le versioni locali del calendario CPI/Employment Situation. A ogni cutoff usa l'ultimo snapshot completo per release type già acquisito entro quel momento; revisioni e rimozioni future non vengono anticipate. Scheduled time, first-seen availability e actual publication restano campi distinti. L'actual publication non viene inferita; consenso/surprise e altri calendari macro restano mancanti.

### 24 novembre 2026 — Retrieval relazionale della Episodic Memory

Aggiunto `search-replay-memory` per recuperare episodi locali tramite filtri esatti su strumento, scenario, stato, ipotesi e cutoff temporali. Non si introducono embeddings o similarity score: la ricerca vettoriale rimane opzionale e successiva alla memoria relazionale. Il digest del replay verifica i parametri, non autentica il contenuto del report.
