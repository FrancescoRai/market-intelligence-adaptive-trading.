# 00 — MASTER ARCHITECTURE
Versione 0.3 — 23 novembre 2026  
Stato: baseline architetturale; richiede revisione puntuale contro tutte le specifiche sorgenti.

## 1. Missione
Realizzare un sistema personale di Market Intelligence & Adaptive Trading, locale e modulare, che integri dati di mercato, contesto macro, conoscenza metodologica, memoria storica, ricerca quantitativa e supporto alle decisioni. Non deve essere un semplice generatore di segnali: deve spiegare evidenze, ipotesi, scenari, condizioni, invalidazioni e risultati successivi.

Mercati iniziali: XAUUSD e Nasdaq CFD. Primo adapter previsto: MetaTrader 5 (MT5). I dati CFD dipendono dal broker; il tick volume di un CFD Nasdaq non equivale al volume centralizzato dell'intero mercato.

## 2. Vincoli non negoziabili
1. Local-first su Windows, costi minimi e approccio zero-cost-first. Nessuna API AI a pagamento obbligatoria.
2. Nessun live trading prima di validazione, shadow/paper trading e autorizzazione esplicita.
3. Risk Engine deterministico, separato dall'AI e non aggirabile.
4. Nessun agente può bypassare limiti, kill switch o controlli.
5. Nessun voto a maggioranza tra agenti: conservare evidenze, alternative, dissensi e incertezze.
6. LLM event-driven, non a ogni tick e fuori dal percorso critico deterministico.
7. Non modificare regole o parametri soltanto perché si è verificata una perdita.
8. Probabilità numeriche solo per eventi definiti, con dati sufficienti, validazione e calibrazione.
9. Separare dato osservato, misura, interpretazione, ipotesi, forecast, decisione ed esito.
10. Forecast e decisioni versionati e ricostruibili nel tempo.
11. Ogni esperimento deve poter falsificare un'ipotesi.
12. Evitare microservizi e dipendenze cloud premature.

## 3. Architettura logica
- Data Foundation / Market Data Gateway: acquisizione, normalizzazione, timestamp, provenienza e qualità.
- Market Intelligence Engine (MIE): analisi quantitativa e strutturale multi-timeframe.
- Macro & Historical Intelligence Engine: calendario, banche centrali, tassi, rendimenti reali, valute, intermarket e contesto storico.
- Knowledge & Methodology Engine (KME): fonti, definizioni, metodologie, regole formalizzate e versioni.
- Scenario & Forecast Intelligence: scenari alternativi, trigger, invalidazioni, orizzonti e confidenza.
- Historical Intelligence & Memory Engine (HIME): memoria episodica, semantica, relazionale, decisionale e forecast.
- Research, Experiment & Validation Engine (REVE): ipotesi, replay, metriche, robustezza e OOS.
- Agent Orchestration & Governance Engine (AOGE): agenti, contratti, dissenso, audit e approvazioni.
- Risk, Trade Management & Execution Engine (RTMEE): rischio, sizing, posizioni, ordini, riconciliazione e kill switch.
- Local Runtime & UI: processi locali, interfaccia, configurazione, logging e backup.

## 4. Agenti
Macro Analyst, Market Analyst, Methodology Analyst, Scenario Analyst e Research Reviewer. Ogni agente produce output strutturati con fonti, timestamp, assunzioni e limiti. L'orchestratore non trasforma il consenso in verità e non genera ordini sulla base di testo libero.

## 5. Cicli distinti
**Operativo:** acquisizione → qualità dati → feature/stato → verifica condizioni → Risk Engine → eventuale proposta/gestione.  
**Ragionamento:** evento significativo → contesto → analisi specialistica → scenari → revisione → memoria.  
**Ricerca:** ipotesi → protocollo preregistrato → replay → metriche → robustezza/OOS → decisione documentata.

## 6. Persistenza provvisoria
- SQLite: configurazioni, metadati, stato, audit, esperimenti, forecast e decisioni.
- Parquet: storico OHLC/tick e feature.
- DuckDB: interrogazione e analisi.
- PostgreSQL/pgvector non adottati inizialmente; rivalutabili solo con requisito concreto.
La scelta resta provvisoria finché non sono verificati volumi, concorrenza, backup e requisiti di ricerca.

## 7. Runtime
Ambiente primario: Windows 11 sul PC locale (Intel Core Ultra 9 275HX, RTX 5070, 32 GB RAM, SSD 1 TB). Python come linguaggio primario; MT5 primo adapter. NumPy/Pandas e Ollama sono candidati, non vincoli definitivi. Backend locale e dashboard devono essere specificati prima dell'implementazione.

## 8. Validazione
Replay cronologico senza look-ahead; costi realistici (spread, commissioni, slippage); gestione dell'ambiguità intrabar; separazione train/validation/test e OOS; robustezza per regime/sessione. Un backtest non dimostra redditività futura.

## 9. Sicurezza e governance
Default read-only/simulazione. Segreti fuori dal repository. Audit degli eventi critici. Limiti di rischio deterministici e kill switch. Nessuna esecuzione live attivata da un output LLM.

## 10. Stato
Il progetto è nella fase di consolidamento documentale. Prima del codice occorre confrontare le fonti originarie, risolvere conflitti, fissare contratti e schemi, definire criteri di accettazione e approvare il piano di implementazione. Le fonti originali devono essere preservate; questo documento non le sostituisce senza approvazione.
