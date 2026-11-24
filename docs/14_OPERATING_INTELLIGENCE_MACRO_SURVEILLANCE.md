# 14 — Operating Intelligence, Macro Research e Market Surveillance

Versione: 1.1 — 24 novembre 2026  
Stato: specifica funzionale e architetturale; da integrare nel piano di implementazione  
Dipendenza: Blueprint operativo (doc 11), prompt di ripresa (doc 12), matrice Pine (doc 13)

---

## 1. Principio fondamentale

Market Intelligence & Adaptive Trading non è un indicatore, un segnalatore BUY/SELL o un semplice Expert Advisor. È un sistema di osservazione, ricerca, interpretazione, formulazione di scenari e valutazione continua dei mercati.

Deve operare come un gruppo coordinato di funzioni specialistiche:
- Macro & Central Bank Analyst;
- Economic Calendar & Event Research Analyst;
- Geopolitical & Policy Risk Analyst;
- Intermarket Analyst;
- Market Structure & Liquidity Analyst;
- Methodology Research Analyst;
- Quantitative Research & Validation;
- Critical Reviewer / Contradiction Analyst;
- Briefing & Communication Engine.

Queste funzioni condividono un'unica base di evidenze e un unico stato del mercato. Non sono chatbot indipendenti né fonti che votano BUY/SELL.

## 2. Orizzonti e cadenze di osservazione

Il sistema deve mantenere una sorveglianza multi-orizzonte, distinguendo esplicitamente:
1. **Strategic / macro:** settimane, mesi e ciclo economico.
2. **Weekly outlook:** bias condizionato per la settimana, livelli e catalizzatori.
3. **Daily context:** cosa è accaduto nella sessione precedente, cosa cambia oggi e quali eventi sono attesi.
4. **Intraday surveillance:** aggiornamenti di prezzo, struttura, liquidità, sessioni, volatilità e news.
5. **Event window:** preparazione pre-evento, reazione immediata, follow-through e rivalutazione post-evento.

Cadenze funzionali:
- briefing mattutino prima dell'apertura/sessione configurata;
- briefing settimanale all'inizio della settimana;
- aggiornamento pre-evento per eventi macro ad alto impatto;
- monitoraggio intraday con notifiche solo per cambiamenti significativi;
- riepilogo di fine giornata e confronto tra scenari attesi e risultati osservati.

Gli orari, le sessioni e il calendario devono essere configurabili per strumento, broker e fuso orario. Nessuna frequenza o orario deve essere codificato assumendo un unico mercato.

## 3. Dominio macroeconomico e monetario

Il Macro Intelligence Engine deve raccogliere e contestualizzare almeno:

- Federal Reserve, ECB, BoE, BoJ e altre banche centrali pertinenti;
- tassi ufficiali, decisioni, verbali, minutes, conferenze, dichiarazioni e guidance;
- CPI, core CPI, PCE, PPI, salari, NFP, disoccupazione, richieste sussidi;
- PIL, consumi, vendite, PMI/ISM, produzione, credito e condizioni finanziarie;
- Treasury nominali, TIPS, rendimenti reali, curva dei rendimenti e breakeven;
- DXY e principali valute;
- liquidità, condizioni di finanziamento e indicatori di stress;
- revisioni dei dati, sorprese rispetto al consenso e divergenza tra aspettative e dato effettivo.

Il sistema deve distinguere:
- dato pubblicato;
- consenso disponibile prima della pubblicazione;
- precedente e precedente revisionato;
- nowcast/forecast di terze parti;
- interpretazione interna;
- reazione del mercato.

Non confondere inflazione alta con rialzo automatico dei rendimenti o oro ribassista: la reazione dipende da sorpresa rispetto alle attese, composizione del dato, funzione di reazione della banca centrale, posizionamento e condizioni già prezzate.

## 4. Geopolitica, politica pubblica e news intelligence

Il sistema deve osservare eventi con potenziale impatto sui mercati, tra cui:
- conflitti, escalation, tregue, sanzioni e interruzioni delle catene di approvvigionamento;
- politiche fiscali, dazi, restrizioni commerciali e decisioni governative;
- elezioni e cambiamenti istituzionali quando incidono su policy o rischio;
- energia, materie prime strategiche e infrastrutture;
- dichiarazioni ufficiali e decisioni documentate di governi e istituzioni.

Ogni elemento deve essere registrato con fonte, autore/ente, timestamp di pubblicazione, timestamp dell'evento, area geografica, strumenti/settori potenzialmente esposti, stato di verifica e aggiornamento.

Regole:
- separare fatto verificato, dichiarazione attribuita, indiscrezione, analisi e speculazione;
- verificare le notizie importanti con fonti indipendenti e primarie quando disponibili;
- gestire breaking news e successive smentite/correzioni;
- evitare duplicati di agenzia e amplificazione di una stessa notizia;
- non dedurre automaticamente una direzione di mercato dal tono politico della notizia.

## 5. Economic Event Forecasting — previsione condizionata, non certezza

Per ogni evento (es. CPI, PCE, NFP, FOMC) il sistema costruisce un dossier pre-evento:

1. definizione dell'evento e timestamp ufficiale;
2. consenso e distribuzione delle stime, con timestamp e fonte;
3. dato precedente e revisioni;
4. componenti/indicatori anticipatori pertinenti;
5. nowcast esterni e loro storico di errore, se disponibile;
6. condizioni macro correnti e funzione di reazione della banca centrale;
7. reazioni storiche a sorprese comparabili, con regime e periodo espliciti;
8. posizionamento/volatilità implicita e aspettative già incorporate, se i dati sono disponibili;
9. scenari alternativi e cosa li confermerebbe;
10. impatto potenziale distinto per strumento e orizzonte.

Gli scenari devono includere almeno:
- dato sopra le attese;
- dato in linea;
- dato sotto le attese;
- dato misto o revisioni che cambiano la lettura;
- eventuale sorpresa di composizione (es. headline vs core, servizi vs beni).

Per ciascuno si analizzano possibili conseguenze su aspettative tassi, Treasury nominali/reali, USD, oro, Nasdaq e volatilità. La direzione non è una regola meccanica: un dato CPI superiore alle attese può produrre reazioni differenti in base a composizione, posizionamento, guidance e pricing precedente.

Il sistema può stimare distribuzioni o intervalli solo quando dispone di dati, metodo e validazione adeguati. Deve mostrare l'incertezza, il campione, il regime di riferimento, l'errore storico e lo stato di calibrazione. Se mancano questi requisiti, produce scenari qualitativi e dichiara i limiti; non inventa percentuali.

Dopo la pubblicazione:
- acquisire il dato effettivo e le revisioni;
- confrontare actual vs consensus e nowcast con snapshot pre-evento;
- misurare la sorpresa per componente;
- registrare la reazione su più finestre temporali;
- distinguere reazione iniziale, follow-through e reversal;
- aggiornare il modello solo tramite processo di ricerca controllato, non riscrivendo retroattivamente la previsione.

## 6. Historical Analog & Regime Research

Il sistema deve poter cercare episodi storici comparabili, non limitarsi a cercare un anno con numeri simili.

Un analog deve confrontare vettori di condizioni:
- regime inflazionistico e crescita;
- politica monetaria e aspettative;
- rendimenti reali e curva;
- USD e condizioni di liquidità;
- volatilità e correlazioni;
- posizionamento e contesto geopolitico quando osservabili;
- struttura e regime tecnico dello strumento.

Ogni analog deve riportare periodo, criteri di selezione, differenze, dimensione campione e outcome osservati. Vietato selezionare soltanto analog che confermano la tesi corrente. Gli analog storici sono evidenza condizionata, non una previsione deterministica.

## 7. Intermarket Intelligence

Costruire una rappresentazione aggiornata delle relazioni rilevanti, con particolare attenzione a:
- XAUUSD: USD, rendimenti reali/nominali, aspettative Fed, inflazione, rischio geopolitico, flussi e domanda ufficiale quando verificabili;
- Nasdaq: rendimenti reali/nominali, aspettative sui tassi, USD, utili e guidance, breadth, volatilità e concentrazione;
- relazioni tra oro, Nasdaq, DXY, Treasury, volatilità e altri asset pertinenti.

Le correlazioni devono essere dinamiche, misurate su finestre e regimi differenti. Una correlazione storica non è una legge causale né una relazione stabile. Evidenziare rotture di correlazione e spiegazioni alternative.

## 8. Market Narrative e Scenario Intelligence

Per ogni strumento e orizzonte il sistema mantiene:
- scenario rialzista;
- scenario ribassista;
- scenario laterale/di consolidamento;
- scenario di transizione/event risk.

Ogni scenario include:
- tesi e meccanismo causale ipotizzato;
- evidenze favorevoli;
- evidenze contrarie;
- dati mancanti e qualità delle fonti;
- livelli e condizioni strutturali;
- catalizzatori macro/eventi;
- trigger di attivazione;
- condizioni di invalidazione;
- orizzonte temporale;
- prossima verifica richiesta.

Il sistema deve rispondere a domande del tipo:
- Che cosa è cambiato rispetto al briefing precedente?
- Perché il bias settimanale è cambiato o resta invariato?
- Quale informazione supporta la tesi e quale la contraddice?
- Quale evento potrebbe invalidarla?
- Il prezzo sta confermando il contesto macro oppure lo sta smentendo?
- Quale condizione manca per trasformare un contesto interessante in un'opportunità?

Un bias settimanale non è un ordine, una certezza o un invito a entrare. Può restare neutrale o conflittuale.

## 9. Daily Briefing e comunicazione proattiva

Il briefing mattutino deve contenere:

1. **Executive summary:** stato generale e cambiamenti rispetto al giorno precedente.
2. **Overnight recap:** sessioni, movimenti, volatilità, livelli toccati e reazioni.
3. **Macro dashboard:** Fed, tassi, rendimenti reali, USD, dati e aspettative.
4. **News/geopolitics:** eventi verificati, impatto potenziale, fonti e incertezza.
5. **Economic calendar:** eventi del giorno/settimana, orari, consenso, precedente e rischio.
6. **Instrument view:** XAUUSD, Nasdaq e altri strumenti abilitati; multi-timeframe e intermarket.
7. **Scenario board:** bull/base/bear/transition, evidenze pro/contro, trigger e invalidazione.
8. **Watchlist:** livelli e condizioni da monitorare, non segnali anticipati.
9. **No-trade / wait conditions:** perché non agire può essere la conclusione corretta.
10. **Source & freshness footer:** fonti consultate, ultimo aggiornamento, dati mancanti e problemi di feed.

Notifiche intraday solo per cambiamenti di stato significativi: livello raggiunto con reazione, rottura confermata, scenario invalidato, news verificata ad alto impatto, dato macro pubblicato, divergenza macro/prezzo o deterioramento della qualità dei dati. Evitare notifiche ripetitive sullo stesso stato.

Il riepilogo serale confronta ciò che era stato ipotizzato con ciò che è realmente accaduto, inclusi i no-trade.

## 10. Architettura logica proposta

Pipeline funzionale:

1. **Source & Data Ingestion:** prezzi, calendari, banche centrali, statistiche, news, documenti e feed.
2. **Evidence & Provenance Store:** contenuto originale, URL/documento, publisher, timestamp, acquisizione, hash/versione, affidabilità e stato verifica.
3. **Macro & Event Engine:** serie macro, policy, consenso, nowcast, surprise e dossier evento.
4. **Geopolitical & News Engine:** eventi, entità, impatti potenziali, verifica e aggiornamenti.
5. **Intermarket Engine:** relazioni, sensitività, correlazioni e regime.
6. **Market Intelligence Engine:** primitive, indicatori adattati, struttura, liquidità, fasi e Market State.
7. **Historical Analog Engine:** ricerca di periodi comparabili e risultati condizionati.
8. **Scenario Intelligence:** scenari multi-orizzonte, prove, contraddizioni, trigger e invalidazioni.
9. **Opportunity Assessment:** valuta se esiste una configurazione tecnica coerente e matura.
10. **Risk Engine:** deterministico, separato dall'AI, con limiti e controlli espliciti.
11. **Research & Calibration:** replay point-in-time, forecast log, valutazione, calibrazione e drift.
12. **Briefing & Alert Engine:** report mattutini/settimanali, aggiornamenti e notifiche.

La pipeline non è un semplice flusso lineare: gli eventi aggiornano lo stato, lo scenario può cambiare e la revisione critica può chiedere nuove evidenze.

## 11. Ruolo dell'AI e separazione dei compiti

L'AI deve:
- sintetizzare fonti e documenti;
- estrarre fatti, eventi, aspettative e relazioni;
- proporre ipotesi e scenari;
- confrontare evidenze favorevoli e contrarie;
- identificare informazioni mancanti e contraddizioni;
- spiegare i cambiamenti in linguaggio comprensibile;
- suggerire ricerche e test da eseguire.

I motori deterministici devono:
- calcolare indicatori, feature, livelli, eventi e timestamp;
- applicare regole point-in-time;
- calcolare esposizione, sizing, limiti e controlli di rischio;
- registrare risultati e metriche in modo riproducibile.

L'AI non può inventare dati, alterare prezzi, aggirare il Risk Engine, trasformare una narrativa in autorizzazione all'ordine o dichiarare calibrata una probabilità non validata.

Un modello linguistico può assistere l'analisi, ma non è da solo un modello quantitativo predittivo. Le sue affermazioni devono essere riconducibili a evidenze registrate.

## 12. Forecast Ledger e apprendimento verificabile

Ogni previsione/scenario deve essere salvato prima dell'evento o dell'orizzonte di valutazione, con:
- forecast_id e versione del modello;
- timestamp di emissione e cutoff informativo;
- strumento, evento e orizzonte;
- scenario e condizioni;
- evidenze e fonti disponibili in quel momento;
- consenso/nowcast snapshot;
- trigger, invalidazione e incertezza;
- outcome successivo, misurato con definizione preimpostata;
- errore, score appropriato e note di revisione.

La valutazione deve includere benchmark semplici, baseline, Brier/log loss quando applicabili, calibration curves, errori per regime, copertura degli intervalli, falsi allarmi, stabilità e costi di transazione quando si passa a test di strategia.

Le previsioni non possono essere modificate retroattivamente. Le correzioni sono nuove versioni con audit trail. Registrare anche scenari non attivati e decisioni di attesa/no-trade.

## 13. Gerarchia decisionale e conflitti

Nessuna singola fonte domina sempre. In caso di conflitto:
- non fare media ingenua tra segnali;
- mantenere le evidenze separate per dominio e orizzonte;
- verificare qualità, freschezza, causalità e dipendenze;
- distinguere conflitto temporale (macro settimanale vs intraday) da conflitto informativo;
- mantenere più scenari aperti;
- abbassare la qualità della conclusione o dichiarare INSUFFICIENT_DATA;
- richiedere conferme specifiche senza inventarle.

Esempio: macro favorevole all'oro ma struttura H1 deteriorata non equivale a BUY. Può significare bias strategico positivo e timing operativo non maturo.

## 14. Requisiti di accuratezza e limiti

L'obiettivo è massimizzare accuratezza, qualità delle evidenze e capacità di aggiornamento. Nessun sistema può garantire funzionamento o previsione al 100% in mercati non stazionari.

Il sistema deve essere progettato per:
- minimizzare look-ahead, leakage e survivorship bias;
- conservare snapshot point-in-time di news, consenso e revisioni;
- dichiarare copertura e freschezza dei feed;
- distinguere causalità, correlazione e semplice coincidenza;
- misurare falsi positivi e falsi negativi;
- evitare overfitting e narrative fitting;
- includere scenari contrari e condizioni di invalidazione;
- degradare in modo sicuro quando i dati sono mancanti o contraddittori;
- non eseguire ordini reali; eventuale paper/demo solo dopo criteri e autorizzazione umana separata.

## 15. Ordine di sviluppo

1. Formalizzare data model comune per evidenze macro, news, eventi e forecast.
2. Inventariare fonti e disponibilità/costi/licenze/limiti di ciascun feed (zero-cost-first).
3. Implementare acquisizione, provenance, timestamp e snapshot point-in-time.
4. Implementare calendario economico e dossier pre/post evento.
5. Implementare Macro/Intermarket State e relative feature misurabili.
6. Implementare news/geopolitical event registry con verifica e deduplica.
7. Integrare questi domini nel Market State e Scenario Intelligence già definiti nel Blueprint.
8. Implementare Forecast Ledger e benchmark di valutazione.
9. Implementare Daily/Weekly Briefing e alert significativi.
10. Integrare le evidenze tecniche dei tre Pine solo dopo la matrice funzione-per-funzione e il contratto comune.
11. Validare separatamente forecast macro, scenari di mercato e opportunity assessment.
12. Solo dopo risultati fuori campione valutare paper/demo controllato.

## 16. Criteri di accettazione del prodotto finale

Il sistema è funzionalmente maturo quando può:
- produrre briefing mattutini e settimanali con fonti, cutoff e dati mancanti;
- spiegare cosa è successo e perché è rilevante senza spacciare ipotesi per fatti;
- costruire scenari condizionati per CPI/FOMC/NFP e valutare gli outcome;
- monitorare macro, geopolitica, intermarket e struttura tecnica insieme;
- mantenere bias strategico e timing operativo distinti;
- aggiornare scenari quando cambiano dati, news o prezzo;
- registrare ogni forecast e ogni no-trade;
- dimostrare nel tempo, con benchmark e test point-in-time, quali componenti aggiungono valore;
- non produrre ordini o superare i limiti del Risk Engine.

Questa specifica amplia la visione del prodotto; non dichiara implementate le funzioni sopra elencate.


## 17. Knowledge base e metodologie operative dell'utente

La conoscenza non deve essere limitata ai tre Pine Script. Il Knowledge/Methodology Engine deve indicizzare, estrarre e confrontare i concetti, le metodologie, le regole, gli esempi e i casi studio presenti negli 86 PDF pertinenti già indicati nel progetto. Per ogni contenuto mantenere documento/pagina, citazione o estratto, definizione, condizioni, controesempi, prerequisiti, limiti e stato di conoscenza. Distinguere ciò che il documento afferma da ciò che il sistema ha verificato e da ciò che è stato validato quantitativamente.

CRT e MSNR (Malaysian Support and Resistance), incluse le varianti di supporto/resistenza e role reversal descritte dall'utente, devono essere considerate metodologie candidate da formalizzare e confrontare con IPDA, Wyckoff e gli altri framework trovati nei PDF. Non assumere che una metodologia sia universalmente valida o superiore: ricostruire regole operative, contesti, invalidazioni e condizioni di applicabilità, poi confrontare in replay e out-of-sample. L'Opportunity Assessment deve poter utilizzare una metodologia selezionata quando il contesto è adatto, senza forzare ogni mercato dentro lo stesso schema.


## 18. Memoria temporale multi-orizzonte e analisi ricorsiva

L'intelligence deve mantenere contemporaneamente una lettura giornaliera, settimanale, mensile e di regime/storica. Ogni nuova analisi aggiorna il quadro precedente: non riparte da zero e non sostituisce retroattivamente le valutazioni già registrate.

- **Giornaliera:** analizza l'ultima sessione completa e l'overnight rilevante, includendo eventi, dati, news, livelli raggiunti, reazioni, follow-through/reversal e differenze rispetto alle attese. Deve esplicitare cosa è cambiato rispetto al briefing precedente.
- **Settimanale:** ricostruisce l'intera settimana di riferimento, non soltanto l'ultima seduta. Il lunedì considera esplicitamente il venerdì precedente e l'intera settimana appena conclusa, con sessioni, driver, eventi e variazioni di regime.
- **Mensile:** ricostruisce l'intero mese di riferimento, andamento e sorprese dei dati, cambiamenti nelle aspettative di politica monetaria, condizioni finanziarie, rendimenti, dollaro, intermarket, politica e geopolitica.
- **Regime/storica:** conserva i trend e le transizioni dei mesi e trimestri precedenti, i cicli macro e gli analoghi storici pertinenti. Un singolo dato o una settimana non devono cancellare evidenze strutturali di più lungo periodo.

Ogni briefing deve dichiarare data/ora di cutoff, fuso orario, periodo esaminato, sessioni incluse, fonti disponibili e dati mancanti. Distinguere dati definitivi da sessioni ancora aperte, stime, revisioni e informazioni pubblicate dopo il cutoff. I periodi devono essere espliciti e coerenti con il calendario del mercato: settimana e mese appena conclusi per i report di chiusura; settimana/mese in corso per gli aggiornamenti intermedi.

Il sistema deve confrontare gli orizzonti e segnalare divergenze: ad esempio un impulso giornaliero rialzista in contrasto con un quadro settimanale/mensile deteriorato. Non forzare una sintesi artificiale: mantenere separati bias di breve, scenario swing e regime macro, spiegando quale evidenza pesa su ciascuno. Conservare snapshot e versioni dei briefing per misurare cosa il sistema sapeva in ciascun momento.

## 19. Ricerca di posizionamento e scenari swing pre-evento

Prima di eventi come CPI, PCE, NFP e FOMC, il sistema può formulare scenari swing condizionati (ad esempio per XAUUSD o Nasdaq): cosa è già prezzato, quali catalizzatori sono attesi, quali livelli e strutture contano, quali condizioni renderebbero plausibile un'estensione, un'inversione o una fase laterale, e quali segnali invaliderebbero la tesi. Deve distinguere almeno: previsione del dato; aspettative già incorporate nei prezzi; possibile reazione iniziale; follow-through nei giorni successivi; rischio di reversal e orizzonte della tesi.

La domanda «gli istituzionali si stanno posizionando short?» non può essere risolta leggendo una candela o deducendo intenzioni dal solo prezzo. Il sistema deve trattarla come ipotesi da verificare con evidenze indipendenti e datate: posizionamento CFTC/COT (con ritardo e categorie corrette), open interest e volumi futures, opzioni e skew se disponibili, flussi/ETF, basis e dati di mercato affidabili, oltre a struttura prezzo-volume e reazioni ai livelli. Ogni proxy deve dichiarare copertura, ritardo, limiti e possibili interpretazioni alternative. Non attribuire un'operazione a «istituzionali» senza evidenza identificabile; distinguere hedging, speculazione, copertura dealer e flussi non classificabili.

Una proposta swing è un **Opportunity Assessment**, non un ordine: tesi, orizzonte, catalizzatori, evidenze favorevoli e contrarie, livelli/trigger, invalidazione, condizioni di attesa, rischio evento/gap, liquidità, spread e rapporto rischio/rendimento stimato. La posizione può essere «nessuna opportunità» o «attendere conferma». Prima di qualsiasi futura operatività, la tesi deve essere registrata nel Forecast Ledger e valutata fuori campione. Nessun ordine reale o automatismo esecutivo.

## 20. Revisione critica e falsificazione

Il sistema deve avere un passaggio esplicito di challenge: cercare l'argomento più forte contro lo scenario principale, verificare se le evidenze sono indipendenti o duplicate, distinguere correlazione da causalità e indicare cosa potrebbe dimostrare che la tesi è sbagliata. Deve poter contraddire l'utente e sé stesso, correggere le proprie conclusioni con nuove evidenze e spiegare l'errore senza riscrivere il forecast originario. Il successo non è confermare una direzione, ma migliorare la qualità e la calibrazione delle decisioni, inclusa la capacità di non agire.


## 21. External Research, confronto tra analisti e sentiment retail

L'Intelligence Layer deve poter cercare e confrontare prospettive esterne per ogni scenario rilevante: ricerca accademica e istituzionale, analisi di economisti, strategist e trader con metodologia trasparente, commenti di mercato e community pubbliche. Lo scopo è sottoporre a stress test la tesi interna, scoprire dati o interpretazioni trascurate e raccogliere argomenti contrari. Non si tratta di copiare il consenso o fare una media delle opinioni. Ogni affermazione esterna deve avere autore/fonte, data, link, strumento e orizzonte, evidenze citate e limiti; distinguere fatti verificabili, interpretazioni e previsioni. Valutare competenza specifica, trasparenza, conflitti, accuratezza storica verificabile e possibili bias.

### Sentiment retail e social listening

Prevedere un modulo separato per sentiment e attenzione retail su Reddit e, se accessibili in modo sostenibile e conforme, altre piattaforme/community. Finnhub è un candidato per news, calendario e dati finanziari/sentiment secondo endpoint realmente disponibili; Reddit API e provider social sono candidati da verificare. Nessun provider è considerato già approvato: verificare disponibilità effettiva, copertura strumenti, limiti, latenza, profondità storica, licenza/termini, retention e costo prima di progettare l'adapter. Priorità zero-cost-first, senza presumere accesso gratuito o illimitato.

Misurare separatamente attenzione/volume, sentiment direzionale, intensità, dispersione, cambiamento rispetto alla baseline e qualità del campione. Segmentare per piattaforma, strumento/argomento e finestra temporale. Gestire bot, spam, duplicati, sarcasmo, ticker ambigui, campagne coordinate, survivorship e bias della community. Rendere visibili campione, copertura, timestamp, metodo e dati mancanti. Non aggregare retail sentiment, sell-side consensus, COT, futures OI e flussi istituzionali in un unico indicatore.

L'ipotesi contrarian (retail molto long → possibile opportunità short, o viceversa) va verificata empiricamente e contestualmente: può fallire durante trend persistenti, squeeze o eventi macro. Il sentiment non è un segnale d'ingresso autonomo e non prova il posizionamento istituzionale. Cercare conferme/contraddizioni in prezzo, struttura, liquidità, volumi, OI, opzioni, flussi e catalizzatori; verificare se il sentiment è anticipatore, reattivo o già prezzato. Conservare snapshot point-in-time per evitare look-ahead e valutare out-of-sample se aggiunge valore incrementale rispetto a un modello senza sentiment.

## 22. Router adattivo delle metodologie e confronto delle opportunità

Il sistema non deve essere costretto a scegliere un'unica «modalità» per tutta la giornata. Deve valutare in modo contestuale quali framework sono applicabili a ciascun mercato e timeframe: lettura macro/swing, Wyckoff, CRT, MSNR, IPDA/AMD, trend-following e approcci contrarian possono coesistere su orizzonti diversi. Ogni proposta deve indicare framework, contesto d'applicabilità, trigger, invalidazione, orizzonte, evidenze indipendenti, conflitti e condizioni di non-validità.

Un Opportunity/Methodology Router confronta le proposte, evita doppio conteggio di evidenze correlate, separa setup swing e intraday e individua conflitti tra segnali o posizioni. Non presume che un framework sia sempre superiore e può rifiutare tutte le opportunità. Le proposte convergono in un unico Risk/Position Manager deterministico, che mantiene autorità esclusiva su esposizione, sizing, stop, limiti e qualsiasi futura autorizzazione operativa. AI e ricerca esterna non possono aggirarlo.

Nota di integrità: precedenti prototipi/analisi contenevano sentiment retail placeholder (ad esempio LONG 82%) e valori macro/news statici; non sono dati osservati e devono essere esclusi da inferenze e decisioni finché non sostituiti da feed verificabili. Un proxy OHLC/tick-volume non è order flow bid/ask né prova di flusso istituzionale.


## Stato runtime e dipendenze — 24 novembre 2026

La pipeline dispone ora di Evidence Graph multi-timeframe e Scenario Engine dichiarativo collegato a analyze-mtf. Questa integrazione gestisce condizioni tecniche esplicite per timeframe, copertura e stati di dati insufficienti; non implementa ancora acquisizione macro, calendario economico, consensus/actual/revisions, news/geopolitical ingestion, intermarket series, historical analogues o Forecast Ledger.

La prossima implementazione Macro/Intermarket deve rispettare l'ordine §15: data contract, source registry e verifica di disponibilità/licenze/costi/semantica prima degli adapter. Non usare placeholder statici come se fossero dati acquisiti e non attribuire direzioni automatiche a una singola variabile. Docs/25 e docs/33 restano vincolanti per capability e provenienza.


## Prima tranche runtime Macro Data Acquisition — 24 novembre 2026

È stato aggiunto un candidate adapter read-only per il feed XML ufficiale U.S. Treasury Daily Interest Rate, limitato alle curve nominali e reali giornaliere; il mapping nominale include BC_1_5MONTH introdotto nel 2025. I campi Atom updated (entry/feed) sono conservati come raw metadata e non vengono interpretati come publication timestamp. Il contratto normalizzato conserva source ID, serie/maturity, observation date, valore e unità, frequenza, geografia, raw value, hash del payload, retrieved_at e first-seen available_at.

Il feed non espone nel contratto usato un publication timestamp storico verificato né una vintage/revision history completa. Perciò published_at resta null; available_at indica soltanto il primo momento di acquisizione da parte del sistema. I dati non possono essere retrodatati in replay anteriori a quel momento. Non vengono calcolati spread, breakeven o segnali direzionali in questa tranche.

Il Source Registry resta DISCOVERED fino a verifica effettiva dell'endpoint, dei campi, dei termini/licenza, della copertura e della semantica. Codice e test deterministici sono presenti ma NON ESEGUITI; nessun download live è stato eseguito.


### Treasury curve feature tranche — 24 novembre 2026

È stato aggiunto macro_features.py e il comando analyze-macro. Il loader verifica che ogni snapshot abbia raw XML presente e hash SHA-256 coerente, e controlla source ID, source URL, first-seen timestamp e observation identity. Le feature vengono calcolate soltanto da osservazioni note al cutoff.

Feature attuali:
- US_TREASURY_2S10S_SLOPE_BP = nominal 10Y meno nominal 2Y, in basis points.
- US_TREASURY_10Y_BREAKEVEN_PROXY_BP = nominal 10Y meno real 10Y, in basis points.

Le due curve devono avere la stessa observation_date; non vengono interpolate o forward-filled. Il breakeven resta un proxy: non separa expected inflation, inflation-risk premium e TIPS-liquidity premium. Le feature sono CALCULATION, non forecast, causal claim o bias direzionale. Se manca una serie, la relativa feature resta assente e viene dichiarata nei missing inputs.



## Aggiornamento runtime — Forecast & No-Trade Ledger (24 novembre 2026)

È stata aggiunta la prima slice di src/market_intelligence/forecast_ledger.py:
- record immutabili distinti per FORECAST e NO_TRADE;
- information_cutoff, issued_at, orizzonte e riferimenti alle evidenze con available_at;
- validazione che nessuna evidenza del forecast sia successiva al cutoff informativo;
- outcome separati dal forecast originale, collegati tramite forecast_id e valutabili solo dopo la fine dell'orizzonte dichiarato;
- envelope JSON con SHA-256 del payload, scrittura esclusiva e retry idempotente solo se il contenuto è identico;
- test contrattuali in tests/test_forecast_ledger.py.

Limiti: storage iniziale file-based JSON, non SQLite; nessuna CLI o integrazione automatica con Scenario Engine; nessuna probabilità, calibrazione, scoring o edge prodotto. La scrittura è append-only a livello di record, ma un'interruzione durante la creazione può lasciare un file incompleto: il loader rileva record illeggibili/hash mismatch e fallisce, senza tentare riparazioni. Test NON ESEGUITI. Nessun import, lint, replay, backtest, CI/Actions o operazione MT5 eseguiti.



## Runtime update — historical multi-horizon context (24 novembre 2026)

The first Market History Context slice is now implemented in src/market_intelligence/market_history.py and wired into analyze-mtf. For each available timeframe it aggregates closed bars into daily, weekly and monthly calendar periods, using the next observed bar open as proof that the prior bar close was available. It preserves OHLC, bar count, period return/range and last regime/volatility fields when present. The CLI exposes --history-days (default 90) and --history-timezone (default UTC); output is included in multi_timeframe_context.json.

Calendar periods are explicitly not broker sessions. Session/holiday calendars, historical analogues, Wyckoff/AMD phase interpretation and point-in-time macro/news/options archives are not implemented by this slice. Contract tests exist in tests/test_market_history.py but are NOT EXECUTED.


## Macro Release Verification, Consensus & Surprise — design update (24 novembre 2026)

Il calendario programmato non è la prova che un comunicato sia stato pubblicato. La nuova specifica `docs/45_MACRO_RELEASE_VERIFICATION_CONSENSUS_SURPRISE_CONTRACT.md` separa schedule, timestamp dichiarato dal publisher, prima osservazione del sistema, disponibilità point-in-time e actual publication timestamp verificato.

Nuovi publisher candidati:
- **BEA:** schedule ufficiale e release pages per GDP (advance/second/third), Personal Income and Outlays/PCE e commercio. I comunicati osservati espongono embargo date/time, titolo e periodo; il timestamp dichiarato va conservato separatamente da first_seen_at.
- **Federal Reserve:** FOMC statement, implementation note, press conference, SEP e minutes sono eventi/documenti distinti. Le minutes non ereditano il timestamp della decisione.
- **BLS:** l'attuale calendario CPI/Employment Situation resta solo schedule; serve un verificatore dei comunicati effettivi e dei rispettivi reference period.

Consensus:
- nessun provider è stato ancora selezionato;
- Finance Calendar è candidato da valutare, non dipendenza approvata;
- forecast blend, survey consensus, provider consensus e model estimate sono classi differenti;
- i record storici senza un available_at pre-release verificato non sono utilizzabili in replay point-in-time.

Surprise:
- calcolo solo con metric ID, periodo, unità, seasonal adjustment, rate basis e release stage compatibili;
- Decimal; nessuna conversione implicita;
- revisioni del dato precedente separate dalla sorpresa sul dato corrente;
- z-score solo con distribuzione storica stabile e point-in-time;
- surprise è una misura, non un segnale direzionale o un'autorizzazione al trade.

Nessun account o abbonamento Finance Calendar è stato creato e nessuna acquisizione live è stata eseguita. Implementazione runtime ancora pending.

## Runtime update — Macro Release Verification (24 novembre 2026)

La prima slice runtime di verifica delle pagine ufficiali BLS/BEA è ora presente in `src/market_intelligence/release_verification.py` e collegata a `verify-macro-release` e al Macro Evidence Graph. Il comando richiede `--source-verified`; l'acquisizione è limitata a host e path allowlisted e conserva HTML raw, hash, event identity, periodo, publisher-declared embargo/release time, first_seen_at, available_at e stato di verifica. L'available_at è il primo momento di osservazione del sistema, non viene retrodatato.

La slice è limitata alla verifica di una pagina fornita nell'input: non implementa ancora un BEA release schedule adapter, l'autodiscovery degli eventi BLS/BEA, l'osservazione dei valori numerici actual, il consensus ledger o il surprise engine. `actual_published_at` resta null quando il publisher non espone un timestamp verificabile. L'evento verificato entra nel grafo macro come evidenza di pubblicazione, non come dato numerico macro e non come segnale direzionale.

La review statica ha corretto regex, redirect cross-host e timestamp first-seen catturato prima del fetch. I test sono stati aggiunti ma NON ESEGUITI. Nessuna acquisizione live è stata eseguita; Source Registry e diritti/semantica delle fonti restano soggetti a review.

Il primo envelope v0.2 è ora completato: event_version_id, source ID, linkage status e publisher statement kind sono conservati. BLS è collegato alla versione esatta del calendario locale; BEA resta un riferimento esterno non verificato fino al relativo schedule adapter. Prossime dipendenze: consensus observations point-in-time e surprise Decimal con comparabilità rigorosa. News/geopolitica e social intelligence restano moduli separati, non implementati nel runtime.


## Macro release verification — event-version envelope (24 novembre 2026)

Il record runtime v0.2 conserva l'identità esatta della versione evento e distingue linkage BLS verificato localmente, riferimento esterno BEA non verificato e identità non collegata. La dichiarazione publisher è classificata come EMBARGO_NOTICE, RELEASE_STATEMENT o NONE. Il grafo macro espone questi attributi senza dedurre actual numerici o direzione. Il calendario BEA resta da implementare; nessun dato live acquisito e test NON ESEGUITI.


## Consensus observation ledger — first runtime slice (24 November 2026)

The provider-neutral consensus ledger is now implemented and connected to `analyze-macro` and Macro Evidence Graph v0.3. It preserves forecast type, provider/source-family provenance, source edition, measure/unit/period semantics, Decimal value, provider update time and system first-seen availability. Pre-release eligibility requires an exact verified local schedule-version link and a first-seen time before scheduled release. Historical provider values with unknown availability are excluded from pre-release eligibility. CLI ingestion is local-file only and requires manual source confirmation; no provider/API is selected or activated.

The next required macro dependency is the official actual-release observation ledger/extractor. Surprise calculation remains blocked until actual and consensus observations are comparable in event version, metric definition, unit, period, seasonal adjustment, rate basis and release stage.


**Limite di provenienza del primo ledger:** il campo `source_reference` è obbligatorio, ma il CLI locale calcola l'hash dei campi normalizzati in input, non di una risposta HTTP raw non acquisita. Il timestamp provider è conservato come dichiarato dalla fonte; la disponibilità point-in-time resta ancorata a first_seen_at locale. Nessun provider è attivato.


## Official Macro Actual Observation Ledger — first implementation

The runtime now supports recording an official actual value from an already acquired and verified BLS/BEA release page. The command is gated by `--source-verified` and explicitly labels the operation `MANUAL_VERIFIED_TRANSCRIPTION`; it is not automatic extraction. Source URL, publisher and raw evidence hash come from the immutable release verification. The system assigns first-seen availability at transcription time, never backdates to the scheduled or declared release time.

Initial print and each revision are immutable and linked to the previous value. Revisions may appear in a later release event while referring to the same prior reference period; the ledger keeps the release event identity distinct from the metric's reference period. Macro Evidence Graph links actual values to the exact release page and revision predecessor. Surprise calculations remain blocked pending publisher-specific extraction and a strict actual/consensus metric crosswalk.


## Exact publisher table extraction primitive

Added local inspection and exact-cell extraction from verified release HTML. The selector is fingerprinted and requires exact row/column labels and coordinates; parser changes, label mismatches, nested tables and non-numeric values fail closed. Raw cell text and source evidence hash are preserved. This is not fuzzy or autonomous metric discovery: reviewed source-specific selector packs remain to be created. Separate BLS Employment Situation summary tables need linked supplementary evidence; current extraction reads the primary verified release page only.



## Supplementary official release evidence — A-064 (24 novembre 2026)

Il runtime aggiunge un archivio append-only per pagine ufficiali supplementari separate dal comunicato principale. Il record conserva l'identità esatta della release parent e della sua event version, publisher/source ID, URL allowlisted, ruolo della pagina, marker visibili sottoposti a review, raw HTML hash e first-seen locale. Il CLI archivia un file HTML locale già acquisito: nessun fetch di rete.

Le pagine supplementari sono collegate nel Macro Evidence Graph al nodo della release parent tramite `SUPPLEMENTARY_EVIDENCE_FOR_RELEASE`. Il record non è una seconda release verification e non attribuisce un proprio actual_published_at. L'ispezione tabelle può ora puntare al supplementary evidence ID; l'estrazione actual da pagina supplementare resta da implementare, così come i selector pack CPI/BEA/Employment. Test authored ma NON ESEGUITI.


## Supplementary actual extraction — A-065 (24 novembre 2026)

`extract-macro-actual` può ora usare una pagina supplementary già archiviata, indicata dal suo `supplementary_evidence_id`. Il record conserva la release parent e l'event version, ma URL e hash della sorgente actual identificano il documento HTML realmente usato. Macro Evidence Graph crea due relazioni distinte: actual→parent release e actual→supplementary evidence. Il ledger actual v0.2.0 mantiene la compatibilità di lettura con i record v0.1.0.

Questo completa il collegamento tecnico per pagine secondarie, non i selector source-specific: nessun CPI/PCE/Employment selector pack reale è ancora configurato e nessuna pagina publisher reale è stata processata. Test authored ma NON ESEGUITI.