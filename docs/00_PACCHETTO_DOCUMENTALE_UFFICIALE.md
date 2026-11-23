# PACCHETTO DOCUMENTALE UFFICIALE
Versione 0.3 — baseline consolidata, non ancora validata tecnicamente.

Questo file raccoglie l'indice e i requisiti comuni degli undici documenti. Non è una trascrizione parola per parola delle specifiche originali: le fonti originarie devono restare conservate e confrontate prima di dichiarare il pacchetto definitivo.

## Indice ufficiale
| ID | Documento | Ambito |
|---|---|---|
| 00 | Master Architecture | Missione, principi, architettura e vincoli |
| 01 | [Market Intelligence Engine](01_MARKET_INTELLIGENCE_ENGINE.md) | Specifica analitica: pipeline, market state, timeframe, liquidità, metodologie, scenari e contratti |
| 02 | Macro & Historical Intelligence Engine | Macro, intermarket e storia |
| 03 | Knowledge & Methodology Engine | Fonti e formalizzazione metodologica |
| 04 | Historical Intelligence & Memory Engine | Memoria e integrità temporale |
| 05 | Research, Experiment & Validation Engine | Ricerca, replay e validazione |
| 06 | Risk, Trade Management & Execution Engine | Rischio e possibile esecuzione |
| 07 | Agent Orchestration & Governance Engine | Agenti, orchestrazione e audit |
| 08 | Data Architecture, Infrastructure & Local Runtime | Persistenza e runtime locale |
| 09 | Registro decisioni e avanzamento | Stato verificabile |
| 10 | Handoff e continuità tra chat | Ripresa del lavoro |

## 01 — Market Intelligence Engine (MIE)
Acquisisce e normalizza dati; gestisce timeframe e sessioni; calcola misure e feature; identifica swing, range, trend, volatilità, livelli ed eventi strutturali; produce uno stato del mercato versionato. Ogni output riporta timestamp, strumento, timeframe, provenienza e qualità. Separare dato grezzo, feature e interpretazione.

## 02 — Macro & Historical Intelligence Engine
Organizza calendario macro, comunicazioni delle banche centrali, tassi, rendimenti reali, inflazione, valute, materie prime, indici e relazioni intermarket. Distingue attese, valori effettivi e revisioni; conserva il momento in cui l'informazione era disponibile. Le analogie storiche sono contesto, non previsioni automatiche.

## 03 — Knowledge & Methodology Engine (KME)
Ingestione controllata di documenti e fonti, provenienza, versioni, glossario, registro metodologie, definizioni operative, regole, eccezioni e invalidazioni. Conserva varianti tra autori/scuole. Una metodologia non diventa regola eseguibile finché non è formalizzata, testabile e approvata. I claim non dimostrati restano ipotesi.

## 04 — Historical Intelligence & Memory Engine (HIME)
Memoria episodica, semantica, relazionale, decisionale e dei forecast. Registra contesto, ipotesi, scenari, decisioni, motivazioni, no-trade ed esiti. Forecast immutabili e versionati: emissione, mercato, orizzonte, evento definito, condizioni, invalidazione, esito e calibrazione. Impedire contaminazione da informazioni future.

## 05 — Research, Experiment & Validation Engine (REVE)
Trasforma idee in ipotesi falsificabili; preregistra dataset, periodi, strumenti, parametri, benchmark e metriche; esegue replay; modella spread, commissioni, slippage e ambiguità intrabar; misura performance, rischio e robustezza; separa in-sample, validation e out-of-sample. Ogni esperimento produce report riproducibile e decisione motivata.

## 06 — Risk, Trade Management & Execution Engine (RTMEE)
Risk Engine deterministico, limiti di esposizione, sizing, stop, target, gestione posizioni, ordini, riconciliazione e kill switch. Può rifiutare qualsiasi proposta. Esecuzione reale disabilitata per default; richiede autorizzazione esplicita, controlli pre-trade e validazione shadow/paper. Nessun agente può bypassare i limiti.

## 07 — Agent Orchestration & Governance Engine (AOGE)
Coordina agenti specialistici con contratti input/output, attivazione event-driven, gestione errori/versioni/provenienza, registrazione dissensi, escalation e approvazioni. Nessun majority vote. L'orchestratore espone evidenze e alternative. Gli LLM non sono nel percorso critico deterministico e non vengono invocati a ogni tick.

## 08 — Data Architecture, Infrastructure & Local Runtime
Definisce architettura locale, processi, adapter, configurazioni, persistenza, logging, backup, restore, UI e packaging. Baseline provvisoria SQLite + Parquet + DuckDB; MT5 primo adapter; AI locale dietro adapter. Evitare servizi distribuiti prematuri. Segreti e dati personali fuori dal repository.

## 09 — Registro
Registro unico di decisioni, modifiche, commit, verifiche, problemi, rischi, stato dei componenti e prossime attività. Aggiornamento obbligatorio ad ogni sessione.

## 10 — Handoff
Punto di ripartenza per ogni nuova chat: obiettivo, stato, decisioni vincolanti, fonti lette, commit, lavoro completato, questioni aperte e prossima azione. Aggiornamento obbligatorio insieme al registro.

## Contratto trasversale minimo
Ogni artefatto tra moduli deve includere identificatore, schema/versione, timestamp di creazione e riferimento temporale dei dati, mercato/strumento/timeframe ove applicabile, provenienza, qualità, classificazione (osservazione/misura/interpretazione/ipotesi/forecast/decisione), contenuto, limiti e correlazione con evento/esperimento. Schemi JSON/DB definitivi ancora da progettare.

## Questioni aperte prima dell'implementazione
1. Audit puntuale delle nove fonti originali e recupero di ogni dettaglio omesso.
2. Chiarire il rapporto tra i due file sorgente che sembrano riferirsi a Data Architecture/Local Runtime.
3. Definire contratti JSON, schema DB, API interne, eventi e versionamento.
4. Specificare feed, calendario macro, licenze, disponibilità e qualità dati.
5. Definire criteri quantitativi di accettazione e protocollo shadow/paper.
6. Specificare limiti Risk Engine e condizioni di autorizzazione live.


## Regola di completezza introdotta con v0.4
Le descrizioni sintetiche sopra riportate sono soltanto l'indice dei domini e non costituiscono specifiche implementabili. Ogni documento 01–08 deve essere portato a una specifica analitica autonoma. Per ogni sezione sorgente devono essere riportati, ove presenti: missione, principi, moduli, input, campi/dati, pipeline, regole di elaborazione, stati, contratti, output, error handling, limiti, dipendenze, criteri di accettazione e fasi. I requisiti non definiti devono restare marcati come TBD. Non si devono inventare soglie, formule, parametri o comportamenti per colmare lacune.

La Master Architecture v0.4 è stata ampliata; il completamento del pacchetto specialistico è ancora in corso. Consultare Registro e Handoff per il punto di ripresa.


## Stato di dettaglio dei documenti
- `00_MASTER_ARCHITECTURE.md`: v0.4, ampliata sulla Specifica Tecnica Madre.
- `01_MARKET_INTELLIGENCE_ENGINE.md`: v0.4, specifica analitica sviluppata dalla fonte `Testo incollato (2).txt`.
- I documenti specialistici successivi devono seguire lo stesso livello di dettaglio. Le descrizioni riassuntive nella tabella iniziale restano un indice, non sostituiscono le specifiche.


## Fonte integrale originale — documenti 00–10

È stato aggiunto `docs/PACCHETTO_DOCUMENTALE_INTEGRALE_00-10.md`, contenente la trascrizione Markdown integrale del PDF sorgente `Trading note.pdf` (177 pagine), mantenuta con separatori delle pagine originali e con tutte le sezioni dei documenti 00–10. Non è un riassunto.

Il file è il riferimento di consultazione della fonte completa. I documenti specialistici separati 00–10 potranno essere creati o riallineati successivamente a partire da questa base integrale, senza sostituirla con sintesi. Le versioni ripetute o differenti presenti nel PDF sono conservate nel file integrale.


## Separazione delle fonti 00–10 — 23 novembre 2026

Oltre al pacchetto integrale `docs/PACCHETTO_DOCUMENTALE_INTEGRALE_00-10.md`, sono stati creati undici file Markdown autonomi, estratti dalle pagine originali di `Trading note.pdf`. I file conservano il testo delle rispettive pagine e i relativi marker di pagina; non sono riassunti né sostituiscono il pacchetto integrale.

| Documento | File sorgente |
|---|---|
| 00 — Master Architecture | `docs/00_MASTER_ARCHITECTURE_SOURCE.md` |
| 01 — Market Intelligence Engine | `docs/01_MARKET_INTELLIGENCE_ENGINE_SOURCE.md` |
| 02 — Macro & Historical Intelligence Engine | `docs/02_MACRO_HISTORICAL_INTELLIGENCE_ENGINE_SOURCE.md` |
| 03 — Knowledge & Methodology Engine | `docs/03_KNOWLEDGE_METHODOLOGY_ENGINE_SOURCE.md` |
| 04 — Historical Intelligence & Memory Engine | `docs/04_HISTORICAL_INTELLIGENCE_MEMORY_ENGINE_SOURCE.md` |
| 05 — Research, Experiment & Validation Engine | `docs/05_RESEARCH_EXPERIMENT_VALIDATION_ENGINE_SOURCE.md` |
| 06 — Risk, Trade Management & Execution Engine | `docs/06_RISK_TRADE_MANAGEMENT_EXECUTION_ENGINE_SOURCE.md` |
| 07 — Agent Orchestration & Governance Engine | `docs/07_AGENT_ORCHESTRATION_GOVERNANCE_ENGINE_SOURCE.md` |
| 08 — Data Architecture, Infrastructure & Local Runtime | `docs/08_DATA_ARCHITECTURE_INFRASTRUCTURE_LOCAL_RUNTIME_SOURCE.md` |
| 09 — Registro decisioni e avanzamento | `docs/09_REGISTRO_DECISIONI_AVANZAMENTO_SOURCE.md` |
| 10 — Handoff e continuità tra chat | `docs/10_HANDOFF_CONTINUITA_CHAT_SOURCE.md` |

Il Documento 00 include sia la versione estesa sia la versione ripetuta/condensata presenti nella fonte. Le pagine sono state ripartite secondo gli intervalli individuati nell'indice sorgente. Prossimo passaggio: verifica di integrità dei singoli file e confronto incrociato dei contenuti. La documentazione non è ancora dichiarata chiusa.
