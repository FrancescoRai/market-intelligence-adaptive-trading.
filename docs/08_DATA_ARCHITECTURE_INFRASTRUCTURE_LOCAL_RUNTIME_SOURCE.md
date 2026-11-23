# 08 DATA ARCHITECTURE INFRASTRUCTURE LOCAL RUNTIME

Fonte integrale: `Trading note.pdf`, pagine 147–157. Trascrizione separata dal pacchetto integrale; contenuto originale mantenuto, senza sintesi o riconciliazioni.

<!-- PAGINA PDF 147 -->

   Modifiche ai contratti fondamentali.

Ogni autorizzazione è registrata.


11. Criteri di accettazione
   Task tracciabili.
   Ruoli separati.
   Workflow dinamici.
   Nessuna maggioranza.
   Divergenze conservate.
   Costi e latenza controllati.
   Modelli sostituibili.
   Autorizzazioni verificabili.
   Nessun bypass del Risk Engine.



───



DOCUMENTO 08 — DATA


<!-- PAGINA PDF 148 -->

ARCHITECTURE,
INFRASTRUCTURE & LOCAL
RUNTIME

1. Obiettivo
Realizzare una piattaforma privata che funzioni
principalmente sul computer Windows
dell'operatore.
Il nucleo deve funzionare gratuitamente, senza
API AI a pagamento obbligatorie e senza
dipendenza da server cloud.


2. Principio zero-cost-first
Gratuito non significa senza limiti.
Dati storici, quotazioni, frequenza, modelli e
condizioni del broker possono avere limitazioni.
Il sistema deve renderle esplicite.
Non deve essere una versione economica da


<!-- PAGINA PDF 149 -->

sostituire successivamente: deve essere
modulare e potenziabile.


3. Stack

 Area                      Tecnologia

 Sistema operativo         Windows 11

 Linguaggio                Python

 Trading                   MetaTrader 5

 AI locale                 Ollama

 Modelli candidati         Qwen / DeepSeek

 Database                  SQLite

 Dati quantitativi         Pandas / NumPy

 Analisi storica           DuckDB

 Archiviazione             Parquet


<!-- PAGINA PDF 150 -->

 Backend                  FastAPI

 Interfaccia              Dashboard web locale

 Fonti macro              Fonti ufficiali / FRED



4. Architettura applicativa
Un'unica applicazione modulare iniziale.
Servizi logici:

1. Market Data Service.
2. Intelligence Engine.
3. Historical Memory.
4. Research Engine.
5. AI Runtime.
6. Risk Engine.
7. Execution Connector.
8. Local Database.
9. Web Dashboard.


<!-- PAGINA PDF 151 -->

Non introdurre microservizi prematuri.


5. Data Storage

SQLite
Per:

   Configurazioni.
   Metadati.
   Eventi.
   Decisioni.
   Audit.
   Esperimenti.
   Stato applicativo.
   Autorizzazioni.


Parquet
Per:

   OHLC.


<!-- PAGINA PDF 152 -->

    Tick.
    Feature storiche.
    Dataset.
    Risultati quantitativi.


DuckDB
Per interrogazioni, aggregazioni, analisi e report
sui dati Parquet.


Vector Search
Componente opzionale, introdotto quando la
Knowledge Base lo richiede.
PostgreSQL e pgvector non sono obbligatori
nella prima fase.


6. Market Data Gateway
Responsabilità:

    Collegamento MT5.


<!-- PAGINA PDF 153 -->

    Identificazione strumenti.
    Download dati.
    Aggiornamento storico.
    Controllo qualità.
    Normalizzazione.
    Gestione timestamp.
    Gestione disconnessioni.
    Registrazione errori.

Il gateway deve separare i dati grezzi da quelli
normalizzati.


7. AI Runtime
Ollama è il candidato iniziale per l'esecuzione
locale.
Il sistema deve utilizzare un adapter per poter
sostituire il runtime.
I modelli candidati Qwen e DeepSeek saranno
valutati sulla macchina effettiva.
Non si deve presumere che ogni modello sia


<!-- PAGINA PDF 154 -->

adatto alla RAM e GPU disponibili.
I calcoli quantitativi e il rischio non dipendono
dagli LLM.


8. Backend e interfaccia
FastAPI gestirà le API locali.
La dashboard consentirà:

    Stato sistema.
    Analisi.
    Scenari.
    Contesto macro.
    Eventi.
    Memoria.
    Ricerca.
    Rischio.
    Posizioni.
    Configurazioni.
    Audit.


<!-- PAGINA PDF 155 -->

L'accesso da telefono sarà un'estensione futura.
La rete privata non deve esporre
indiscriminatamente il servizio a Internet.


9. Offline Capability
Le elaborazioni che non richiedono dati esterni
devono funzionare offline.
Il sistema deve distinguere:

    Servizi disponibili.
    Servizi degradati.
    Fonti non raggiungibili.
    Dati non aggiornati.

Non deve presentare dati vecchi come
aggiornati.


10. Logging e diagnostica
Registrare:


<!-- PAGINA PDF 156 -->

    Avvio e arresto.
    Connessioni.
    Errori.
    Tempi di elaborazione.
    Stato modelli.
    Stato dati.
    Esecuzioni.
    Modifiche.
    Audit.

I log devono essere consultabili e ruotati per
evitare crescita incontrollata.


11. Backup e ripristino
Prevedere:

    Backup SQLite.
    Backup configurazioni.
    Backup dataset.
    Verifica integrità.


<!-- PAGINA PDF 157 -->

    Versionamento dei dataset.
    Ripristino controllato.

La perdita della memoria non deve rendere
impossibile ricostruire lo stato operativo.


12. Criteri di accettazione
    Avvio locale.
    Connessione MT5.
    Database persistente.
    Dati Parquet leggibili.
    Analisi DuckDB.
    Modello locale sostituibile.
    Dashboard locale.
    Modalità offline per funzioni compatibili.
    Backup e ripristino verificabili.



───
