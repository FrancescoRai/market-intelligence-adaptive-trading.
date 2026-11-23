# PACCHETTO DOCUMENTALE INTEGRALE 00–10

Fonte: `Trading note.pdf` — 177 pagine. Questo file conserva il contenuto estratto dal PDF, organizzato per pagina sorgente e senza ridurlo a riassunto. I documenti 00–10 sono individuati dai titoli originali; le versioni ripetute presenti nella fonte sono mantenute.



<!-- PAGINA PDF 1 -->

DOCUMENTO 00 — MASTER
ARCHITECTURE

Sistema privato di Market Intelligence
& Adaptive Trading
Versione: 0.2 — Consolidamento architetturale
Stato: Documento Master in consolidamento
Mercati iniziali: XAUUSD e Nasdaq CFD
Ambiente: Windows 11, esecuzione locale
Connettore iniziale: MetaTrader 5
Modello economico: Zero-cost-first
Documento prevalente: Sì, una volta approvato il
pacchetto documentale consolidato


───


<!-- PAGINA PDF 2 -->

1. Scopo del documento
Questo documento definisce la visione
complessiva, gli obiettivi, i confini funzionali,
l'architettura e i principi non negoziabili del
progetto.
È il riferimento centrale per tutte le specifiche
tecniche successive.
Il sistema dovrà essere capace di raccogliere
informazioni, analizzare i mercati, interpretare il
contesto macroeconomico, studiare
metodologie differenti, formulare scenari,
confrontare le proprie ipotesi con i risultati
storici e migliorare attraverso esperimenti
verificabili.
Non deve essere progettato come un semplice
bot che riconosce configurazioni e invia ordini.
L'obiettivo è costruire una piattaforma privata di
intelligenza finanziaria, con capacità


<!-- PAGINA PDF 3 -->

quantitative, memoria storica, ricerca e
possibilità di operatività automatizzata
controllata.
La qualità dell'analisi e la capacità di verificare le
proprie conclusioni hanno priorità rispetto alla
frequenza delle operazioni.


2. Missione e obiettivi

2.1 Missione
Realizzare un sistema adattivo che sappia:

1. Osservare i mercati e ricostruirne la struttura.
2. Comprendere il contesto economico,
   monetario e geopolitico.
3. Confrontare metodologie di analisi differenti.
4. Individuare configurazioni, relazioni e
   comportamenti ricorrenti.
5. Formulare scenari alternativi.
6. Produrre previsioni con condizioni e orizzonti


<!-- PAGINA PDF 4 -->

   definiti.
7. Conservare tutte le analisi e le decisioni
   rilevanti.
8. Confrontare previsioni e risultati.
9. Sottoporre ipotesi e metodologie a ricerca
   quantitativa.
10. Identificare quando una relazione perde
    efficacia.
11. Proporre miglioramenti sottoposti a
    validazione.
12. Arrivare, se i risultati lo giustificano,
    all'esecuzione automatizzata.


2.2 Mercati iniziali
Il sistema partirà da:

    XAUUSD — oro contro dollaro.
    Nasdaq — strumento CFD collegato al
    Nasdaq, secondo il simbolo e le specifiche
    effettive del broker.


<!-- PAGINA PDF 5 -->

La denominazione commerciale dello strumento
non sarà sufficiente per definirne le
caratteristiche.
Per ogni strumento dovranno essere registrati
almeno:

    Broker e server.
    Simbolo effettivo.
    Valuta di denominazione.
    Dimensione del contratto.
    Tick size e tick value.
    Volume minimo, massimo e step.
    Orari di negoziazione.
    Regole di margine.
    Commissioni.
    Spread.
    Modalità di esecuzione.
    Disponibilità e qualità dello storico.

Le differenze tra CFD e mercato sottostante
dovranno essere esplicite. In particolare, il tick


<!-- PAGINA PDF 6 -->

volume fornito dal broker non sarà presentato
come volume centralizzato dell'intero mercato
Nasdaq.


2.3 Orizzonti di analisi
Il sistema dovrà poter lavorare su più orizzonti:

    Contesto macro e storico: mensile,
    settimanale e giornaliero.
    Analisi strategica: settimanale e giornaliera.
    Analisi tattica: H4, H1, M30 e M15.
    Analisi operativa: M5, M1 e tick, quando
    disponibili e necessari.

I timeframe non saranno obbligatoriamente tutti
attivi. La loro utilità dovrà essere verificata per
ciascun mercato e per ciascun tipo di analisi.


3. Cosa il sistema non deve
diventare


<!-- PAGINA PDF 7 -->

Il progetto non deve degenerare in:

   Un insieme di indicatori che votano BUY o
   SELL.
   Un bot basato su una sola strategia.
   Un sistema che applica sempre la stessa
   metodologia.
   Un gruppo di agenti che decide per
   maggioranza.
   Un LLM che calcola autonomamente il
   rischio finanziario.
   Un modello linguistico che invia
   direttamente ordini al broker.
   Un sistema che modifica le regole dopo una
   perdita.
   Un motore che confonde correlazione e
   causalità.
   Un sistema che presenta ipotesi come fatti.
   Un sistema che inventa probabilità non
   validate.


<!-- PAGINA PDF 8 -->

    Un sistema che deve necessariamente
    operare ogni giorno.
    Un progetto dipendente da servizi cloud o
    API AI a pagamento per funzionare.

La possibilità di non operare è una funzione
essenziale.
Il sistema deve poter concludere che le
informazioni sono insufficienti, che gli scenari
sono contraddittori oppure che il rischio non è
accettabile.


4. Architettura generale
L'architettura iniziale sarà un'applicazione
modulare Python eseguita localmente.
I componenti saranno separati per
responsabilità e comunicheranno attraverso
contratti informativi definiti.
Non verranno introdotti microservizi,
infrastrutture distribuite o database complessi


<!-- PAGINA PDF 9 -->

senza una necessità dimostrata.


4.1 Componenti principali

A. Data Foundation & Market Data Gateway
Responsabile dell'acquisizione, della
normalizzazione e del controllo dei dati.
Fonti iniziali:

    MetaTrader 5.
    Quotazioni e storico del broker.
    Tick e candele disponibili.
    Spread e informazioni sul contratto.
    Fonti macroeconomiche ufficiali.
    Calendari economici accessibili.
    Altre fonti gratuite e documentate.

Deve garantire timestamp, provenienza, qualità,
completezza e identificazione dello strumento.


B. Market Intelligence Engine


<!-- PAGINA PDF 10 -->

Responsabile dell'osservazione e
dell'interpretazione della struttura di mercato.
Comprende:

    Analisi multi-timeframe.
    Swing e struttura.
    Livelli e aree di interesse.
    Liquidità e sweep.
    FVG e squilibri.
    Order Block e altre strutture metodologiche.
    Break of Structure e Change of Character.
    Compressione ed espansione.
    Analisi delle sessioni.
    Identificazione dei cambiamenti di regime.

I rilevamenti quantitativi e le interpretazioni
devono rimanere distinguibili.


C. Macro & Historical Intelligence Engine
Responsabile del contesto macroeconomico,


<!-- PAGINA PDF 11 -->

monetario, finanziario e geopolitico.
Studia:

    Inflazione e occupazione.
    Crescita economica.
    Politiche monetarie.
    Aspettative sui tassi.
    Rendimenti nominali e reali.
    Dollaro.
    Condizioni finanziarie.
    Relazioni intermarket.
    Eventi geopolitici.
    Cicli economici e monetari.
    Analogie storiche.

Non deve imporre direzioni automatiche al
mercato sulla base di una singola variabile.


D. Knowledge & Methodology Engine
Responsabile della conoscenza teorica e
documentale.


<!-- PAGINA PDF 12 -->

Deve poter acquisire e studiare:

    PDF.
    Libri e manuali.
    Documentazione tecnica.
    Materiali di ricerca.
    Metodologie di trading.
    Indicatori e sistemi esistenti.
    Documentazione di strumenti e fonti.

Deve estrarre, classificare, collegare e
confrontare i concetti, mantenendo la
provenienza delle informazioni.
La presenza di un documento nell'archivio non
equivale alla sua comprensione o verifica.


E. Scenario & Forecast Intelligence
Responsabile della formulazione di scenari e
previsioni.
Deve produrre scenari rialzisti, ribassisti, laterali
e di transizione, senza essere obbligato a


<!-- PAGINA PDF 13 -->

sceglierne uno.
Ogni scenario dovrà contenere:

   Orizzonte temporale.
   Evidenze favorevoli.
   Evidenze contrarie.
   Livelli rilevanti.
   Condizioni di attivazione.
   Condizioni di invalidazione.
   Obiettivi potenziali.
   Incertezze.
   Informazioni mancanti.
   Eventuale stima probabilistica e relativo
   stato di calibrazione.

Le previsioni devono essere versionate e non
sovrascritte retroattivamente.


F. Historical Intelligence & Memory Engine
Responsabile della memoria persistente.
Deve conservare:


<!-- PAGINA PDF 14 -->

    Dati e osservazioni.
    Contesti di mercato.
    Scenari.
    Previsioni.
    Decisioni.
    Operazioni.
    Risultati.
    Esperimenti.
    Errori.
    Periodi di non-operatività.
    Evoluzione delle metodologie.

La memoria non sarà costituita esclusivamente
da embedding o ricerca semantica. Deve poter
ricostruire cronologicamente ciò che il sistema
conosceva in un determinato momento.


G. Research, Experiment & Validation Engine
Responsabile della verifica delle ipotesi.
Deve consentire:


<!-- PAGINA PDF 15 -->

    Backtest.
    Replay cronologico.
    Analisi statistica.
    Confronto tra metodologie.
    Esperimenti controllati.
    Validazione fuori campione.
    Analisi di robustezza.
    Monitoraggio del deterioramento delle
    prestazioni.
    Verifica delle probabilità.
    Produzione di report.

La ricerca deve poter respingere un'ipotesi, non
soltanto confermarla.


H. Agent Orchestration & Governance Engine
Coordina le funzioni intelligenti.
Determina quali specialisti attivare, assegna i
compiti, gestisce le dipendenze, confronta le
risposte e conserva le motivazioni.


<!-- PAGINA PDF 16 -->

Gli specialisti non devono comunicare
liberamente senza controllo.
L'orchestratore non sostituisce i motori
quantitativi e non possiede il potere di superare
il Risk Engine.


I. Risk, Trade Management & Execution Engine
Responsabile della protezione del capitale, della
gestione delle posizioni e dell'interazione con il
broker.
È indipendente dai modelli linguistici.
È composto da:

1. Risk Engine.
2. Trade Management Engine.
3. Execution Engine.

Nessun agente può aggirare i controlli di rischio.


J. Local Runtime & User Interface


<!-- PAGINA PDF 17 -->

Responsabile dell'esecuzione locale e
dell'interazione con l'operatore.
Dovrà offrire una dashboard privata per:

    Stato del sistema.
    Mercati osservati.
    Analisi e scenari.
    Contesto macro.
    Eventi economici.
    Previsioni e relative revisioni.
    Ricerca ed esperimenti.
    Rischio e posizioni.
    Registro delle decisioni.
    Configurazioni e autorizzazioni.

L'accesso da telefono è un'estensione futura
dell'interfaccia, non un requisito per
l'elaborazione centrale.


5. Architettura multi-agente


<!-- PAGINA PDF 18 -->

Le funzioni specialistiche iniziali saranno:


 Funzione                  Responsabilità

 Macro Analyst             Contesto economico,
                           monetario e storico

 Market Analyst            Struttura, prezzo e
                           liquidità

 Methodology Analyst       Applicabilità e
                           confronto delle
                           metodologie

 Scenario Analyst          Scenari alternativi,
                           condizioni e
                           invalidazioni

 Research Reviewer         Critica, verifica e
                           ricerca


L'orchestratore potrà attivare solo gli specialisti


<!-- PAGINA PDF 19 -->

necessari alla richiesta.
Non tutti gli agenti devono essere eseguiti a ogni
aggiornamento del mercato.


5.1 Gestione dei disaccordi
Il sistema non utilizzerà il voto a maggioranza.
Quando due analisi divergono, dovrà:

1. Conservare entrambi i risultati.
2. Identificare le evidenze utilizzate.
3. Verificare se gli agenti stanno considerando
   orizzonti differenti.
4. Individuare dati mancanti o contraddittori.
5. Richiedere approfondimenti mirati quando
   utili.
6. Esporre il disaccordo all'operatore.

Una divergenza non deve essere eliminata
artificialmente per produrre una conclusione
apparentemente sicura.


<!-- PAGINA PDF 20 -->

6. Separazione tra fatti, misure e
interpretazioni
Ogni informazione deve essere classificabile.
Categorie minime:

   Dato osservato: informazione proveniente da
   una fonte.
   Misura quantitativa: valore calcolato in
   modo riproducibile.
   Rilevamento: evento o struttura identificati
   da una regola.
   Interpretazione: significato attribuito alle
   evidenze.
   Ipotesi: spiegazione da verificare.
   Scenario: possibile evoluzione condizionata.
   Previsione: affermazione riferita a un evento
   e a un orizzonte definiti.
   Decisione: scelta operativa o di non-
   operatività.


<!-- PAGINA PDF 21 -->

    Risultato: esito effettivamente osservato.

Queste categorie non devono essere confuse nei
report, nella memoria o nei processi decisionali.
Ogni elemento deve conservare, quando
disponibile, fonte, timestamp, autore o
componente produttore, versione e riferimenti
alle evidenze.


7. Contratti informativi
I moduli comunicheranno mediante strutture
dati versionate.
I contratti principali comprendono:

    Instrument Specification.
    Market Snapshot.
    Data Quality Report.
    Market Observation.
    Market Structure Event.
    Macro Snapshot.


<!-- PAGINA PDF 22 -->

    Macro Context.
    Methodology Assessment.
    Scenario Record.
    Forecast Record.
    Research Experiment.
    Risk Assessment.
    Trade Proposal.
    Execution Request.
    Trade Record.
    Decision Record.

Ogni contratto dovrà definire:

    Identificativo.
    Versione dello schema.
    Timestamp.
    Strumento e timeframe, quando applicabili.
    Dati e risultati.
    Provenienza.
    Stato di validità.
    Eventuali incertezze.


<!-- PAGINA PDF 23 -->

    Relazioni con altri record.

I moduli non devono dipendere da testo libero o
convenzioni implicite per comunicare
informazioni operative.


8. Cicli di funzionamento
Il sistema avrà cicli distinti.


8.1 Ciclo di intelligence
Comprende:

1. Raccolta dei dati.
2. Controllo della qualità.
3. Aggiornamento delle misure.
4. Ricostruzione della struttura.
5. Aggiornamento del contesto macro.
6. Consultazione delle conoscenze pertinenti.
7. Formulazione o revisione degli scenari.
8. Registrazione delle informazioni.


<!-- PAGINA PDF 24 -->

8.2 Ciclo operativo
Comprende:

1. Monitoraggio delle condizioni di mercato.
2. Verifica delle condizioni operative già
   autorizzate.
3. Ricezione di una proposta di operazione.
4. Valutazione deterministica del rischio.
5. Autorizzazione o blocco.
6. Invio dell'ordine autorizzato.
7. Verifica dell'esecuzione.
8. Gestione e riconciliazione della posizione.
9. Registrazione dell'esito.

Non sarà necessario interrogare un LLM a ogni
tick.
L'elaborazione AI sarà principalmente event-
driven e attivata quando emergono condizioni
che richiedono una nuova interpretazione.


<!-- PAGINA PDF 25 -->

8.3 Ciclo di ricerca e apprendimento
Comprende:

1. Recupero delle analisi e delle previsioni
   precedenti.
2. Confronto con i risultati osservati.
3. Identificazione di anomalie o errori ricorrenti.
4. Formulazione di una nuova ipotesi.
5. Definizione di un esperimento.
6. Test su dati storici.
7. Validazione fuori campione.
8. Revisione indipendente.
9. Approvazione umana.
10. Eventuale introduzione in ambiente
    controllato.

Una proposta di miglioramento non modifica
automaticamente le regole operative.


<!-- PAGINA PDF 26 -->

9. Forecast e probabilità
Una previsione deve avere un evento verificabile.
Non è sufficiente dichiarare che il mercato è
probabilmente rialzista.
Ogni previsione dovrà definire:

   Strumento.
   Timestamp di emissione.
   Prezzo o condizione iniziale.
   Evento da verificare.
   Direzione o risultato previsto.
   Orizzonte temporale.
   Condizioni di conferma.
   Condizioni di invalidazione.
   Metodo utilizzato.
   Evidenze.
   Risultato successivo.
   Stato di calibrazione.


<!-- PAGINA PDF 27 -->

Le probabilità numeriche potranno essere
presentate come calibrate soltanto dopo una
validazione adeguata.
In assenza di dati sufficienti, il sistema dovrà
utilizzare descrizioni qualitative dell'incertezza e
dichiarare i limiti.


10. Risk e operatività
La protezione del capitale è una responsabilità
deterministica e separata dall'AI.
Il Risk Engine dovrà verificare almeno:

    Equity e balance.
    Margine disponibile.
    Rischio delle posizioni aperte.
    Rischio della nuova proposta.
    Volume e caratteristiche del contratto.
    Stop loss.
    Spread e costi.
    Esposizione complessiva.


<!-- PAGINA PDF 28 -->

    Limiti giornalieri.
    Drawdown.
    Stato del conto.
    Condizioni di mercato e di esecuzione.

Il sistema deve poter bloccare un ordine anche
quando tutti gli agenti lo ritengono interessante.
Il Risk Engine non può essere bypassato
dall'orchestratore, dagli specialisti o da un
modello linguistico.


10.1 Livelli di autonomia
L'operatività sarà introdotta progressivamente:

1. Research: analisi e ricerca senza ordini.
2. Simulation: operazioni simulate e replay.
3. Shadow: analisi in tempo reale senza invio di
   ordini.
4. Paper/Demo: ordini su ambiente
   dimostrativo.


<!-- PAGINA PDF 29 -->

5. Controlled Live: eventuale operatività reale
   con autorizzazioni e limiti espliciti.

Il passaggio da un livello all'altro richiede criteri
di accettazione, risultati verificabili e
approvazione umana.
Nessuna operatività reale è autorizzata
automaticamente dal completamento dello
sviluppo software.


11. Apprendimento e modifica
delle metodologie
Il sistema potrà studiare e confrontare
metodologie quali, a titolo esemplificativo:

    Wyckoff.
    SMC e ICT.
    CRT e Turtle Soup.
    Supply & Demand.
    Analisi delle sessioni.


<!-- PAGINA PDF 30 -->

    Struttura classica del prezzo.
    Approcci quantitativi e statistici.
    Relazioni macro e intermarket.

Le definizioni dovranno essere versionate e
documentate.
Non si assumerà che concetti con lo stesso
nome abbiano sempre la stessa definizione tra
fonti differenti.
Una metodologia non sarà considerata valida
soltanto perché descrive bene alcuni grafici
storici.
Dovrà essere tradotta in ipotesi verificabili e
sottoposta a test che considerino costi,
robustezza e dati non utilizzati nello sviluppo.
Il sistema potrà proporre nuove relazioni o
metodologie, ma non trasformarle
autonomamente in regole operative.


12. Memoria, tracciabilità e


<!-- PAGINA PDF 31 -->

integrità temporale
La memoria dovrà conservare la storia senza
riscriverla retroattivamente.
Principi:

    Le previsioni precedenti non vengono
    sovrascritte.
    Le revisioni generano nuove versioni.
    Le decisioni mantengono il contesto
    disponibile al momento in cui furono prese.
    I dati macro revisionati conservano i valori
    originariamente pubblicati.
    Gli esperimenti mantengono dataset,
    parametri e risultati.
    Le operazioni mantengono gli eventi di
    gestione.
    Le sessioni senza operazioni possono
    essere registrate come decisioni di non-
    operatività.


<!-- PAGINA PDF 32 -->

Il sistema deve poter ricostruire che cosa
sapeva, che cosa aveva previsto e quali
condizioni aveva considerato in un determinato
istante.


13. Architettura tecnologica ed
economica

13.1 Principio zero-cost-first
Il nucleo deve funzionare senza abbonamenti
obbligatori o API AI a pagamento.
Le tecnologie iniziali proposte sono:


 Area                     Tecnologia

 Sistema operativo        Windows 11

 Linguaggio               Python

 Trading connector        MetaTrader 5


<!-- PAGINA PDF 33 -->

 Calcolo quantitativo      NumPy e Pandas

 Analisi dati              DuckDB

 Database operativo        SQLite

 Storico quantitativo      Parquet

 AI locale                 Ollama, tramite
                           adapter

 Modelli candidati         Qwen e DeepSeek

 Backend                   FastAPI

 Interfaccia               Dashboard web locale


Queste sono scelte architetturali iniziali, non un
obbligo a installare tutto immediatamente.


13.2 Database
La scelta iniziale è:


<!-- PAGINA PDF 34 -->

    SQLite per configurazioni, metadati, eventi,
    decisioni, audit, esperimenti e stato
    applicativo.
    Parquet per lo storico quantitativo e i
    dataset versionati.
    DuckDB per interrogazioni e analisi sui dati
    storici.

PostgreSQL e pgvector non saranno introdotti
nella prima fase senza un requisito concreto che
ne giustifichi complessità e manutenzione.
La scelta dovrà essere rivalutata se emergono
limiti reali di concorrenza, dimensione,
prestazioni o ricerca.


13.3 AI locale
I modelli saranno utilizzati attraverso
un'interfaccia indipendente dal provider.
Il sistema dovrà poter cambiare modello senza


<!-- PAGINA PDF 35 -->

riscrivere i motori quantitativi, i contratti o la
logica di rischio.
L'impiego di modelli locali dovrà considerare le
risorse hardware effettive e non presupporre che
ogni modello sia eseguibile con prestazioni
adeguate.
Non è richiesto l'utilizzo continuo di un modello
di grandi dimensioni.


13.4 Infrastruttura
L'applicazione iniziale sarà modulare e locale.
Non saranno introdotti Docker, Kubernetes,
microservizi o database distribuiti soltanto per
seguire una moda tecnologica.
Ogni nuova dipendenza dovrà avere una
motivazione funzionale e un costo di
manutenzione giustificato.


14. Supervisione umana e


<!-- PAGINA PDF 36 -->

governance
L'operatore mantiene il controllo sulle decisioni
che modificano il comportamento del sistema.
Richiedono autorizzazione:

    Modifica delle regole operative.
    Introduzione di nuove metodologie in
    produzione.
    Modifica dei parametri di rischio.
    Attivazione di nuove modalità operative.
    Passaggio a operatività reale.
    Modifiche che aumentano l'autonomia del
    sistema.

Le autorizzazioni devono essere registrate con
data, oggetto, versione e motivazione.
Il sistema deve poter interrompere l'operatività in
presenza di dati incoerenti, errori di
connessione, anomalie del conto o condizioni di
rischio non gestibili.


<!-- PAGINA PDF 37 -->

15. Fasi di sviluppo
Lo sviluppo dovrà procedere per capacità
verificabili.


 Fase            Obiettivo       Criterio di
                                 completamen
                                 to

 0               Consolidame     Specifiche e
                 nto             contratti
                 documentale     coerenti

 1               Data            Dati MT5
                 Foundation      acquisiti e
                                 controllati

 2               Knowledge       Documenti
                 Engine          indicizzati e
                                 fonti
                                 recuperabili


<!-- PAGINA PDF 38 -->

3   Market          Strutture e
    Intelligence    misure
                    riproducibili

4   Macro           Contesto
    Intelligence    macro con
                    provenienza
                    e revisioni

5   Memory          Storico
                    persistente e
                    ricostruibile

6   Scenario        Scenari
    Intelligence    versionati e
                    verificabili

7   Research &      Esperimenti
    Replay          senza look-
                    ahead

8   Orchestration   Agenti


<!-- PAGINA PDF 39 -->

                                coordinati
                                con contratti
                                definiti

 9              Shadow/         Osservazione
                Paper            e
                                simulazione
                                controllate

 10             Risk &          Controlli
                Execution       deterministici
                                 e
                                riconciliazion
                                e

 11             Valutazione     Eventuale
                operativa       autorizzazion
                                e a un livello
                                superiore


Nessuna fase si considera completata soltanto


<!-- PAGINA PDF 40 -->

perché il codice è stato scritto.
Ogni fase deve avere test, criteri di accettazione
e documentazione del risultato.


16. Regole di progetto
I seguenti vincoli sono obbligatori:

1. Sviluppo sul computer locale dell'operatore.
2. Nessuna dipendenza obbligatoria da servizi
   AI a pagamento.
3. Nessun repository GitHub o workflow CI
   richiesto per lo sviluppo.
4. Nessuna operatività reale prima della
   validazione.
5. Nessun ordine senza autorizzazione del Risk
   Engine.
6. Nessun accesso ai dati futuri durante replay
   e backtest.
7. Nessuna modifica automatica delle regole in
   produzione.


<!-- PAGINA PDF 41 -->

8. Nessuna maggioranza tra agenti come
   metodo decisionale.
9. Nessuna probabilità presentata come
   calibrata senza evidenze.
10. Nessuna metodologia considerata
    universalmente valida.
11. Nessuna confusione tra CFD e mercato
    sottostante.
12. Nessuna previsione senza timestamp e
    orizzonte.
13. Nessuna cancellazione della storia delle
    decisioni.
14. Nessuna dipendenza infrastrutturale
    introdotta senza necessità.
15. Ogni cambiamento architetturale deve
    essere documentato e motivato.


17. Documenti ufficiali del progetto
Il pacchetto documentale sarà composto da:


<!-- PAGINA PDF 42 -->

00 — Master Architecture: visione,
architettura e vincoli generali.
01 — Market Intelligence Engine: analisi
quantitativa e strutturale del mercato.
02 — Macro & Historical Intelligence Engine:
contesto economico e storico.
03 — Knowledge & Methodology Engine:
acquisizione, conoscenza e confronto
metodologico.
04 — Historical Intelligence & Memory
Engine: memoria e integrità temporale.
05 — Research, Experiment & Validation
Engine: ricerca e validazione.
06 — Risk, Trade Management & Execution
Engine: rischio e operatività.
07 — Agent Orchestration & Governance
Engine: coordinamento e supervisione.
08 — Data Architecture, Infrastructure &
Local Runtime: dati e infrastruttura locale.


<!-- PAGINA PDF 43 -->

    09 — Registro decisioni e avanzamento:
    stato, decisioni, lacune e criteri di
    completamento.
    10 — Handoff e continuità tra chat: istruzioni
    per riprendere il lavoro senza perdere il
    contesto.

Le specifiche tecniche originarie saranno
conservate come fonti. Una volta consolidato il
pacchetto, il Documento Master sarà il
riferimento prevalente in caso di conflitti.


18. Criterio finale di successo
Il progetto non sarà valutato in base al numero
di agenti, alla quantità di indicatori o alla velocità
con cui invia ordini.
Sarà valutato in base alla capacità di:

    Acquisire dati affidabili.
    Ricostruire il contesto disponibile in ogni


<!-- PAGINA PDF 44 -->

    momento.
    Interpretare il mercato senza dipendere da
    una sola metodologia.
    Formulare scenari alternativi.
    Riconoscere l'incertezza.
    Conservare e recuperare la propria
    esperienza.
    Verificare le proprie ipotesi.
    Individuare quando una metodologia non
    funziona più.
    Proteggere il capitale.
    Rendere ogni decisione ricostruibile.

La priorità è costruire un sistema che
comprenda, analizzi e verifichi. L'esecuzione
automatizzata sarà una conseguenza di questa
capacità, non il punto di partenza.

───

Fine Documento 00 — Master Architecture v0.2


<!-- PAGINA PDF 45 -->

Prossima revisione: dopo l'allineamento delle
specifiche 01–08 e la creazione del Registro
ufficiale.




PACCHETTO DOCUMENTALE
UFFICIALE

SISTEMA PRIVATO DI MARKET
INTELLIGENCE & ADAPTIVE
TRADING
Versione del pacchetto: 0.2
Data: 22 novembre 2026
Stato: Consolidamento documentale
Mercati iniziali: XAUUSD e Nasdaq CFD
Ambiente: Windows 11, esecuzione locale
Connettore iniziale: MetaTrader 5
Principio economico: Zero-cost-first


<!-- PAGINA PDF 46 -->

Documenti: 00–10


───



INDICE GENERALE

 Codice            Documento

 00                Master Architecture

 01                Market Intelligence
                   Engine

 02                Macro & Historical
                   Intelligence Engine

 03                Knowledge &
                   Methodology Engine

 04                Historical Intelligence
                   & Memory Engine


<!-- PAGINA PDF 47 -->

05   Research, Experiment
     & Validation Engine

06   Risk, Trade
     Management &
     Execution Engine

07   Agent Orchestration
     & Governance Engine

08   Data Architecture,
     Infrastructure & Local
     Runtime

09   Registro ufficiale
     decisioni e
     avanzamento

10   Handoff e continuità
     tra chat


<!-- PAGINA PDF 48 -->

───



DOCUMENTO 00 — MASTER
ARCHITECTURE

1. Missione
Realizzare un sistema privato di Market
Intelligence e Trading adattivo capace di
osservare i mercati, comprendere il contesto
macroeconomico e storico, studiare
metodologie differenti, formulare scenari,
verificare le proprie ipotesi e migliorare
attraverso esperimenti quantitativi.
Il sistema non deve essere un semplice bot di
segnali.
Deve essere una piattaforma di intelligenza
finanziaria in grado di combinare:


<!-- PAGINA PDF 49 -->

    Analisi quantitativa.
    Struttura del prezzo.
    Contesto macroeconomico.
    Conoscenza teorica.
    Metodologie di trading.
    Memoria storica.
    Ricerca e validazione.
    Intelligenza artificiale.
    Gestione deterministica del rischio.
    Eventuale esecuzione automatizzata.

La priorità è la qualità del processo decisionale,
non la frequenza delle operazioni.


2. Mercati iniziali
Il sistema partirà da:

1. XAUUSD.
2. Nasdaq CFD.

Ogni strumento sarà identificato attraverso le


<!-- PAGINA PDF 50 -->

specifiche reali del broker.
Saranno registrati simbolo, contratto, tick size,
tick value, volume minimo e massimo, step,
spread, commissioni, margine, orari e modalità
di esecuzione.
Il tick volume di un CFD non dovrà essere
presentato come volume centralizzato del
mercato sottostante.


3. Architettura generale
Il sistema sarà inizialmente un'applicazione
modulare Python locale.
I componenti saranno logicamente indipendenti,
ma non saranno necessariamente processi o
servizi separati.
Moduli:

1. Data Foundation & Market Data Gateway.
2. Market Intelligence Engine.
3. Macro & Historical Intelligence Engine.


<!-- PAGINA PDF 51 -->

4. Knowledge & Methodology Engine.
5. Scenario & Forecast Intelligence.
6. Historical Intelligence & Memory Engine.
7. Research, Experiment & Validation Engine.
8. Agent Orchestration & Governance Engine.
9. Risk, Trade Management & Execution Engine.
10. Local Runtime & User Interface.


4. Principi fondamentali
   Nessun voto a maggioranza tra agenti.
   Nessuna metodologia obbligatoria.
   Nessuna previsione senza timestamp e
   orizzonte.
   Nessuna probabilità numerica non calibrata
   presentata come certezza.
   Nessuna modifica autonoma delle regole
   operative.
   Nessun ordine senza autorizzazione del Risk
   Engine.


<!-- PAGINA PDF 52 -->

    Nessun utilizzo di dati futuri nei replay.
    Nessuna dipendenza obbligatoria da API AI
    a pagamento.
    Nessuna operatività reale prima della
    validazione.
    Nessuna cancellazione della storia delle
    decisioni.

Il sistema deve poter concludere che non
esistono condizioni sufficienti per operare.


5. Tre cicli distinti

Ciclo di intelligence
Acquisizione, controllo, misurazione,
interpretazione, consultazione delle conoscenze,
formulazione degli scenari e aggiornamento
della memoria.


Ciclo operativo


<!-- PAGINA PDF 53 -->

Monitoraggio, verifica delle condizioni
autorizzate, valutazione del rischio, eventuale
invio dell'ordine e gestione della posizione.


Ciclo di ricerca
Formulazione delle ipotesi, esperimenti, replay,
validazione, revisione e proposta di
miglioramento.
I tre cicli non devono essere confusi.


6. Livelli di autonomia
1. Research.
2. Simulation.
3. Shadow.
4. Paper/Demo.
5. Controlled Live.

Il passaggio a un livello superiore richiede criteri
di accettazione e autorizzazione umana.


<!-- PAGINA PDF 54 -->

7. Stack iniziale
    Windows 11.
    Python.
    MetaTrader 5.
    NumPy.
    Pandas.
    SQLite.
    Parquet.
    DuckDB.
    Ollama come runtime AI locale candidato.
    Qwen e DeepSeek come modelli candidati.
    FastAPI.
    Dashboard web locale.

SQLite sarà il database operativo iniziale;
Parquet conserverà lo storico quantitativo;
DuckDB sarà utilizzato per le analisi. PostgreSQL
e pgvector non saranno dipendenze iniziali
obbligatorie.


<!-- PAGINA PDF 55 -->

8. Criterio di successo
Il sistema sarà considerato maturo quando
saprà:

   Acquisire dati affidabili.
   Ricostruire il contesto disponibile in ogni
   momento.
   Interpretare il mercato attraverso più
   metodologie.
   Formulare scenari alternativi.
   Riconoscere l'incertezza.
   Conservare la propria esperienza.
   Verificare le proprie ipotesi.
   Proteggere il capitale.
   Rendere ricostruibile ogni decisione.



───


<!-- PAGINA PDF 56 -->

DOCUMENTO 01 — MARKET
INTELLIGENCE ENGINE

1. Missione
Il Market Intelligence Engine (MIE) osserva,
ricostruisce e interpreta le condizioni del
mercato.
Non deve limitarsi a produrre segnali BUY o
SELL.
Deve comprendere la struttura del prezzo,
individuare livelli, ricostruire eventi, riconoscere
regimi e formulare spiegazioni alternative.
Deve distinguere sempre ciò che è osservato da
ciò che è interpretato.


2. Pipeline di elaborazione
La pipeline è composta da:


<!-- PAGINA PDF 57 -->

1. Raw Market Data.
2. Data Validation & Normalization.
3. Quantitative Features.
4. Market Events Detection.
5. Structural Interpretation.
6. Contextual Analysis.
7. Scenario Generation.
8. Market State Publication.

Ogni fase deve avere input, output e
responsabilità definiti.


3. Acquisizione dei dati
Fonte iniziale: MetaTrader 5.
Dati:

    OHLC.
    Tick.
    Tick volume.
    Spread.


<!-- PAGINA PDF 58 -->

    Timestamp.
    Specifiche dello strumento.
    Informazioni sul broker.
    Altri dati disponibili.

Il sistema deve identificare correttamente i
simboli effettivi utilizzati dal broker.


4. Controllo e normalizzazione
Prima dell'analisi devono essere verificati:

    Completezza delle candele.
    Duplicazioni.
    Timestamp.
    Buchi temporali.
    Candele anomale.
    Discontinuità.
    Cambiamenti nelle specifiche.
    Coerenza tra timeframe.
    Freschezza dei dati.


<!-- PAGINA PDF 59 -->

Un errore di acquisizione non deve essere
interpretato come un evento di mercato.
Ogni dato normalizzato deve mantenere il
riferimento alla fonte originale.


5. Quantitative Features
Il motore calcola misure deterministiche:

    Swing high e swing low.
    Range.
    ATR.
    Volatilità realizzata.
    Ampiezza delle candele.
    Velocità del movimento.
    Compressione ed espansione.
    Distanza dai livelli.
    Frequenza dei test.
    Estensione rispetto alla struttura.
    Distribuzione dei volumi, quando i dati lo
    consentono.


<!-- PAGINA PDF 60 -->

Le feature non rappresentano automaticamente
una spiegazione del mercato.


6. Market Events Detection
Eventi da rilevare:

    Superamento di massimi e minimi
    precedenti.
    Rottura strutturale.
    Mancata continuazione.
    Sweep.
    Rientro in un range.
    Espansione improvvisa della volatilità.
    Compressione prolungata.
    Test ripetuti.
    Apertura e chiusura delle sessioni.
    Gap e discontinuità.

Il superamento di un massimo può essere
breakout, sweep o breakout fallito. La


<!-- PAGINA PDF 61 -->

classificazione dipende dagli sviluppi successivi.


7. Gerarchia informativa

 Categoria                Significato

 Facts                    Dati osservati

 Measurements             Misure calcolate

 Events                   Eventi rilevati

 Interpretations          Letture della struttura

 Hypotheses               Possibili spiegazioni

 Conditions               Condizioni
                          necessarie per
                          un'azione


Esempio:

    Fact: prezzo sopra il massimo asiatico.


<!-- PAGINA PDF 62 -->

    Measurement: estensione di 18 punti.
    Event: superamento del massimo.
    Interpretation: possibile sweep.
    Hypothesis A: prosecuzione rialzista.
    Hypothesis B: breakout fallito.
    Condition: rientro sotto il livello e conferma
    strutturale.


8. Market State Representation
Ogni snapshot deve contenere:


Identità e qualità

    Strumento.
    Broker.
    Simbolo.
    Timeframe.
    Timestamp.
    Ultimo aggiornamento.
    Qualità dei dati.


<!-- PAGINA PDF 63 -->

    Anomalie.


Condizioni

    Regime.
    Direzionalità.
    Volatilità.
    Compressione o espansione.
    Sessione.
    Condizioni di liquidità osservabili.

Regimi iniziali:

    Trend.
    Range.
    Compression.
    Expansion.
    Transition.
    Unknown.


Struttura


<!-- PAGINA PDF 64 -->

    Swing principali.
    Massimi e minimi.
    Struttura interna ed esterna.
    Livelli rotti e recuperati.
    Zone di interesse.
    Eventi recenti.


Obiettivi potenziali

    Previous Day High/Low.
    Previous Week High/Low.
    Previous Month High/Low.
    Session High/Low.
    POC, VAH e VAL quando affidabili.
    Swing rilevanti.
    Zone di liquidità candidate.

Ogni livello deve avere origine, timeframe,
timestamp, stato e motivazione.


<!-- PAGINA PDF 65 -->

9. Analisi multi-timeframe

Strategic Layer
Weekly e Daily:

   Contesto generale.
   Struttura di medio periodo.
   Zone importanti.
   Regimi.
   Obiettivi su più sessioni.


Tactical Layer
H4, H1, M30, M15:

   Struttura intraday.
   Nuovi range.
   Contraddizioni con il contesto superiore.
   Livelli e condizioni degli scenari.


<!-- PAGINA PDF 66 -->

Operational Layer
M5, M1 e tick:

    Reazioni vicino alle zone.
    Rifiuti.
    Accelerazioni.
    Perdita di momentum.
    Condizioni operative.

Un timeframe superiore non ha
automaticamente ragione su quello inferiore.
Una situazione intraday può essere valida anche
contro il contesto settimanale se orizzonte e
rischio sono coerenti.


10. Liquidity & Target Intelligence
Livelli da individuare:

    Equal Highs e Equal Lows.
    Previous Highs e Previous Lows.


<!-- PAGINA PDF 67 -->

    Swing Highs e Swing Lows.
    Session Highs e Session Lows.
    Daily, Weekly e Monthly High/Low.
    POC e Value Areas.
    Altre zone strutturali.

La rilevanza può considerare distanza,
timeframe, freschezza, numero di test, reazioni,
confluenze, volatilità e sessione.
Un punteggio di rilevanza non è una probabilità
di raggiungimento.
Ogni livello mantiene un registro storico con
stati active, tested, swept, broken o invalidated.


11. Methodology Intelligence
Metodologie candidabili:

    Wyckoff.
    IPDA.
    AMD.


<!-- PAGINA PDF 68 -->

   CRT.
   MSNR.
   Market Structure.
   Liquidity Analysis.
   Volume Profile.
   Order Blocks.
   Fair Value Gaps.
   Breaker e Mitigation Blocks.
   Supporto e resistenza.

Ogni metodologia è un modulo indipendente.
Output obbligatori:

   Interpretazione.
   Evidenze.
   Applicabilità.
   Contraddizioni.
   Elementi mancanti.
   Orizzonte.
   Limiti.
   Stato: applicable, partially_applicable,


<!-- PAGINA PDF 69 -->

   not_applicable o insufficient_data.

AMD, TrendSurfer e Contrarian saranno studiati
come fonti di concetti e logiche, non come
dipendenze operative.


12. Scenario Engine
Il motore mantiene scenari concorrenti:

   Rialzista.
   Ribassista.
   Laterale.
   Transizione, se pertinente.

Ogni scenario contiene:

   Identificativo e versione.
   Direzione.
   Orizzonte.
   Evidenze favorevoli.
   Evidenze contrarie.


<!-- PAGINA PDF 70 -->

   Condizioni di attivazione.
   Condizioni di invalidazione.
   Obiettivi.
   Informazioni mancanti.
   Incertezza.
   Timestamp.

Le versioni precedenti non vengono cancellate.


13. Probabilità
Le probabilità numeriche saranno consentite
solo con:

   Evento definito.
   Campione sufficiente.
   Backtest temporale.
   Validazione fuori campione.
   Calibrazione.
   Monitoraggio della deriva.

Un confidence score di un LLM non equivale a


<!-- PAGINA PDF 71 -->

una probabilità statistica.


14. Temporal Integrity
Ogni elemento deve conservare:

    event_timestamp.
    observed_at.
    ingested_at.
    calculated_at.
    source_timestamp.
    data_version.
    analysis_version.

Il replay deve utilizzare soltanto informazioni
disponibili in quel momento.
Gli swing che richiedono candele successive
non possono essere considerati già confermati
prima della loro conferma effettiva.


15. Output Contract


<!-- PAGINA PDF 72 -->

Il Market State deve includere almeno:

    instrument.
    as_of.
    data_quality.
    market_state.
    observations.
    structural_events.
    liquidity_levels.
    interpretations.
    scenarios.
    uncertainties.
    missing_information.

Gli schemi definitivi saranno versionati e validati
automaticamente.


16. Criteri di accettazione
Il MIE dovrà:

1. Acquisire e normalizzare correttamente i dati.


<!-- PAGINA PDF 73 -->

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


<!-- PAGINA PDF 74 -->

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


<!-- PAGINA PDF 75 -->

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


<!-- PAGINA PDF 76 -->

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


<!-- PAGINA PDF 77 -->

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


<!-- PAGINA PDF 78 -->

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


<!-- PAGINA PDF 79 -->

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


<!-- PAGINA PDF 80 -->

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


<!-- PAGINA PDF 81 -->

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


<!-- PAGINA PDF 82 -->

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


<!-- PAGINA PDF 83 -->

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


<!-- PAGINA PDF 84 -->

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


<!-- PAGINA PDF 85 -->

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


<!-- PAGINA PDF 86 -->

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


<!-- PAGINA PDF 87 -->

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


<!-- PAGINA PDF 88 -->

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


<!-- PAGINA PDF 89 -->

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


<!-- PAGINA PDF 90 -->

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


<!-- PAGINA PDF 91 -->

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


<!-- PAGINA PDF 92 -->

teorica e tecnica utilizzata dal sistema.
Deve trasformare documenti e materiali in
conoscenza consultabile, verificabile e collegata
alle fonti.
Non deve limitarsi a indicizzare PDF.


2. Tipologie di materiale
    PDF.
    Libri e manuali.
    Documentazione tecnica.
    Studi e ricerche.
    Articoli.
    Indicatori.
    Script.
    Specifiche.
    Materiali formativi.
    Descrizioni di metodologie.
    Documentazione dei mercati e degli
    strumenti.


<!-- PAGINA PDF 93 -->

3. Document Ingestion
Pipeline:

1. Registrazione del documento.
2. Identificazione del formato.
3. Estrazione del testo.
4. OCR, quando necessario.
5. Suddivisione in sezioni.
6. Estrazione dei concetti.
7. Identificazione delle definizioni.
8. Collegamento delle fonti.
9. Verifica dell'estrazione.
10. Indicizzazione.
11. Pubblicazione nella Knowledge Base.

Ogni documento mantiene:

    document_id.
    titolo.
    autore.


<!-- PAGINA PDF 94 -->

    fonte.
    data.
    versione.
    formato.
    hash.
    lingua.
    stato di elaborazione.
    qualità dell'estrazione.
    riferimenti alle pagine.

Stati:

    Not Processed.
    Processing.
    Extracted.
    Partially Extracted.
    OCR Required.
    Unreadable.
    Verified.
    Needs Review.


<!-- PAGINA PDF 95 -->

L'inserimento nell'indice non equivale alla
verifica del contenuto.


4. Knowledge Model
Il sistema dovrà organizzare le conoscenze in
entità:

    Concetto.
    Definizione.
    Metodologia.
    Regola.
    Condizione.
    Pattern.
    Indicatore.
    Ipotesi.
    Evidenza.
    Fonte.
    Controversia.
    Limitazione.
    Relazione.


<!-- PAGINA PDF 96 -->

Ogni concetto deve poter essere collegato a più
fonti.
Definizioni differenti dello stesso termine
devono poter coesistere, senza essere fuse
arbitrariamente.


5. Methodology Registry
Ogni metodologia avrà una scheda autonoma:

    methodology_id.
    nome.
    versione.
    descrizione.
    origine.
    fonti.
    concetti principali.
    condizioni di applicabilità.
    regole dichiarate.
    elementi soggettivi.
    limiti.


<!-- PAGINA PDF 97 -->

    controversie.
    ipotesi verificabili.
    stato di ricerca.
    stato di validazione.

Metodologie iniziali:

    Wyckoff.
    SMC.
    ICT.
    IPDA.
    AMD/PO3.
    CRT.
    Turtle Soup.
    MSNR.
    Supply & Demand.
    Volume Profile.
    Market Structure.
    Supporto e resistenza.

Non devono essere considerate equivalenti solo


<!-- PAGINA PDF 98 -->

perché condividono termini.


6. Formalizzazione
Ogni concetto destinato all'analisi quantitativa
deve essere formalizzato.
Esempio: Fair Value Gap.
La formalizzazione dovrà indicare:

    Pattern di candele.
    Condizioni geometriche.
    Timeframe.
    Timestamp di conferma.
    Dimensione minima, se prevista.
    Regole di invalidazione.
    Eventuale trattamento delle zone
    parzialmente riempite.

Le definizioni alternative saranno versionate.
Lo stesso principio vale per Order Block, Breaker,
BOS, CHoCH, Sweep e altri concetti.


<!-- PAGINA PDF 99 -->

Non si deve assumere che un Order Block
dimostri l'esistenza di ordini istituzionali.


7. Methodology Comparison
Il motore deve confrontare:

    Definizioni.
    Presupposti.
    Condizioni.
    Elementi osservabili.
    Elementi soggettivi.
    Orizzonti.
    Limitazioni.
    Contraddizioni.
    Evidenze disponibili.

Deve distinguere:

    Fatti documentati.
    Affermazioni dell'autore.
    Interpretazioni.


<!-- PAGINA PDF 100 -->

    Ipotesi.
    Evidenze empiriche.
    Affermazioni non verificate.


8. Knowledge Retrieval
Il recupero deve considerare:

    Query semantica.
    Parole chiave.
    Concetti collegati.
    Metodologia.
    Strumento.
    Timeframe.
    Contesto.
    Fonte.
    Versione.

Ogni risposta deve poter riportare la provenienza
dei concetti utilizzati.
Il sistema deve segnalare quando una fonte non


<!-- PAGINA PDF 101 -->

è disponibile o quando il recupero è incompleto.


9. Collegamento con Research Engine
Il KME può generare domande di ricerca.
Esempio:
Una metodologia sostiene che un particolare
tipo di sweep sia più significativo durante una
determinata sessione.
Il KME registra l'affermazione e la sua fonte.
Il REVE trasforma l'affermazione in ipotesi e la
verifica quantitativamente.
Il KME non dichiara autonomamente valida la
metodologia.


10. Apprendimento della conoscenza
Il sistema può proporre:

    Nuovi collegamenti tra concetti.
    Definizioni alternative.


<!-- PAGINA PDF 102 -->

    Contraddizioni tra fonti.
    Ipotesi non esplorate.
    Aggiornamenti della Knowledge Base.

Ogni modifica deve mantenere la versione
precedente, la fonte e la motivazione.


11. Criteri di accettazione
Il KME deve:

1. Importare i formati previsti.
2. Rilevare estrazioni incomplete.
3. Conservare riferimenti alle pagine.
4. Organizzare i concetti.
5. Gestire definizioni alternative.
6. Versionare metodologie.
7. Recuperare fonti e passaggi.
8. Distinguere affermazioni e fatti.
9. Generare ipotesi verificabili.
10. Collegarsi al REVE senza sostituirlo.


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


<!-- PAGINA PDF 113 -->

DOCUMENTO 05 — RESEARCH,
EXPERIMENT & VALIDATION
ENGINE

1. Missione
Il REVE è responsabile della ricerca quantitativa
e della validazione delle ipotesi.
Non deve cercare la strategia più profittevole nel
passato a qualsiasi costo.
Deve verificare se una relazione, metodologia o
osservazione possiede valore ripetibile e
robusto.
Può concludere che un'ipotesi non è supportata.


2. Research Questions
Le domande possono provenire da:

    MIE.


<!-- PAGINA PDF 114 -->

   HIME.
   KME.
   Agenti.
   Risultati delle operazioni.
   Revisione umana.
   Analogie storiche.

Esempi:

   Il rientro dopo lo sweep del massimo
   asiatico presenta caratteristiche statistiche?
   Le reazioni ai massimi giornalieri cambiano
   con la volatilità?
   La compressione prima dell'apertura
   americana modifica la distribuzione dei
   movimenti?
   Alcuni FVG sono più rilevanti in determinati
   regimi?
   Una struttura H1 modifica il comportamento
   di un evento M5?
   Le relazioni oro, dollaro e rendimenti reali


<!-- PAGINA PDF 115 -->

    cambiano nei diversi regimi?

Domande simili devono essere raggruppate per
evitare esperimenti duplicati.


3. Hypothesis Engine
Ogni ipotesi deve specificare:

    Variabile osservata.
    Condizione iniziale.
    Evento da verificare.
    Orizzonte.
    Risultato misurabile.
    Condizioni di esclusione.
    Variabili di controllo.
    Spiegazioni alternative.
    Evidenze che potrebbero smentirla.

Un'ipotesi vaga non è accettabile.


4. Experiment Contract


<!-- PAGINA PDF 116 -->

Campi:

   experiment_id.
   hypothesis_id.
   research_question.
   instrument.
   timeframe.
   market_period.
   event_definition.
   outcome_definition.
   observation_window.
   evaluation_horizon.
   inclusion_criteria.
   exclusion_criteria.
   variables.
   control_variables.
   cost_model.
   data_version.
   feature_version.
   experiment_version.


<!-- PAGINA PDF 117 -->

    evaluation_method.

Il contratto viene definito prima della valutazione
finale.


5. Historical Replay
Modalità:


Candle Replay
Ricostruzione sequenziale OHLC per struttura,
livelli, regimi e scenari.


Tick Replay
Quando i tick sono disponibili e affidabili, per
sequenza intrabar, spread, esecuzioni e
ambiguità.


Event Replay
Ricostruzione delle osservazioni, interpretazioni,


<!-- PAGINA PDF 118 -->

scenari e revisioni registrate.
Il replay non deve conoscere le candele future.


6. Ambiguità intrabar
Se una candela contiene sia stop loss sia take
profit, OHLC non permette di conoscere l'ordine
degli eventi.
Il sistema deve:

1. Utilizzare tick sufficienti, quando disponibili.
2. In alternativa applicare una regola
   conservativa.
3. Segnalare l'ambiguità.
4. Non scegliere arbitrariamente il risultato
   migliore.


7. Statistical Evaluation
Metriche per eventi e previsioni:

    Frequenza degli eventi.


<!-- PAGINA PDF 119 -->

    Frequenza degli esiti.
    Precision.
    Recall.
    False Positive Rate.
    False Negative Rate.
    Distribuzione temporale degli esiti.
    Brier Score.
    Calibration Error.
    Intervalli di confidenza.

Metriche di trading:

    Expectancy.
    Profit Factor.
    Win Rate.
    Average Win.
    Average Loss.
    Drawdown.
    MFE.
    MAE.
    Rendimento netto.


<!-- PAGINA PDF 120 -->

    Costi medi.
    Risultati in R.
    Durata delle posizioni.

Metriche di stabilità:

    Sessione.
    Regime.
    Volatilità.
    Timeframe.
    Periodo.
    Strumento.
    Sensibilità ai parametri.
    Sensibilità ai costi.

Ogni metrica deve riportare campione, periodo,
metodo e limiti.


8. Cost Model
Deve comprendere:


<!-- PAGINA PDF 121 -->

    Spread.
    Commissioni.
    Slippage.
    Swap.
    Specifiche contrattuali.
    Volume minimo e step.
    Margine.
    Orari.
    Condizioni del broker.

Risultati lordi e netti devono essere separati.


9. Overfitting & Robustness
Il motore deve identificare:

    Parametri eccessivamente ottimizzati.
    Risultati concentrati in pochi periodi.
    Dipendenza da pochi trade.
    Sensibilità estrema.
    Instabilità tra sessioni.


<!-- PAGINA PDF 122 -->

    Instabilità tra regimi.
    Differenze tra training e test.
    Molteplici ipotesi provate.
    Selezione retrospettiva dei migliori risultati.

Deve registrare il numero totale degli
esperimenti e delle varianti.
Una metodologia robusta non deve dipendere da
un unico parametro esatto.


10. Out-of-Sample Validation
Approccio iniziale:

1. Sviluppo.
2. Validazione.
3. Test fuori campione.
4. Avanzamento della finestra.
5. Nuovo ciclo.

Quando gli orizzonti si sovrappongono,
dovranno essere considerate tecniche di purging


<!-- PAGINA PDF 123 -->

ed embargo.
Ogni esperimento deve avere una baseline:

    Nessuna operazione.
    Regola semplice.
    Strategia di riferimento.
    Versione precedente.
    Benchmark indipendente.

Conclusioni ammesse:

    Supported.
    Partially Supported.
    Not Supported.
    Inconclusive.
    Rejected Due to Data Quality.


11. Methodology Research
Confronti possibili:
A. Market Structure Analysis.


<!-- PAGINA PDF 124 -->

B. Market Structure + Wyckoff.
C. Market Structure + Wyckoff + Contextual
Features.
L'esperimento deve verificare il valore aggiunto,
non il numero di segnali prodotti.
Lo stesso principio vale per CRT, AMD/IPDA,
MSNR, Volume Profile, FVG e Order Blocks.


12. Improvement Proposal Manager
Ogni proposta contiene:

    Problema.
    Evidenze.
    Ipotesi.
    Componente interessato.
    Modifica.
    Versione attuale.
    Versione candidata.
    Esperimenti.
    Risultati.


<!-- PAGINA PDF 125 -->

    Rischi.
    Limiti.
    Decisione richiesta.

Stati:

    Draft.
    Under Review.
    Testing.
    Validated.
    Rejected.
    Approved.
    Deployed.
    Rolled Back.

Il REVE non modifica autonomamente il sistema
operativo.


13. Experiment Registry
Entità:


<!-- PAGINA PDF 126 -->

   research_questions.
   hypotheses.
   experiments.
   experiment_versions.
   experiment_datasets.
   experiment_runs.
   experiment_metrics.
   validation_windows.
   baseline_comparisons.
   robustness_reports.
   improvement_proposals.
   approval_records.

Ogni esecuzione deve essere riproducibile.


14. Separazione operativa
Il REVE non può:

   Inviare ordini.
   Modificare il rischio.


<!-- PAGINA PDF 127 -->

   Cambiare gli stop live.
   Modificare il capitale.
   Aggiornare autonomamente le regole
   operative.


15. Criteri di accettazione
   Ipotesi formalizzate.
   Esperimenti versionati.
   Replay senza look-ahead.
   Costi modellati.
   Ambiguità gestite.
   Baseline confrontate.
   Test fuori campione.
   Overfitting analizzato.
   Risultati riproducibili.
   Proposte tracciate.
   Nessuna modifica operativa senza
   autorizzazione.


<!-- PAGINA PDF 128 -->

───



DOCUMENTO 06 — RISK, TRADE
MANAGEMENT & EXECUTION
ENGINE

1. Missione
Il RTMEE protegge il capitale, gestisce le
posizioni e interagisce con il broker.
È indipendente dai modelli AI.
La protezione del capitale ha priorità sulla
continuità operativa.


2. Architettura
Tre motori:

1. Risk Engine.


<!-- PAGINA PDF 129 -->

2. Trade Management Engine.
3. Execution Engine.

Comunicazione attraverso contratti strutturati.
Nessun componente può bypassare il Risk
Engine.


3. Risk Engine
Prima di ogni ordine deve conoscere:

    Equity.
    Balance.
    Margine disponibile.
    Esposizione corrente.
    Rischio delle posizioni aperte.
    Rischio della nuova operazione.
    Costi stimati.
    Stop loss.
    Caratteristiche contrattuali.

Il volume non è deciso dall'AI: viene calcolato


<!-- PAGINA PDF 130 -->

deterministicamente.


Risk Budget
Il sistema deve prevedere:

    Rischio massimo per operazione.
    Rischio massimo complessivo.
    Limite di perdita giornaliera.
    Limite di drawdown.
    Limiti di esposizione.
    Limiti per strumento.
    Limiti per posizioni correlate.

I valori numerici non vengono fissati
arbitrariamente in questa specifica: saranno
parametri espliciti, configurabili e approvati
dall'operatore.


Position Sizing
Il calcolo deve considerare:


<!-- PAGINA PDF 131 -->

    Distanza dello stop.
    Tick value.
    Tick size.
    Dimensione del contratto.
    Valuta del conto.
    Costi.
    Volume minimo.
    Volume massimo.
    Step del volume.

Se il volume minimo comporta un rischio
superiore al budget, l'operazione viene bloccata.


Controlli
Il Risk Engine verifica:

    Stop loss valido.
    Margine sufficiente.
    Spread accettabile.
    Costi stimati.


<!-- PAGINA PDF 132 -->

    Esposizione.
    Limiti giornalieri.
    Drawdown.
    Stato del conto.
    Qualità dei dati.
    Coerenza della proposta.

Può restituire:

    Approved.
    Rejected.
    Requires Human Approval.
    Insufficient Data.


4. Trade Management Engine
Gestisce:

    Stop loss.
    Take profit.
    Trailing stop.


<!-- PAGINA PDF 133 -->

    Break-even.
    Parzializzazioni.
    Uscite condizionali.
    Invalidazione dello scenario.

Ogni modifica deve essere registrata.
Una modifica allo stop non deve aumentare il
rischio oltre i limiti autorizzati.
Le regole di gestione devono essere versionate e
verificabili.


5. Execution Engine
Responsabilità:

    Connessione MT5.
    Verifica del conto.
    Invio ordini autorizzati.
    Modifica ordini.
    Chiusura posizioni.
    Verifica esecuzioni.


<!-- PAGINA PDF 134 -->

    Gestione errori.
    Riconnessione.
    Riconciliazione.
    Audit.

L'Execution Engine non consulta documenti o
avvia discussioni tra agenti durante l'invio.


6. Order Lifecycle
Stati minimi:

    Proposed.
    Risk Pending.
    Approved.
    Rejected.
    Submitted.
    Accepted by Broker.
    Partially Filled.
    Filled.
    Cancelled.


<!-- PAGINA PDF 135 -->

    Rejected by Broker.
    Unknown Execution State.
    Reconciled.

Uno stato incerto non deve essere trattato come
ordine certamente non eseguito.
In caso di timeout, il sistema deve prima
riconciliare con il broker per evitare ordini
duplicati.


7. Reconciliation
Lo stato interno deve essere confrontato con
quello effettivo del broker.
Verifiche:

    Posizioni aperte.
    Ordini pendenti.
    Prezzi di esecuzione.
    Volume.
    Stop e target.


<!-- PAGINA PDF 136 -->

    Commissioni.
    Swap.
    P&L.
    Identificativi broker.

Le discrepanze devono generare un evento di
audit e, se necessario, un blocco operativo.


8. Kill Switch
Il sistema deve poter interrompere l'invio di
nuovi ordini in presenza di:

    Errori persistenti.
    Dati incoerenti.
    Disconnessione.
    Stato del conto non verificabile.
    Limiti di rischio superati.
    Mancata riconciliazione.
    Comportamento anomalo dell'esecutore.

La gestione delle posizioni già aperte deve


<!-- PAGINA PDF 137 -->

seguire una procedura separata e sicura.


9. Audit
Ogni operazione deve conservare:

   Proposta originale.
   Valutazione del rischio.
   Autorizzazione.
   Richiesta inviata.
   Risposta del broker.
   Esecuzione.
   Modifiche.
   Chiusura.
   Risultato.
   Costi.
   Errori.


10. Criteri di accettazione
   Calcolo del volume deterministico.


<!-- PAGINA PDF 138 -->

    Limiti di rischio verificati.
    Ordini non autorizzati bloccati.
    Riconciliazione affidabile.
    Gestione degli stati incerti.
    Audit completo.
    Kill switch funzionante.
    Nessun bypass AI.



───



DOCUMENTO 07 — AGENT
ORCHESTRATION &
GOVERNANCE ENGINE

1. Missione
L'AOGE coordina le capacità intelligenti del
sistema.
Deve decidere quali specialisti attivare, fornire


<!-- PAGINA PDF 139 -->

contesto, gestire dipendenze, raccogliere
risultati, individuare contraddizioni e conservare
le motivazioni.
Non è semplicemente un altro agente che
genera testo.
È il coordinatore del processo decisionale.


2. Architettura
    Central Orchestrator.
    Specialist Agents.
    Quantitative Services.
    Shared Memory.
    Governance Layer.
    Human Supervision.

Gli specialisti non comunicano liberamente
senza controllo.


3. Central Orchestrator


<!-- PAGINA PDF 140 -->

Responsabilità:

1. Ricevere richiesta o evento.
2. Identificare obiettivo.
3. Determinare orizzonte.
4. Verificare dati disponibili.
5. Selezionare specialisti.
6. Preparare contesto.
7. Assegnare compiti.
8. Stabilire priorità.
9. Raccogliere risultati.
10. Verificare completezza.
11. Gestire disaccordi.
12. Richiedere revisioni.
13. Produrre sintesi.
14. Registrare processo.

Non deve necessariamente essere il modello più
potente.


<!-- PAGINA PDF 141 -->

4. Agenti specialistici

Macro Analyst
Analizza dati economici, politica monetaria,
intermarket, geopolitica e cicli storici.


Market Analyst
Analizza struttura, prezzo, volatilità, liquidità e
livelli.


Methodology Analyst
Consulta la Knowledge Base, valuta applicabilità
e confronta metodologie.


Scenario Analyst
Costruisce scenari concorrenti, condizioni e
invalidazioni.


<!-- PAGINA PDF 142 -->

Research Reviewer
Valuta coerenza, limiti, qualità delle evidenze e
possibilità di verifica.
Ogni agente deve avere ruolo e permessi definiti.


5. Workflow dinamico
L'orchestratore non esegue sempre tutti gli
agenti.
Esempi:


Analisi settimanale oro
Macro Analyst, Market Analyst, Scenario Analyst
e Research Reviewer quando emergono ipotesi
da verificare.


Reazione intraday a un livello
Market Analyst, Methodology Analyst se
pertinente, Scenario Analyst.


<!-- PAGINA PDF 143 -->

Dopo una decisione Fed
Macro Analyst, Market Analyst, Scenario Analyst
e Research Reviewer.


6. Contratti degli agenti
Ogni task contiene:

   task_id.
   agent_id.
   obiettivo.
   strumento.
   timeframe.
   timestamp.
   contesto disponibile.
   fonti consentite.
   output richiesto.
   limiti.
   scadenza logica.
   versione del prompt e del modello.


<!-- PAGINA PDF 144 -->

Ogni risultato contiene:

    conclusion.
    evidence.
    opposing_evidence.
    assumptions.
    uncertainty.
    missing_information.
    sources.
    model_version.
    execution_metadata.


7. Gestione delle divergenze
Non si utilizza la maggioranza.
L'orchestratore deve:

1. Conservare tutte le conclusioni.
2. Individuare le divergenze.
3. Separare differenze di orizzonte.
4. Verificare i dati.


<!-- PAGINA PDF 145 -->

5. Chiedere approfondimenti mirati.
6. Esporre le incertezze.
7. Evitare una sintesi artificiosamente sicura.


8. Event-driven Intelligence
Gli agenti non devono essere attivati a ogni tick.
Trigger possibili:

    Nuovo evento strutturale.
    Rottura di un livello rilevante.
    Cambio di regime.
    Pubblicazione macro.
    Cambiamento significativo della volatilità.
    Invalidazione di scenario.
    Nuova informazione.
    Richiesta dell'operatore.


9. Model Router
Il sistema deve disporre di un adapter


<!-- PAGINA PDF 146 -->

indipendente dal modello.
Deve poter scegliere tra modelli locali in base a:

    Tipo di task.
    Complessità.
    Latenza.
    Risorse.
    Qualità richiesta.

Il modello non può modificare i propri permessi.
Se il modello non è disponibile, il sistema deve
degradare in modo controllato.


10. Governance
Azioni soggette ad autorizzazione:

    Modifica delle regole operative.
    Introduzione di metodologie.
    Modifica del rischio.
    Passaggio a live.
    Aumento dell'autonomia.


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
