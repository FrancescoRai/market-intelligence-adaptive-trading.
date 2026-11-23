# 00 — MASTER ARCHITECTURE
Versione 0.4 — 23 novembre 2026
Stato: revisione analitica della Specifica Tecnica Madre v0.1; non ancora approvata come baseline definitiva.

> Questo documento esplicita l'architettura generale. Le specifiche di dominio 01–08 devono mantenere i dettagli operativi dei rispettivi motori. Nessun requisito sorgente è da considerarsi superato per semplice omissione: le divergenze sono registrate come questioni aperte.

## 1. Missione del progetto

Realizzare un sistema autonomo di Market Intelligence & Adaptive Trading capace di acquisire e verificare informazioni di mercato, comprendere il contesto macroeconomico e storico, interpretare la struttura del prezzo, consultare metodologie differenti, formulare scenari alternativi, verificare le ipotesi su dati storici e apprendere dai risultati.

Il sistema non deve dipendere da una strategia predefinita, da un singolo indicatore o da un solo modello linguistico. Deve poter confrontare fonti e metodologie, individuare relazioni e produrre interpretazioni proprie, mantenendo verificabili dati, ragionamenti, decisioni e risultati.

**Mercati iniziali:** XAUUSD e Nasdaq, da identificare attraverso le specifiche effettive degli strumenti CFD del broker.  
**Primo collegamento operativo:** MetaTrader 5.  
**Ambiente iniziale:** applicazione modulare Python su Windows, eseguita localmente.

### 1.1 Obiettivi funzionali

1. Comprendere il contesto macroeconomico e storico.
2. Interpretare la struttura del mercato su più timeframe.
3. Identificare liquidità, livelli, aree di valore e comportamenti ricorrenti.
4. Conoscere e confrontare metodologie di analisi differenti.
5. Formulare scenari alternativi con condizioni di conferma e invalidazione.
6. Elaborare previsioni su orizzonti differenti, dalla settimana all'intraday.
7. Conservare una memoria storica delle analisi, previsioni e decisioni.
8. Valutare le prestazioni attraverso test quantitativi e replay.
9. Migliorare attraverso esperimenti riproducibili e verificabili.
10. Consentire, solo in una fase successiva e dopo autorizzazione, l'esecuzione controllata tramite MT5.

### 1.2 Esclusioni esplicite

Il prodotto non deve diventare:
- un sistema che decide per maggioranza degli indicatori;
- un bot che applica sempre Wyckoff, IPDA, MSNR o qualsiasi altra metodologia;
- un LLM che invia direttamente ordini al broker;
- un sistema che modifica regole operative dopo ogni perdita;
- un generatore di certezze o probabilità prive di calibrazione;
- un sistema che usa informazioni future per giustificare decisioni passate;
- un sistema obbligato a operare ogni giorno o in ogni sessione.

## 2. Principi architetturali

### 2.1 Modularità prima della distribuzione

La prima versione è un'applicazione modulare Python. I confini tra moduli devono essere espliciti, ma non è previsto partire con una rete di microservizi. La distribuzione su processi o macchine diverse potrà essere valutata soltanto quando esista una necessità misurabile.

### 2.2 Separazione tra dato e interpretazione

Ogni informazione deve essere classificata almeno come:
- dato grezzo acquisito;
- dato normalizzato;
- misura o feature quantitativa;
- evento rilevato;
- interpretazione;
- ipotesi o scenario;
- previsione;
- proposta operativa;
- autorizzazione;
- esecuzione;
- risultato osservato.

Una misura non dimostra automaticamente un'interpretazione. Una previsione non è una certezza. Una proposta non è un ordine.

### 2.3 Tracciabilità temporale

Ogni informazione deve conservare timestamp di riferimento, pubblicazione (se pertinente), acquisizione e disponibilità al sistema. Le analisi storiche devono poter ricostruire soltanto le informazioni disponibili in quel momento. Dati macro revisionati, aspettative aggiornate successivamente e strutture riconosciute a posteriori non possono contaminare simulazioni o valutazioni point-in-time.

### 2.4 Nessun automatismo metodologico

Il sistema deve riconoscere quando una metodologia è applicabile, quando non lo è e quando le evidenze non sono sufficienti. Le metodologie sono strumenti interpretativi sottoposti a confronto e ricerca, non dogmi né segnali automatici.

## 3. Componenti principali e responsabilità

### 3.1 Market Intelligence Core

Responsabilità:
- avviare e coordinare i processi di analisi;
- distribuire attività agli agenti e ai motori;
- verificare la disponibilità e la qualità dei dati necessari;
- coordinare analisi parallele quando indipendenti;
- raccogliere interpretazioni e divergenze;
- produrre una rappresentazione unificata ma non artificiosamente concorde del mercato;
- mantenere la tracciabilità delle decisioni.

Limiti: non inventa informazioni mancanti, non trasforma automaticamente l'output di un agente in una decisione e non sostituisce i controlli deterministici.

### 3.2 Macro & Historical Intelligence

Analizza politiche monetarie, tassi nominali e reali, rendimenti obbligazionari, inflazione e aspettative, DXY, dati economici, geopolitica, comunicazioni delle banche centrali, cicli economici e relazioni intermarket.

Output obbligatori:
- regime macroeconomico e relative evidenze;
- fattori favorevoli e contrari per ciascun mercato;
- relazioni tra variabili e periodo osservato;
- eventi potenzialmente rilevanti;
- analogie storiche e differenze strutturali;
- affidabilità, incertezze e informazioni mancanti.

Le correlazioni devono essere contestualizzate nel tempo. Nessuna variabile macro singola impone un veto automatico di acquisto o vendita.

### 3.3 Knowledge & Methodology Engine

Gestisce PDF, libri, manuali, documentazione tecnica, indicatori, materiali di ricerca e altre fonti autorizzate.

Funzioni:
- estrazione testo e OCR quando necessario;
- indicizzazione e classificazione;
- identificazione dei concetti;
- collegamento tra concetti correlati;
- confronto tra metodologie e varianti;
- recupero della fonte originaria;
- verifica della qualità dell'estrazione;
- registrazione di definizioni, condizioni, eccezioni e limiti.

Stati di elaborazione documentale: non elaborato; in elaborazione; estratto correttamente; parzialmente elaborato; richiede OCR; non leggibile; verificato; da approfondire. La presenza nell'indice non equivale a comprensione o verifica.

### 3.4 Market Structure Intelligence

Ricostruisce il comportamento del prezzo e non si limita agli indicatori tradizionali. Ambiti previsti:
- analisi multi-timeframe;
- swing, massimi e minimi significativi;
- trend, range, compressione ed espansione;
- Previous Day High/Low e Previous Week High/Low;
- livelli mensili;
- POC e Volume Profile quando la qualità dei dati consente una stima significativa;
- FVG e squilibri;
- Order Block e BPR;
- Liquidity Sweep;
- Break of Structure e Change of Character;
- accumulazione e distribuzione;
- sessioni e cambiamenti di regime.

Ogni rilevamento deve contenere identificativo, strumento, timeframe, livello/intervallo, timestamp, metodo, evidenze e stato (potenziale, confermato, invalidato, non più rilevante). Gli aggiornamenti non cancellano la storia del rilevamento.

### 3.5 Scenario & Decision Intelligence

Genera scenari rialzisti, ribassisti, laterali e di transizione. Ogni scenario specifica motivazioni, evidenze favorevoli e contrarie, livelli, trigger di attivazione, condizioni di invalidazione, possibili obiettivi, orizzonte, incertezza e dati mancanti.

Il sistema può mantenere più scenari contemporaneamente e può dichiarare che non esistono elementi sufficienti per selezionarne uno. Non è obbligato a produrre un segnale.

### 3.6 Research & Learning Engine

Recupera casi storici, confronta previsioni e risultati, individua errori ricorrenti, propone esperimenti, valuta metodologie e monitora il deterioramento delle prestazioni. Non può modificare autonomamente i parametri operativi in produzione.

## 4. Motori quantitativi e confini

### 4.1 Market Data Engine

Acquisisce MT5, storico broker, tick disponibili, candele, spread, volumi disponibili, calendari economici e fonti macro autorizzate. Gestisce fusi orari, sessioni, dati mancanti, duplicati, timestamp, differenze tra strumenti, qualità e freschezza.

Il nome logico XAUUSD o Nasdaq non identifica da solo lo strumento: occorre mappare simbolo broker, tipologia, specifiche contrattuali e fonte. I CFD sono specifici del broker. Il tick volume di un CFD Nasdaq non è volume centralizzato dell'exchange.

### 4.2 Quantitative Structure Engine

Calcola feature e misure riproducibili del mercato. Non decide autonomamente il significato economico o metodologico di una configurazione: consegna misure e metadati ai componenti interpretativi.

### 4.3 Replay & Backtesting Engine

Riproduce i dati in ordine cronologico e ricostruisce le informazioni disponibili a ogni istante. Deve impedire look-ahead e leakage e simulare ordini, commissioni, spread, slippage, posizioni, stop loss, take profit, risultati in R, MFE e MAE. Deve gestire l'ambiguità intrabar: se stop e target sono entrambi attraversati nella stessa candela, non può scegliere arbitrariamente il risultato più favorevole.

### 4.4 Risk Engine

È deterministico e indipendente dall'AI. Controlla rischio per operazione, esposizione complessiva, sizing, volume minimo/massimo/step, margine, leva, spread, perdite giornaliere, drawdown, limiti per strumento, stato del conto e integrità degli ordini. Può bloccare qualsiasi proposta. Nessun agente può aggirarlo.

### 4.5 Execution Engine

Interagisce con MT5 soltanto per operazioni autorizzate. Gestisce connessione, verifica account, invio/modifica/chiusura ordini, conferma dell'esecuzione, riconciliazione con il broker, errori, riconnessioni e audit. Non interroga PDF, memoria vettoriale o agenti durante il percorso di invio ordini.

## 5. Architettura multi-agente

Ruoli iniziali:
- Macro Analyst: contesto economico e storico;
- Market Analyst: struttura, prezzo e liquidità;
- Methodology Analyst: confronto metodologico;
- Scenario Analyst: ipotesi, alternative e invalidazioni;
- Research Reviewer: revisione e apprendimento.

Gli agenti ricevono input definiti e restituiscono output strutturati. Le analisi indipendenti possono essere parallele; il confronto avviene dopo la raccolta dei risultati.

Non esiste voto a maggioranza. L'orchestratore conserva accordi, disaccordi, evidenze, limiti e dati mancanti. Il consenso non è prova di correttezza.

## 6. Contratti informativi minimi

I contratti seguenti sono requisiti concettuali della fonte madre; gli schemi JSON definitivi e i vincoli DB restano da progettare.

### 6.1 Market Snapshot
Campi: snapshot_id, instrument_id, timestamp, timeframe, bid, ask, spread, OHLC, volume, session, volatility_features, market_structure, relevant_levels, data_quality.

### 6.2 Macro Snapshot
Campi: timestamp di osservazione, variabili macro, valore, fonte, timestamp di pubblicazione, timestamp di acquisizione, eventuale revisione e stato di affidabilità.

### 6.3 Market Observation
Campi: observation_id, component_id, timestamp, instrument_id, timeframe, observation_type, description, evidence, confidence, validity_status, source_references.

### 6.4 Scenario Record
Campi: scenario_id, instrument_id, creation_timestamp, horizon, direction, supporting_evidence, opposing_evidence, activation_conditions, invalidation_conditions, target_zones, probability_estimate, probability_calibration_status, status.

Le probabilità non calibrate devono essere etichettate come tali; non possono essere presentate come frequenze verificate.

### 6.5 Trade Record
Campi: trade_id, instrument_id, setup_reference, decision_timestamp, entry, stop_loss, take_profit, position_size, execution_price, commission, spread, slippage, exit_price, result_R, MFE, MAE, outcome, management_events.

### 6.6 Research Experiment
Campi: experiment_id, hypothesis, methodology, dataset_version, training_period, validation_period, out_of_sample_period, parameters, baseline, results, limitations, approval_status.

## 7. Memoria storica trasversale

La memoria non è soltanto un archivio vettoriale. Deve combinare:
1. persistenza relazionale per dati, eventi, decisioni e risultati;
2. ricerca semantica per documenti, osservazioni e conoscenze;
3. collegamenti tra concetti, strutture e situazioni storiche;
4. storico immutabile delle decisioni originali;
5. versionamento di ipotesi, forecast ed esperimenti.

Ogni elemento mantiene provenienza e temporalità. Una previsione non viene sovrascritta quando il mercato cambia: si crea una nuova versione, mantenendo la precedente e registrando la causa della revisione.

## 8. Ciclo operativo e timeframe

### 8.1 Analisi strategica
Orizzonti settimanale, giornaliero e multi-sessione. Responsabilità: regime macro, contesto storico, direzionalità potenziale, livelli superiori e scenari della settimana.

### 8.2 Analisi tattica
Orizzonti H4, H1, M30, M15 e altri timeframe giustificati. Responsabilità: aggiornamento struttura, liquidità, zone di interesse, conferme, invalidazioni e cambiamenti di scenario.

### 8.3 Analisi operativa
Orizzonti M5, M1 e tick quando necessari. Responsabilità: condizioni di ingresso, verifica setup, controlli quantitativi e gestione operazione.

L'uso dei timeframe è configurabile e deve essere validato per ciascun mercato e broker.

## 9. Separazione tra ragionamento ed esecuzione

**Ciclo di ragionamento:** analisi macro, consultazione della conoscenza, ricostruzione struttura, scenari, revisione e memoria.

**Ciclo operativo:** monitoraggio prezzi, verifica condizioni già autorizzate, controlli deterministici del rischio e gestione ordini.

L'intelligenza può proporre un aggiornamento del piano soltanto tramite una nuova proposta strutturata e validata. Non è necessario né consentito interrogare un LLM a ogni tick.

## 10. Apprendimento controllato

Sequenza richiesta:
1. registrazione dell'osservazione originale;
2. registrazione dello scenario formulato;
3. registrazione della decisione;
4. acquisizione del risultato;
5. confronto tra previsione e realtà;
6. analisi delle differenze e delle possibili cause;
7. formulazione di un'ipotesi di miglioramento;
8. test storico;
9. validazione fuori campione;
10. approvazione prima di ogni eventuale introduzione operativa.

La qualità del processo è distinta dalla qualità del risultato: una perdita non dimostra automaticamente un'analisi errata e un profitto non dimostra automaticamente un processo corretto.

## 11. Stack tecnologico e decisioni ancora aperte

La Specifica Tecnica Madre propone Python, Windows locale, MT5, PostgreSQL, pgvector, NumPy/Pandas, parser PDF/OCR, AI indipendente dal modello, dashboard web privata, test e Git.

La specifica Local Runtime propone invece SQLite, Parquet, DuckDB e runtime AI locale. La scelta corrente del progetto è provvisoriamente SQLite per stato/metadati/audit/esperimenti/forecast, Parquet per storico voluminoso e DuckDB per analisi. PostgreSQL/pgvector non sono adottati nella prima fase. Questa è una decisione di consolidamento da validare, non una cancellazione silenziosa della proposta originaria.

L'AI deve essere dietro un adapter sostituibile. L'architettura non deve dipendere permanentemente da un provider o da un modello.

## 12. Fasi e criteri di completamento

| Fase | Risultato richiesto | Criterio minimo |
|---|---|---|
| 1. Architettura | Moduli e contratti definiti | Responsabilità e dipendenze non ambigue |
| 2. Knowledge Engine | Documenti consultabili | Provenienza e qualità verificabili |
| 3. Data Engine | Dati MT5 affidabili | Timestamp, completezza e coerenza controllati |
| 4. Structure Engine | Lettura quantitativa | Rilevamenti riproducibili e versionati |
| 5. Intelligence Core | Analisi e scenari | Output tracciabili e confrontabili |
| 6. Historical Memory | Memoria persistente | Recupero e temporalità corretti |
| 7. Replay & Research | Validazione storica | Nessun look-ahead; costi e ambiguità gestiti |
| 8. Shadow Trading | Osservazione live senza ordini | Log completi e risultati verificabili |
| 9. Risk & Execution | Operatività controllata | Controlli indipendenti e riconciliazione |
| 10. Validazione finale | Eventuale valutazione live | Criteri quantitativi e autorizzazione superati |

Una fase non è completata perché il codice è stato scritto: occorrono verifiche e criteri di accettazione documentati.

## 13. Principi non negoziabili

1. Nessun accesso ai dati futuri durante simulazioni e ricerca.
2. Nessuna modifica automatica delle regole operative in produzione.
3. Nessun ordine senza autorizzazione del Risk Engine.
4. Nessuna previsione senza timestamp, orizzonte e contesto.
5. Nessuna fonte priva di provenienza quando disponibile.
6. Nessuna metodologia obbligatoria per ogni situazione.
7. Nessuna probabilità AI presentata come verificata senza calibrazione.
8. Nessuna dipendenza da un unico modello linguistico.
9. Nessuna operatività reale prima di validazione e autorizzazione.
10. Ogni decisione deve essere ricostruibile.

## 14. Questioni da risolvere prima dell'approvazione

- Allineare questa architettura con le specifiche complete dei motori 01–08.
- Chiarire il rapporto tra i due documenti sorgente che contengono Data Architecture/Local Runtime e la nota zero-cost-first.
- Definire contratti JSON, schema DB, API interne, eventi e versionamento.
- Definire feed, calendario macro, licenze, disponibilità e qualità dei dati.
- Formalizzare definizioni metodologiche e criteri quantitativi di accettazione.
- Definire risk budget, circuit breaker e gate di autorizzazione.
- Validare la scelta SQLite/Parquet/DuckDB rispetto a volumi, concorrenza, backup e query reali.

## 15. Stato documentale

Questa versione espande la Specifica Tecnica Madre e rende esplicite le sue sezioni architetturali. Non sostituisce le specifiche specialistiche e non costituisce approvazione tecnica finale. Le specifiche di ogni motore devono essere riportate integralmente nei rispettivi documenti, con input, output, regole, errori, dipendenze, dati, criteri di accettazione e fasi di implementazione.
