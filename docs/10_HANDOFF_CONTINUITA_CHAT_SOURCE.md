# 10 HANDOFF CONTINUITA CHAT

Fonte integrale: `Trading note.pdf`, pagine 169–177. Trascrizione separata dal pacchetto integrale; contenuto originale mantenuto, senza sintesi o riconciliazioni.

<!-- PAGINA PDF 169 -->

DOCUMENTO 10 — HANDOFF E
CONTINUITÀ TRA CHAT

1. Scopo
Questo documento consente di riprendere il
progetto in una nuova chat senza ricostruire da
zero le decisioni, le specifiche e il contesto.
È il punto di ingresso per ogni nuova sessione di
lavoro.


2. Identità del progetto
Sistema privato di Market Intelligence &
Adaptive Trading.
Mercati iniziali:

    XAUUSD.
    Nasdaq CFD.


<!-- PAGINA PDF 170 -->

Ambiente:

    Windows 11.
    Python.
    MetaTrader 5.
    AI locale.
    SQLite, Parquet e DuckDB.
    Dashboard locale.

Obiettivo: analisi, ricerca, memoria e possibile
esecuzione automatizzata controllata.


3. Vincoli inderogabili
    Tutto lo sviluppo sul PC locale.
    Zero-cost-first.
    Nessuna API AI a pagamento obbligatoria.
    Nessun repository GitHub obbligatorio.
    Nessun workflow CI.
    Nessun live trading prima della validazione.
    Risk Engine indipendente.


<!-- PAGINA PDF 171 -->

       Nessuna maggioranza tra agenti.
       Nessuna modifica automatica delle regole.
       Nessuna probabilità non calibrata.
       Nessun look-ahead.
       Nessuna perdita della storia.


4. Stato documentale
Pacchetto previsto: documenti 00–10.
Il Documento 00 è stato consolidato in versione
0.2.
Le specifiche originarie 01–08 esistono in
versioni iniziali e devono essere allineate.
Il Documento 03, 09 e 10 sono stati formalizzati
nel presente pacchetto.
La versione 0.2 è una base consolidata di lavoro,
non una dichiarazione di completamento tecnico.


5. Decisioni tecnologiche
Stack iniziale:


<!-- PAGINA PDF 172 -->

   Python.
   MT5.
   SQLite.
   Parquet.
   DuckDB.
   Ollama candidato.
   Qwen e DeepSeek candidati.
   FastAPI.
   Dashboard locale.

Non introdurre PostgreSQL, pgvector, Docker o
microservizi senza motivazione concreta.


6. Architettura funzionale
Componenti:

1. Data Foundation.
2. Market Intelligence.
3. Macro & Historical Intelligence.
4. Knowledge & Methodology.


<!-- PAGINA PDF 173 -->

5. Scenario & Forecast Intelligence.
6. Historical Memory.
7. Research & Validation.
8. Agent Orchestration.
9. Risk & Execution.
10. Local Runtime & UI.


7. Metodo di lavoro
Il lavoro deve essere svolto per capacità
complete e coerenti.
Non creare attività ripetitive o documenti
duplicati.
Non iniziare a sviluppare codice prima di aver
completato il pacchetto documentale.
Ogni decisione deve essere registrata.
Ogni nuova specifica deve essere confrontata
con il Master.
Le modifiche devono essere motivate.


<!-- PAGINA PDF 174 -->

8. Prossime attività
Ordine:

1. Rilettura e consolidamento completo delle
   specifiche 01–08.
2. Verifica incrociata dei contratti.
3. Definizione degli schemi informativi.
4. Definizione delle dipendenze.
5. Revisione dei criteri di accettazione.
6. Aggiornamento del Registro.
7. Chiusura del pacchetto documentale.
8. Preparazione del piano di implementazione
   locale.
9. Solo successivamente: installazione e
   sviluppo.


9. Cosa non ripetere
Non ripetere l'audit generale delle nove


<!-- PAGINA PDF 175 -->

repository già esaminate.
Non ricominciare da zero lo studio delle
metodologie già analizzate.
Non chiedere nuovamente le decisioni già
registrate.
Non proporre GitHub, PR o CI come passaggio
necessario.
Non chiedere di ricaricare documenti già
presenti quando sono accessibili nel progetto.
Se una fonte è effettivamente mancante,
identificare esattamente quale e perché serve.


10. Prompt di ripresa
Quando si apre una nuova chat, utilizzare questo
testo:
«Continuiamo il progetto TRADING — Sistema
privato di Market Intelligence & Adaptive Trading.
Il riferimento è il pacchetto documentale
ufficiale 00–10, versione 0.2.


<!-- PAGINA PDF 176 -->

Prima di proporre nuove attività, verifica i
documenti e il Registro di Avanzamento.
Mantieni tutti i vincoli già stabiliti: sviluppo
locale su Windows, zero-cost-first, MT5, AI
locale, Risk Engine deterministico, nessun voto a
maggioranza, nessuna modifica autonoma delle
regole operative, nessun live trading prima della
validazione e nessuna dipendenza obbligatoria
da GitHub.
La priorità è completare e allineare tutti i
documenti, i contratti e i criteri di accettazione.
Non iniziare lo sviluppo software finché il
pacchetto documentale non è chiuso.
Non ripetere le analisi già svolte senza una
lacuna concreta. Registra ogni decisione e
aggiorna il Registro e questo Handoff.»


───


<!-- PAGINA PDF 177 -->

FINE PACCHETTO
DOCUMENTALE 00–10
Versione: 0.2
Stato: Consolidamento di lavoro
Prossima milestone: revisione incrociata
completa delle specifiche e chiusura
documentale.
