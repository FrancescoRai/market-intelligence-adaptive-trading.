# Roadmap vincolante di continuità e integrazione — 27 novembre 2026

## Scopo
Evitare la perdita di direzione tra chat. Questo documento è un indice operativo strategico, non una sostituzione del Registro, dei contratti o del codice. Ogni handoff successivo deve copiarne le priorità e aggiornare lo stato.

## Quattro pilastri permanenti (nessuno va dimenticato)
1. **Sistema operativo end-to-end**: acquisition/normalization, data quality & causal integrity, market state, scenarios, forecasts, deterministic risk, decision, replay, shadow/paper, persistence, outcome/learning. Priorità al wiring e alle prove, non moduli isolati.
2. **Tre indicatori TradingView di riferimento** — fonti di evidenza, mai ordini/voti autonomi:
   - Trend Surfer Pro 8.6: regime, direzione, trend quality, pullback/continuation e contesto di gestione; non un motore di entrate ripetute.
   - AMD: struttura/sequenza, accumulation-manipulation-distribution, FVG/retest e transizioni di stato.
   - Contrarian Level Strength PRO v20 FIX: livelli e strength, reazioni, sweep, ipotesi absorption, breakout/invalidation.
   Contract adapter comune: indicator/version, symbol/timeframe, observation timestamp, bar closed, state/observations, quality/availability, provenance/source hash, invalidation, conflicts. Parity Pine/Python soltanto su output osservabili e sorgenti disponibili; non inventare logiche proprietarie. Gate pre-adapter va avanzato con test/equivalence, non usato per rinviare indefinitamente.
3. **Repository di ricerca/benchmark** — sempre consultare il registry e usare pattern selettivi quando migliorano implementazioni/test: Vibe-Trading (MT5/data/research workflows); Astra Quant Agent (agent governance, risk separation, protection, lifecycle; license/crypto assumptions scrutinati); Zipline (event-driven replay, temporal integrity, costs); TradingAgents e TradingAgents-CN (orchestration/debate/workflows); Superalgos (data pipeline/mining); AI-Trader (agent collaboration, skills); Kronos (forecast research, non presumere edge); day-trader-skill (methodology workflow). Non copiare codice/assunzioni/licenze senza verifica. Mantenere un reference registry con: URL, pattern utile, target interno, rischio/limite/license, status review e commit/doc evidenza.
4. **Knowledge corpus degli 86 PDF + AI locale**: ingestion riproducibile PDF hashing, page-aware extraction/OCR, chunk con source/page/hash, extraction quality, review status; queue per scansioni/OCR e correzioni; grounded rule cards (definizione, conditions, evidence, data requirements, timeframe, invalidation, limits, dependencies, test criteria, source locator); retrieval deterministico/semantico locale con citations, versioning e cutoff. Integrazione local LLM (Ollama/Qwen/DeepSeek compatibili) per interpretazione/proposal, output JSON validato, no risk/execution authority. Non dichiarare corpus ingested finché inventario, hash, pagine, errori OCR e review coverage non sono misurati.

## Pipeline d'integrazione
MT5/provider inputs → normalized observations & quality/cutoff → indicator evidence adapters + methodology cards + macro/intermarket/news/positioning → fusion/context & conflict handling → scenario lifecycle/forecast → opportunity/decision → deterministic risk & portfolio guard → review-only shadow/paper → outcomes, replay, memory & calibration.
Indicatori e AI contribuiscono evidenze/analisi; Risk deterministico e gates sono indipendenti e fail-closed. Nessun live execution.

## Ordine di lavoro (non interrompere il filone corrente)
P0 — Repository/runtime: checkout/runtime Windows baseline, py_compile/import e test suite; audit end-to-end dei componenti già presenti, wiring CLI/offline cycle/shadow packet, identificare e risolvere blockers con test; fixture replay e smoke test. Test remoti authored ≠ executed.
P1 — Data & integrated review: evidenze/observation provenance, causal closed bars, freshness, instrument/timeframe/session policy; wired risk policy (nessun account dato inventato), stress, events, decision packet, ledger. Integrare runtime senza micro-moduli isolati.
P2 — Tre indicatori: preparare reference/output mapping, adapter contract e fixtures; evidence fusion/conflict/invalidation/staleness; implementare parity solo quando dati sorgente/output disponibili e pre-adapter gate testato. Le tre fonti devono comparire nella roadmap, nel packet e nei test, non solo nei Markdown.
P3 — PDF corpus: inventory 86 file, batch extraction/OCR, source-page chunks, hashing, ingestion queue, review and methodology rule-card extraction, retrieval integration con cited source chunks; quality metrics e test.
P4 — Local AI: Ollama 0.40.19 and Qwen2.5 7B are now installed and smoke-validated through `operational_review_cycle` on an empty synthetic market packet. Continue with source-bearing snapshot evaluation, semantic citation/rejection dataset, repeated-cycle latency/stability and deterministic fallback; LLM remains supervision only, never risk/execution. Setup: `docs/MIATS_LOCAL_AI_SETUP.md`.
P5 — Replay/shadow: decision snapshot, forecasts frozen before outcomes, scenario triggers, risk gate, paper-position lifecycle, outcome attribution/counterfactuals, audit/recovery. End-to-end test matrix.
P6 — Benchmark research: reference registry, priorità per concrete gap e implementazioni; implementare/adattare solo dopo code/license/fit review, registrare benchmark e acceptance tests.
P7 — Installation/reproducibility: Windows setup, MT5 read-only connection, config/credentials safe, offline mode, smoke tests, documentation and user-run verification. No live authorization.

## Acceptance criteria per ogni tranche
- Changes to code/config/tests, not only explanatory prose, whenever tractable.
- Tests with deterministic fixtures and causal cutoffs; clearly report NOT RUN if no local runtime.
- API/schema and downstream integration verified by source inspection and test; no claims of runtime readiness without execution.
- Register + handoff updated on same batch; link/commit identifiers.
- Every tranche tagged with pillar/workstream and next dependency.
- Stop creating standalone primitives unless they directly fix a blocker or are wired in the same workstream.
- Live order submission remains disabled.

## Handoff rule for every future chat
Start by reading this document, docs/03_REGISTER, docs/04_HANDOFF, docs/335 status, relevant architecture/contracts, and source/test call sites. Verify latest commit. Do NOT re-open settled planning as a new project or omit indicators, repositories, PDF/local AI. Pick the next concrete tranche in the ordered workstreams, perform repository changes, tests and wiring, then update the register and handoff. If missing source corpus or runtime prevents a step, implement a grounded ingestion/validation scaffold and report the exact dependency rather than pretend completion.
