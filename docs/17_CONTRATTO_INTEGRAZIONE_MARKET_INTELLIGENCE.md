# 17 — Contratto di integrazione della Market Intelligence

Versione: 0.1
Data: 2026-11-23
Stato: SPECIFICA ARCHITETTURALE — da implementare dopo la tracciabilità delle sorgenti e la definizione dei contratti dati.

## 1. Principio fondamentale

Il prodotto non è un bot che attende tre indicatori e combina BUY/SELL. È una Market Intelligence multi-dominio, persistente e point-in-time, che costruisce una rappresentazione coerente del mercato e aggiorna le proprie ipotesi quando arrivano nuove informazioni.

I tre Pine Script sono fonti specializzate di misure, eventi, filtri e lifecycle. Non sono tre strategie indipendenti da votare e non definiscono da soli il contesto. Diventeranno adapter metodologici soltanto dopo la scomposizione completa del loro comportamento.

Il sistema deve descrivere cosa è successo e cosa sta succedendo; spiegare cause plausibili e alternative; collegare prezzo, struttura, liquidità, volatilità, sessioni, macro, intermarket, news e sentiment; costruire scenari alternativi; esporre prove favorevoli/contrarie, trigger e invalidazioni; confrontare previsioni precedenti con gli esiti; e poter concludere che non esiste un'opportunità valida.

Nessuna parte dell'analisi autorizza da sola l'invio di ordini.

## 2. Pipeline logica end-to-end

1. **Data Foundation:** acquisizione timestamped di OHLC, tick volume, spread e metadati broker/feed; news, calendario, dati macro e fonti esterne.
2. **Data Quality & Provenance:** completezza, ritardo, timezone, revisioni, duplicati, feed mismatch, unità e copertura.
3. **Deterministic Market Primitives:** ATR/volatilità, swing/pivot causali, trend, range, sessioni, livelli, FVG, sweep, break/reclaim e proxy volume.
4. **Methodology Adapters:** TrendSurfer, AMD, Contrarian e successivamente Wyckoff, CRT, MSNR, IPDA e framework emersi dal corpus.
5. **Market State & Context:** stato multi-timeframe, regime, sessione, liquidità, volatilità, calendario e contesto macro/intermarket.
6. **Macro & External Intelligence:** dossier eventi, news, ricerca web, analisti/strategist, studi e social/crowd sentiment.
7. **Scenario Intelligence:** scenari bull/bear/sideways/transition, alternative, condizioni, trigger e invalidazioni.
8. **Research Challenge:** controevidenze, contraddizioni, dipendenze duplicate e spiegazioni concorrenti.
9. **Opportunity/Methodology Router:** confronto opportunità per strumento e orizzonte; può non selezionarne nessuna.
10. **Risk/Position Manager:** unico motore deterministico per limiti e qualsiasi futura autorizzazione operativa.
11. **Forecast & Decision Ledger:** snapshot immutabili, motivazioni, decisioni/no-trade, esiti e valutazione.
12. **Briefing & Surveillance:** briefing giornalieri/settimanali, dossier pre/post evento e aggiornamenti intraday significativi.

L'AI può orchestrare ricerca, sintesi, spiegazione, ipotesi e critica. Non sostituisce calcoli deterministici, non inventa osservazioni e non modifica i vincoli del Risk Engine.

## 3. Ruolo concreto dei tre sorgenti Pine

### 3.1 TrendSurfer Pro — trend, momentum, sessioni e reazioni

Famiglie candidate:
- trend e allineamento multi-media;
- volatilità relativa e condizioni ATR;
- sweep e contesto successivo allo sweep;
- BPR/FVG e reazioni;
- Order Block secondo l'algoritmo effettivo del sorgente;
- session range, external rejection e midline rejection;
- TP consensus e anomalous TP;
- eventi K-Candle/MT e segnali del Trade Manager.

Non importare Master Trend come voto indipendente: i componenti e le dipendenze vanno esposti per deduplicare le evidenze. I TP sono consenso di condizioni correlate, non probabilità. Gli Order Block descrivono il codice proprietario, non provano attività istituzionale.

### 3.2 AMD — sequenza range/manipolazione/espansione

Ruolo candidato: riconoscere range/accumulazione, manipolazione e successiva espansione/imbalance in una sequenza temporale esplicita.

L'adapter dovrà conservare range candidate, estremi e periodo; sessione e compressione; sweep side, livello e available_at; timestamp delle tre candele FVG e soglia ATR; prova della sequenza FVG successiva alla manipolazione se richiesta; modalità immediate/retest come eventi distinti; stato e mitigazione della zona.

AMD non deve duplicare il detector FVG comune: il suo valore è contestualizzazione e state machine. Difetti/ambiguità del Pine su array zone, pending, limiti, statistiche e fill non vanno replicati senza correzione documentata.

### 3.3 Contrarian Level Strength PRO — livelli e reazioni contrarian

Può fornire prossimità/avvicinamento al livello; forza di arrivo; compressione/estensione; rejection, break, fake break e sweep; pressione OHLC-volume dichiaratamente proxy; divergenza MACD disponibile solo dopo conferma pivot; contesto HTF e qualità del livello secondo la definizione sorgente.

Il bias di direzione di arrivo non è trend macro. La metrica chiamata probabilità non è calibrata. Il proxy OHLC-volume non è bid/ask delta né order flow istituzionale.

### 3.4 Regola comune

I tre adapter producono evidenze strutturate, non un voto BUY/SELL. Se due detector descrivono lo stesso fenomeno o condividono input, il sistema conserva la dipendenza e non li conta come conferme indipendenti.

Ogni detector può confermare, contraddire, essere neutrale, non applicabile o non produrre evidenza per dati insufficienti. L'assenza di segnale non è prova contraria.

## 4. Contratto comune di ogni evidenza

Ogni evento/feature metodologica deve conservare:
- event_id, source_system, source_script, versione e methodology_id;
- strumento, feed/provider e timeframe;
- event_type, direzione e semantica esatta;
- origin_time, event_time, available_at e observed_at;
- livelli/prezzi/valori e unità;
- input, parametri e versione formula;
- filter mask e condizioni superate/non superate;
- riferimenti a primitive/eventi da cui dipende;
- stato provisional/confirmed/invalidated/expired;
- qualità e copertura dati;
- fonte e riferimenti a documento/pagina;
- limiti, incertezza e note.

Per pivot, zone, FVG, session range, BPR, OB e segnali MTF, il tempo grafico/origine non va confuso con il momento in cui l'informazione diventa conoscibile. Ogni record deve essere ricostruibile come era noto allora.

## 5. Macro, intermarket e calendario

Sorvegliare Fed e banche centrali; CPI/PCE/PPI, NFP, occupazione, salari e crescita; tassi policy, curva Treasury e rendimenti reali; USD/DXY e valute; oro, Nasdaq e strumenti correlati; energia/materie prime quando rilevanti; geopolitica, politica economica, commercio e sanzioni; calendario, aste, discorsi, verbali e comunicazioni ufficiali.

Per CPI/PCE/NFP/FOMC:
1. registrare consenso e timestamp dello snapshot prima della pubblicazione;
2. conservare precedente e revisioni distinguendo dato iniziale e revisionato;
3. acquisire indicatori anticipatori/nowcast solo con fonte e timestamp;
4. costruire scenari sopra/in linea/sotto consenso;
5. separare previsione del dato, pricing pre-evento e previsione della reazione;
6. descrivere canali di trasmissione plausibili e condizioni che li rafforzano/indeboliscono;
7. dopo il rilascio confrontare actual/consensus e analizzare reazione iniziale, follow-through e reversal.

Niente regole automatiche come "dato caldo = oro short": la reazione dipende da aspettative, pricing, revisioni, dettagli del dato, rendimenti reali, USD e regime.

## 6. Internet research, fonti esterne e social sentiment

### 6.1 Ricerca esterna

Per gli scenari rilevanti, cercare fonti primarie ufficiali, ricerca accademica/istituzionale, analisi di economisti/strategist/desk e commenti di trader/community. Lo scopo è stress-testare la tesi interna, scoprire dati trascurati e trovare argomenti contrari, non copiare il consenso.

Conservare autore, publisher, URL, data pubblicazione/accesso, strumenti/orizzonte, affermazioni supportate, evidenze e limiti. Distinguere fatti, interpretazioni e previsioni. Valutare competenza specifica, trasparenza, conflitti e track record verificabile. Popolarità e follower non sono verità.

### 6.2 Social listening e crowd sentiment

Modulo separato per Reddit e altre piattaforme/community accessibili e sostenibili. Finnhub, Reddit API e altri provider sono candidati, non integrazioni approvate: verificare endpoint, copertura XAUUSD/Nasdaq, storico, rate limit, latenza, licenze/termini, retention e costi. Approccio zero-cost-first, senza presumere accesso gratuito o completo.

Misurare separatamente:
- volume/attenzione e variazione rispetto alla baseline;
- sentiment direzionale;
- intensità linguistica, senza confonderla con probabilità;
- dispersione/disaccordo e polarizzazione;
- velocità del cambiamento;
- distribuzione per piattaforma, argomento e finestra;
- numerosità, copertura e qualità del campione.

Gestire bot, spam, duplicati, cross-post, campagne coordinate, sarcasmo, ticker ambigui, contenuti fuori tema e bias di selezione. Conservare snapshot point-in-time nel rispetto delle licenze/policy. Con copertura scarsa o campione non rappresentativo, dichiararlo e non produrre un aggregato fuorviante.

Retail sentiment, sell-side consensus, COT, futures open interest, opzioni e flussi ETF sono fonti diverse: non fonderle in un unico indicatore. L'uso contrarian del sentiment è un'ipotesi da validare out-of-sample, non un segnale automatico; il sentiment può restare estremo durante trend, squeeze o catalizzatori persistenti.

### 6.3 Integrità

Ogni dato esterno/sentiment è marcato observed, derived, estimated, missing o placeholder. Placeholder statici (es. LONG 82%) non entrano in analisi, score, forecast o routing. Dati stimati non si presentano come osservazioni reali.

## 7. Adaptive Methodology & Opportunity Router

Il Router valuta più metodologie per strumento e timeframe, non una modalità unica per tutta la giornata. Framework candidati: macro/swing e intermarket; TrendSurfer/trend; AMD/IPDA; Contrarian; Wyckoff; CRT; MSNR; ulteriori metodologie scoperte nel corpus.

Per ciascun framework definire regimi/timeframe applicabili, prerequisiti, input, eventi, trigger, invalidazioni, orizzonte, evidenze contrarie, failure modes e stato di validazione.

Il Router deve valutare applicabilità, mantenere proposte parallele su orizzonti diversi senza fonderle, individuare conflitti, deduplicare evidenze dipendenti, confrontare qualità dati/rischio evento/liquidità/spread, spiegare esclusioni e poter concludere NO_OPPORTUNITY o WAIT.

Non può creare segnali mancanti, trasformare inferenze in fatti o ignorare invalidazioni.

## 8. Scenario Intelligence e Research Challenge

Ogni scenario contiene tesi/orizzonte; stato bull/bear/sideways/transition; evidenze favorevoli e contrarie con provenienza; indipendenza/dipendenze; trigger e invalidazioni; catalizzatori e rischio evento; incertezza/copertura/dati mancanti; framework applicati/esclusi; spiegazioni alternative; stato hypothesis/active/triggered/invalidated/expired.

Il passaggio di challenge formula il miglior argomento contrario, verifica correlazioni/doppio conteggio, cerca fonti dissonanti e specifica cosa falsificherebbe la tesi. L'AI deve poter dissentire dall'utente e da una propria analisi precedente.

## 9. Ciclo operativo e briefing

- **Mattutino:** giorno precedente e overnight, livelli/reazioni, contesto settimanale/mensile, macro/intermarket, news, calendario, scenari, trigger e rischi.
- **Settimanale:** intera settimana conclusa; il lunedì include il venerdì precedente. Valutare struttura, regime, macro, forecast e qualità delle ipotesi.
- **Mensile/storico:** collegare mese, trimestre e regime storico senza ripartire da zero.
- **Intraday:** aggiornare per cambiamento significativo (break/reclaim, nuovo swing, cambio regime, release macro, news materiale, invalidazione scenario, variazione volatilità/liquidità), non a ogni tick.
- **Pre/post evento:** dossier point-in-time, sorpresa, reazione multi-asset e valutazione forecast.

Ogni briefing dichiara timezone, cutoff, periodo, sessione, fonti, qualità e lacune dati.

## 10. Forecast Ledger e valutazione

Registrare anche no-trade, attese e scenari non attivati. Ogni snapshot è immutabile e contiene ciò che era noto allora. Le valutazioni successive aggiungono esito senza modificare la previsione originaria.

Misurare accuratezza per orizzonte; calibrazione solo se esistono probabilità formalmente prodotte e dataset sufficiente; qualità trigger/invalidazioni; falsi positivi/negativi; performance per regime/strumento/sessione/metodologia; valore incrementale di macro/news/sentiment rispetto al baseline; robustezza out-of-sample e a costi/assunzioni.

Non usare win rate isolato per dichiarare edge. Evitare leakage temporale, survivorship, narrative fitting e selezione ex-post.

## 11. Confini AI e determinismo

**Deterministico:** parsing dati, timestamp, feature, pivot causali, eventi, livelli, risk limits, sizing, simulazioni, ledger e controlli integrità.

**AI assistita:** ricerca e confronto fonti, estrazione argomenti, sintesi news, classificazione qualitativa, ipotesi, scenari, controargomentazioni e spiegazioni. Ogni output AI cita evidenze e distingue osservazione da inferenza.

L'AI non inventa prezzi/dati/sentiment/fonti, non attribuisce flussi istituzionali senza prova, non presenta score euristici come probabilità, non sovrascrive snapshot, non modifica Risk Engine e non invia ordini in questa fase.

## 12. Sequenza di implementazione e gate

1. Completare audit statico funzione-per-funzione dei tre Pine, input, call site, filtri, alert e lifecycle.
2. Completare matrice primitive comuni, dipendenze, timestamp e semantiche divergenti.
3. Definire schema canonico evidenze/eventi e provenance.
4. Completare Data Quality, Market State e snapshot MTF.
5. Definire e validare adapter metodologici in replay, uno alla volta, senza duplicare primitive.
6. Integrare KME e corpus PDF con fonti/pagine/casi studio.
7. Verificare provider macro/news/social e termini/costi prima degli adapter esterni.
8. Costruire Scenario Intelligence, Research Challenge e Forecast Ledger.
9. Implementare Router adattivo e unico Risk/Position Manager.
10. Attivare briefing e surveillance event-driven.

Nessun adapter prima della matrice completa. Nessun provider esterno è dichiarato integrato finché endpoint, dati e licenze non sono verificati. Test possono essere scritti ma non eseguiti secondo il vincolo attuale; niente Actions/CI. Nessun ordine reale.

## 13. Documenti collegati

- docs/11_BLUEPRINT_OPERATIVO_MARKET_INTELLIGENCE.md — visione prodotto e ruolo indicatori.
- docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md — requisiti macro, news, social, router e forecast.
- docs/13_MATRICE_TRACCIABILITA_PINE.md — tracciabilità sorgenti.
- docs/15_ANALISI_DETTAGLIATA_CONTRARIAN.md — audit Contrarian.
- docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md — audit TrendSurfer.
- docs/03_REGISTRO_AVANZAMENTO.md e docs/04_HANDOFF_NUOVE_CHAT.md — avanzamento e ripresa.

Questo documento collega requisiti prodotto e futura architettura tecnica; non dichiara implementate le capacità descritte.


## 14. Crosswalk tra evidenze comuni e rischio di doppio conteggio

| Dominio | TrendSurfer | AMD | Contrarian | Regola d'integrazione |
|---|---|---|---|---|
| Trend | Master Trend, EMA stack, VIDYA, Butterworth, SuperTrend, MT candles | EMA Master | EMA/HTF/SuperTrend come filtri e bias di arrivo | Una sola famiglia di contesto trend con componenti dipendenti; i voti compositi non sono conferme aggiuntive. |
| Sweep/liquidità | Sweep 1 e 2 su swing pivot, sweep master window | Sweep di estremi del range di accumulazione | Sweep/reclaim presso livello configurato | Un evento canonico di breach/reclaim può alimentare adapter distinti; preservare definizione, pivot availability, range/level provenance e filtri. |
| FVG/imbalance | FVG a tre barre come input BPR e BPR lifecycle | FVG con soglia ATR, sequenza e retest | Non è un detector FVG principale | Un solo detector FVG base; soglie, contesto AMD e pairing BPR sono adapter/lifecycle, non copie del detector. |
| Livelli | PDH/PDL/PDC, session high/low/mid, OB, MT lines | Accumulation high/low e manipulation extreme | Profili/livelli manuali e qualità/touch | Level Registry tipizzato: origine, timeframe, metodo, available_at, lifecycle e gerarchia; non fondere livelli con provenienza diversa. |
| Rejection/acceptance | OB, session external/midline, EMA750, VIDYA, Butterworth, MT line, anomalous TP line | Retest FVG e conferma di fase | Rejection, fake break, break, reazione al livello | Primitive OHLC comuni, geometrie specifiche per adapter; distinguere touch, wick rejection, body reclaim, acceptance e close confirmation. |
| Volume | Relative volume, Volume Strength, up/down candle volume | Non è la base della sequenza principale | Proxy pressione OHLC-volume | Conservare feed e semantica; nessuna di queste misure è automaticamente aggressor-side order flow. |
| Volatilità | ATR score, ATR Mode EMA(TR,750), ATR14 label, VIDYA ATR200 | ATR14 e soglie range/FVG/SL | ATR14 e strength normalization | Feature registry con formula e periodo; non un singolo campo ATR sovrascritto. |
| Tempo/sessione | time filters, 15m session ranges, LTF 1m reconstruction | tre sessioni con offset UTC fisso | HTF/session filters | Session engine IANA/DST condiviso, ma preserva le finestre e i confini originali come configurazioni distinte. |
| Momentum/divergence | RSI/Stochastic/MACD/CCI/EMA e TP consensus | non centrale al pattern AMD | MACD divergence e proxy momentum | Cluster di dipendenza prezzo/momentum; quorum per famiglie indipendenti, non numero grezzo di oscillatori. |
| Trade management | Trade Manager visuale con entry/SL/TP/partial/BE/trailing | gestione trade e piramidazione | simulazione entry/exit proprietaria | Non importare le simulazioni come Risk Engine. Ricostruire solo le osservazioni; Risk/Position Manager unico e indipendente. |

### 14.1 Come il Router userà la crosswalk

Il Router non assegna punti a ogni segnale come se fossero voti. Costruisce un grafo di evidenze: primitive di base, eventi derivati, adapter che li hanno qualificati, dipendenze e controevidenze. Un break di swing osservato da due adapter può essere una sola evidenza di prezzo con due interpretazioni metodologiche; un FVG AMD e una BPR TrendSurfer possono condividere una delle zone sorgente e non devono diventare due prove indipendenti senza dimostrare informazione incrementale.

Le proposte metodologiche restano distinte per timeframe/orizzonte. Per esempio una tesi macro/swing su XAUUSD può essere neutrale o rialzista mentre un setup contrarian intraday è short su un livello; il sistema non deve forzare una media direzionale, ma descrivere la coesistenza, i trigger, le invalidazioni e il rischio di conflitto/esposizione.



## 15. Ulteriore normalizzazione delle evidenze TrendSurfer

Le ultime tranche di audit (docs/16 sezioni 47–52; docs/13 TS-G84…TS-G96) precisano ulteriori confini che l'architettura MIE deve rispettare:

- **Master Trend:** esportare separatamente stato EMA/RSI, evento crossover EMA4/5, gate candle, Master Trend line, rejection e first touch. La tabella e il trigger condividono dati e non sono conferme indipendenti.
- **Master Trend line:** ogni linea deve avere un ID e conservare open-price, origine, durata e touch/rejection. Un first touch OHLC intrabar è provisional; rejection con wick/body e close è un evento diverso.
- **Order Block:** separare impulso di creazione, zona candidata, conferma, mitigation/invalidation, expiry e rejection. Non chiamare automaticamente OB "istituzionale": il detector sorgente usa z-score di variazione close, breakout di close e una candela selezionata per estremo wick nel lookback. La semantica del codice non prova ordini istituzionali.
- **Butterworth/VIDYA:** mantenere istanze/formule e rejection detector distinti; non confondere linea visualizzata con valore calcolato, né volume candle-direction con order flow.
- **KCandle:** il pattern sorgente è engulfing del corpo, non necessariamente dell'intero range. Linee, Golden Area, bar coloring e alert hanno gate parzialmente accoppiati; un toggle grafico non deve controllare il calcolo nel MIE.
- **Volumi:** qualsiasi accumulo per candela verde/rossa va etichettato come proxy OHLC/candle-direction. Dati mancanti durante warmup non diventano zero implicito.
- **Filter masks:** ogni evento conserva la maschera dei filtri realmente applicati al suo call site. Non esiste una maschera universale ereditata da tutti i detector.

Il Router deve costruire scenari usando questi eventi come evidenze tecniche con provenienza, qualità e dipendenze. Li confronta con contesto macro, news, intermarket e sentiment social/web; nessuna singola metodologia può sostituire la lettura complessiva del mercato.


## 16. Contratto canonico per Order Block e zone di origine impulso

L'audit TrendSurfer (docs/16 sezioni 53–54; docs/13 TS-G97…TS-G104) impone di non assumere che i tre framework chiamino "Order Block" lo stesso oggetto. Ogni adapter deve dichiarare il proprio algoritmo. Per il detector TrendSurfer la zona nasce da un impulso Z-score della variazione close e breakout del massimo/minimo dei close precedenti; la candela base è selezionata per estremo wick nel lookback, senza requisito di colore opposto. La box può essere retrodatata, ma l'evento è disponibile solo quando l'impulso è confermato.

Il contratto comune per zone price-action deve contenere almeno: `zone_id`, `zone_type`, `methodology_id`, `source_event_id`, `origin_time`, `available_at`, `top`, `bottom`, `direction`, `selection_rule`, `creation_filter_mask`, `rejection_filter_mask`, `active_from`, `expiry_at/bar`, `mitigation_policy`, `invalidation_reason`, `source_timeframe` e `confidence_status`. L'etichetta "institutional" non va usata come fatto osservato senza dati indipendenti che la giustifichino.

### 14.2 Vincoli adapter derivati dall'audit OB/BPR/Entry Router

L'adapter TrendSurfer non deve appiattire Order Block e BPR in semplici booleani LONG/SHORT.

**Order Block**
- Conservare formula Z-score, finestra, soglia, breakout su close e algoritmo effettivo di selezione base candle. Non reinterpretare il tooltip come “last opposing candle”.
- Conservare separatamente impulso origin bar, base candle origin bar e available_at (barra in cui l'impulso qualifica la zona).
- Modellare i gate di creazione e rejection come fasi differenti, con la filter mask effettiva e la motivazione di ogni gate.
- Conservare top/bottom, direzione, timeframe, origine, stato, birth bar, mitigazione close-through, expiry, overlap policy e zone ID.
- Distinguere zone candidate, zone attive, mitigate ed expired. Non eliminare la zona solo perché non è più disegnata.
- Esportare la geometria rejection completa (wick endpoint, candle body, threshold e zone ID); un flag aggregato non è sufficiente.

**BPR**
- Un evento In/Out deve contenere BPR ID, FVG source IDs, direzione, bounds, close precedente/corrente, tipo transizione e timestamp.
- Separare BPR event validity da entry eligibility: l'evento può essere valido mentre un secondo filtro master impedisce l'entry.
- Rendere esplicita la filter mask BPR (time, EMA BPR, MT Candle, SuperTrend) e quella dell'entry (master filters completi). Evitare che un alert valido sia interpretato come autorizzazione di trade.
- Se più BPR generano lo stesso evento sulla barra, preservare l'elenco delle zone coinvolte invece di un singolo booleano.

**Entry Router**
- Ogni adapter deve dichiarare trigger, input dependencies, filter mask versionata, dati mancanti, stato provisional/confirmed, origine e motivazione di pass/fail.
- Il Router deve ricevere eventi tipizzati e valutarne dipendenze/correlazioni; non può sommare il trigger e i suoi filtri come prove indipendenti.
- Tenere separati signal_detected, scenario_compatibility, entry_eligibility, risk_eligibility, paper_execution e visualization. Un trigger Pine non è una raccomandazione né un ordine.
- Conservare le differenze tra close-confirmed e intrabar/provisional. Nessun first-touch OHLC va promosso a rejection confermata.


## 17. Contratto di filter mask e stato dati

L'audit (docs/16 sezioni 55–56; docs/13 TS-G105…TS-G110) dimostra che i filtri dichiarati "Master" non sono applicati uniformemente a tutti i detector. Il MIE deve salvare per ogni evento una `filter_mask` effettiva, con campi `filter_id`, enabled, result (`pass`/`fail`/`unknown`/`not_applicable`), input snapshot, feature value, reason e call_site. La configurazione globale da sola non permette di ricostruire perché un segnale sia passato.

Un dato mancante (es. linea SuperTrend non ancora disponibile) non deve diventare automaticamente `pass`. Nel MIE lo stato `unknown` deve rimanere distinto da `pass`; il Router decide se una metodologia può operare con dati incompleti e lo dichiara nello scenario. Analogamente, warmup, feed missing e feature non calcolabile non devono essere sostituiti implicitamente con zero.

Ogni briefing, scenario e forecast deve conservare uno snapshot versionato delle configurazioni e dei dati disponibili al momento della valutazione. Cambiare soglia, timeframe, timezone, filtro o adapter non può riscrivere retroattivamente gli eventi o le previsioni già registrate.


## 18. Detector, consumer e filter mask non universali

La matrice call-site TrendSurfer in docs/16 sezione 57 (rilievi TS-G111…TS-G114 in docs/13) mostra che non esiste un unico filtro globale applicato a tutti i segnali. La stessa famiglia di evento può avere condizioni diverse nel detector, nell'alert, nell'entry router e nel Trade Manager. Perciò ogni consumer deve dichiarare la propria policy, senza ereditare implicitamente la mask di un altro modulo.

Il contratto evento deve separare:
1. `raw_observation`: fenomeno prezzo/volume/tempo osservato;
2. `detector_event`: evento qualificato da geometria e stato del detector;
3. `filter_assessment`: valutazione per una specifica metodologia/consumer;
4. `opportunity_candidate`: eventuale opportunità derivata;
5. `alert_delivery`: notifica;
6. `paper_trade_simulation`: simulazione esplicita, mai ordine reale.

Il Router può chiedere a più metodologie di valutare lo stesso evento, ma deve conservare le rispettive filter mask e dipendenze. Un evento non deve cambiare identità perché è consumato da un'altra strategia; un alert non deve trasformarsi in fill; una simulazione non deve essere confusa con execution.

### 14.3 Alert delivery, deduplica e Telegram

- Un evento canonico può essere pubblicato su più canali, ma deve mantenere un solo event_id e una deduplication/idempotency key.
- Separare detector/event generation, conferma temporale, alert policy, formatter e provider delivery. Un alert intrabar/provisional non diventa confermato perché è stato consegnato.
- Le famiglie di alert devono avere policy esplicite (once-per-bar, close-confirmed, threshold crossing), con available_at e stato provisional/confirmed.
- Le notifiche TradingView legacy che espongono contemporaneamente alertcondition e alert() non devono generare doppie notifiche nel MIE.
- Telegram è un provider opzionale: usare un serializer JSON affidabile, credenziali in secret store e un outbox/log di consegna. Non costruire JSON per concatenazione di stringhe.
- L'eventuale integrazione Telegram non deve essere confusa con ordini, fill o stato broker. La consegna è un'operazione separata dall'analisi e dal Forecast Ledger.

## 19. Volume, candle proxies e qualità del dato

- Separare tick volume, exchange volume, broker volume e aggressor-side bid/ask delta. Non chiamare order flow una misura basata soltanto su volume della candela o posizione close nel range.
- Ogni feature volume deve dichiarare formula, periodo SMA, feed/source, sessione, strumento, timeframe e stato di disponibilità. Volume/SMA non disponibile o denominatore nullo produce unknown/unavailable, mai zero sintetico.
- Tenere distinti i due score TrendSurfer: Triangle volume score con SMA(20) hardcoded e Volume Strength con periodo SMA configurabile. Stessa formula apparente e default coincidente non li rendono la stessa feature.
- Il lato bull/bear derivato da close/open è candle-direction proxy; un filtro EMA aggiuntivo non lo trasforma in classificazione aggressor-side.
- La catena IIR custom dei triangoli e il filtro Butterworth sono feature diverse; se entrambe sono presenti nello stesso detector, registrare dipendenza/gate e non contarle come due osservazioni indipendenti di order flow.
- Presentation e alert non devono essere accoppiati: showVolStrengthLabels e hide-on-triangle sono stati di rendering legacy, non condizioni per calcolare o pubblicare l'evidenza canonica.

## 20. Time eligibility e presentation state

- Il Time Engine deve rappresentare finestre temporali come intervalli espliciti con timezone IANA, DST, calendario e confini; non assumere che più finestre siano mutuamente esclusive.
- Nessuna finestra abilitata può significare “nessuna restrizione temporale” soltanto se tale comportamento è esplicitamente configurato; non inferire fail/pass da una lista vuota.
- Separare session eligibility, session identity, session range visualization e bar-color overlays. Il colore di una candela non è un evento di mercato autonomo se non esiste un detector con semantica e provenance.
- Un parametro di estensione grafica può essere anche una finestra di validità di un detector/entry: modellare separatamente object rendering lifetime e event/entry eligibility lifetime.
- I toggle UI devono essere classificati per call site: presentation-only, detector enable, data/lifecycle gate, alert delivery o combinazioni; il nome del controllo non basta.

## 21. Alert event time vs delivery frequency

- Il tempo dell'evento (event_time/available_at), il suo stato (provisional/confirmed) e la frequenza di delivery sono campi distinti.
- Le condizioni dichiarate tramite alertcondition non definiscono da sole la frequenza: per i consumer TradingView legacy la frequenza è selezionata dall'utente nella configurazione dell'alert. Le chiamate alert() possono invece avere frequenza codificata nel sorgente.
- Il MIE non deve retrodatare l'evento all'orario di consegna né confondere “once per bar close” con la disponibilità originaria del dato.

## 22. Cross-source audit — primitive condivise e semantiche non equivalenti

La presenza dello stesso nome nei tre sorgenti non autorizza a unificare formula, evento o lifecycle. La normalizzazione avviene a livello di primitive misurabili e di eventi tipizzati; le regole metodologiche restano negli adapter.

| Famiglia | TrendSurfer Pro | AMD | Contrarian Level Strength PRO | Regola di convergenza |
|---|---|---|---|---|
| Trend/context | Master Trend composito, EMA stack, VIDYA, Butterworth, SuperTrend, MT candles | EMA Master e contesto fase | Bias di arrivo, EMA/HTF/SuperTrend come filtri | Feature trend condivise, ma stato, trigger e gate sono distinti. Una tabella composita non è una conferma aggiuntiva rispetto ai suoi componenti. |
| Swing/liquidity | Pivot swing con barre a destra; sweep same-bar breach/reclaim e delayed close re-entry | Estremi del range di accumulazione; manipolazione entro manLook/sessione | Sweep/reclaim presso livello configurato e soglia ATR | Un solo raw price event; preservare livello target, pivot confirmation, pattern, breach/reclaim e available_at. Le interpretazioni metodologiche restano separate. |
| FVG/BPR | FVG a tre candele come sorgente; pairing BPR e lifecycle dedicato | FVG con soglia ATR, sequenza e retest/immediate entry | Non è un detector FVG primario | Un FVG canonico con source candle IDs e formula versionata; BPR è un composite zone event che referenzia gli FVG sorgente, non un secondo FVG indipendente. |
| Order Block/levels | OB price-action da Z-score e breakout close; PDH/PDL/PDC, session levels e MT lines | Accumulation high/low e manipulation extreme | Profili/level presets e livelli di supporto/resistenza | Level Registry comune ma tipizzato. OB, accumulation range e livello manuale non sono lo stesso oggetto. L'etichetta institutional non è un fatto senza dati indipendenti. |
| Rejection/acceptance | OB, session external/midline, EMA750, VIDYA, BF, MT line e TP anomaly line | Retest FVG e conferma di fase | Wick rejection, fake break, break, sweep e reazione livello | Primitive OHLC comuni; geometrie e stati distinti: touch, penetration, reclaim, wick rejection, body hold, acceptance e close confirmation. |
| Volume | Relative volume, Volume Strength, candle-direction volume; feed può essere tick volume | Non è base della sequenza principale | Proxy pressione OHLC-volume, non bid/ask delta | Volume feature con feed/source e formula; non chiamare order flow senza aggressor-side data. |
| Volatilità | ATR score, ATR Mode EMA(TR,750), ATR14, VIDYA ATR200 | ATR14 e soglie per range/FVG/SL | ATR14 e normalizzazioni di forza/soglia | Feature registry per formula, periodo, smoothing, unità e timeframe. Nessun campo ATR universale sovrascritto. |
| Tempo/sessione | Tre time filters, finestre sessione 15m, ricostruzione LTF 1m, timezone legacy UTC+1 fisso | Tre sessioni con offset UTC fisso | Filtri temporali/session e contesto HTF | Time Engine IANA/DST condiviso; ogni metodologia mantiene session windows, calendario e cutoff originali. |
| Momentum/divergence | RSI, Stochastic, MACD, CCI, EMA e quorum TP | EMA Master; fase è il nucleo del pattern | MACD divergence e score/pressure proxy | Feature calcolate una volta, dipendenze esplicite e cluster correlati. Il numero di oscillatori non equivale a numero di conferme indipendenti. |
| Trade management | Simulazione Trade Manager con entry/SL/TP/partial/BE/trailing | Trade lifecycle e piramidazione | Simulazione entry/exit propria | Non importare i tre simulatori come Risk Engine. Conservare le osservazioni storiche, poi un solo Risk/Position Manager deterministico. |

### 22.1 Principio raw event → methodology interpretation

Un medesimo movimento di prezzo può produrre:
- una raw observation di breach/reclaim su un livello;
- un evento sweep TrendSurfer con pivot e filtri propri;
- una fase manipulation AMD rispetto a un accumulation range;
- una reazione Contrarian su un livello configurato.

Questi eventi possono essere collegati allo stesso raw observation, ma non sommati come tre prove indipendenti. Il Router valuta le interpretazioni, le dipendenze e l'informazione incrementale. Se due adapter osservano lo stesso swing break, l'identità del raw event resta unica; cambiano le qualificazioni e le ipotesi metodologiche.

## 23. Contratto canonico per eventi cross-methodology

Ogni evento derivato da una primitive condivisa deve conservare almeno:

- Identità: event_id, event_type, event_schema_version, raw_observation_id.
- Contesto: instrument_id, venue/feed, timeframe, session_id, timezone/calendar.
- Tempo: origin_time, observed_at, available_at, confirmed_at (se applicabile), state provisional/confirmed/invalidated.
- Geometria: direction, price, zone_top/bottom o level_id, source candle IDs, swing/pivot origin e pivot confirmation.
- Provenienza: source_indicator, methodology_id, adapter_version, source_event_ids, formula_version e configuration_snapshot_id.
- Qualificazione: pattern_variant, threshold/ATR normalization, filter_mask per call site, pass/fail/unknown reason, evidence_family e correlation_group.
- Lifecycle: active_from, expiry, mitigation/invalidation policy, invalidation_time/reason.
- Qualità: data_quality, missing_features, feed_volume_type, lookahead/repaint risk e confidence_status non probabilistico.

Le regole di identità devono essere deterministiche e versionate. Due adapter che consumano la stessa osservazione non creano automaticamente due raw event; generano due interpretazioni collegate. Se non è possibile dimostrare che una seconda evidenza aggiunge informazione indipendente, il Router deve mantenerla nello stesso correlation group e non sommare il suo peso.

## 24. Gate di completamento prima degli adapter

Prima di scrivere adapter o modificare runtime, la revisione incrociata deve confermare per ogni famiglia:

1. Formula/algoritmo esatto per ciascun sorgente, inclusi parametri hardcoded e default.
2. Identità della primitive comune e differenze metodologiche che devono restare adapter-specific.
3. Origin time, available_at, causal confirmation, realtime/provisional behavior e rischio repaint.
4. Lifecycle completo: creazione, update, mitigazione, invalidazione, expiry e retention.
5. Filter mask effettiva per detector, alert e consumer downstream.
6. Dipendenze e correlation groups per prevenire doppio conteggio.
7. Dati richiesti, missingness, feed semantics e fallback dichiarati.
8. Separazione compute/display/alert/simulation e mapping di tutti gli input con side effect.
9. Test case deterministici derivati dal sorgente e piano di replay/validation; i test possono essere scritti ma non eseguiti finché resta il vincolo corrente.
10. Tracciabilità al sorgente PDF e decisione esplicita: reuse primitive, adapter, oppure non portare una feature.

Il gate non dichiara i sorgenti validi o profittevoli. Stabilisce soltanto che la loro logica è stata compresa abbastanza da poter essere tradotta senza inventare equivalenze o duplicare segnali.

## 25. Decision register — reuse, adapter-specific state e legacy da non importare

| Componente | Decisione | Perché |
|---|---|---|
| OHLCV bars, timestamp, symbol metadata | Reuse come Data Foundation canonica | È il substrato comune; ogni feed mantiene venue, timezone, session e volume semantics. |
| True Range / ATR | Reuse engine parametrico con varianti nominate | Periodo e smoothing diversi (ATR14, EMA(TR,750), ATR200 ecc.) devono coesistere; non sovrascrivere una singola colonna ATR. |
| Swing/pivot | Reuse detector causale parametrico | Conservare left/right bars e available_at dopo la conferma; adapter consuma pivot con policy proprie. |
| Level Registry | Reuse modello, non algoritmo di generazione | PD levels, session ranges, AMD accumulation bounds, Contrarian manual levels e TS OB hanno origine/lifecycle differenti. |
| FVG primitive | Reuse detector base solo se la formula canonica copre le varianti; altrimenti detector versionati | TS e AMD condividono pattern a tre candele ma soglie, contesto, retest, availability e lifecycle non coincidono. |
| BPR pairing/lifecycle | Adapter TrendSurfer specifico | È un composite di FVG con pairing, mitigazione e filtri propri; non è un FVG generico. |
| AMD accumulation/manipulation/expansion | Adapter AMD specifico | È una state machine sequenziale con range, finestra, primo lato manipolato e sessione; non riducibile a sweep generico. |
| Contrarian level quality/decision score | Adapter Contrarian specifico, score non probabilistico | Profili, nearest level, touch count, quality e decision tree sono dipendenti da livelli configurati e non sono una strategia universale. |
| Sweep raw observation | Reuse evento base breach/reclaim; adapter per qualificazione | Le tre metodologie qualificano target, pivot, range, soglie e sequenza in modo differente. |
| Trend features | Reuse feature primitive, adapter per composite state | EMA, RSI, Stochastic, SuperTrend, Butterworth, VIDYA non sono voti indipendenti; i composite state restano source-specific. |
| Volume features | Reuse normalizzazione feed-aware, adapter per proxy | Candle ratio, candle direction volume e OHLC pressure proxy non sono bid/ask delta. |
| Session/time engine | Reuse motore IANA/DST, configurazioni adapter-specific | Sostituire offset fissi con timezone corrette non deve alterare retroattivamente le sessioni storiche originali. |
| Pine scores/probabilities | Legacy-only per confronto | Non sono calibrati e non possono essere importati come probabilità MIE. |
| Pine alerts/dashboard/colors | Presentation/delivery legacy | Non sono eventi canonici; i side effect dei toggle devono essere separati nel MIE. |
| Pine trade simulations | Legacy-only per analisi dei limiti | Non sono un Risk Engine validato e non devono diventare ordini o sizing operativo. |

### 25.1 Criterio per condividere una primitive

Una primitive viene condivisa soltanto se coincidono: definizione matematica, unità, timestamp/availability, dati necessari, causalità, trattamento dei missing, lifecycle e significato economico. Se differisce anche una sola proprietà che cambia la semantica dell'evento, si condivide al massimo il calcolo sottostante con parametri/versione espliciti, mantenendo adapter o event type distinti.

Esempio: lo stesso pattern di tre candele può alimentare FVG AMD e FVG TrendSurfer solo se formula, direzione e timestamp coincidono; soglia ATR, fase AMD, retest, BPR pairing e mitigation restano attributi/consumer distinti. Non si deve “normalizzare” cancellando proprio le differenze che rendono riconoscibile la metodologia sorgente.

## 26. Liquidity & Sweep — confronto puntuale dei tre sorgenti

### 26.1 La primitive comune non è un segnale sweep

I tre sorgenti condividono soltanto osservazioni di prezzo rispetto a un riferimento. Il riferimento può essere un pivot swing confermato, un livello manuale configurato o il bordo di un range di accumulazione. Il MIE deve quindi separare:

1. **Reference level:** oggetto tipizzato con ID, origine, prezzo/bounds, timeframe, sessione, validità e available_at.
2. **Raw interaction:** relazione OHLC/close con il reference level, senza attribuire intenzione o metodologia.
3. **Pattern geometry:** sequenza misurabile di touch, wick penetration, close-through, reclaim o re-entry.
4. **Methodology qualification:** regole specifiche del sorgente e relative filter mask.
5. **Context state:** eventuale finestra temporale successiva (es. Sweep Master) che deriva da un evento già qualificato.

Non esiste un livello universale né un evento raw chiamato liquidità istituzionale. La primitive comune è la misurazione causale delle interazioni prezzo-livello.

### 26.2 TrendSurfer Pro — due varianti di sweep su pivot

Il riferimento è l'ultimo swing high/low generato da pivot con swingLenSweep_TS barre a sinistra e a destra (default 5). L'indice del pivot è retrodatato, ma il livello è disponibile soltanto dopo le barre destre di conferma. L'adapter deve mantenere pivot_origin_time e pivot_available_at distinti.

Il sorgente definisce due pattern separati:

- same_bar_wick_reclaim: bearish high > lastSwingHigh && close < lastSwingHigh; bullish low < lastSwingLow && close > lastSwingLow. La stessa candela attraversa il livello con il wick e chiude nuovamente dall'altro lato.
- delayed_close_reentry: una delle close precedenti entro sweepLookback_TS era oltre il livello e la close corrente torna al di qua. Non richiede che il wick della barra corrente riattraversi il livello.

Il detector finale applica time filter, EMA750 direzionale (default ON), filtri VIDYA/VWAP locali (default OFF), Volatility Score, BPR Master, ATR Mode, MT Candles Master e SuperTrend Master. Non applica Butterworth né usa direttamente i toggle VWAP/EMA750 Master: i gate locali sweep sono autonomi. lastSweepBar si aggiorna soltanto dopo che il pattern ha superato i filtri; Sweep Master consente poi altri detector entro N barre dall'ultimo sweep qualificato (default 5). Il detector non usa il proprio Sweep Master, evitando dipendenza circolare.

### 26.3 AMD — manipulation rispetto a un accumulation range

AMD non usa il pivot swing né il livello nearest manuale. Costruisce un range rolling da highest(high, accLen) e lowest(low, accLen); il range è candidato ad accumulazione se la sua ampiezza è <= ATR × accWidth (default 2 ATR) e la barra appartiene a una sessione abilitata. Ogni barra che continua a soddisfare la condizione aggiorna/sovrascrive range e confini temporali, resettando i flag di manipolazione.

Dopo la fine dell'accumulazione, entro manLook barre e in sessione:
- manipulation-high viene attivata dal primo high > accHigh; l'estremo segue poi il massimo successivo;
- manipulation-low viene attivata dal primo low < accLow; l'estremo segue poi il minimo successivo;
- il primo lato impedisce l'attivazione dell'altro per quel range.

Questa attivazione non richiede un close reclaim immediato del bordo. Il setup bearish successivo richiede FVG con gap low[2] - high > ATR × fvgThreshold e close < accHigh; il setup bullish richiede low - high[2] > ATR × fvgThreshold e close > accLow, oltre al gate EMA Master se attivo. La sequenza implementata è quindi range compresso → prima escursione oltre un bordo → FVG qualificato con close rientrata rispetto al range. Non è equivalente al wick-sweep/reclaim TrendSurfer o Contrarian.

Ulteriore caveat causale: il sorgente non impone che la prima candela del FVG (bar_index−2) sia successiva alla barra di manipolazione. Conservare i tre timestamp FVG e quello della manipolazione; finché non è verificata la sequenza, classificare il pattern come amd_range_manipulation_fvg_candidate, non come espansione post-manipolazione rigorosamente sequenziale.

### 26.4 Contrarian Level Strength PRO — sweep sul livello configurato più vicino

Il riferimento è il livello non nullo più vicino al close, scelto dai profili utente (fino a quattro profili × sei livelli); in caso di parità prevale il primo livello nell'ordine del codice. Il matching profilo usa sottostringa ticker e può collidere. Il livello nearest può cambiare dinamicamente, quindi ogni evento deve congelare level ID, prezzo, profilo e snapshot di configurazione al momento dell'osservazione.

Sweep bearish: high > level + ATR × sweepATR e close < level; bullish: low < level − ATR × sweepATR e close > level (default sweepATR=0.05). È un wick breach con close reclaim sulla stessa barra, come geometria generale TrendSurfer same-bar, ma cambia il reference level e la soglia. Non dipende da un pivot swing confermato né da una sequenza di accumulazione. La direzione di arrivo/bias è un'altra feature e non è il livello né il trend macro.

La classificazione reaction ha priorità tra assorbimento proxy, divergenza, sweep, fake break, break, rejection, touch e prealert; la stringa può nascondere eventi simultanei. Il MIE deve conservare i flag/eventi simultanei e non importare un singolo enum prioritario come verità esclusiva. Le decisioni raw OF/sweep precedono alcuni filtri di forza, compressione, estensione e qualità: il filtro SuperTrend opzionale interviene dopo la raw decision. Non trasferire questa precedenza come policy universale.

### 26.5 Tassonomia canonica proposta

La Data Foundation deve produrre osservazioni atomiche e non interpretative. Il layer di primitive può esporre:

| Primitive/evento | Definizione neutrale | Campi essenziali |
|---|---|---|
| level_touch | Range OHLC interseca il prezzo/bounds del riferimento | reference_id, bar_id, overlap geometry |
| wick_penetration | High supera un upper level o low scende sotto un lower level | penetration_side, extreme_price, distance |
| close_through | Close termina oltre il riferimento | close_side, close_price |
| same_bar_reclaim | Nella stessa barra c'è wick penetration e close di ritorno | penetration + reclaim side, bar_id |
| delayed_close_reentry | Una close precedente era oltre il livello e una close successiva rientra | outside_bar_id, reentry_bar_id, lookback |
| range_boundary_excursion | High/low oltrepassa un bordo di range registrato | range_id, boundary, first_side, extremum |
| range_reentry_close | Close torna all'interno del range dopo un'escursione | excursion_id, reentry_bar_id |
| qualified_sweep | Interpretazione adapter-specific dopo pattern e filter mask | methodology_id, pattern_variant, filter_assessment |

Questi eventi non sono automaticamente bullish/bearish signal, stop hunt, absorption o prova di ordini. Direzione e significato dipendono dal riferimento e dalla regola adapter.

### 26.6 Contratto evento e causalità

Ogni reference level deve includere reference_id, reference_type (swing_pivot, configured_level, accumulation_boundary, session_level, prior_period_level, altro), source_methodology, source_config_id, origin_time, available_at, price/bounds, timeframe, session/calendar, active_from e expiry/invalidation.

Ogni interazione deve includere interaction_id, reference_id, bar_id, OHLC utilizzato, origin_time, observed_at, available_at, lato penetrato, wick extreme, close side, distanza in prezzo/tick/ATR versionato, pattern_variant, source_event_ids, provisional/confirmed, data_quality e lookahead_risk.

Per pivot confermati, origin_time è la barra del pivot ma available_at è la barra in cui le right bars lo confermano. Per livelli manuali, available_at è il momento in cui la configurazione è stata attivata/versionata. Per range AMD, il boundary è disponibile quando il range candidato è effettivamente definito; il suo inizio storico non deve retrodatare la conoscenza del range.

### 26.7 Regole anti-doppio conteggio

- Un singolo OHLC bar che supera e recupera lo stesso prezzo produce una raw interaction identificata una volta. TrendSurfer e Contrarian possono emettere due qualificazioni metodologiche collegate allo stesso raw_observation_id, non due raw sweeps indipendenti.
- same_bar_reclaim e delayed_close_reentry sono pattern distinti anche se condividono lo stesso pivot.
- Una manipolazione AMD è collegata al range_id e non va contata come sweep di swing se il riferimento è il bordo di accumulazione.
- Il successivo FVG è una nuova osservazione/feature collegata alla manipolazione, non una seconda prova indipendente del medesimo wick breach. La sua sequenza temporale va verificata.
- Sweep Master TrendSurfer è uno stato derivato da qualified_sweep recente, non un nuovo evento di liquidità.
- Contrarian absorption proxy, pressure score e sweep possono condividere la stessa candela e lo stesso livello: raggrupparli per correlation group, senza sommare automaticamente i pesi.
- I tre simulatori trade e le relative statistiche non sono conferme di qualità del liquidity event.

### 26.8 Decisioni aperte prima dell'implementazione

1. Stabilire se il Level Registry esistente in liquidity.py debba ospitare tutti i reference types o se serva un registry generale separato da swing/pool lifecycle.
2. Specificare la formula ATR per ogni soglia: AMD/Contrarian/TrendSurfer usano parametri Pine con smoothing e periodi che non vanno presunti equivalenti all'ATR SMA attuale.
3. Definire se le interazioni sono valutate intrabar provisional e confermate a close, mantenendo separati i dati disponibili.
4. Decidere la policy per più livelli coincidenti o sovrapposti: un wick può interagire con più reference IDs nello stesso bar.
5. Per AMD, definire una variante stretta che richieda FVG origin successivo alla manipulation availability, senza alterare retroattivamente la variante sorgente.
6. Definire un event deduplication key deterministico basato su feed/instrument/timeframe/bar/reference/pattern, ma mantenere separati i methodology event IDs.
7. Non modificare ancora liquidity.py, fvg.py o i detector runtime: prima chiudere le definizioni e i test case causali.

## 27. FVG & BPR — confronto dei sorgenti e contratto di zona

### 27.1 La geometria base FVG e le varianti non coincidono

La geometria minima a tre candele è:
- Bullish gap: low della terza candela > high della prima; zona tra first.high e third.low.
- Bearish gap: high della terza candela < low della prima; zona tra third.high e first.low.

Questa geometria è già implementata in src/market_intelligence/fvg.py. Il detector Python richiede barre ordinate, timestamp univoci e OHLC validi; considera la terza candela completata e assegna available_at all'apertura della barra successiva. Non implementa soglia ATR, close filter sulla candela centrale, contesto di range, pairing, mitigazione o retest.

**TrendSurfer BPR source FVG** aggiunge un vincolo: bullish richiede anche close della candela centrale > high della prima; bearish richiede close della candela centrale < low della prima. Quindi il suo insieme di FVG è più selettivo della geometria base Python. Il BPR non è il FVG: è un composite zone derivato dal pairing del nuovo FVG con FVG candidati precedenti.

**AMD FVG** usa la geometria del gap a tre candele con ampiezza strettamente maggiore di ATR × fvgThreshold (default 0.1 ATR), e aggiunge il contesto: manipolazione precedente del bordo accumulation e close della barra corrente rientrata rispetto al bordo del range (bear close < accHigh; bull close > accLow). Non richiede il filtro close della candela centrale presente nel detector FVG di TrendSurfer. Il gap deve inoltre essere ricondotto a un pattern AMD, non classificato come FVG generico qualificato.

**Contrarian Level Strength PRO** non implementa un detector FVG/BPR primario. Può produrre sweep/rejection/quality presso livelli manuali; la futura Market Intelligence potrà osservare un FVG come contesto indipendente, ma non attribuirlo al sorgente Contrarian.

### 27.2 FVG come primitive geometrica parametrica

Decisione: mantenere un'unica base geometrica causale a tre candele, senza imporre un unico set di filtri metodologici. L'evento base deve registrare:
- fvg_id deterministico, direction, lower/upper/midpoint;
- first/middle/third candle IDs e timestamp;
- source instrument/feed/timeframe e formula_version;
- origin_time (prima candela) e detected_at/available_at (fine della terza candela, o timestamp effettivo di conferma);
- gap_size assoluto, tick-normalized e ATR-normalized con identificazione esatta della variante ATR;
- state provisional/confirmed e data_quality.

Le varianti devono essere nominate e versionate:
- fvg_geometry_3bar: solo gap geometrico;
- trendsurfer_bpr_source_fvg: gap geometrico + middle candle close filter;
- amd_atr_context_fvg: gap geometrico + soglia ATR + riferimento al range/manipulation AMD.

Non duplicare il calcolo OHLC del gap in tre moduli; implementare predicate/qualificazioni versionate sopra la geometria comune. Se un predicate cambia la direzione, i confini, l'available_at o il significato dell'evento, deve produrre un event type/version distinto.

### 27.3 Causalità e realtime

La disponibilità non coincide con l'origine grafica del FVG. Le tre candele devono essere registrate separatamente; il gap non è noto alla prima candela. Il detector Python attuale attende l'apertura della barra successiva alla terza, quindi è conservativo e causalmente stabile.

I sorgenti Pine possono valutare condizioni con la barra terza ancora in formazione: il gap può apparire/scomparire intrabar. TrendSurfer BPR HTF usa request.security senza un contratto esplicito di HTF bar chiusa; la zona HTF in formazione è provisional. AMD invia alert FVG once_per_bar e il suo pattern usa OHLC della barra corrente: non equiparare il primo alert a conferma close. Il MIE deve poter registrare candidate/provisional, confirmed-at-close e HTF-confirmed senza retrodatare available_at.

Per AMD, il pattern stretto di sequenza richiede che la prima candela FVG sia successiva alla manipulation availability. Il Pine sorgente non impone tale condizione: mantenere la variante fedele come source-compatible candidate e definire una variante strict_sequential separata. Non correggere retroattivamente il sorgente.

### 27.4 BPR TrendSurfer: composite pairing, non secondo FVG

Il BPR deve referenziare uno o più FVG sorgente tramite source_fvg_ids. Il codice usa quattro relazioni geometriche di inclusione/intersezione; non impone che i due FVG abbiano direzioni opposte, benché il tooltip lo suggerisca. Un nuovo FVG può generare più BPR e gli FVG precedenti possono essere riutilizzati finché non mitigati. Quindi più BPR possono dipendere dallo stesso FVG e non sono evidenze indipendenti.

Il BPR eredita la direzione del FVG più recente. La sua identità deve comprendere ordinamento e identità dei source FVG, formula di pairing, bounds dell'intersezione e versione del detector. Se in futuro si decide di imporre FVG opposti, la regola dovrà essere una nuova versione di pairing, non una modifica silenziosa alla definizione legacy.

### 27.5 Lifecycle: FVG, BPR e pending setup sono tre oggetti

Non fondere i tre lifecycle:

**FVG source zone**
- AMD: opzioni wick, close o touch; wick/close mitigano quando oltrepassano il bordo opposto, touch al primo overlap.
- TrendSurfer: FVG candidati sono rimossi secondo la regola di mitigazione collegata al processo BPR; non c'è expiry temporale esplicito nel pool candidati.
- Il difetto statico AMD-G01 (array fvgZones senza var) può impedire persistenza del tracking; non replicarlo. Va confermato su TradingView prima di proporre una patch al Pine.

**BPR composite zone**
- Mitigazione configurabile Wick o Close e percentuale di profondità; la zona mitigata viene rimossa dagli array attivi, mentre il box può restare congelato come display.
- Filtro EMA BPR governa la visibilità, non la validità o la membership attiva. Una BPR invisibile può ancora qualificare il BPR Master Filter.
- HTF BPR deve conservare timeframe sorgente e stato provisional/confirmed.

**AMD pending retest**
- È un setup in attesa, non una FVG zone né un BPR.
- Il touch è OHLC overlap e il prezzo d'ingresso simulato è fissato al bordo vicino; non è prova che il mercato abbia eseguito a quel prezzo.
- Il pending sorgente non ha creation/expiry/invalidation/provenance sufficienti; al touch viene rimosso prima del gate EMA/capacità, quindi può essere perso come blocked. Il MIE deve usare stati espliciti created, eligible, touched, blocked, consumed, expired e invalidated.

### 27.6 Contratto BPR e relazioni di dipendenza

BPR payload minimo:
- bpr_id, direction, top/bottom, midpoint, pairing_version;
- source_fvg_ids (almeno due), source directions, source origin/available times;
- overlap/intersection case e geometria di calcolo;
- timeframe, session/calendar, feed, config snapshot;
- created_at/available_at, state provisional/confirmed/active/mitigated/expired;
- mitigation type, threshold/depth, event time e invalidation reason;
- display state separato da active validity;
- filter assessment BPR Master separato dal detector e dal consumer entry.

Una BPR non crea una seconda osservazione indipendente di gap: è una relazione composita tra FVG. Le dipendenze devono essere esplicite nel grafo evidenze e nei correlation groups.

### 27.7 Decisioni prima del runtime

1. Mantenere fvg.py come base geometrica; estendere solo dopo test causali e senza rimuovere l'attuale contratto disponibile_at.
2. Implementare le varianti TS/AMD come predicate versionati con parametri e contesto espliciti, non duplicando il detector base.
3. Separare FVG source lifecycle, BPR pairing/lifecycle e AMD pending retest lifecycle.
4. Decidere e documentare la policy di conferma intrabar vs close per ogni feed/timeframe.
5. Definire la regola di pairing BPR legacy (anche same-direction) e una eventuale variante corretta separata.
6. Conservare source_fvg_ids e deduplicare le dipendenze: molte BPR da un FVG non sono molte prove.
7. Nessuna modifica a fvg.py, BPR, AMD o adapter in questa fase; prima completare le altre famiglie e il gate di review.

## 28. Price Levels, Ranges e Order Blocks — Level Registry senza appiattire i lifecycle

### 28.1 Tre famiglie di riferimenti e una distinzione fondamentale

Il MIE deve distinguere almeno:
- **Point level:** prezzo singolo, statico o derivato (manuale, previous day, session high/low, swing pivot).
- **Range reference:** coppia top/bottom con un intervallo e un lifecycle (AMD accumulation range, dealing range).
- **Zone object:** area derivata da un pattern o da un'origine candela (TrendSurfer Order Block, BPR/FVG zone).

Un'astrazione comune può indicizzare e identificare questi oggetti, ma non deve imporre a tutti lo stesso stato o la stessa regola di invalidazione. Un pivot non è un OB; un livello manuale non è un range di accumulazione; una zona OB non è una singola linea.

### 28.2 Contrarian — livelli manuali profilati e nearest dinamico

CLS carica fino a quattro profili strumento, ciascuno con sei livelli e pesi configurabili. Il mapping simbolo usa substring matching e il primo profilo corrispondente prevale: può produrre collisioni e non identifica univocamente broker/contratto. Il nearest level è il livello non nullo con minima distanza assoluta dal close; in parità prevale il primo nell'ordine del codice. Il livello successivo sopra/sotto è calcolato separatamente.

I livelli non hanno una semantica intrinseca (PDH, session, swing, weekly, volume profile, manuale): il sorgente conserva prezzo e peso utente. Il nearest può cambiare da barra a barra; i conteggi touch e lo stato gestito possono quindi passare a un altro riferimento. Ogni evento deve congelare profile_id, configured_level_id, price, weight, source/config snapshot e nearest-selection timestamp. Il peso è metadata utente, non qualità oggettiva.

### 28.3 AMD — accumulation range come range state, non Level Registry point

AMD calcola highest(high, accLen) e lowest(low, accLen) su finestra rolling. Se l'ampiezza è <= ATR × accWidth e la barra appartiene a una sessione abilitata, sovrascrive accHigh/accLow e accStartBar/accEndBar; i flag di manipolazione vengono resettati mentre la condizione continua. Il range è quindi un candidato rolling che si aggiorna, non un livello consolidato immutabile.

Dopo la fine della condizione, il primo superamento di accHigh o accLow avvia la manipolazione e blocca l'altro lato. Il range può poi essere consumato/azzerato quando si forma un FVG qualificato. Il MIE deve creare un range_id con snapshot/versioni dei bounds, valid_from, available_at, update sequence, session, ATR variant e stato; i due bordi sono figli del range e non due livelli indipendenti. La finestra storica accStartBar/accEndBar non deve retrodatare la disponibilità del range.

### 28.4 TrendSurfer — point levels e zone distinte

TrendSurfer contiene più sorgenti di prezzo:
- PDH/PDL/PDC da barra giornaliera precedente, tramite request.security con high[1]/low[1]/close[1] e lookahead_on; i dati sono riferiti alla giornata completata e diventano utilizzabili all'inizio del periodo successivo. I touch alert sono range-intersection intrabar/once_per_bar, non close-confirmed break.
- Session high/low e midline, creati dal Session Engine con finestre session-specific; l'aggiornamento dei livelli dipende dai toggle showTokyo/showLondon/showNewYork, che nel sorgente agiscono anche da data gate. External rejection richiede close break oltre il bordo, flag persistente e successivo wick retest/hold con body interamente oltre il bordo. Midline rejection è un detector diverso e non richiede breakout precedente.
- Swing high/low, provenienti da pivot confermati con right bars; origine grafica e available_at sono differenti.
- Order Block, una zona price-action derivata da impulso Z-score e breakout dei close. La base è scelta tramite lowest low (bull) / highest high (bear) nel lookback, senza richiedere candela opposta. L'intera wick range della base diventa zona; la box è retrodatata ma disponibile soltanto alla barra impulso.
- Master Trend line, TP anomaly line e BPR/FVG sono altri oggetti geometrici con consumer e scadenze proprie; non vanno convertiti automaticamente in point level.

### 28.5 Order Block TrendSurfer — zona con lifecycle dedicato

La creazione richiede impulso close-change Z-score, candela direzionale, breakout dei close precedenti, filtro EMA locale e una specifica filter mask (time, VWAP, EMA750, Butterworth, Sweep, BPR, ATR Mode e SuperTrend; senza Volatility Score e MT Candles Master). La funzione di creazione applica anche un secondo gate EMA sull'estremo della base candle. La rejection ha una mask più ampia e una geometria specifica: wick endpoint dentro la zona, candle color coerente e close-to-extreme superiore alla percentuale della zona. Non richiede close oltre il bordo esterno.

Lifecycle: bull si invalida con close sotto bottom, bear con close sopra top; expiry quando age > max_age_ob. Il semplice touch non mitiga progressivamente la zona. Overlap prevention è same-direction only. show_bullish_ob/show_bearish_ob controllano anche la creazione; show_rejections_ob governa il detector, mentre show_midline_ob è display. Il MIE deve separare zone active/mitigated/expired, creation eligibility, rejection event e rendering.

La formula non prova ordini istituzionali: usare order_block_candidate o impulse_origin_candle_zone, non una dichiarazione fattuale di presenza di ordini bancari.

### 28.6 Stato del repository e riuso possibile

Il modulo src/market_intelligence/liquidity.py contiene oggi:
- previous day/week/month high/low con available_at all'inizio del periodo successivo;
- cluster di swing high/low confermati in equal-high/equal-low pools;
- tracking point-in-time ACTIVE → TESTED → SWEPT/BROKEN, senza inferire INVALIDATED senza regola esplicita.

Il modulo src/market_intelligence/sessions.py costruisce session high/low su finestre locali esplicite con timezone IANA e DST, disponibili al primo bar open dopo la fine sessione.

Questi moduli sono primitive utili ma non costituiscono ancora un Level Registry generale. Mancano profili manuali CLS, range state AMD, zone OB/BPR/FVG e lifecycle per tipologia. Non estendere il tracker puntuale esistente a zone senza introdurre un modello tipizzato.

### 28.7 Decisione architetturale proposta

Introdurre in fase di design un **Reference Registry** tipizzato, non un unico oggetto level monolitico:
- ReferenceBase: reference_id, instrument/feed, source_methodology, source_config_id, reference_type, origin_time, available_at, timeframe, session/calendar, state e provenance.
- PointLevel: price, side/role (high/low/close/neutral), weight/source priority, validity window.
- RangeReference: top/bottom, rolling/frozen, boundary IDs, update sequence, first-side manipulation state.
- ZoneReference: top/bottom, origin candle/event, selection rule, creation filter mask, active lifecycle, mitigation/expiry/invalidation.
- Interactions: eventi point/range/zone collegati al reference_id; non duplicare la stessa osservazione OHLC se più riferimenti vengono attraversati nella stessa barra.

Il Registry indicizza e risolve identità, disponibilità e provenienza; i detector mantengono regole di selezione, aggiornamento e invalidazione specifiche. La selezione nearest CLS è una query/adapter, non il comportamento predefinito del Registry. I livelli daily/session e gli swing pools restano generati dai moduli esistenti, con possibilità di registrazione nel Registry.

### 28.8 Decisioni aperte prima del codice

1. Definire la chiave univoca del PointLevel manuale CLS: provider/broker/instrument/contract + profile + slot + version.
2. Decidere se Reference Registry sia un catalogo sovraordinato ai moduli liquidity/sessions o se questi debbano emettere direttamente oggetti tipizzati.
3. Definire lifecycle range AMD: rolling_candidate, frozen, manipulated_high/low, consumed, expired/invalidated.
4. Definire lifecycle zone OB distinto da FVG/BPR e dalla loro mitigazione; non riutilizzare un'unica enum.
5. Definire come più point levels e zone sovrapposte vengono restituite alla stessa interazione OHLC; non selezionare soltanto il nearest quando il compito è sorveglianza completa.
6. Decidere la policy per gli effetti dei toggle legacy (es. show session/OB) separando compute_enabled da render_enabled.
7. Nessuna modifica a liquidity.py, sessions.py o runtime in questa fase.

## 29. Trend & Momentum — primitive quantitative, stati compositi e trigger

### 29.1 Distinguere feature, contesto, trigger e filtro

Il MIE non deve avere un singolo campo trend_direction ottenuto sommando indicatori eterogenei. Separare:
1. **Primitive quantitative:** EMA/SMA, slope, distanza prezzo-media, RSI, Stochastic, MACD line/signal/histogram, SuperTrend line/direction, Butterworth e VIDYA con formule versionate.
2. **Context state:** stack/allineamento delle medie, trend regime, momentum state e timeframe context, con componenti esplicite.
3. **Trigger event:** crossover, threshold crossing, divergence pivot-confirmed, engulfing o flip; evento con available_at e stato provisional/confirmed.
4. **Filter assessment:** gate locale o master che abilita un consumer specifico.
5. **Methodology interpretation:** Master Trend TrendSurfer, bias/score Contrarian o semplice EMA gate AMD.

Un valore EMA, una condizione close > EMA e un segnale composito che usa la stessa EMA non sono tre conferme indipendenti.

### 29.2 TrendSurfer — Master Trend composito

Il contesto tabellare MT richiede EMA4 > EMA5, RSI14 > 50 e close sopra EMA21, SMA50, EMA55, EMA89 ed EMA750 (bearish speculare). Il trigger Master Trend richiede anche crossover EMA4/EMA5 sulla barra corrente, RSI direzionale, close oltre tutte le medie e un gate candle: Stochastic K >52/<48 oppure breakout EMA89 confermato nel time filter oppure KCandle engulfing valido. Si aggiungono time filter, master/local filters specifici.

La tabella MT e il trigger Master Trend condividono gli stessi ingredienti. Current Trend è una terza sintesi: Very Bull/Bear con tutti i componenti; Bull/Bear se close ed EMA750/VIDYA sono concordi; altrimenti neutral. Sono tre rappresentazioni/stati con dipendenze sovrapposte, non tre prove.

Il Master Trend genera anche una linea al prezzo open della barra segnale. La successiva rejection e il first touch sono eventi separati: rejection richiede wick attraversante e open/close entrambi dal lato corretto; first touch richiede soltanto intersezione OHLC e può essere intrabar. Nessuno dei due va fuso con il trigger crossover originario.

### 29.3 TrendSurfer — Butterworth, VIDYA, Stochastic e KCandle

- **Butterworth:** IIR ricorsivo custom a 2 poli (default length 20) o 3 poli. Non sostituire con EMA/SMA. La rejection è wick touch + body hold rispetto alla linea, con EMA locale e filter mask dedicata; il Master BF è un gate distinto.
- **VIDYA:** coefficiente adattivo basato su CMO assoluto, momentum 20, length 10 e smoothing SMA(15) sul risultato ricorsivo. Con band_distance=0 le bande coincidono con la linea. Il flip di regime azzera gli accumulatori volume up/down; il relativo volume è classificato dal segno della candela, non aggressor-side.
- **Stochastic:** per KCandle/first stochastic candle usa Stoch(10) smoothed K=3 e D=3; K>52 bullish, K<48 bearish, transizioni/neutralità sono eventi distinti. Il TP system usa un'altra istanza Stochastic 14/3/3: non riutilizzare lo stesso feature ID.
- **KCandle:** engulfing del body tra due candele (open/close), non engulfing completo di high/low. È riutilizzato come gate candle Master Trend e in altri overlay; il suo riuso non crea conferme indipendenti.

### 29.4 Contrarian — contesto, non trend engine

CLS usa SuperTrend (ATR 10, factor 3) e un filtro opzionale controtrend, disattivato per default. Con default blockAgainstST=false, SuperTrend influenza score/UI e non blocca la decisione raw. Il contesto MTF usa EMA fast/slow 9/21 sul timeframe superiore (default 15m), ma la barra HTF aperta può mutare realtime. La divergenza MACD 12/26/9 usa pivot prezzo e histogram con left/right 5; available_at è la conferma dopo le barre destre, non l'origine del pivot.

La direzione di arrivo (close vs close[lookback]) è una feature di breve periodo e alimenta un bias contrarian; non è trend macro, struttura HH/HL o trend regime. Il MIE deve mantenere distinti arrival_direction, swing_structure, moving_average_context, momentum_state e SuperTrend context.

### 29.5 AMD — EMA Master come gate, non come strategia trend

AMD non implementa un motore autonomo di trend/momentum paragonabile al Master Trend o al contesto CLS. Usa EMA Master (default EMA750) come gate direzionale: long se close > EMA; short se close < EMA, sia nella qualificazione FVG sia nel retest pending. È una condizione di ammissibilità del setup AMD, non un evento trend indipendente e non una conferma aggiuntiva da sommare al pattern accumulation/manipulation/FVG.

### 29.6 Feature registry e compatibilità matematica

Per ogni feature quantitativa registrare: formula/versione, input source (close/hl2/ohlc), periodo, smoothing/seed, timeframe, warmup, missingness, bar confirmation policy, timezone/feed e parametri. La stessa EMA può essere riutilizzata soltanto se strumento/feed, timeframe, source, periodo, smoothing e disponibilità coincidono; i consumer mantengono filter assessment separati.

Non assumere equivalenza tra:
- ATR Pine ta.atr (RMA/Wilder) e ATR SMA corrente in features.py;
- RSI Pine e una futura implementazione con smoothing differente;
- Stochastic 10/3/3 e Stochastic 14/3/3;
- Butterworth IIR e EMA/SMA;
- VIDYA custom e una generica moving average adattiva;
- SuperTrend instances con ATR period/factor diversi;
- valori HTF in formazione e barre HTF chiuse.

I moduli runtime attuali features.py/regime.py/structure.py coprono OHLC, TR, ATR SMA, realized volatility, range/body, swing causali, directional efficiency, ATR ratio e structure breaks. Non risultano ancora feature engine canoniche per EMA, RSI, Stochastic, MACD, SuperTrend, VIDYA o Butterworth. Non introdurre formule isolate prima della specifica e dei test di confronto.

### 29.7 Correlation groups e anti-doppio conteggio

- TrendSurfer MT table, MT trigger, Current Trend e relativi EMA/RSI stack condividono componenti: cluster MT_COMPOSITE.
- EMA750 AMD, EMA750 TrendSurfer e filtri EMA locali possono condividere il calcolo numerico soltanto quando parametri e serie coincidono; la loro qualificazione metodologica resta distinta.
- Contrarian SuperTrend score/filter e TrendSurfer SuperTrend Master/TP SuperTrend sono istanze separate se periodo/factor/consumer differiscono.
- Contrarian MACD divergence e MACD feature generale condividono la stessa serie base soltanto se parametri/timeframe/feed coincidono; la divergenza pivot è un evento derivato con ritardo di conferma.
- Stochastic gate Master Trend, KCandle bar color, first stochastic candle e TP Stochastic usano smoothing/periodi e consumer differenti; non contare più output della stessa istanza come più evidenze.
- VIDYA, Butterworth, EMA stack e RSI possono essere correlati per esposizione al trend; il Router deve usare dependency graph e correlation groups, non sommare voti nominali.

### 29.8 Decisioni prima del runtime

1. Definire Feature Registry e cache per istanze identiche, con formula/source/timeframe/warmup/version.
2. Specificare esattamente EMA, RSI, Stochastic, MACD, SuperTrend, VIDYA e Butterworth prima di implementarle.
3. Stabilire la policy HTF: provvisorio intrabar e confermato a close, con timestamp distinti.
4. Mappare ogni stato composito ai componenti sorgente e registrare i correlation groups.
5. Mantenere Master Trend/CLS/AMD come adapter metodologici distinti; nessun trend score universale.
6. Non implementare ancora feature runtime o adapter; prima completare Rejection/Acceptance e le altre famiglie.

## 30. Rejection & Acceptance — geometrie comuni, interpretazioni distinte

### 30.1 Non esiste un singolo evento rejection

La parola rejection copre fenomeni diversi nei sorgenti. Il MIE deve rappresentare prima le geometrie osservabili, poi la qualificazione metodologica. Distinguere:
- wick_touch: high/low interseca il reference;
- wick_penetration: estremo supera il reference;
- body_side: open e close restano dallo stesso lato;
- close_side: close sopra/sotto il reference;
- same_bar_reclaim: wick oltre il reference e close rientrata nella stessa barra;
- close_break: close termina oltre il reference;
- failed_break/reentry: una close precedente era oltre e una successiva torna indietro;
- break_retest_hold: close rompe, una barra successiva ritesta e il corpo mantiene il lato esterno;
- zone_endpoint_inside: estremo wick termina dentro una zona, senza attraversarla completamente;
- midline_cross_body_hold: wick attraversa la midline ma il body resta da un lato.

Queste geometrie possono coesistere sulla stessa barra e rispetto a più reference. Non aggregarle in un enum esclusivo né attribuire automaticamente causalità, intenzione istituzionale o inversione.

### 30.2 Contrarian — rejection, break, fake break e sweep su point level

Il riferimento è il livello configurato nearest:
- rejectUp: high > level e close < level; wick oltre una resistenza e close di ritorno sotto;
- rejectDown: low < level e close > level; wick sotto un supporto e close di ritorno sopra;
- breakUp/breakDown: close attraversa il livello rispetto alla close precedente;
- fakeUp/fakeDown: una barra precedente ha chiuso oltre il livello e la barra corrente chiude di nuovo dall'altro lato;
- sweepShort/sweepLong: la stessa geometria di wick breach + close reclaim, ma con estensione minima ATR (default 0.05).

Rejection non richiede una soglia minima wick; sweep sì. Fake break è multi-bar e non è lo stesso pattern di sweep same-bar. La priorità della stringa reaction può nascondere eventi simultanei; i flag atomici devono essere preservati. La raw decisione di OF/sweep precede alcuni filtri strength/compression/extension/quality; SuperTrend è un gate opzionale successivo. Non trasferire questa priorità ai detector MIE.

### 30.3 AMD — manipolazione, FVG e retest non sono rejection generiche

La manipulation AMD inizia al primo wick oltre accHigh o accLow; non richiede close reclaim sulla stessa barra. La successiva qualificazione FVG richiede gap ATR e close tornata rispetto al bordo del range. La sequenza è un pattern range/manipulation/FVG e non una rejection isolata del livello.

Il pending retest AMD è attivato da semplice overlap OHLC con la zona FVG. Il sorgente rimuove il pending prima di controllare capacità e EMA e assume ingresso al bordo vicino. Non richiede una candle rejection, close reclaim o body hold. Il MIE deve emettere distintamente fvg_zone_touched, pending_setup_touched, entry_eligibility e fill_assumption; non chiamare il touch una rejection o un fill osservato.

### 30.4 TrendSurfer — rejection detector specifici

- **Master Trend line:** wick attraversa la linea generata al prezzo open della candela segnale; open e close devono rimanere dalla parte corretta. La linea ha expiry configurabile; il loop restituisce il primo match e può perdere line ID.
- **Master Trend first touch:** basta intersezione OHLC entro la finestra della linea; non richiede body hold né close confirmation. È un touch, non una rejection.
- **Butterworth / VIDYA:** wick tocca la linea e il body resta interamente dal lato direzionale; candle color e EMA locale più filter mask dedicata. VIDYA rejection usa vidya_value anche quando il punto non è visibile nel plot.
- **EMA750 rejection:** per bull candela verde, low <= EMA750 e body interamente sopra EMA750; bear speculare. Il toggle showEMA750Rejection abilita il detector, alert e modalità entry; la mask non include VWAP Master.
- **Order Block rejection:** wick endpoint deve restare dentro la zona, candle color coerente e close-to-extreme oltre la soglia percentuale della zona. Non richiede close fuori dal bordo esterno; attraversamento completo del bordo lontano non qualifica.
- **Session external rejection:** close break oltre session high/low, stato break persistente e successivo wick retest/hold con body interamente oltre il bordo. È un pattern sequenziale break_retest_hold, non un singolo wick rejection.
- **Session midline rejection:** wick attraversa midline e body resta da un lato; non richiede precedente break del session high/low. È un detector distinto dall'external rejection.
- **BPR In/Out:** transizione close-to-close dentro/fuori dalla zona, non wick rejection; evento e consumer entry hanno filter mask differenti.

Ogni famiglia ha filter mask, toggle e timing propri. Il MIE deve mantenere detector_event, filter_assessment, alert_event e entry_eligibility separati. Un first touch non può diventare rejection confirmed; un break-retest hold non va retrodatato al primo break.

### 30.5 Acceptance: termine da usare con cautela

Una close oltre un livello è close_break, non automaticamente acceptance. Un body che resta oltre il bordo durante un retest è un break_retest_hold candidate; per dichiarare acceptance confirmed il MIE deve definire una regola esplicita di persistenza/close, numero di barre, retest e invalidazione. Nessuno dei tre sorgenti fornisce una definizione universale di acceptance che possa essere importata tale e quale.

Il pattern Session External TrendSurfer è la variante più vicina a break → retest → body hold, ma conserva il nome e la regola adapter-specifica. Non generalizzarlo a tutti i livelli o a ogni close oltre un confine.

### 30.6 Payload canonico e causalità

Ogni evento di interazione deve conservare:
- reference_id/zone_id/line_id e reference_type;
- raw bar OHLC, wick extreme, open/close side e bounds;
- geometry flags indipendenti (touch, penetration, close_break, reclaim, body_hold, retest, zone_endpoint_inside);
- pattern_variant e methodology_id;
- event origin, observed_at, available_at, confirmed_at e provisional/confirmed;
- first_break_event_id e retest_event_id per pattern sequenziali;
- filter mask per detector/alert/entry consumer;
- config snapshot, source candle IDs, timeframe, session e timezone;
- invalidation/expiry policy e correlation_group.

Per un evento intrabar, conservare eventuali aggiornamenti provisional e il valore finale a close. Se il sorgente invia alert once_per_bar ma non close-confirmed, la notifica non deve promuovere il pattern a confirmed. Le linee e le zone retrodatate conservano origin_time separato da available_at.

### 30.7 Regole anti-doppio conteggio

- Contrarian rejectUp e sweepShort possono essere veri sulla stessa candela e sullo stesso livello: sweep aggiunge una soglia ATR, non una seconda osservazione indipendente.
- Contrarian fake break e same-bar reclaim sono pattern con sequenza differente; non duplicare il raw close/level interaction.
- AMD manipulation e FVG sono eventi collegati in sequenza; il retest è una nuova interazione con la zona, non conferma autonoma della manipulation.
- TrendSurfer Master Trend rejection, BF/VIDYA rejection, EMA750 rejection e OB rejection possono osservare la stessa candela contro linee/zone diverse; conservare reference IDs e correlation group per barra.
- Session external break/retest e midline rejection possono verificarsi nello stesso contesto, ma hanno trigger e prerequisiti diversi.
- Touch, rejection e acceptance non sono tre voti cumulabili: sono stati/geometrie di una stessa interazione, se condividono reference e sequenza.
- Alert, label, entry candidate e trade simulation non sono evidenze di mercato aggiuntive.

### 30.8 Decisioni prima del runtime

1. Definire una libreria di geometrie atomiche indipendente dai nomi metodologici.
2. Versionare pattern adapter-specifici per CLS, AMD e ogni detector TrendSurfer.
3. Stabilire quando un evento OHLC è provisional e quando diventa confirmed per ciascun feed/timeframe.
4. Definire la semantica di acceptance solo nel MIE, senza attribuirla retroattivamente ai sorgenti.
5. Conservare reference/zone/line ID e relazioni break→retest→hold.
6. Mantenere filter mask distinte per detector, alert e consumer entry.
7. Non implementare ancora detector o runtime; completare prima volatilità, sessioni e volume e la review del gate.

## 31. Volatility, Sessions & Volume — varianti sorgente e qualità dei dati

### 31.1 ATR non è una singola colonna universale

Le implementazioni usano più definizioni e consumatori:
- **AMD:** Pine ta.atr(14) (RMA/Wilder) per larghezza accumulation (2 ATR), soglia FVG (0.1 ATR), stop iniziale (2 ATR) e trailing step (0.25 ATR corrente).
- **Contrarian:** Pine ta.atr(14) per touch/prealert, strength normalization, sweep threshold (0.05 ATR), compression/extension e stop/target. Il sorgente usa anche EMA50 per estensione e ATR14 per normalizzare.
- **TrendSurfer Volatility Score:** ta.atr(14) diviso per SMA dell'ATR con periodo base 5 adattato a scatti per timeframe; score centrato a 50, sensitivity e clamp 1–100. È volatilità relativa alla propria media, non volatilità assoluta né probabilità.
- **TrendSurfer ATR Mode:** EMA750 del True Range, moltiplicata per 5 e aggiunta/sottratta a EMA750 del prezzo. I gate sono unilaterali (bull close <= upper band; bear close >= lower band), non un semplice test simmetrico "dentro il canale".
- **TrendSurfer VIDYA:** ATR(200) parte della costruzione delle bande; con band_distance=0 le bande collassano sulla VIDYA. Non è intercambiabile con ATR14.
- **Repository:** features.py e regime.py calcolano ATR via rolling SMA del True Range; non equivalgono a Pine ta.atr con RMA/Wilder.

Decisione: un ATR Feature Registry con varianti nominate (true_range, atr_rma, atr_sma, ema_true_range, atr_ratio, atr_normalized_distance), ciascuna con smoothing, periodo, seed/warmup, timeframe, input series e formula_version. Nessun adapter deve sovrascrivere una colonna ATR generica se le varianti differiscono.

### 31.2 Volatility Score e regime non sono la stessa cosa

TrendSurfer score confronta ATR14 con una SMA ATR adattiva per timeframe e trasforma il rapporto in scala 1–100. Contrarian usa ATR per normalizzare la forza locale, distanza dal livello e soglie; non produce lo stesso score. AMD usa ATR come unità per range/FVG/stop. Il regime repository usa directional efficiency e ATR ratio con mediana baseline per etichettare TREND/RANGE/COMPRESSION/EXPANSION/TRANSITION.

Questi output misurano proprietà diverse:
- volatilità assoluta (prezzo per barra);
- volatilità relativa alla propria baseline;
- distanza/soglia normalizzata ATR;
- compressione del range locale;
- regime euristico con efficienza direzionale.

Non sommare o sostituire questi campi. Ogni feature deve indicare unità, baseline e finalità.

### 31.3 Sessions e timezone: tre semantiche sorgente

**Contrarian:** non emerge un time/session gate operativo nel detector analizzato; usa contesto MTF e dati barra, ma non va aggiunto un filtro sessionale attribuendolo al sorgente.

**AMD:** tre finestre 06:00–14:00, 14:00–22:00 e 22:00–06:00, tutte abilitate per default. Il default usa offset UTC fisso +2; non applica DST. Le finestre abilitate sono combinate con OR, mentre la session tag per statistiche assegna priorità TF1, poi TF2, poi TF3. Quindi eligibility e session attribution hanno semantiche diverse.

**TrendSurfer:** time filters generali 06:00–14:00, 14:00–22:00 e 22:00–06:00, default UTC+1 fisso senza DST; tutti OFF equivale a nessuna restrizione. Il Session Engine usa invece finestre brevi di 15 minuti (Tokyo 02:00–02:15, London 08:00–08:15, New York 14:00–14:15) nel timezone selezionato; non sono l'intera sessione di mercato. Quando useUTC=false usa syminfo.timezone. Il motore ricostruisce range con dati LTF 1m per chart da 3m a 1h e usa fallback OHLC chart se l'intrabar non è disponibile. I toggle showTokyo/showLondon/showNewYork agiscono anche come data gate.

**Repository:** sessions.py richiede definizioni esplicite di timezone IANA, start/end e gestisce DST tramite ZoneInfo; pubblica high/low al primo bar open dopo la fine finestra. Non presume sessioni broker o orari standard. Non include ancora un calendario completo di festività/early close.

Decisione: Session Engine IANA/DST con calendario/provider e session definition versionata; mantenere configurazioni legacy come profili distinti, senza reinterpretare gli offset fissi storici come timezone IANA o retrocorreggere i timestamp. Separare session eligibility, session identity/tagging, range generation e display.

### 31.4 Volume: tre sorgenti, tre semantiche

**Contrarian:** usa volume per relative volume, strength e OHLC pressure proxy. relVol = volume / SMA(volume, volLen) (default 20); se la media non è positiva il sorgente usa fallback 1.0. Il proxy distribuisce volume in base alla posizione close nel range candela (buyPressure/sellPressure) e non osserva bid/ask aggressor. Il campo delta percent può tornare 0 quando volume non è positivo. Questi fallback legacy non devono far sembrare disponibile un dato assente: nel MIE registrare feed type e data_quality; preservare i fallback solo nella riproduzione source-compatible.

**TrendSurfer:** almeno tre misure distinte:
- Triangle volume score: volume/SMA(volume,20) ×5, clamp 1–10; volumeScaled >5 è hard gate anche se il filtro configurabile è OFF.
- Volume Strength: rapporto analogo ma SMA configurabile; close>=open determina il lato visualizzato, con filtro EMA locale.
- VIDYA up/down volume: accumulo del volume delle candele verdi/rosse tra flip VIDYA; warmup iniziale na fino al primo flip; delta normalizzato rispetto alla media dei due accumulatori. Non è aggressor-side volume.
Il feed TradingView può esporre tick volume per CFD; il codice sorgente non dimostra che sia volume exchange centralizzato.

**AMD:** il detector accumulation/manipulation/FVG non usa volume come input della sequenza principale; non attribuire un volume confirmation gate al sorgente.

**Repository:** features.py, liquidity.py e sessions.py non implementano attualmente una feature engine volume canonica né distinguono exchange volume, broker volume e tick volume.

Decisione: Volume Feature Registry feed-aware con volume_type (exchange, broker, tick, unknown), provider, unità, sessione, timeframe, formula, SMA baseline, availability e missingness. Le feature candle-direction e OHLC pressure proxy devono avere nomi espliciti. Volume mancante/zero/invalid produce unknown/unavailable nella feature canonica, non un neutral score sintetico.

### 31.5 Data quality e confronto inter-sorgente

Ogni valore ATR/volume/session deve includere:
- instrument_id, venue/provider/feed e timeframe;
- formula_version, input source e parametri;
- unità, smoothing/seed, warmup e baseline;
- event_time, available_at e provisional/confirmed;
- timezone IANA oppure fixed_utc_offset legacy esplicitamente dichiarato;
- session_definition_id e calendario;
- volume_type e volume availability;
- data_quality e fallback_used.

Per confrontare gli indicatori su serie identiche occorre allineare feed, bar construction, timezone, session boundaries, missing bars, ATR smoothing, volume semantics e timestamp. Un valore numericamente uguale non è equivalente se la serie sottostante o il significato differiscono.

### 31.6 Decisioni prima del runtime

1. Definire ATR variants e confrontare Pine RMA con l'attuale SMA TR; nessuna sostituzione automatica.
2. Definire le configurazioni sessioni per XAUUSD, Nasdaq e ogni feed/broker, usando IANA e calendario esplicito.
3. Preservare le finestre AMD/TrendSurfer legacy come configurazioni versionate; non attribuire loro il significato di sessioni istituzionali complete.
4. Definire il contratto volume MT5 (tick_volume vs real_volume) e i dati disponibili per ciascun provider.
5. Separare relative volume, candle-direction volume, OHLC pressure proxy e aggressor-side delta (solo se il feed lo supporta davvero).
6. Progettare test di replay per DST, overnight, session overlap, missing bars, ATR warmup e volume missing/zero; scriverli, non eseguirli nel vincolo attuale.
7. Nessuna modifica runtime o adapter in questa tranche.

## 32. Review complessiva delle sei famiglie e gate di chiusura

### 32.1 Matrice di stato

| Famiglia | Esito della prima review | Decisione architetturale | Debito aperto |
|---|---|---|---|
| Liquidity / Swing / Sweep | Primitive OHLC-reference comuni; tre definizioni sweep non equivalenti | Interaction primitives + adapter qualification; pivot/configured level/accumulation boundary distinti | Level Registry integration, ATR parity, event dedup/replay |
| FVG / BPR | Geometria 3-bar condivisibile; AMD/TS predicates differenti; CLS non genera FVG | FVG base + predicates versionati; BPR composite con source IDs; pending retest separato | Pine realtime/HTF confirmation, pairing policy versionata, AMD FVG array issue |
| Levels / Ranges / OB | PointLevel, RangeReference e ZoneReference distinti | Reference Registry tipizzato; lifecycle specifici | Contratto finale Registry, config manuale CLS, zone lifecycle test |
| Trend / Momentum | Feature primitive e composite state/trigger distinti; correlazioni forti | Feature Registry + methodology states; nessun trend score universale | Implementazioni EMA/RSI/Stoch/MACD/ST/VIDYA/BF e parity Pine |
| Rejection / Acceptance | Geometrie atomiche; nessuna rejection/acceptance universale | Raw geometry + pattern adapters; acceptance MIE esplicita | Soglie/persistenza acceptance, replay intrabar e reference identity |
| Volatility / Sessions / Volume | ATR, sessioni e volume hanno varianti/feed/timezone diversi | ATR Feature Registry, Session Engine IANA, Volume Feature Registry feed-aware | ATR RMA/SMA parity, session calendars XAU/NQ/provider, tick vs real volume |

### 32.2 Contraddizioni e limiti da non nascondere

1. **Fonti Pine:** l'analisi deriva da estrazione statica del PDF disponibile, non da compilazione/strumentazione dei file Pine originali. TrendSurfer presenta discrepanza tra titolo 8.6 e dashboard v.8.67; non scegliere arbitrariamente una versione.
2. **AMD FVG persistence:** la dichiarazione fvgZones senza var è un difetto statico ad alta confidenza, ma la conferma runtime resta aperta. Non replicare il difetto e non patchare il sorgente originale senza verifica mirata.
3. **Realtime/lookahead:** pivot, FVG, BPR HTF, MTF EMA, alert intrabar e session LTF possono avere disponibilità diverse tra storico e realtime. Ogni adapter deve dichiarare available_at e provisional/confirmed.
4. **ATR parity:** Pine ta.atr e l'attuale ATR SMA Python non sono equivalenti; il confronto numerico non è ancora eseguito.
5. **Volume provenance:** i sorgenti Pine non garantiscono volume exchange centralizzato; MT5 può fornire tick_volume o real_volume a seconda del broker/strumento. Nessuna feature deve fingere aggressor-side delta.
6. **Session definitions:** gli offset fissi UTC+1/UTC+2 e le finestre brevi legacy non vanno convertiti retroattivamente in sessioni IANA standard senza una scelta esplicita per strumento/provider.
7. **Copertura sorgenti:** Contrarian e AMD restano analisi statiche non validate numericamente; TrendSurfer ha indice 268 input, ma ciò non equivale a verifica di ogni singolo effetto/call-site su TradingView.
8. **Corpus Library:** gli 86 PDF non risultano ancora importati/studiati integralmente; i concetti non verificati restano UNMAPPED e non possono diventare regole operative.
9. **Performance:** score, percentuali e statistiche interne dei Pine non sono probabilità calibrate né evidenza di edge. Nessun risultato economico è stato validato.

### 32.3 Test deterministici da scrivere (non eseguire)

Prima di ogni adapter devono essere preparati fixture e test causali per:
- FVG: geometria 3-bar, middle-close filter TS, soglia ATR AMD, bounds, source candle IDs e available_at;
- BPR: pairing same/opposite direction, multi-pair, source reuse, overlap cases, wick/close/depth mitigation, display invisibile ma active, HTF provisional/confirmed;
- Sweep: pivot origin/confirmation, same-bar reclaim, delayed close re-entry, level nearest/tie, range first-side lock, filter masks e correlation IDs;
- Reference Registry: manual profiles, period levels, session levels, range updates, overlapping zones, OB creation/selection/expiry/invalidation;
- Trend/Momentum: EMA/RSI/Stochastic/MACD/SuperTrend formulas, warmup, HTF close policy, Butterworth recurrence, VIDYA flip/reset e composite dependency graph;
- Rejection/Acceptance: wick-only, body hold, close break, failed break, break-retest-hold, zone endpoint inside, multi-reference same-bar e intrabar ambiguity;
- Volatility: ATR RMA vs SMA, EMA(TrueRange,750), ATR ratio baseline adattiva, warmup e zero denominator;
- Sessions: DST start/end, overnight, overlap, all filters disabled, session priority vs eligibility, missing LTF bars e fallback;
- Volume: exchange/tick/real/unknown, zero/missing SMA, candle-direction proxy, OHLC pressure proxy e fallback legacy;
- Causal ledger: origin_time vs available_at, immutable config snapshot, provisional→confirmed/retracted, no retroactive rewriting.

I test possono essere aggiunti in forma deterministica ma non devono essere eseguiti finché resta il vincolo operativo corrente.

### 32.4 Gate di approvazione prima di qualsiasi adapter

Un adapter può iniziare soltanto quando:
1. i tre sorgenti sono stati confrontati per la famiglia interessata e le differenze sono registrate;
2. primitive condivise, predicate metodologici e correlation groups sono definiti;
3. event schema/version, identity, available_at, lifecycle e filter mask sono completi;
4. i test deterministici sopra applicabili sono scritti e revisionati;
5. le ambiguità realtime/Pine non risolte sono marcate e non simulate come certezze;
6. Registro, Handoff, matrice e README sono allineati;
7. gli adapter metodologici restano bloccati fino all'approvazione documentale complessiva; questo gate non blocca la costruzione incrementale di primitive comuni source-agnostic, la loro integrazione nel Market State/CLI e i componenti infrastrutturali non metodologici, purché non incorporino predicate proprietari o decisioni di strategia.

**Stato corrente:** sei famiglie confrontate in prima stesura; gate metodologico NON CHIUSO e nessun adapter autorizzato. Lo sviluppo delle primitive condivise e della pipeline generale prosegue in parallelo: deve essere source-agnostic, causale, versionato e privo di logiche proprietarie/decisioni operative. I test possono essere aggiunti ma non eseguiti senza autorizzazione; nessun ordine.

### 32.5 Scenario Engine su Evidence Graph multi-timeframe

L'estensione multi-timeframe resta una capacità infrastrutturale dichiarativa e non introduce predicate metodologici:

- Il grafo MULTI conserva il timeframe originale di ogni nodo e la copertura delle sorgenti per singolo timeframe (source_coverage_by_timeframe).
- Una definizione multi-timeframe dichiara timeframe = MULTI e un elenco esplicito timeframes.
- Ogni trigger e invalidazione dichiara il proprio timeframe; required_sources usa coppie esplicite source_collection/timeframe. Non è consentito cercare una condizione su un altro timeframe per colmare un dato mancante.
- Tutte le condizioni trigger configurate sono congiuntive; una invalidazione esplicita prevale. L'assenza di un timeframe o di una sorgente richiesta produce INSUFFICIENT_DATA; una sorgente presente senza eventi non diventa evidenza negativa.
- Nessun voto, media, ranking, confluence automatica, probabilità, expected return o autorizzazione operativa viene prodotto. I conflitti restano distinti per timeframe.
- analyze-mtf --scenarios-config applica la configurazione versionata al grafo unificato. Il loader mantiene compatibilità con scenario-config/0.1.0 e accetta scenario-config/0.2.0; l'output scenario è versionato scenario-evaluation/0.2.0, il grafo evidence-graph/0.2.0 e il contesto multi-timeframe multi_timeframe_context.json schema 0.2.0.

Questa integrazione è ammessa dal §32.4 perché riusa evidenze source-agnostic e condizioni dichiarate dall'utente; non autorizza adapter TrendSurfer/AMD/Contrarian o regole proprietarie. Test deterministici aggiunti ma NON ESEGUITI.

### 32.6 Contratto MacroObservation e first-seen temporal integrity

Il primo data contract macro/intermarket è implementato in macro_data.py (schema macro-observation/0.1.0). Ogni osservazione conserva almeno source_id, source_name, source_url, series_id, observation_date, valore Decimal, unità, frequenza, geografia, retrieved_at, available_at, published_at, vintage, revision metadata, availability basis, temporal integrity status, epistemic class e raw source locator.

Regole:
- observation_date descrive il periodo/data di riferimento; non equivale al momento di pubblicazione o disponibilità.
- published_at resta null quando la fonte non espone un timestamp verificato. Campi provider come Atom updated possono essere conservati come raw metadata, ma non equivalgono automaticamente a published_at.
- available_at può rappresentare il primo momento in cui il sistema ha osservato il record (FIRST_OBSERVED_BY_SYSTEM), oppure un timestamp di pubblicazione verificato. La base deve essere esplicita.
- Un record FIRST_SEEN_SNAPSHOT_ONLY è utilizzabile soltanto per cutoff >= available_at. Non può ricostruire ciò che era noto prima della prima acquisizione.
- Dati con available_at assente o temporal_integrity_status non ammesso non sono point-in-time eligible.
- Revisioni/vintage non vanno inventate: quando la fonte non le espone, i campi restano null e lo snapshot raw è conservato.
- I valori numerici usano Decimal e unità esplicite; nessuna conversione implicita.
- Il contratto descrive osservazioni, non interpretazioni, forecast, consensus o decisioni.

Il primo adapter Treasury utilizza questo contratto e mantiene il limite della fonte. La presenza dell'adapter non chiude GAP-I01/I02 e non autorizza l'integrazione di segnali macro nell'Opportunity/Risk Engine.

### 32.7 Treasury curve feature calculation

Le prime feature derivate da macro_data sono calcoli deterministici versionati, non metodologie o forecast:
- 2s10s nominal slope = nominal 10Y − nominal 2Y, convertito da percentuali annue a basis points.
- 10Y breakeven proxy = nominal 10Y − real 10Y, stessa observation_date, convertito in basis points. Il nome resta proxy perché inflation-risk premium e TIPS-liquidity premium non sono separati.

Requisiti: tutte le osservazioni devono avere source ID registrato, unità PERCENT_PER_ANNUM, observation_id verificabile, first-seen/publication availability point-in-time e cutoff non precedente ad available_at. Non si combinano date differenti; non si interpola né forward-filla. Se una dipendenza manca, la feature non viene prodotta. Il feature record conserva dependency_group e observation IDs originari. Nessuna relazione causale o direzione di mercato viene inferita.

## 33. Piano di test causali

La specifica eseguibile dei casi deterministici è in docs/18_PIANO_TEST_CAUSALI_CROSS_SOURCE.md. Include fixture/aspettative per FVG/BPR, sweep, Reference Registry/OB, trend/momentum, rejection/acceptance, ATR, sessioni, volume, event graph e idempotenza.

Il piano non equivale a test implementati. Stato: test plan scritto; test non implementati e non eseguiti. La parity Pine richiede fonti canoniche e/o fixture TradingView di riferimento. Il gate §32 resta NON CHIUSO.


## 34. Estensione obbligatoria: catalogo generale delle metodologie e Reference Map

La tassonomia non può essere limitata ai tre Pine, a FVG o ai detector già implementati. Il catalogo generale e il piano di formalizzazione sono in `docs/19_CATALOGO_METODOLOGIE_E_REFERENCE_MAP.md`.

Il perimetro comprende almeno Price Action e supporti/resistenze; struttura e trend; Wyckoff e schematics; ICT/SMC/PD Arrays/IPDA; CRT; liquidità; supply/demand e zone; Auction Market Theory; Volume/Market Profile; VWAP session/anchored; livelli istituzionali e multi-sessione; order flow e microstruttura; volatilità e modelli quantitativi; sessioni/ciclicità; indicatori classici; macro/intermarket/positioning/news/social; risk, execution e validazione.

### 34.1 Conseguenza architetturale

I tre Pine sono soltanto sorgenti di logiche da integrare. Non definiscono l'universo delle metodologie. Il KME deve scoprire e formalizzare anche le metodologie contenute nei documenti e nel corpus di 86 PDF, comprese quelle non nominate in questo elenco. Le fonti esterne ampliano la ricerca ma non sostituiscono il corpus.

### 34.2 Reference Map unificata

Il sistema dovrà gestire livelli e aree tramite un Reference Registry tipizzato, non con un unico array di prezzi. Le categorie includono:
- price action: swing, horizontal S/R, trendline, range e role reversal;
- period/session: PDH/PDL/PWH/PWL/PMH/PML, opens, overnight, session highs/lows, opening range e initial balance;
- auction/volume: POC, VAH/VAL, HVN/LVN, single prints e profili developing/completed;
- benchmark: session/weekly/monthly/anchored VWAP e bands;
- methodology: dealing range, premium/discount, IRL/ERL, OB/supply-demand/PD Arrays, Wyckoff range events e CRT range;
- external/market data: futures settlement, options-derived levels, positioning e macro event references, solo se feed e metodologia sono verificabili.

Ogni riferimento conserva fonte, formula, strumento/feed, session template, timezone, timeframe, origin_time, available_at, lifecycle, invalidazione, confidence type e dipendenze. Un livello non viene chiamato istituzionale per il solo nome: il sistema dichiara se è un benchmark osservato, un riferimento derivato o un'ipotesi metodologica.

### 34.3 VWAP, Volume Profile e dati istituzionali

VWAP e Volume/Market Profile sono famiglie di prima classe, non semplici indicatori decorativi. Devono essere formalizzate con reset/anchor, sessione, algoritmo, fonte e qualità del volume. CFD tick volume non è volume exchange consolidato. Futures, opzioni, COT e order book richiedono provider e frequenze specifiche; senza dati il sistema espone unavailable e non inventa livelli.

### 34.4 Priorità di lavoro aggiornata

La priorità passa dalla sola estensione dei test delle primitive a una fase parallela di domain inventory e formalizzazione:
1. inventario completo dei concetti nei documenti 00–10 e negli 86 PDF;
2. Price Action e supporti/resistenze;
3. Reference Map: livelli multi-timeframe/istituzionali, sessioni, VWAP, Volume/Market Profile;
4. Wyckoff e schematics;
5. ICT/SMC/PD Arrays/IPDA;
6. CRT e varianti documentate;
7. Auction/Order Flow/positioning;
8. macro/intermarket/news/social e integrazione scenari;
9. test e primitive tecniche, assegnati alle definizioni effettivamente formalizzate.

L'ordine è documentale e architetturale, non una graduatoria di redditività. Le due linee di lavoro (qualità tecnica delle primitive e ampiezza metodologica) procedono entrambe; i test non devono monopolizzare la roadmap.

### 34.5 Stato

Catalogo iniziale scritto in docs/19. Inventario esaustivo e schede verificate ancora da completare. Nessun nuovo adapter o runtime autorizzato; nessun test eseguito. Gate di implementazione resta soggetto ai criteri di docs/17 §32.


## 35. Specifica funzionale Price Action e Reference Map

La prima specifica di dominio successiva al catalogo è `docs/20_PRICE_ACTION_REFERENCE_MAP.md`. Definisce PointLevel, ZoneReference, RangeReference, BenchmarkReference e ClusterReference; period/session levels; VWAP session/anchored; Volume/Market Profile; futures/options references; price-reference interactions; lifecycle; confluence e anti-double-counting; requisiti distinti per XAUUSD e Nasdaq CFD.

La Reference Map deve essere la base condivisa per Price Action, Wyckoff, ICT/SMC, CRT, IPDA e Auction Market Theory. Non è un motore di segnali. Le reference conservano identità e provenienza distinte; i cluster non generano conferme indipendenti. Il sistema non usa l'etichetta “istituzionale” senza provider o benchmark verificabile.

Stato: specifica prima stesura; inventario fonti, provider, formule e varianti ancora da verificare. Nessun runtime/adapter implementato.


## 36. Source Registry del corpus e prime evidenze metodologiche

Il corpus Library è stato ricensito: 87 PDF complessivi, di cui 84 in `/TRADING 📈/` e 3 nella root. Escluso il PDF EdilMotion restano 86 PDF candidati al corpus trading. L'inventario con nomi, percorsi, classificazione preliminare per titolo e possibili duplicati è in docs/21. L'inventario non dichiara i file studiati; hash, page count, estrazione pagina per pagina, OCR e review restano stati separati.

La prima estrazione source-backed è in docs/22. Sono emerse evidenze preliminari da Price Action, Wyckoff, ICT/SMC, CRT e Volume Profile/VWAP. I risultati sono attribuiti alle fonti e alle pagine; non sono assunti come fatti universali. In particolare: Wyckoff descrive schematics come modelli ideali e flessibili, non pattern rigidi; i range possono essere neutrali; support/resistance e role reversal hanno varianti; i claim su VWAP/VPOC come magneti/ordini pendenti restano ipotesi dell'autore; gli acronimi ICT e le definizioni SMC/CRT richiedono schede e versioni separate.

La prossima formalizzazione non sarà un altro batch di test FVG. Continuerà con Price Action/S&R e Reference Map, poi approfondirà Wyckoff, ICT/SMC e CRT, includendo VWAP/Profile e requisiti di dati/provider. La linea macro/intermarket/news/social e Forecast Ledger resta parte integrante del prodotto e procede come workstream separato.

Stato: inventory + prima estrazione avviati; review completa degli 86 PDF NON completata; nessun adapter/runtime autorizzato; nessun test eseguito in questa milestone.


## 37. Varianti source-backed CRT e SMC Order Block

La lettura page-level di docs/22 aggiunge varianti attribuite che il KME deve mantenere distinte:
- CRT Timon: 3-candle classic, 2-candle aggressive, multiple-candle, inside-bar, third-candle purge/revert; la variante esaminata usa HTF liquidity/PD Array, range candle, purge/rejection della seconda candela, time element e DOL. I sottotipi richiedono schede separate e ulteriori estrazioni.
- SMC Gomez: classic OB, breaker block, primary-impulse OB, micro-range OB e validation tramite imbalance/non-mitigated. Il POI è una categoria composita che può includere OB, FVG, liquidity e congestion.

Non esiste un CRT o OB universale derivabile da queste etichette. Le regole sono source-specific; OB/FVG/POI che dipendono dallo stesso impulso devono condividere dependency/correlation graph e non essere contati come conferme indipendenti. Le narrative su ordini istituzionali non sono provate dalla sola geometria OHLC.

Stato: estrazione parziale; confronto degli altri PDF CRT/ICT/SMC ancora aperto; nessun adapter/runtime implementato.

## 38. Capability contract per Market Depth e dati istituzionali

La capability matrix e i requisiti point-in-time sono definiti in [docs/25_DATA_CAPABILITY_MATRIX_MT5_BROKER_INSTITUTIONAL.md](25_DATA_CAPABILITY_MATRIX_MT5_BROKER_INSTITUTIONAL.md); la prospettiva partecipanti/inventory/execution è in docs/24.

La Python API MT5 espone `market_book_add/get/release`, ma ciò non dimostra che il broker esponga DOM per XAUUSD o Nasdaq CFD, né che il book sia consolidato o rappresentativo di una venue. Prima di usare imbalance, absorption, replenishment o liquidity vacuum occorre verificare sorgente, copertura, timestamp, profondità e semantica. Snapshot DOM non equivale a MBO o queue history.

Il COT deve essere mappato al report e mercato corretti: Disaggregated per categorie commodity e TFF per financial futures. As-of e release time sono distinti; il Router non può usare il dato prima della pubblicazione. Il piano CFTC di pubblicazione semi-settimanale annunciato nel 2026 non è generalizzato ai mercati finanziari senza conferma ufficiale.

Stati capability: AVAILABLE_VERIFIED, AVAILABLE_LIMITED, BROKER_DEPENDENT_UNVERIFIED, EXTERNAL_PROVIDER_REQUIRED, NOT_AVAILABLE, STALE_OR_INCOMPLETE, LICENSE_RESTRICTED. In assenza del requisito minimo la metodologia è INSUFFICIENT_DATA o PARTIALLY_APPLICABLE. Questo contratto è documentale: nessun adapter autorizzato e nessuna modifica runtime.

## 39. Contratto microstruttura ed execution

La specifica dettagliata è in [docs/26_MICROSTRUCTURE_AND_INSTITUTIONAL_EXECUTION_RESEARCH.md](26_MICROSTRUCTURE_AND_INSTITUTIONAL_EXECUTION_RESEARCH.md). Il contratto impone: (a) separazione market structure vs microstructure; (b) capability minima dichiarata per ogni feature; (c) distinzione tra quote, trade, aggressor side osservato/stimato, book imbalance e inferenza; (d) liquidità multidimensionale; (e) execution valutata rispetto al mandato e benchmark, includendo non-fill e costi; (f) dependency graph per feature derivate dalla stessa sorgente.

Un DOM snapshot non autorizza ricostruzione di cancellazioni, queue priority o MBO. Absorption richiede trade aggressor classificato e risposta prezzo/book coerente; altrimenti usare una descrizione più debole. VPIN è metodologia controversa e non può essere trigger autonomo. La MIE deve restituire INSUFFICIENT_DATA quando il feed non soddisfa i requisiti. Nessun adapter/runtime è autorizzato e il gate pre-adapter resta aperto.

## 40. Contratto dealer positioning, opzioni e auction

Applicare [docs/27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md](27_DEALER_POSITIONING_OPTIONS_AUCTIONS_PRICE_DISCOVERY.md). OI osservato va distinto da dealer inventory attribuita; GEX/DEX e gamma flip derivati da OI sono MODEL_ESTIMATED_POSITIONING e devono dichiarare sign assumptions, Greeks, multiplier, expiry coverage, timestamp e cross-hedging unknown. Le ipotesi di gamma hedging sono scenari condizionali, non segnali direzionali deterministici.

FX/metalli OTC e CFD hanno visibilità frammentata; il DOM broker non è book consolidato. Auction imbalance/NOII è utilizzabile solo con feed ufficiale della venue, schedule version e timestamp point-in-time. Price discovery cross-market è ipotesi da testare per prodotto e orizzonte. Stati P0–P4 non possono essere promossi senza dati. Nessun adapter/runtime autorizzato; gate pre-adapter resta aperto.

## 41. Contratto COT, capital flows e intermarket

Applicare [docs/28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md](28_INSTITUTIONAL_POSITIONING_CAPITAL_FLOWS_INTERMARKET.md). Distinguere position stock, transaction flow, funding, hedging e liquidity. COT deve essere point-in-time al release timestamp, conservare report type, gross long/short, spreading, net, %OI, trader count e vintage. La categoria CFTC descrive business purpose prevalente, non la motivazione della singola posizione. Net positioning e OI non sono segnali direzionali autonomi. Intermarket relations devono essere stimate condizionalmente e con timestamp/frequenza coerenti; no causalità da correlazione.

## 42. Contratto Auction Market Theory e Market Profile

Applicare [docs/29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md](29_AUCTION_MARKET_THEORY_MARKET_PROFILE_VALUE_MIGRATION.md). TPO e volume-at-price sono dimensioni distinte; ogni POC/VAH/VAL deve dichiarare metric namespace, session, feed e algoritmo. Acceptance/rejection non sono deducibili da una singola wick/close. Separare continuous auction, Market Profile e call auction venue-specific. NOII Nasdaq non è un feed NQ/CFD.

## 43. Contratto financial plumbing, Fed operations e options expiry

Applicare [docs/30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md](30_FINANCIAL_PLUMBING_FED_TREASURY_OPTIONS_EXPIRY.md). Separare policy stance, balance-sheet policy e implementation; riserve aggregate non equivalgono a funding capacity distribuita. Treasury issuance, dealer balance sheet, repo e collateral sono canali distinti. Options OI non rivela dealer inventory; expiry deve includere AM/PM, fixing, exercise e settlement. Gamma e hedge demand sono model estimates salvo inventory osservata. Calendario eventi è contesto, non direzione.


## 44. Knowledge Acquisition & Research Library — requisito trasversale

La Market Intelligence non può affidarsi alla conoscenza implicita dell'LLM né a ricerche occasionali. La conoscenza persistente deve essere esterna al modello, versionata, interrogabile e auditabile. Il nuovo documento [docs/31 — Knowledge Acquisition, Research Library & Evidence-Grounded Intelligence](31_KNOWLEDGE_ACQUISITION_RESEARCH_LIBRARY_EVIDENCE_GROUNDED_INTELLIGENCE.md) specifica Source Registry, pipeline di acquisizione/studio, Knowledge Records, Evidence Ledger, Knowledge Graph, retrieval ibrido, ricerca istituzionale e criteri di trasferibilità.

Il corpus tecnico iniziale comprende gli 86 PDF censiti in docs/21, ma inventario e ricerca semantica preliminare non equivalgono a lettura completa: review page-level, OCR e visual review restano parziali. Per Fed, Treasury, repo/funding, dealer positioning, opzioni, expiry, auction e microstruttura occorre costruire un corpus specialistico con fonti primarie e ricerca accademica, includendo risultati contrari e limiti metodologici. Le fonti seed raccolte in docs/24–30 non costituiscono ancora una biblioteca istituzionale integralmente acquisita e revisionata.

Ogni affermazione deve distinguere OBSERVED, SOURCE_CLAIM, DERIVED, ESTIMATED, INFERRED, HYPOTHESIS, NARRATIVE e UNKNOWN. Il bot deve poter restituire KNOWLEDGE_GAP, DATA_GAP e NOT_TRANSFERABLE. Documented non significa formalized, implementable o empirically validated. Nessuna regola diventa operativa per il solo fatto di essere stata estratta da un testo.

Questo requisito è parte del gate documentale: non autorizza runtime, adapter, test/CI, ordini o deployment. Il gate pre-adapter resta aperto.


## Addendum runtime — Macro Evidence Graph e confine di integrazione (24 novembre 2026)

La costruzione del grafo macro giornaliero è una primitive source-agnostic ammessa dal §32.4: non è un adapter metodologico e non introduce predicate proprietari.

- `analyze-macro` crea nodi `MACRO_OBSERVATION` (`OBSERVATION`) e `MACRO_FEATURE` (`CALCULATION`) con archi `DERIVED_FROM` verso gli observation ID effettivi.
- Il grafo ha scope `US_MACRO_DAILY` e resta separato dai grafi XAUUSD/Nasdaq intraday/MTF.
- La fusione cross-asset non è autorizzata per semplice somiglianza temporale: occorrono policy esplicite di timezone, release/availability, freshness, session calendar, staleness e mapping della feature al mercato/orizzonte.
- Nessun calcolo Treasury è trasformato automaticamente in bullish/bearish, scenario attivo, forecast o trade decision. Le feature conservano natura CALCULATION e le proprie limitazioni.
- Il gate metodologico del §32.4 resta NON CHIUSO per adapter TrendSurfer/AMD/Contrarian e per predicate proprietari; non blocca primitive comuni e integrazioni infrastrutturali prive di logica di strategia.

Stato: implementato staticamente in `macro_evidence_graph.py` e `cli.py analyze-macro`; test scritti ma NON ESEGUITI. Treasury Source Registry resta DISCOVERED.


## Addendum — BLS actual macro observations (24 novembre 2026)

Il provider BLS è un candidato ufficiale per valori osservativi CPI e occupazione, non per consenso o forecast. Runtime `bls_data.py` implementa soltanto due serie allowlisted: CPI-U all items seasonally adjusted (`CUSR0000SA0`) e total nonfarm employment seasonally adjusted (`CES0000000001`).

La API v1 ha limiti pubblicati di 25 query/giorno, 25 serie per richiesta e 10 anni per richiesta; restituisce valori e footnotes ma non metadati di serie o vintage timestamp. La documentazione BLS segnala un giorno di lag tra pubblicazione e disponibilità API. Il runtime conserva `retrieved_at/available_at` come FIRST_OBSERVED_BY_SYSTEM, `published_at=null` e snapshot distinti per eventuali revisioni. Non ricostruisce retroattivamente l'ora di pubblicazione.

`analyze-macro` include le osservazioni BLS verificate nel Macro Evidence Graph daily, senza produrre ancora feature CPI/NFP, surprise, consenso o direzione. Per i calendari ufficiali occorre un'acquisizione distinta; per consenso e dispersione serve un provider con timestamp storico e licenza verificabili. Source Registry `SRC-BLS-PUBLIC-DATA-API-V1-2026-A` resta DISCOVERED e l'acquisizione è bloccata senza `--source-verified`. Nessun adapter metodologico è coinvolto.


## Addendum — BLS CPI/payroll feature engine e version lineage (24 novembre 2026)

`bls_features.py` calcola esclusivamente: CPI-U all items SA m/m %, CPI-U all items SA y/y % e total nonfarm employment SA level change in migliaia. Le formule sono confronti esatti tra mese corrente e mese precedente/12 mesi prima; mesi mancanti producono missing input, non interpolazione.

Ogni feature dichiara formula, unità, dependency group, source IDs, observation version IDs, available_at=max(available_at degli input) ed epistemic class CALCULATION. La selezione usa la versione più recente conosciuta al cutoff; revisioni tardive non possono influenzare replay precedenti. Il delta payroll è un calcolo dai livelli, non il consensus surprise del report Employment Situation. CPI SA m/m e y/y non sono rinominati come le misure ufficiali headline NSA.

`observation_id` identifica i campi contenuto; `observation_version_id` identifica la specifica prima osservazione del contenuto al suo available_at. Il grafo conserva versioni successive anche quando il valore ritorna a un valore già visto e rifiuta collisioni tra record discordanti con la stessa versione. Nessuna direzione, causalità o decisione viene inferita.


## Addendum — as-of anche per metadati di archivio

Il cutoff point-in-time deve governare sia le osservazioni sia i metadati derivati dall'archivio. `load_treasury_snapshots(as_of=...)` e `load_bls_snapshots(as_of=...)` restituiscono conteggi, nomi snapshot e record soltanto per acquisizioni note al cutoff. I file successivi possono essere verificati per integrità, ma non devono comparire nell'output storico né influenzare i conteggi presentati al consumer. `analyze-macro` passa lo stesso as_of a entrambi i loader.


## Addendum — integrità della trasformazione raw→normalized

Ogni adapter con snapshot deve verificare sia il raw payload hash sia la riproducibilità della normalizzazione: il loader riesegue il parser sul raw acquisito usando i parametri registrati e confronta metadata e record normalizzati completi. La sola verifica dell'observation ID non prova che il valore locale provenga dal raw originale, perché l'ID potrebbe essere ricalcolato dopo una modifica. Questo controllo prova coerenza di trasformazione, non autenticità del provider o correttezza della fonte.


## Addendum — release schedule events (BLS)

Le date/orari programmati sono entità distinte dalle osservazioni economiche e dai timestamp di pubblicazione effettiva. Il primo adapter supporta esclusivamente pagine BLS CPI ed Employment Situation, con `scheduled_at` in UTC, `scheduled_local`, `scheduled_timezone=America/New_York` e `available_at` pari al primo retrieval del sistema. I due comunicati PFEI sono programmati alle 08:30 Eastern Time secondo la policy BLS.

Le revisioni schedule sono point-in-time: un cambiamento genera una nuova versione first-seen; snapshot invariati non duplicano la versione; una reversione dopo un cambiamento viene mantenuta come versione distinta. Il calendario non prova l'effettiva pubblicazione: `actual_published_at=null`, `actual_release_verified=false`. Un adapter separato dovrà osservare il rilascio effettivo prima di valorizzare quei campi.

Il macro context espone le prossime release note al cutoff, ma non produce ancora event risk score, directional bias o scenario. Il consenso e i valori actual restano provider/adapter distinti.


## Addendum — current schedule set versus event revision history

La cronologia evento e lo stato schedule corrente sono output distinti. Il loader conserva le versioni schedule first-seen, ma espone anche `current_schedule_events` dalla più recente snapshot conosciuta al cutoff per ciascuna pagina. L'analisi delle prossime release usa questo set corrente; l'assenza di un evento nella pagina più recente non viene trasformata in un fatto di cancellazione, che richiede evidenza esplicita separata.


## Addendum — portabilità locale/timezone dei calendari

I parser di fonti con nomi mese localizzati non devono dipendere dalla locale di processo della workstation. Il calendario BLS usa mapping esplicito dei mesi inglesi e parsing numerico; la conversione IANA richiede il pacchetto `tzdata` nelle dipendenze per ambienti Windows senza database timezone di sistema.



## 45. Prima slice Forecast & No-Trade Ledger — 24 novembre 2026

Il modulo src/market_intelligence/forecast_ledger.py implementa un registro file-based immutabile per congelare scenari e decisioni NO_TRADE prima dell'outcome. Ogni forecast contiene strumento/timeframe, issued_at, information_cutoff, orizzonte, versione modello, scenario/trigger/invalidation oppure motivazione NO_TRADE, riferimenti alle evidenze e timestamp available_at. Le evidenze successive al cutoff sono rifiutate.

Gli outcome sono record separati (forecast-outcome/0.1.0) e non modificano il forecast originario. La registrazione dell'outcome richiede che l'orizzonte sia terminato e che le evidenze di valutazione siano disponibili entro evaluated_at. I file sono scritti in modalità esclusiva; un retry con contenuto identico è idempotente, un ID già usato con contenuto diverso genera conflitto. Un hash SHA-256 rileva alterazioni del payload.

Questo modulo è indipendente dallo schema SQLite: non modifica né aggira A-015/A-016 e non chiude il gate metodologico §32.4. È una prima slice di persistenza, non un Forecast/Research Engine completo: manca il collegamento automatico a Scenario Engine, CLI, metriche di calibrazione, replay causale, benchmark e report. I test sono stati scritti ma NON ESEGUITI. Nessun import/lint/replay/backtest/CI/Actions/MT5/ordine/deployment.



## 46. Market History Context — prima implementazione (24 novembre 2026)

src/market_intelligence/market_history.py aggiunge una ricostruzione storica multi-orizzonte a partire dagli archivi feature già prodotti dal runtime. analyze-mtf la esegue per ogni timeframe disponibile e include il risultato in multi_timeframe_context.json.

Il modulo applica il cutoff as_of e considera una barra utilizzabile solo quando l'apertura della barra successiva prova che la close precedente era osservabile. Produce aggregazioni daily/weekly/monthly su calendario e timezone dichiarati, con OHLC, numero barre, return, range e ultime feature regime/volatilità disponibili. La finestra è configurabile con --history-days (default 90); --history-timezone specifica il fuso del calendario.

La denominazione daily/weekly/monthly descrive periodi di calendario, non sessioni ufficiali del broker. Il modulo non identifica ancora session boundaries, holiday/early close, analoghi storici, fasi Wyckoff/AMD o causalità macro. Non ricostruisce fonti storiche che non siano state archiviate point-in-time.

Test aggiunti in tests/test_market_history.py ma NON ESEGUITI. Nessun import, lint, replay, backtest, CI/Actions, MT5, ordine o deployment.


## 47. Bridge Scenario Engine → Forecast & No-Trade Ledger

src/market_intelligence/forecast_integration.py trasforma gli output analyze-mtf in record ledger immutabili, solo quando l'utente abilita --record-forecast-ledger.

- Il flag richiede --scenarios-config e rifiuta --as-of esplicito: un replay storico non viene registrato come forecast live.
- Ogni scenario deve contenere un oggetto evaluation non vuoto, definito nella configurazione prima dell'emissione. Lo Scenario Engine lo conserva nel risultato senza attribuirgli un significato statistico.
- ACTIVE produce un record FORECAST condizionale. WATCH, WAITING, INVALIDATED, INSUFFICIENT_DATA e NOT_CONFIGURED producono un record NO_TRADE riferito allo specifico scenario. Stati sconosciuti sono rifiutati.
- Il record congela le definizioni e le valutazioni di trigger/invalidation, la coverage, le alternative concorrenti, tutti i node ID e available_at, l'hash del grafo e quello del Market History Context.
- issued_at è catturato dopo l'analisi; l'orizzonte inizia all'emissione e termina dopo horizon_minutes. Il cutoff informativo resta quello del grafo.
- Tutti i record vengono costruiti e validati prima della prima scrittura. La persistenza resta per-file: non esiste atomicità batch multi-file in caso di errore I/O.

Il comando non è stato eseguito. Il flag non crea ordini e non valuta outcome. Il ledger congela la regola, ma il relativo evaluator e il causal replay sono ancora da implementare. Test scritti ma NON ESEGUITI.


## 48. Outcome Evaluator — closed_bar_threshold/0.1.0

Il primo evaluator deterministico applica soltanto una regola congelata nel forecast:

{
  "schema_version": "forecast-evaluation/0.1.0",
  "metric": "closed_bar_threshold",
  "timeframe": "M15",
  "field": "close",
  "operator": "gt",
  "threshold": 21000,
  "observation_policy": "last_closed_bar_available_by_horizon_end"
}

Operatori ammessi: gt, gte, lt, lte, eq. Il campo è attualmente limitato a close. L'evaluator seleziona l'ultima barra per cui la successiva apertura prova la disponibilità della close e tale available_at non supera horizon_end. L'esecuzione può avvenire solo quando evaluated_at è successivo o uguale alla fine dell'orizzonte.

Esiti:
- CONDITION_MET: la condizione congelata è vera;
- CONDITION_NOT_MET: la condizione congelata è falsa;
- INDETERMINATE: nessuna barra chiusa eleggibile disponibile; non equivale a condizione falsa.

Il comando CLI evaluate-forecast carica il forecast immutabile, legge il Parquet locale del timeframe richiesto e registra un outcome separato con la stessa evaluation rule e le evidenze della barra. Non scarica dati e non si connette a MT5.

Limite fondamentale: il confronto soglia non valuta il profitto di una strategia, la correttezza economica di una decisione NO_TRADE, stop/target, costi, spread, slippage o edge. profitability_assessment è sempre NOT_EVALUATED. Il causal replay e il report statistico restano tranche successive. Test scritti ma NON ESEGUITI.


## 49. Causal Scenario Replay — scenario-replay/0.1.0

src/market_intelligence/replay.py ricostruisce la sequenza di valutazioni dello Scenario Engine su una finestra storica. La timeline deriva dalle aperture successive del timeframe clock: ogni apertura rende conoscibile la close della barra precedente. A ogni cutoff il modulo:
- costruisce il contesto MTF dalle feature archive;
- filtra i nodi dei grafi con available_at <= as_of;
- rivaluta le regole scenario senza voting;
- conserva alignment, timeframe disponibili, stati scenario, coverage, evidence node IDs e hash del grafo.

La funzione richiede archivi e grafi per lo stesso insieme esatto di timeframe, cutoff timezone-aware, start < end e limite massimo snapshot. Il report contiene gli hash di Parquet, graph snapshot e scenario config, replay_id deterministico e scrittura JSON immutabile/idempotente. CLI: replay-scenarios.

Limiti: il replay eredita la semantica temporale degli archivi e non ricostruisce vintage di fonti non archiviate. Non è backtest, simulazione di esecuzione, P&L, probabilità, edge o performance analysis. Test scritti ma NON ESEGUITI.


## 50. Forecast Quality Report — forecast-quality-report/0.1.0

forecast_analytics.py legge forecast e outcome immutabili e produce una sintesi descrittiva:
- separazione FORECAST/NO_TRADE;
- raggruppamento per scenario_id e fingerprint evaluation;
- record totali, pending, outcome history e status più recente;
- CONDITION_MET e CONDITION_NOT_MET come campione osservato per la specifica regola;
- INDETERMINATE separato ed escluso dal denominatore della frequenza di match.

Per ogni forecast con più outcome viene usato il più recente nella sintesi, mentre tutte le versioni rimangono nel conteggio storico. Il report non chiama la frequenza osservata probabilità predittiva e non deduce la correttezza economica di una decisione NO_TRADE. CLI: forecast-report [--output path.json].

Nessuna metrica P&L, win rate, expectancy, profit factor, drawdown, commissione, spread o slippage viene prodotta. Un execution simulator separato è prerequisito per tali metriche. Test scritti ma NON ESEGUITI.



## 51. Macro Release Verification nel Macro Evidence Graph — prima slice runtime (24 novembre 2026)

La verifica di una pagina release ufficiale è un'evidenza distinta dal calendario programmato e dall'osservazione numerica del dato macro.

Prima slice runtime:
- record `macro-release-verification/0.1.0` in `release_verification.py`;
- publisher BLS/BEA con host e path allowlisted;
- titolo e reference period attesi, publisher statement e timestamp embargo/release quando parsabile;
- `first_seen_at` e `available_at` rappresentano l'osservazione del sistema; nessun backdating;
- raw response HTML conservata con SHA-256;
- comando `verify-macro-release --input FILE.json --source-verified`;
- `analyze-macro` carica i record locali e li collega come `MACRO_RELEASE_VERIFICATION` nel Macro Evidence Graph, rispettando il cutoff `as_of`.

Confini:
- il record dimostra che una pagina ufficiale allowlisted è stata osservata con identità/periodo e statement compatibili; non contiene il valore numerico actual;
- `actual_published_at` resta null se il publisher non espone un timestamp pubblico verificabile;
- il runtime v0.2 conserva `event_version_id`, `event_version_source_id`, `event_version_link_status` e `publisher_statement_kind`; il linkage BLS è verificato sulla versione locale, mentre BEA resta `EXTERNAL_REFERENCE_UNVERIFIED` finché manca il calendario BEA;
- il verifier non sostituisce l'official observation adapter e non produce consensus, surprise, bias, forecast o decisione;
- il Source Registry non viene promosso a VERIFIED dalla sola presenza del codice; nessuna acquisizione live è stata eseguita;
- test authored ma NON ESEGUITI.

La prossima estensione deve collegare il record alla versione esatta dell'evento calendario e completare il target envelope. Successivamente: consensus observations point-in-time append-only, snapshot pre-release immutabili, Decimal surprise e revision delta separato. Nessuna direzione automatica e nessuna autorizzazione di ordine.

Questa tranche è infrastrutturale e source-agnostic; è ammessa dal gate docs/17 §32.4. Il gate metodologico Pine resta NON CHIUSO e nessun adapter TrendSurfer/AMD/Contrarian è autorizzato.


### 51.1 Release verification envelope v0.2 — calendar event identity

The publisher-page verifier now records `event_version_id`, `event_version_source_id`, `event_version_link_status` and `publisher_statement_kind`.

For BLS, `verify-macro-release` must resolve the exact `event_version_id` from the locally archived BLS calendar snapshots and verify event identity, release code, reference period and source. The exact selected version is carried into the release-verification record; a conflicting supplied schedule time fails closed.

For BEA, the record may preserve an externally supplied event-version reference, but its state is `EXTERNAL_REFERENCE_UNVERIFIED` until a BEA schedule adapter and version archive exist. A deterministic derived ID is marked `UNLINKED`; it is not evidence of a calendar match.

Publisher statement classification is explicit: `EMBARGO_NOTICE`, `RELEASE_STATEMENT` or `NONE`. The classifier does not turn the statement into a numeric actual observation and does not populate `actual_published_at`.

Schema is `macro-release-verification/0.2.0`. The reader remains compatible with immutable `0.1.0` records and labels their missing linkage/classification as legacy unknowns. Macro Evidence Graph exposes the new fields without changing directional or execution semantics.

Remaining: implement BEA schedule ingestion and exact linkage; review actual publisher parsing against live official pages only after explicit source approval; implement numerical official actual observations separately. No tests or live acquisition executed.


### 51.2 Consensus Observation Ledger and graph integration

The provider-neutral `consensus_ledger.py` now stores immutable expectation snapshots. It keeps survey/provider consensus distinct from model estimates, preserves metric/unit/reference-period/seasonal-adjustment/rate-basis/release-stage identity, provider and source-family provenance, source edition, aggregation method, optional source-family count, provider update time, first system observation and source-payload hash. Values are normalized through `Decimal`; no float arithmetic is used for the stored value.

`first_seen_at` and `available_at` are assigned by the local ingestion command and must match. `cutoff_verified` is derived on load for an explicit `as_of`, never accepted from input. Historical snapshots without independently verified historical availability are ineligible for point-in-time pre-release use. BLS event-version links are resolved against the local BLS calendar; other calendar references remain unverified.

`analyze-macro` loads the ledger and Macro Evidence Graph v0.3 adds explicit schedule-version and consensus nodes. A verified consensus observation links to its exact schedule event version with `EXPECTATION_FOR_EVENT_VERSION`; a verified release-page observation links with `VERIFIES_EVENT_VERSION`. External/unlinked references are preserved without false graph edges. No direction, surprise or trading decision is inferred.

The CLI records a user-supplied local snapshot only after `--source-verified`; it does not fetch providers. No provider has been selected or activated. The next dependency is the Official Macro Actual Observation Ledger and source extraction adapter. Decimal surprise and prior revision delta follow only after actual/consensus comparability is enforceable.

Tests authored, not executed. No live provider acquisition.


### 51.3 Consensus source provenance boundary

`source_reference` is mandatory. The first local-file CLI hashes canonical normalized input fields and marks the hash basis `NORMALIZED_INPUT_FIELDS`; it does not claim raw provider-response integrity. `provider_updated_at` is retained as a provider-declared timestamp, while system `first_seen_at` remains the availability boundary. Historical provider values without verified historical availability remain ineligible for pre-release use. `source_family_count` is optional and must not be confused with provider count; `source_family_id` is the dependency/deduplication key for downstream analysis.


### 51.4 Causal linkage and exact Decimal input

Macro Evidence Graph independently recomputes consensus pre-release status and rejects a schedule event version whose own `available_at` is later than the consensus/release record's `first_seen_at`. This prevents retroactive event-version linkage. Consensus numeric values must enter as decimal strings; binary floats are rejected at ingestion. Tests authored, not executed.


### 51.5 Official actual observation ledger

`macro_actual_ledger.py` adds an append-only official actual-value ledger. The initial CLI path is a reviewed manual transcription from an immutable `VERIFIED_PUBLISHED` release record (`record-macro-actual --input ... --source-verified`). The caller supplies the metric definition, unit, reference period, seasonal adjustment, rate basis, release stage and decimal-string value. Publisher, source URL, release-verification ID and raw evidence hash are bound to the verified release record. The ledger assigns first-seen availability locally and does not backdate extraction time.

`INITIAL` and `REVISION_n` records are immutable. Revisions point to the immediately preceding observation and preserve metric semantics/reference period, while the publishing event/version and source evidence may change because a later release can revise an earlier reference period. Macro Evidence Graph v0.3 includes actual nodes and exact release/predecessor edges. Surprise is still blocked: it needs publisher-specific extraction adapters plus an explicit actual-to-consensus metric mapping and exact event-version comparability.


### 51.6 Metric period versus publishing release period

Actual records preserve `reference_period` (the period being measured) separately from `publisher_release_reference_period` (the period/report identified by the linked release page). They can differ for revisions published in later monthly releases. The latter is derived from the verified release record, never supplied by the caller. Revision chains preserve the measured metric period and semantics while allowing the publishing event/version and raw source evidence to change.


### 51.7 Exact HTML table extraction primitive

`macro_release_tables.py` provides a deterministic HTML table inspector and exact-cell extractor. A reviewed selector pins table ordinal + SHA-256 fingerprint, row/column coordinates and exact expected row/column labels. It fails closed if the table changes or labels do not match. Basic row/column spans are expanded. Numeric text is parsed without fuzzy matching or implicit unit conversion; raw cell text, numeric affixes, table fingerprint and coordinates are preserved in the actual ledger and graph.

This is not yet a source-specific auto-mapping catalog. The user/operator must review the table inventory and define the selector and metric semantics. The verified release's primary captured page is the only current extraction source. Separate BLS Employment Summary Table pages require a linked supplementary-evidence artifact before they can be safely extracted. No real page has been run through this parser in the current static-only session.


### 51.8 Next source-integration dependency

The generic exact-cell parser is not a source adapter. The next required component is a supplementary release-evidence store linked to the parent release verification/event version, to support separate official tables such as BLS Employment Summary Table B. Then build versioned CPI and BEA PIO selectors from real locally inspected release HTML, archive fixtures and test them. No table fingerprint/coordinate may be guessed. Metric crosswalk and surprise follow only after this validation.



### 51.9 Supplementary official release evidence

`macro_supplementary_evidence.py` stores separately published official pages/tables as immutable evidence linked to an exact parent `verification_id`, `event_id` and `event_version_id`. The parent must already be a public `VERIFIED_PUBLISHED` release with explicit non-unlinked event-version identity. The supplementary URL is validated against the same publisher HTTPS host/path allowlist and must differ from the primary page URL.

The local CLI command `record-macro-supplementary-evidence --input ... --source-verified` archives an already captured HTML file; it does not fetch the network. The operator must review and provide the page role, expected title, reference-period label and exact visible marker. The system verifies these markers are present, preserves raw bytes/hash and assigns first-seen availability locally. `inspect-macro-release-tables` can then inspect the supplementary page by `--supplementary-evidence-id`.

Macro Evidence Graph represents the supplementary page as `MACRO_SUPPLEMENTARY_RELEASE_EVIDENCE` and links it to the exact parent release node with `SUPPLEMENTARY_EVIDENCE_FOR_RELEASE`. This is a manually reviewed evidence relationship, not a second release verification and not proof of a separate publication timestamp. A-065 now extends `extract-macro-actual` to supplementary pages with explicit dual provenance; see §51.10. Tests authored, NOT EXECUTED.


### 51.10 Exact-cell actual extraction from supplementary pages

`extract-macro-actual` accepts an optional `supplementary_evidence_id` in its reviewed input. When supplied, the CLI loads the immutable supplementary HTML record against the exact parent release verification and event version, then runs the same fingerprint/coordinate/label exact-cell parser on those raw bytes. The actual record keeps `release_verification_id`, event identity and `publisher_release_reference_period` from the parent, while `source_reference` and `source_evidence_sha256` identify the supplementary page actually parsed. This prevents attributing the primary release page's hash to a separate table page.

Actual ledger schema is now `macro-actual-observation/0.2.0`; legacy `0.1.0` records remain readable. A supplementary ID is allowed only for exact HTML cell extraction and requires schema 0.2.0. Macro Evidence Graph v0.5.0 verifies the supplementary node's parent, event/version, publisher, URL, raw hash and availability, then links the actual to both the parent release and the supplementary evidence node. No source-specific selector pack is yet configured; tests authored, NOT EXECUTED.

## 39. Session VWAP e Anchored VWAP — prima implementazione source-agnostic

`src/market_intelligence/vwap.py` implementa:
- Session VWAP su session windows esplicite con IANA timezone, start/end e gestione overnight/DST.
- Anchored VWAP soltanto da anchor_id e bar-open timestamp espliciti; nessun anchor automatico.
- Price basis close, typical, HL2 e OHLC4.
- Volume type e volume source obbligatori; le classi sono EXCHANGE_TRADE_VOLUME, BROKER_TICK_VOLUME e BROKER_REPORTED_VOLUME.
- Temporal integrity: il bar contribuisce solo dopo che il successivo bar open ne prova la chiusura; available_at e derived_at sono distinti.
- Input volume/price mancanti, non finiti o negativi sulle barre completate vengono rifiutati.

La CLI `analyze-features --sessions-config` produce Session VWAP da MT5 `tick_volume`, etichettato BROKER_TICK_VOLUME e con semantica non verificata indipendentemente. Il benchmark resta feed-specific e non equivale a VWAP exchange/futures. La reference viene inclusa in Evidence Graph 0.3.0 e Market State 0.10.0.

Limiti: nessun VWAP bands, weekly/monthly, Volume Profile, TPO, POC/VAH/VAL/HVN/LVN; Anchored VWAP non è ancora esposto da CLI/config. Test scritti ma NON ESEGUITI. Questa è una primitive di misura, non un segnale o una metodologia.


### Chiarimento governance — 24 novembre 2026

A-068/A-070 hanno introdotto esclusivamente un valutatore generico di predicati dichiarativi e il relativo collegamento tecnico alla CLI. Non sono stati inseriti predicate Wyckoff/ICT/SMC/CRT/IPDA, né logiche TrendSurfer/AMD/Contrarian, né schede operative precompilate. Il template resta vuoto. Questo componente non costituisce approvazione di alcun adapter metodologico e **non chiude il gate §32.4**: ogni adapter proprietario resta bloccato finché la review trasversale, i contratti e i test richiesti non sono completati e approvati.


### Stato implementazione runtime — 24 novembre 2026

È disponibile una prima proxy per sessione da barre OHLC. La MIE deve esporla esclusivamente come `BAR_VOLUME_PROXY_AT_PRICE`; non deve trasformarla in Volume Profile trade-level né in TPO. La funzione usa un prezzo rappresentativo per barra e quindi perde la distribuzione intrabar. L'uso del campo MT5 `tick_volume` resta broker-specific e non verificato indipendentemente. Per i dettagli e i limiti consultare la sezione 20 di docs/29. GAP-D01 resta aperto.

### A-073 — TPO proxy da range OHLC (24 novembre 2026)

Il runtime dispone ora di `build_session_bar_range_tpo()` in `src/market_intelligence/tpo_profile.py`. La MIE deve mantenerlo separato da Volume Profile e dalla precedente `BAR_VOLUME_PROXY_AT_PRICE`: namespace `BAR_RANGE_TPO_PROXY`, nodi Evidence Graph `TPO_PROFILE_BIN`, conteggio di presenza per bracket e fascia prezzo. L'intervallo OHLC viene trattato come fascia visitata; non è il percorso effettivo dei trade e non equivale a TPO exchange-grade. Non usare la proxy per certificare acceptance/rejection o per inferire intenzioni degli operatori. GAP-D01 resta aperto.

### A-074 — Initial Balance con copertura verificata (24 novembre 2026)

È disponibile `build_session_initial_balance()` in `src/market_intelligence/initial_balance.py`. Produce livelli IB High/Low/Mid/Range e stati `DEVELOPING`, `COMPLETE`, `INSUFFICIENT_DATA`. La completezza richiede tutte le barre attese e la prova della chiusura tramite il timestamp della successiva apertura attesa; nessun gap viene interpolato. L'Initial Balance è un riferimento descrittivo, non un segnale e non prova acceptance/rejection. Namespace `INITIAL_BALANCE_OHLC`.


### 32.8 Decision Assembly — contract preparatorio (A-088)

`docs/57_A088_DECISION_ASSEMBLY_CONTRACT.md` formalizza un bridge source-agnostic tra briefing/scenari ed assessment, senza codice runtime. Definisce input causali, output classificati, blocchi, lineage e criteri per una futura implementazione. Non introduce predicate proprietari, score, probabilità, sizing, ordini o autorizzazioni. Prima di codificare è richiesta review dei contratti scenario, Decision Memory, Forecast e Risk. Gate Pine §32.4 resta NON CHIUSO; test non eseguiti.


### 32.9 — Assessment envelope normalization (A-090)
The normalization bridge extracts instrument, cutoff, scenarios, briefing and timestamped Evidence Graph nodes into the A-089 envelope. It rejects identity/cutoff mismatch and missing node IDs or availability timestamps; it does not synthesize or interpret evidence. Runtime/CLI integration remains unverified.
