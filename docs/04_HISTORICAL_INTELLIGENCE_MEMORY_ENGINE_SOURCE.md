# 04 HISTORICAL INTELLIGENCE MEMORY ENGINE

Fonte integrale: `Trading note.pdf`, pagine 103–112. Trascrizione separata dal pacchetto integrale; contenuto originale mantenuto, senza sintesi o riconciliazioni.

<!-- PAGINA PDF 103 -->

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


<!-- PAGINA PDF 104 -->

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


<!-- PAGINA PDF 105 -->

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


<!-- PAGINA PDF 106 -->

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


<!-- PAGINA PDF 107 -->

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


<!-- PAGINA PDF 108 -->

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


<!-- PAGINA PDF 109 -->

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


<!-- PAGINA PDF 110 -->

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


<!-- PAGINA PDF 111 -->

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


<!-- PAGINA PDF 112 -->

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
