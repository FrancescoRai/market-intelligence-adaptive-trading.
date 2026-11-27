# A335 — Stato reale del progetto e gap di completamento

Data audit: 2026-11-27
Metodo: readback statico GitHub di README, master architecture, specifica, registro, audit runtime, CLI, offline intelligence cycle, Parquet review workflow, MT5 adapter, storage, scenario monitor, forecast archive, decision memory e gate A328–A334.
Stato: audit statico parziale; non runtime certification.

## Conclusione in breve
Il repository non è vuoto e non siamo a zero: esistono fondamenta dati, primitive analitiche, pipeline di review offline, contesto, scenari candidati, thesis/outlook, learning context, lineage, retrieval PDF, memoria e gate standalone. Tuttavia, la maggior parte del lavoro è ancora prototipo/fondazione o standalone, non un bot operativo end-to-end. La frustrazione è fondata: tranche recenti hanno hardenizzato moduli singoli, mentre il wiring e la verifica del percorso operativo sono ancora il collo di bottiglia.

## Stima indicativa di completamento (non metriche testate)
| Area | Stima | Stato qualitativo |
|---|---:|---|
| Repo, governance, architettura | 85% | Ampia documentazione; documenti di stato non uniformemente aggiornati |
| Data foundation e storage | 55% | MT5 read-only, OHLC/Parquet, quality/storage, recovery da audit; runtime non verificato |
| Market structure/technical primitives | 40% | Feature, structure, regime, liquidity, sessions, MTF, detector; coverage e wiring parziali |
| Acquisition multi-market robusta | 35% | Adapter esiste; mapping, feed coverage, resilienza e live local validation da verificare |
| Macro/intermarket/news | 30% | Registri/feature e context work, ma feed freshness/cross-domain coverage non dimostrati |
| Methodology & knowledge | 35% | Contratti/rule cards/retrieval PDF presenti; corpus effettivo e valutazione insufficienti |
| Evidence/context composition | 45% | Integrated context, graph e conflict tools; integrity/quality/cutoff wiring da consolidare |
| Scenario lifecycle | 25% | Candidate generation/trigger tools; lifecycle completo e validation non dimostrati |
| Forecast archive/outcome | 35% | Frozen archive, ledger/review primitives; outcome coverage/calibration e integration gap |
| Decision/risk | 20% | Validator/gate standalone; position sizing, broker units, portfolio semantics e orchestration incomplete |
| Backtesting | 10% | Nessuna prova di framework end-to-end robusto e risultati verificati |
| Paper/shadow execution | 5% | Workflow operativo non dimostrato |
| Live execution safety | 0% live readiness | Live trading intentionally disabled; non è un obiettivo da abilitare ora |
| Local AI | 25% | Ollama adapter/contract opt-in; model/runtime integration non testata |
| Windows installation/launcher/ops | 10% | Setup operazionale completo non dimostrato |
| Test and verification | 20% | Test files numerosi ma test run, coverage e integration evidence mancanti |

Queste stime non sono una media scientifica e non equivalgono a percentuale di codice: sono una valutazione del percorso verso un sistema utilizzabile. Il completamento complessivo, come software locale paper/shadow-ready, è indicativamente 25–35%; il live-ready è sostanzialmente 0% e deve restare tale.

## Cosa già esiste (e va riutilizzato)
- MT5 adapter read-only, sync CLI e timeframe framework.
- OHLC storage/parquet review e integrated market context pipeline.
- Feature, structure, regime, sessions, liquidity, MTF, methodology primitives.
- Context/scenario/thesis review, market outlook e hypothesis reasoning.
- Global market context, cross-domain relationships, horizon coverage.
- Decision Memory, learning context compiler, forecast ledger/review primitives.
- PDF ingestion e lexical retrieval; Ollama adapter.
- Lineage manifests.
- A328–A334 gates, registri, validator e hardening.

## Bloccanti principali
1. Ambiente di test riproducibile: eseguire suite, correggere import/runtime regressions, misurare coverage.
2. Runtime pipeline: acquisizione/review/context/evidence/scenario/forecast/decision devono comporre un workflow unico.
3. Contracts/wiring: freshness, source-quality, conflict resolver, risk gate e validator devono ricevere dati reali, essere chiamati, e gli esiti consumati downstream.
4. Risk: unit semantics broker, equity/risk snapshots, stop-distance/position sizing, exposure, correlation/concentration, daily loss e fail-closed.
5. Scenario/forecast lifecycle: trigger monitor, immutable forecast, outcome linkage e review.
6. Data coverage: multi-symbol, timeframe, source freshness, broker mapping, historical gaps.
7. Backtest e paper/shadow: simulazione realistica, costi, slippage, out-of-sample e audit.
8. Macro/intermarket/news: fonti reali verificabili e point-in-time; assenza feed esplicitamente degrada readiness.
9. Knowledge corpus: processo ripetibile per 86 PDF, OCR, ingestion, citations e validation; corpus non presume presente.
10. Windows operational packaging: setup, config, launcher, health-check, diagnostics, recovery e backup.

## Piano orientato a consegnare software, non documenti
### Workstream 1 — Runtime baseline (immediato)
- Verificare install/package metadata, dependency extras, importability.
- Eseguire test locali via ambiente checkout, correggere regressioni.
- CLI health/status con dependency/data diagnostics.
- Fissare una pipeline offline repeatable e una output contract.

### Workstream 2 — Pipeline integration
- Wiring pipeline read-only: OHLC review → integrated context/evidence → quality/freshness → scenarios → outlook/frozen forecast → decision candidate → deterministic risk gate → validator → archive.
- Il gate produce blocking reasons e non solo flags; decision output viene persistito.
- Test integration e causality.

### Workstream 3 — Operational data & risk
- Robust sync, mapping symbols, closed bars, gaps, freshness.
- MT5 risk snapshots e contract specs.
- Position-sizing/risk semantics; exposure portfolio and daily controls; no order submission.

### Workstream 4 — Forecast/scenario feedback
- Monitor lifecycle e immutable snapshots.
- Outcomes per horizon e instrument; review, calibration diagnostics e reports.

### Workstream 5 — Backtest & paper/shadow
- Engine con cost assumptions configurabili, broker data, reproducible run IDs.
- Shadow observation e paper simulation, daily logs e metrics.

### Workstream 6 — Sources & knowledge
- Source registry/readiness.
- Macro/intermarket coverage e missing-source behavior.
- Corpus ingestion con citation integrity e review.

### Workstream 7 — PC Windows
- Install/validation scripts, launcher, diagnostics, backup/recovery, logs.

## Priorità di lavoro
P0: Runtime/test baseline + wiring pipeline end-to-end (read-only, fail-closed).
P1: Data quality/freshness and source coverage consumed by pipeline.
P2: Scenario/forecast archive/outcomes integrated.
P3: Risk semantics and portfolio gate integrated.
P4: Backtest and paper/shadow.
P5: Macro, knowledge and local AI coverage expansion.
P6: Windows operational packaging.
P7: Live trading readiness only as a separate, future review; disabled.

## Regole per evitare altra dispersione
- Stop alla creazione di micro-moduli standalone se non sbloccano wiring/tests.
- Ogni tranche P0/P1 deve toccare almeno due livelli: implementazione + integrazione/test.
- Tranche devono terminare con un workflow riproducibile o una blocker evidence.
- Il documento di stato serve da dashboard; aggiornare solo quando fatti nuovi, non duplicare audit.
- Non dichiarare runtime/test verified senza output test effettivo.
