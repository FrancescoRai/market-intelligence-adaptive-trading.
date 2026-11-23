# 09 REGISTRO DECISIONI AVANZAMENTO

Fonte integrale: `Trading note.pdf`, pagine 158–168. Trascrizione separata dal pacchetto integrale; contenuto originale mantenuto, senza sintesi o riconciliazioni.

<!-- PAGINA PDF 158 -->

DOCUMENTO 09 — REGISTRO
UFFICIALE DECISIONI E
AVANZAMENTO

1. Scopo
Il Registro è la fonte ufficiale dello stato del
progetto.
Deve evitare che decisioni, vincoli e attività
vengano persi tra chat o revisioni documentali.
Ogni decisione architetturale e ogni
cambiamento significativo devono essere
registrati.


2. Stato iniziale
Data: 22 novembre 2026
Versione pacchetto: 0.2
Fase corrente: Consolidamento documentale
Sviluppo software: Non avviato nell'ambito di


<!-- PAGINA PDF 159 -->

questo piano documentale.


3. Inventario documentale

 Documento      Origine          Stato

 00 Master      Specifica        Consolidato
                Madre            v0.2

 01 MIE         File originale   Da allineare
                2

 02 MHIE        File originale   Da allineare
                5

 03 KME         Sezione          Nuovo
                Master           documento

 04 HIME        File originale   Da allineare
                3

 05 REVE        File originale   Da allineare


<!-- PAGINA PDF 160 -->

                 4

 06 RTMEE        File originale   Da allineare
                 6

 07 AOGE         File originale   Da allineare
                 7

 08 Runtime      File originale   Separato e
                 9                consolidato

 09 Registro     Nuovo            Creato in
                                  questa
                                  versione

 10 Handoff      Nuovo            Creato in
                                  questa
                                  versione



4. Decision Log

DEC-001 — Mercati iniziali


<!-- PAGINA PDF 161 -->

Decisione: XAUUSD e Nasdaq CFD.
Motivo: concentrare lo sviluppo iniziale su due
strumenti differenti.
Stato: Confermata.


DEC-002 — Ambiente locale
Decisione: Windows 11 e Python locale.
Motivo: autonomia e controllo dei costi.
Stato: Confermata.


DEC-003 — Connettore iniziale
Decisione: MetaTrader 5.
Motivo: accesso iniziale ai dati e possibile
collegamento al broker.
Stato: Confermata.


DEC-004 — Zero-cost-first
Decisione: nessuna API AI a pagamento
obbligatoria.


<!-- PAGINA PDF 162 -->

Stato: Confermata.


DEC-005 — Database iniziale
Decisione: SQLite, Parquet e DuckDB.
Motivo: ridurre complessità e costi.
Stato: Scelta architetturale provvisoria da
validare con i volumi reali.


DEC-006 — AI locale
Decisione: Ollama come runtime candidato,
Qwen e DeepSeek come modelli candidati.
Stato: Da valutare sul computer effettivo.


DEC-007 — Risk Engine indipendente
Decisione: calcolo del rischio deterministico e
separato dall'AI.
Stato: Confermata.


DEC-008 — Nessuna maggioranza tra agenti


<!-- PAGINA PDF 163 -->

Decisione: conservare divergenze ed evidenze.
Stato: Confermata.


DEC-009 — Apprendimento controllato
Decisione: nessuna modifica operativa
automatica.
Stato: Confermata.


DEC-010 — Nessun live trading iniziale
Decisione: prima Research, Simulation, Shadow
e Demo.
Stato: Confermata.


DEC-011 — Nessuna infrastruttura GitHub
obbligatoria
Decisione: sviluppo locale, senza repository o CI
obbligatori per questo progetto.
Stato: Confermata.


<!-- PAGINA PDF 164 -->

5. Registro delle attività

 ID            Attività       Stato

 ACT-001       Inventario     Completato
               delle          parzialmente
               specifiche
               originali

 ACT-002       Verifica dei   Completata
               documenti
               06, 07 e 09

 ACT-003       Definizione    Completata
               del
               pacchetto
               00–10

 ACT-004       Consolidame    Bozza redatta
               nto Master
               0.2


<!-- PAGINA PDF 165 -->

ACT-005   Allineamento   Da
          specifiche     completare
          01–08

ACT-006   Verifica       Da
          contratti      completare
          informativi

ACT-007   Definizione    Da
          schemi dati    completare

ACT-008   Verifica       Da
          criteri di     completare
          accettazione

ACT-009   Chiusura       Da
          documentale    completare

ACT-010   Preparazione   Da
          handoff        completare
          definitivo


<!-- PAGINA PDF 166 -->

6. Registro dei conflitti

 ID            Conflitto        Risoluzione

 CON-001       PostgreSQL/      Stack locale
               pgvector vs      iniziale
               SQLite/
               Parquet/
               DuckDB

 CON-002       Memoria          Entrambe,
               relazionale      con ruoli
               vs vettoriale    differenti

 CON-003       AI vs Risk       Risk Engine
               Engine           deterministic
                                o

 CON-004       Maggioranza      Nessuna
               agenti vs        maggioranza
               contraddittori


<!-- PAGINA PDF 167 -->

                    o

 CON-005            Apprendimen       Approvazione
                    to vs              umana
                    modifica live

 CON-006            Dati CFD vs       Distinzione
                    mercato           esplicita
                    sottostante



7. Criteri di chiusura documentale
Il pacchetto sarà chiuso soltanto quando:

1. Tutti gli undici documenti saranno presenti.
2. Le specifiche 01–08 saranno allineate.
3. I contratti principali saranno definiti.
4. Le responsabilità non saranno ambigue.
5. I conflitti saranno risolti o registrati.
6. I criteri di accettazione saranno verificabili.
7. Il Registro sarà aggiornato.


<!-- PAGINA PDF 168 -->

8. Il documento Handoff consentirà di
   riprendere il lavoro.


8. Regola di aggiornamento
Ogni modifica futura deve indicare:

   ID.
   Data.
   Documento interessato.
   Versione precedente.
   Versione nuova.
   Motivazione.
   Impatto.
   Approvazione.
   Stato.

Non cancellare le decisioni precedenti: marcarle
come sostituite e collegarle alla nuova decisione.


───
