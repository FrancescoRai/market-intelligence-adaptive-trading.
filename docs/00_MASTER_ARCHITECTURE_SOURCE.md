# 00 MASTER ARCHITECTURE

Fonte integrale: `Trading note.pdf`, pagine 1–55. Trascrizione separata dal pacchetto integrale; contenuto originale mantenuto, senza sintesi o riconciliazioni.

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
