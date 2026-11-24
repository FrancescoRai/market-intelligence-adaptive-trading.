# 04 — Historical Intelligence & Memory Engine

> Trasferimento integrale dal PDF sorgente **Trading note.pdf** (pagine 103–112 su 177). Testo estratto e strutturato in Markdown; non è un riassunto. Le eventuali lacune presenti nella fonte sono mantenute.

───



DOCUMENTO 04 — HISTORICAL
INTELLIGENCE & MEMORY
ENGINE

1. Missione
L'Historical Intelligence & Memory Engine
(HIME) è responsabile della memoria
persistente del sistema.
Deve conservare condizioni di mercato,
interpretazioni, scenari, previsioni, decisioni,
operazioni, risultati ed esperimenti.
Non è una semplice raccolta di conversazioni o
operazioni.
È una rappresentazione interrogabile
dell'esperienza.

2. Memoria temporale
Ogni informazione deve conservare due
dimensioni temporali.


Valid Time
Quando un fatto o evento si è verificato nel
mercato.


Transaction Time
Quando il sistema ha acquisito e registrato
l'informazione.
Il sistema deve poter rispondere:

    Che cosa è successo in quel momento?
    Che cosa sapeva effettivamente il sistema in
    quel momento?

La seconda domanda è fondamentale per
backtest e valutazione delle previsioni.

3. Tipologie di memoria

Relational Memory
Contiene strumenti, snapshot, eventi, livelli,
strutture, scenari, previsioni, decisioni,
operazioni, risultati, esperimenti e versioni.


Vector/Semantic Memory
Consente il recupero semantico di documenti,
osservazioni e situazioni.
La ricerca vettoriale è una funzione aggiuntiva,
non il database principale.


Episodic Memory
Conserva episodi completi:

    Contesto.
    Dati disponibili.
    Analisi.

   Disaccordi.
   Scenario.
   Decisione.
   Esito.
   Revisione.


Knowledge Memory
Conserva concetti, fonti, metodologie e relazioni
provenienti dal KME.


4. Entità principali
   instruments.
   market_snapshots.
   market_observations.
   structural_events.
   liquidity_levels.
   macro_observations.
   macro_regimes.
   scenarios.

   forecasts.
   decisions.
   trades.
   trade_events.
   no_trade_sessions.
   historical_cases.
   methodology_versions.
   research_experiments.
   review_records.


5. Forecast Memory
Ogni previsione deve essere immutabile.
Campi:

   forecast_id.
   instrument.
   created_at.
   horizon.
   event_definition.
   initial_conditions.

    direction.
    supporting_evidence.
    opposing_evidence.
    activation_conditions.
    invalidation_conditions.
    target_zones.
    probability.
    calibration_status.
    result.
    evaluation_status.

Quando una previsione cambia, viene creata una
nuova versione.
La previsione originale rimane disponibile.


6. Decision Memory
Ogni decisione conserva:

    decision_id.
    timestamp.

   contesto.
   dati disponibili.
   analisi coinvolte.
   divergenze.
   scenario considerato.
   decisione.
   motivazione.
   rischio.
   autorizzazione.
   risultato successivo.

Anche le decisioni di non-operatività devono
essere memorizzate.


7. Historical Case Library
Il sistema deve poter recuperare situazioni
storiche comparabili.
Il confronto può considerare:

   Regime.

    Volatilità.
    Struttura.
    Sessione.
    Livelli.
    Eventi.
    Contesto macro.
    Metodologia.
    Esito.

Le analogie devono riportare somiglianze e
differenzemo.
Non devono essere utilizzate come previsioni
certe.


8. Review Engine
Deve valutare:

    Accuratezza delle previsioni.
    Qualità delle interpretazioni.
    Coerenza delle decisioni.

    Errori ricorrenti.
    Metodologie efficaci.
    Metodologie inefficaci.
    Cambiamenti di regime.
    Deriva delle prestazioni.

Una perdita non dimostra automaticamente un
errore di analisi. Un profitto non dimostra
automaticamente un processo corretto.


9. Archiviazione
Scelta iniziale coerente con il Documento 08:

    SQLite per dati gestionali, decisioni, audit e
    metadati.
    Parquet per serie storiche e dati quantitativi.
    DuckDB per interrogazione e analisi.
    Ricerca semantica locale come componente
    opzionale.

PostgreSQL e pgvector potranno essere valutati

in futuro.


10. Criteri di accettazione
Il HIME deve:

1. Conservare la storia.
2. Distinguere valid time e transaction time.
3. Versionare le previsioni.
4. Registrare le decisioni.
5. Memorizzare le sessioni senza operazioni.
6. Recuperare casi storici.
7. Collegare dati e fonti.
8. Supportare revisioni.
9. Ricostruire il contesto passato.
10. Alimentare il REVE.



───

---

## Stato runtime — 24 novembre 2026: prima slice episodica derivata dal replay

**Implementato parzialmente:** il report `replay-scenarios` conserva snapshot tecnici e macro point-in-time, Evidence Bundles bullish/bearish e una prima rappresentazione `replay-episode/0.1.0` che raggruppa gli stati contigui per scenario.

La slice registra:
- contesto e timeframe disponibili;
- ID e metadati delle evidenze tecniche;
- ID delle evidenze macro, hash del grafo macro e feature con dipendenze;
- analisi trigger/invalidation iniziale e finale;
- disaccordi supporting/contrary/neutral/unclassified;
- scenario, ipotesi, stato e intervallo dei cutoff del replay.

**Non implementato in questa slice:** Forecast Memory completa, Decision Memory, Trade Memory, no-trade sessions indipendenti, outcome/P&L, review records, Historical Case Library interrogabile, memoria relazionale completa e retrieval semantico.

Decisione/outcome/review sono marcati esplicitamente come non registrati/non valutati. Il record è `PARTIAL_REPLAY_EPISODE`, non un episodio completo. L'intervallo di cutoff non viene confuso con il valid time degli eventi; la provenienza temporale originale resta nei record sorgente.

I test sono stati scritti ma NON ESEGUITI. Nessun runtime o database HIME è stato verificato.

### Estensione Episodic Memory — schedule macro point-in-time

La prima slice episodica ora conserva anche le versioni del calendario BLS note durante ciascun episodio, con event_id/event_version_id, scheduled_at, timezone, first-seen available_at e hash. Il replay ricostruisce lo snapshot completo più recente per release type, quindi anche la rimozione di un evento diventa visibile solo dalla relativa acquisizione. Le revisioni diventano visibili soltanto dai cutoff successivi alla loro acquisizione. `actual_published_at` resta non valorizzato e non viene inferito dall'orario schedulato.

Il perimetro resta parziale: solo BLS CPI ed Employment Situation. Non sono ancora memorizzati actual release verificati, consensus/expected, surprise o altri calendari macro.

### Retrieval relazionale — prima ricerca locale

È disponibile il comando `search-replay-memory`, che recupera episodi dai report locali usando filtri esatti su strumento, scenario, stato, ipotesi e intervallo dei cutoff. Non usa embeddings o similarity ranking: la ricerca semantica resta un'estensione opzionale.

Il comando verifica il replay_id rispetto al digest dei parametri e il collegamento episodio/replay. Non autentica crittograficamente il contenuto del report e lo dichiara nel risultato. La ricerca opera solo su `PARTIAL_REPLAY_EPISODE`; non equivale alla Historical Case Library completa.

### Decision Memory e No-Trade Sessions — prima slice runtime

Il modulo `decision_memory.py` aggiunge registri immutabili separati per decisioni e sessioni senza operazioni.

**Decision Memory** conserva decision_at (valid time), recorded_at (transaction time), information_cutoff, attore, tipo decisione, motivazione, scenari e forecast considerati, analisi/evidenze, divergenze, valutazione del rischio, osservazione dello stato di autorizzazione e riferimenti di contesto.

**No-Trade Session** conserva l'intervallo della sessione, la motivazione di chiusura, le decisioni collegate e il livello di verifica delle esecuzioni:
- `NOT_VERIFIED`: non si può concludere che non siano avvenute esecuzioni;
- `RECONCILED_ZERO`: richiede evidenze di riconciliazione;
- `USER_ATTESTED_ZERO`: richiede l'identità di chi attesta.

I record sono append-only con hash del payload e conflitto su ID riutilizzato. I forecast collegati devono esistere nel Forecast Ledger ed essere temporalmente compatibili. Le decisioni di tipo `TRADE_CANDIDATE` restano annotazioni decisionali: nessun ordine viene inviato o autorizzato dal modulo.

Questa slice non implementa ancora Trade Memory, trade events, broker reconciliation automatica, review engine o Historical Case Library completa. Test scritti ma NON ESEGUITI.

**Vincolo di autorizzazione:** `APPROVED_EXTERNALLY` è una registrazione di approvazione osservata al di fuori del modulo; richiede riferimento, scope ed evidenza disponibile al cutoff. Non è una concessione di permessi da parte del sistema e non abilita l'invio di ordini. Ogni decision record normalizzato espone `execution_status=NOT_PERFORMED_BY_DECISION_MEMORY`.

### Collegamento Decision Memory → Episodic Memory

La ricerca `search-replay-memory` può ora arricchire la vista di un episodio con i record di Decision Memory collegati in modo esatto: stesso `source_replay_id`, `scenario_id`, strumento e `decision_at` compreso nell'intervallo dei cutoff dell'episodio. Le No-Trade Sessions vengono collegate solo se contengono una decisione già collegata e se il loro intervallo si sovrappone all'episodio.

Il collegamento è una vista di query, non modifica il report di replay immutabile. Nessun match produce `NOT_RECORDED`, non la conclusione che nessuna decisione sia avvenuta. Lo stato di verifica delle esecuzioni della sessione resta invariato.

La stessa vista di episodio include inoltre i Forecast Ledger record e i relativi outcome quando sono referenziati dalle decisioni collegate. Il join è quindi esplicito e transitivo: episodio → decisione → forecast → outcome. Gli outcome restano record separati e mantengono la loro evaluation rule congelata; la presenza di un outcome di condizione non equivale a P&L o redditività.

**Integrità e autenticità:** il digest SHA-256 del payload rileva modifiche incoerenti con l'hash registrato, ma non è una firma digitale e non autentica da solo autore, evidenze, riconciliazione o approvazione esterna. I record espongono queste limitazioni; non devono essere presentati come prove indipendenti.
