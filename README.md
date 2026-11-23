# Market Intelligence & Adaptive Trading

Repository privato per il sistema personale di Market Intelligence & Adaptive Trading.

**Repository:** `FrancescoRai/market-intelligence-adaptive-trading.`  
**Branch:** `main`  
**Fase:** implementazione Data Foundation v0.1.0 — acquisizione MT5 read-only.

## Lettura obbligatoria a ogni nuova chat
1. [Master Architecture](docs/00_MASTER_ARCHITECTURE.md)
2. [Pacchetto documentale ufficiale](docs/00_PACCHETTO_DOCUMENTALE_UFFICIALE.md)
3. [Prompt Master di sviluppo](docs/01_PROMPT_MASTER_SVILUPPO.md)
4. [Specifica completa](docs/02_SPECIFICA_COMPLETA_DEL_SISTEMA.md)
5. [Registro di avanzamento](docs/03_REGISTRO_AVANZAMENTO.md)
6. [Handoff nuove chat](docs/04_HANDOFF_NUOVE_CHAT.md)

## Regole Git
- Commit diretti su `main`.
- Nessuna PR, branch di lavoro, merge request, GitHub Actions o workflow CI.
- Ogni sessione aggiorna obbligatoriamente Registro e Handoff.
- Non dichiarare completato/testato ciò che non è stato realmente verificato.

## Perimetro iniziale
XAUUSD e Nasdaq CFD; MT5 primo adapter; ambiente Windows locale; approccio zero-cost-first. Nessun live trading senza validazione e autorizzazione esplicita. Il Risk Engine deve essere deterministico e indipendente dall'AI.

## Struttura prevista
- `docs/`: documenti e governance.
- `src/`: codice applicativo Python in sviluppo, con Data Foundation MT5 read-only v0.1.0.
- `config/`: configurazioni non segrete.
- `tests/`: test locali, da eseguire manualmente senza CI.
- `data/`: dati operativi locali, esclusi dal versionamento.

Non inserire token, password, credenziali, dati personali o database operativi.


## Knowledge & Methodology Engine
- Specifica: [Knowledge & Methodology Engine](docs/05_KNOWLEDGE_METHODOLOGY_ENGINE.md).
- Contratti iniziali: `knowledge.py`; prima lente IPDA IRL/ERL: `ipda.py`.
- Corpus Library censito: 86 PDF pertinenti al trading; non ancora importati/studiati integralmente dal runtime locale.

## Blueprint operativo
- [Blueprint operativo — Market Intelligence e integrazione dei tre indicatori](docs/11_BLUEPRINT_OPERATIVO_MARKET_INTELLIGENCE.md). Questo documento definisce il ruolo di TrendSurfer Pro, AMD e Contrarian Level Strength PRO nel sistema complessivo, la pipeline comune, le regole anti-overtrading e il piano d'implementazione. Consultarlo prima di aggiungere nuovi detector o adapter.

## Cross-methodology intelligence
The Knowledge & Methodology Engine is designed to process all concepts, rules, methods and case studies found in the complete trading corpus—not only IPDA. The initial cross-domain ontology is in `src/market_intelligence/methodology.py`; unverified seed concepts remain UNMAPPED until grounded in source evidence. See `docs/05_KNOWLEDGE_METHODOLOGY_ENGINE.md`.


## Tracciabilità sorgenti Pine
- [Matrice di tracciabilità dei tre Pine Script](docs/13_MATRICE_TRACCIABILITA_PINE.md). Inventario iniziale parziale dei tre sorgenti, delle primitive condivise e dei gap; completare l'analisi funzione per funzione prima degli adapter.


## Operating Intelligence e Macro Surveillance
- [Specifica Operating Intelligence, Macro Research e Market Surveillance](docs/14_OPERATING_INTELLIGENCE_MACRO_SURVEILLANCE.md): briefing mattutini/settimanali, sorveglianza intraday, macro/news/geopolitica, previsioni condizionate degli eventi economici e Forecast Ledger.


## Analisi dettagliata indicatori
- [Analisi dettagliata Contrarian Level Strength PRO v20 FIX](docs/15_ANALISI_DETTAGLIATA_CONTRARIAN.md) — prima scomposizione statica, ancora da verificare numericamente e completare.

- [Analisi dettagliata TrendSurfer Pro 8.6](docs/16_ANALISI_DETTAGLIATA_TRENDSURFER.md) — audit statico esteso (Master Trend, BF/VIDYA/KCandle, Sweep, BPR, sessioni/rejection, TP, Trade Manager, Order Blocks, Entry Router, alert, timezone e inventario 268 input; rilievi TS-G01…TS-G106). Il mapping puntuale input→call-site e la revisione finale incrociata restano aperti.


## Contratto integrato della Market Intelligence
- [Contratto di integrazione della Market Intelligence](docs/17_CONTRATTO_INTEGRAZIONE_MARKET_INTELLIGENCE.md): collega il ruolo operativo dei tre sorgenti Pine alla sorveglianza macro/intermarket, ricerca internet, social sentiment, Scenario Intelligence, Forecast Ledger e Adaptive Methodology Router. Specifica target, non funzionalità già implementate.


### Stato audit TrendSurfer — 23 novembre 2026

Audit statico del sorgente esteso fino ai rilievi TS-G106. Coperti Master Trend, linee/rejection/first-touch, Best MT Hour, Butterworth, VIDYA, KCandle, Order Blocks, BPR, Sweep, sessioni, TP, Trade Manager, Entry Router, alert e input. Restano inventario/call-site residui e revisione incrociata finale. Il contratto end-to-end, incluso macro/news/web/social sentiment e Router adattivo, è in [docs/17](docs/17_CONTRATTO_INTEGRAZIONE_MARKET_INTELLIGENCE.md). Nessun runtime/test/CI/backtest o ordine è stato eseguito.


Audit TrendSurfer aggiornato: rilievi TS-G01…TS-G106; completati Order Blocks, BPR In/Out ed Entry Router. Restano inventario/call-site residuali e revisione incrociata finale prima di qualsiasi adapter/runtime.


Audit TrendSurfer aggiornato: rilievi TS-G01…TS-G110; aggiunti Master Trend state/trigger/rejection, Butterworth, VIDYA, KCandle, Order Blocks e maschere effettive dei Master Filters. Restano inventario dei call-site/input residuali e revisione incrociata dei tre Pine prima degli adapter.


Audit TrendSurfer aggiornato fino a TS-G114. Aggiunta matrice comparativa filter mask per detector/alert/Trade Manager e separazione architetturale tra raw observation, detector event, filter assessment, opportunity, alert e paper simulation. Restano call-site/input residuali e revisione incrociata finale.
