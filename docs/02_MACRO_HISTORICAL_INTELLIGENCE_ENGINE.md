# 02 — Macro & Historical Intelligence Engine

> Trasferimento integrale dal PDF sorgente **Trading note.pdf** (pagine 73–91 su 177). Testo estratto e strutturato in Markdown; non è un riassunto. Le eventuali lacune presenti nella fonte sono mantenute.

2. Produrre feature riproducibili.
3. Ricostruire la struttura senza look-ahead.
4. Identificare e storicizzare i livelli.
5. Rilevare gli eventi definiti.
6. Separare osservazioni e interpretazioni.
7. Mantenere scenari alternativi.
8. Registrare attivazioni e invalidazioni.
9. Supportare Unknown e Insufficient Data.
10. Produrre risultati ripetibili a parità di input e
    versione.



───



DOCUMENTO 02 — MACRO &
HISTORICAL INTELLIGENCE
ENGINE

1. Missione

Il Macro & Historical Intelligence Engine (MHIE)
analizza le condizioni macroeconomiche,
monetarie, finanziarie e geopolitiche che
possono influenzare XAUUSD e Nasdaq.
Non deve limitarsi a raccogliere notizie.
Deve costruire una rappresentazione strutturata
del contesto, individuando relazioni,
cambiamenti, eventi e possibili conseguenze.


2. Principio fondamentale
Il contesto macro non è una regola automatica
di trading.
Non si deve assumere:

    DXY in salita = oro in discesa.
    Rendimenti in salita = Nasdaq in discesa.
    Taglio dei tassi = oro in salita.
    Inflazione alta = dollaro forte.

Le relazioni dipendono da aspettative, regime

economico, posizionamento e condizioni
finanziarie.
Per ogni dato economico il motore distingue:

1. Valore pubblicato.
2. Valore atteso.
3. Valore precedente.
4. Revisione.
5. Sorpresa rispetto alle aspettative.
6. Reazione immediata.
7. Reazione successiva.
8. Interpretazione contestuale.


3. Moduli
1. Macro Data Acquisition.
2. Economic Calendar Intelligence.
3. Central Bank Intelligence.
4. Intermarket Intelligence.
5. Geopolitical Intelligence.

6. Historical Cycle Analysis.
7. Macro Context Engine.
8. Macro Research & Evaluation.


4. Macro Data Acquisition
Categorie iniziali:


Inflazione

    CPI.
    Core CPI.
    PCE.
    Core PCE.
    PPI.
    Aspettative d'inflazione.


Occupazione

    Nonfarm Payrolls.
    Unemployment Rate.

   Average Hourly Earnings.
   Jobless Claims.
   JOLTS.
   Partecipazione.


Crescita

   GDP.
   PMI.
   ISM Manufacturing.
   ISM Services.
   Retail Sales.
   Industrial Production.
   Consumer Confidence.


Politica monetaria

   Federal Funds Rate.
   Decisioni FOMC.
   Verbali.
   Comunicazioni.

    Proiezioni economiche.
    Aspettative sui tassi.


Condizioni finanziarie

    Treasury Yields.
    Real Yields.
    Credit Spreads.
    Dollar Index.
    Volatilità implicita.
    Liquidità finanziaria.

Fonti potenziali:

    Federal Reserve.
    BLS.
    BEA.
    U.S. Treasury.
    FRED.
    ECB.
    Bank of England.

    Bank of Japan.
    World Bank.
    IMF.
    OECD.
    Fonti ufficiali.

Le fonti primarie saranno privilegiate.
Ogni fonte avrà affidabilità, provenienza e limiti
dichiarati.


5. Economic Calendar Intelligence
Ogni evento deve conservare:

    event_id.
    nome.
    paese.
    istituzione.
    categoria.
    scheduled_timestamp.
    actual_value.

    forecast_value.
    previous_value.
    revised_previous_value.
    publication_timestamp.
    source.
    importance.
    affected_markets.

Il motore distingue orario programmato e
pubblicazione effettiva.
La sorpresa economica deve essere calcolata
considerando unità, significato economico,
direzione interpretativa e revisioni.
Dopo una pubblicazione deve osservare la
reazione di rendimenti, dollaro, oro, Nasdaq,
volatilità e spread.
La prima reazione non è necessariamente quella
definitiva.


6. Central Bank Intelligence

La Federal Reserve sarà il primo riferimento.
Elementi:

    Federal Funds Rate.
    FOMC statements.
    Meeting minutes.
    Dot Plot.
    SEP.
    Conferenze stampa.
    Dichiarazioni dei membri.
    Aspettative sui tassi.
    Bilancio Fed.
    QT e liquidità.

Il sistema potrà estendersi a ECB, BoE, BoJ, SNB
e PBoC.
Deve distinguere politica attuale, politica attesa,
cambiamento delle aspettative e divergenza tra
comunicazioni ufficiali e pricing.
Regimi iniziali:

      Restrictive.
      Accommodative.
      Neutral.
      Easing cycle.
      Tightening cycle.
      Transition.
      Unclear.

Le etichette non rappresentano segnali
direzionali automatici.


7. Intermarket Intelligence

Oro
Variabili:

      DXY.
      Treasury Yields.
      Real Yields.
      Aspettative d'inflazione.

    Politica monetaria.
    Rischio geopolitico.
    Domanda rifugio.
    Liquidità.
    Posizionamento, se disponibile.
    Domanda delle banche centrali, se
    documentata.


Nasdaq
Variabili:

    Treasury Yields.
    Real Yields.
    Aspettative sui tassi.
    Condizioni finanziarie.
    Liquidità.
    Risultati societari.
    Valutazioni.
    Crescita.
    Inflazione.

    Sentiment e volatilità.
    Concentrazione dei componenti.

Relazioni da studiare:

    Correlazioni rolling.
    Correlazioni condizionali.
    Relazioni ritardate.
    Cambiamenti di regime.
    Divergenze.
    Reazioni agli eventi.
    Relazioni non lineari verificabili.

Correlazione non significa causalità.


8. Geopolitical Intelligence
Eventi:

    Conflitti.
    Sanzioni.
    Tensioni commerciali.

    Restrizioni.
    Crisi energetiche.
    Elezioni.
    Decisioni politiche.
    Interruzioni delle catene di
    approvvigionamento.

Classificazione:

    Data.
    Area.
    Attori.
    Tipologia.
    Fonte.
    Affidabilità.
    Stato di conferma.
    Durata potenziale.
    Mercati interessati.
    Canali di trasmissione.

Distinguere informazioni ufficiali, dichiarazioni

verificate, notizie affidabili, indiscrezioni,
opinioni e informazioni non confermate.
Notizie che riprendono la stessa fonte originaria
non sono conferme indipendenti.


9. Historical Cycle Analysis
Confronti storici:

    Restrizione monetaria.
    Riduzione dei tassi.
    Inflazione elevata.
    Crisi finanziarie.
    Cambiamenti delle aspettative.
    Espansione.
    Recessione.
    Cambiamenti della liquidità globale.

Ogni analogia considera condizioni macro,
politica monetaria, rendimenti, inflazione,
crescita, condizioni finanziarie, geopolitica e

comportamento dei mercati.
Le analogie generano ipotesi, non previsioni
certe.


10. Macro Context Engine
Produce una rappresentazione contenente:

    Crescita.
    Inflazione.
    Politica monetaria.
    Aspettative.
    Rendimenti nominali e reali.
    Dollaro.
    Condizioni finanziarie.
    Rischio geopolitico.
    Eventi imminenti.
    Regime.
    Incertezze.

Regimi possibili:

    Growth Expansion.
    Growth Slowdown.
    Inflationary Pressure.
    Disinflation.
    Stagflation Risk.
    Recession Risk.
    Monetary Tightening.
    Monetary Easing.
    Transition.
    Unknown.

Le categorie possono coesistere.
Il motore produce interpretazioni distinte per
XAUUSD e Nasdaq.
Non possiede potere di veto automatico sul
Market Intelligence Engine. Il contesto macro e
quello intraday devono essere confrontati
considerando i rispettivi orizzonti.


11. Temporal Integrity

Per ogni dato macro:

    Valore iniziale.
    Valore revisionato.
    Data della revisione.
    Fonte.
    Data di pubblicazione.
    Data di acquisizione.
    Periodo di riferimento.

Le analisi storiche devono usare il dato
disponibile nel momento storico esaminato.
Lo stesso principio vale per le aspettative di
mercato.


12. Macro Research
Domande di ricerca:

    Quanto è stabile la relazione tra real yields e
    oro?
    Come cambia il Nasdaq nei diversi regimi

    monetari?
    Quali variabili anticipano i movimenti in
    determinati contesti?
    Le reazioni ai dati inflazionistici dipendono
    dalle aspettative?
    Le sorprese occupazionali producono effetti
    differenti nei diversi cicli?

Ogni relazione deve essere testata per stabilità,
orizzonte, robustezza, spiegazioni alternative e
risultati fuori campione.


13. Criteri di accettazione
Il motore deve:

1. Raccogliere dati da fonti documentate.
2. Conservare pubblicazioni e revisioni.
3. Distinguere effettivo e atteso.
4. Ricostruire il contesto point-in-time.
5. Analizzare le politiche monetarie.

6. Studiare relazioni intermarket.
7. Distinguere correlazione e causalità.
8. Classificare gli eventi geopolitici.
9. Produrre analogie con limiti espliciti.
10. Generare interpretazioni per strumento.
11. Mantenere separati gli orizzonti macro e
    intraday.
12. Conservare fonti e incertezze.



───



DOCUMENTO 03 — KNOWLEDGE
& METHODOLOGY ENGINE

1. Missione
Il Knowledge & Methodology Engine (KME) è
responsabile dell'acquisizione, organizzazione,
comprensione e confronto della conoscenza


## Stato runtime incrementale — 24 novembre 2026

La prima acquisizione macro implementata è limitata al feed ufficiale U.S. Treasury Daily Interest Rate XML per curve nominali e reali giornaliere. Il contratto MacroObservation distingue observation_date, retrieved_at, available_at e published_at; il feed non viene assunto come fonte di publication timestamp storico o vintage completa. Sono inoltre calcolate le prime due feature descrittive (2s10s nominal slope e 10Y nominal-minus-real breakeven proxy) soltanto su date identiche e dati disponibili al cutoff. Nessuna correlazione, causalità, regime macro o direzione XAUUSD/Nasdaq viene ancora prodotta. Consenso, actual/revisions, calendario, banche centrali, geopolitica e storico macro point-in-time restano da implementare.



## Runtime extension — Macro Evidence Graph (24 November 2026)

`analyze-macro` ora costruisce anche un grafo macro giornaliero separato dal grafo price-action per strumento/timeframe:
- `MACRO_OBSERVATION` conserva serie, valore, unità, observation date, source ID e available_at;
- `MACRO_FEATURE` rappresenta esclusivamente calcoli deterministici con epistemic class `CALCULATION`;
- gli archi `DERIVED_FROM` collegano ogni feature agli esatti observation ID usati;
- il grafo rifiuta dipendenze mancanti, duplicati, dati oltre `as_of` e feature disponibili prima dei propri input.

Il grafo usa scope `US_MACRO_DAILY` e non viene fuso automaticamente nei grafi intraday XAUUSD/Nasdaq: non esiste ancora una regola di allineamento temporale/cross-asset validata. Non inferisce direzione, causalità, regime o decisioni. Il contesto `macro_context.json` include gli snapshot osservativi selezionati per rendere la lineage verificabile. Test scritti, NON ESEGUITI.


## BLS CPI and employment observations — first acquisition adapter (24 November 2026)

`bls_data.py` aggiunge un adapter read-only allowlisted per due serie BLS:
- `CUSR0000SA0`: CPI-U U.S. city average, all items, seasonally adjusted; unità indice 1982–84=100.
- `CES0000000001`: total nonfarm all employees, seasonally adjusted; unità migliaia di occupati.

Il comando `sync-bls-series --start-year YYYY --end-year YYYY` usa API v1, con `--source-verified` obbligatorio. Il parser conserva footnotes e raw value, esclude M13 annual average, rifiuta serie non allowlisted, periodi duplicati/fuori range e risposte API non riuscite. Raw JSON e snapshot normalizzati sono archiviati con SHA-256; revisioni con valore diverso sono conservate come nuove osservazioni first-seen, mentre copie identiche tra snapshot vengono deduplicate nel loader.

Vincoli: API v1 non fornisce release timestamp, vintage history o metadata descrittivi; BLS documenta un giorno di ritardo tra pubblicazione e disponibilità API e limiti 25 query/giorno, 25 serie/query, 10 anni/query. `available_at` è il primo retrieval del sistema, non l'orario ufficiale di rilascio. Il consenso di mercato non è fornito. I record BLS vengono aggiunti al Macro Evidence Graph ma non alimentano ancora feature derivate. Source Registry resta DISCOVERED; nessuna acquisizione live eseguita; test NON ESEGUITI.


## BLS monthly feature calculations — CPI and payroll (24 novembre 2026)

`bls_features.py` aggiunge calcoli point-in-time dai livelli mensili BLS:
- CPI-U all items SA: variazione m/m percentuale e variazione y/y percentuale rispetto all'indice di 12 mesi prima;
- total nonfarm employment SA: differenza m/m dei livelli in migliaia di occupati.

I nomi esplicitano serie e unità. La variazione del livello payroll non viene chiamata surprise o consenso NFP; le variazioni CPI SA non vengono presentate come headline NSA ufficiale. Ogni feature ha ID deterministico, formula versionata, available_at pari al massimo available_at degli input e dipendenze da observation_version_id esatti. La selezione usa la revisione più recente nota al cutoff; una revisione successiva cambia dipendenze, feature ID e available_at. Non si interpolano mesi mancanti.

Il modello distingue observation_id (identità del contenuto) da observation_version_id (identità del valore osservato a uno specifico first-seen timestamp), così una revisione/reversione dello stesso valore non collassa eventi distinti. Il Macro Evidence Graph conserva tutte le versioni e collega le feature alla versione effettivamente usata. Nessun consenso, surprise, previsione o bias direzionale è prodotto. Test scritti ma NON ESEGUITI.


### Historical archive metadata cutoff

`load_treasury_snapshots(root, as_of=...)` filtra ora non soltanto le osservazioni ma anche snapshot_count e observation_record_count in base al retrieval time. `analyze-macro` passa lo stesso cutoff ai loader Treasury e BLS. Gli snapshot successivi ad as_of non compaiono nell'output storico e non contribuiscono ai metadati di archivio esposti. I file futuri vengono comunque sottoposti a verifica integrità prima di essere esclusi. Test scritti ma NON ESEGUITI.


### Raw-to-normalized reconciliation

I loader Treasury e BLS non si limitano più a verificare raw payload hash e observation identity: rianalizzano il payload raw con i parametri registrati nello snapshot e confrontano l'intero output normalizzato e i metadata. Un record locale alterato con ID ricalcolato viene rifiutato se non corrisponde al parser sul payload originale. Questo prova la coerenza della trasformazione raw→normalized, non l'autenticità crittografica della fonte. Test scritti ma NON ESEGUITI.


## BLS release calendar event engine (24 novembre 2026)

`economic_calendar.py` aggiunge un adapter read-only per le pagine ufficiali CPI ed Employment Situation. Il parser accetta soltanto le due URL allowlisted, estrae reference month, release date e release time, rifiuta periodi duplicati e orari inattesi e converte il timestamp locale `America/New_York` in UTC con regole DST IANA. BLS conferma che entrambi i comunicati PFEI sono programmati alle 08:30 Eastern Time.

Ogni evento separa `scheduled_at` dal `available_at` (first retrieval del sistema). `actual_published_at` resta null e `actual_release_verified` false: il calendario non prova che la pubblicazione sia avvenuta. Le modifiche di data/orario sono conservate come versioni first-seen; snapshot successivi senza modifiche non creano revisioni duplicate, mentre una reversione dopo una modifica è preservata. Il loader verifica raw SHA-256, ricalcola la normalizzazione HTML e applica il cutoff as-of anche ai metadati.

CLI: `sync-bls-release-calendar --release-type CPI|EMPLOYMENT_SITUATION --source-verified`. Il comando resta bloccato senza flag. `analyze-macro` include eventi conosciuti al cutoff e le prossime release nel campo `release_calendar`. Nessun evento viene ancora trasformato in bias, scenario o decisione. Source Registry DISCOVERED; test scritti ma NON ESEGUITI; nessuna acquisizione live effettuata.


### Current schedule versus schedule history

Il loader distingue ora lo storico delle versioni evento dalla fotografia corrente per ciascuna pagina BLS. `event_versions` conserva le modifiche/reversioni point-in-time; `current_schedule_events` deriva dall'ultima snapshot nota al cutoff per ogni pagina e sostituisce il set corrente. `analyze-macro` usa soltanto il set corrente per esporre le prossime release, evitando di continuare a mostrare come imminente un evento assente dall'ultima pagina acquisita. L'assenza dalla pagina non viene etichettata come cancellazione: non esiste ancora un cancellation detector.


### Portabilità calendario su Windows e locale non inglese

Il parser BLS non usa più `strptime` per nomi mese inglesi: una tabella esplicita converte i nomi/abbreviazioni e la data/ora viene validata numericamente, evitando dipendenze dalla locale della workstation. `tzdata` è dichiarata nelle dipendenze per garantire `America/New_York` tramite ZoneInfo anche su Windows. Test scritti ma NON ESEGUITI.

## Official macro release page verification — first runtime slice (24 novembre 2026)

È stato aggiunto `release_verification.py` per verificare una pagina di rilascio BLS/BEA contro publisher, titolo, reference period e dichiarazione publisher di pubblicazione/embargo. L'adapter applica host/path allowlist, acquisisce la pagina raw, conserva SHA-256 e crea un record immutabile con scheduled_at, publisher_declared_release_at, first_seen_at, available_at e stato. Il comando `verify-macro-release --input FILE.json --source-verified` è esplicitamente gated; `analyze-macro` carica i record localmente e li inserisce nel Macro Evidence Graph soltanto quando eleggibili al cutoff.

Limiti: non è un feed actual numerico né un calendario BEA; `actual_published_at` resta null. L'envelope v0.2 ora include event_version_id e publisher statement kind; il collegamento BLS è verificato contro la versione locale, mentre il riferimento BEA resta non verificato fino all'implementazione del relativo calendario. Consensus provider, ledger e surprise engine non sono implementati. Nessuna acquisizione live eseguita; test NON ESEGUITI.


## Macro Release Verification — envelope v0.2 and calendar linkage (24 November 2026)

Il verifier emette ora schema `0.2.0` con event_version_id, source ID della versione calendario, stato esplicito del linkage e classificazione della dichiarazione publisher. Per BLS la CLI risolve la versione esatta nell'archivio locale e verifica evento, release type, reference period e source. BEA resta su riferimento esterno non verificato finché non esiste il relativo calendario runtime. I record immutabili v0.1 restano leggibili come legacy non collegati/non classificati. Test aggiunti ma NON ESEGUITI.


## Provider-neutral consensus ledger and graph integration — 24 November 2026

Added an append-only consensus observation ledger with Decimal value normalization, exact metric/unit/reference-period identity, provider/source-family/source-edition provenance, first_seen_at and available_at assigned by local ingestion, and cutoff verification derived at load time. Historical availability without proof is not point-in-time eligible. BLS event versions resolve against the local calendar; other event references remain unverified. `analyze-macro` now loads these snapshots into Macro Evidence Graph v0.3 with schedule and consensus nodes and exact-version edges. CLI ingestion is local-file only and gated by `--source-verified`; no provider fetch or activation.

The numerical surprise engine is deliberately not started yet: first build the official actual-release observation ledger/extractor with first-print/revision semantics and source evidence. Only then compute Decimal surprise and prior revision delta separately.


**Provenienza consenso:** `source_reference` è obbligatorio; il primo CLI calcola SHA-256 dei campi normalizzati (`NORMALIZED_INPUT_FIELDS`), non del body HTTP raw del provider. `provider_updated_at` è un timestamp dichiarato dalla fonte e non sostituisce `first_seen_at` assegnato localmente. `source_family_count` è distinto dal numero di provider. Nessun adapter provider raw è attivo.


## Official Macro Actual Observation Ledger — 24 November 2026

A first actual-value ledger is now implemented and connected to `analyze-macro`. It stores immutable actual observations linked to a public verified release record, preserving exact decimal string, metric definition, unit, reference period, seasonal adjustment, rate basis, publisher, source URL, raw release-page evidence hash and system first-seen availability. Initial print and revisions are separate records with explicit predecessor IDs. A later publisher release may carry a revision to an earlier reference period, so release event/version and raw evidence may differ while metric/period semantics remain fixed.

The current ingestion command is a manual, reviewed transcription (`record-macro-actual`), not an automatic parser. It cannot backdate availability. The graph exposes actual nodes and exact release/revision edges. Automatic extraction and Decimal surprise remain future work; no value is inferred from a headline or from an unverified source.


## Exact publisher HTML table extraction — first deterministic primitive

The runtime now inventories tables from an immutable verified release page and can extract a numeric cell only when a reviewed selector pins the table fingerprint, row/column coordinates and exact expected labels. It preserves raw cell text, table fingerprint, labels and currency/percent affixes; no fuzzy matching or unit conversion. The actual ledger and graph retain this extraction evidence.

This does not yet mean that macro actuals are automatically discovered. Source-specific metric selectors still need to be reviewed and configured. The primary release page is the only current input; separate Employment Situation table pages need linked supplementary evidence. No production selector pack or real-page parser validation has been performed yet.
