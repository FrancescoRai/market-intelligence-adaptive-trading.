# A-160 — End-to-End acceptance e sprint multidisciplinari

## A. Build program non è soltanto coding
La completion richiede contemporaneamente software, dati, ricerca, experiment design, risk controls, operating procedure, review e documentazione.

## B. Sprint tracks in parallelo

### Track 1 — Broker/data reality
- Identificare XAUUSD/Nasdaq CFD symbols effettivi.
- Contract specification snapshot (tick, point, lot, sessions, swap, commission, margin).
- Broker feed limitations, data provenance e quality metrics.
- Historical data acquisition inventory, coverage e gap.
- Acceptance: instrument identity non ambigua, quality gate e PIT checks.

### Track 2 — Research library & evidence
- Inventario PDF e fonti con status acquisition/integrity/extraction/review indipendenti.
- Estrarre definizioni, regole, esempi, condizioni, invalidazioni, contesto, limiti e controevidenze.
- Ogni claim deve avere fonte/locatore, quote limitate o paraphrase, scope e confidence/verification label.
- Non convertire un claim di fonte in segnale operativo.
- Acceptance: evidence map reviewable, source lifecycle e gap register aggiornati.

### Track 3 — Methodology research
Per ogni famiglia: formal definition, inputs, timeframe, detection/interpretation rules, evidence, failure modes, overlap/conflicts, causal test plan, market transferability. Methodologies remain parallel lenses; no single method monopolizes decision output.

### Track 4 — Macro/event/intermarket
- Calendario macro point-in-time, consensus/revision and event reaction windows.
- Rate expectations, yields/real yields, dollar, equity risk, volatility, commodity linkages.
- Geopolitical/policy event source verification and impact hypotheses.
- Acceptance: event provenance/cutoff, source conflicts and freshness visible; no simplistic deterministic causal mapping.

### Track 5 — Scenario and forecast
- Scenario alternatives, conditional paths, trigger, invalidation, horizon, confidence semantics.
- Distinguish forecast probabilities from subjective scores and historical frequencies.
- Record non-forecast/abstention cases.
- Acceptance: reproducible outcome rule and horizon; immutable record.

### Track 6 — Quant research and replay
- Causal event-time feature construction and point-in-time joins.
- Train/validation/test chronological, nested tuning or walk-forward when appropriate.
- Trading cost, spread, slippage, financing, session and broker model.
- Robustness: sample size, distribution, sensitivity, regime breakdown, multiple testing and selection bias.
- Acceptance: report includes limitations and dataset lineage; test set held-out.

### Track 7 — Risk and portfolio
- Exposure across correlated instruments and strategy clusters.
- Limits for per-trade, daily, weekly, equity drawdown, concentration, exposure, event windows and consecutive losses.
- Fail-closed behavior for missing/stale/invalid input.
- Kill-switch, manual override, recovery and reconciliation.
- Acceptance: deterministic policy tests; veto cannot be bypassed by AI.

### Track 8 — Operations and execution progression
- READ-ONLY → DATA VALIDATION → RESEARCH → REPLAY → PAPER → MONITORING.
- MT5 connectivity and symbol mapping in read-only mode.
- Paper orders and fills model; reconcile state, logs, rejected orders, disconnects.
- Live remains separately disabled and requires explicit approvals, independent validation and external controls.

## C. Evidence and decision gate levels
- G0: source/data identities established.
- G1: source/data quality and PIT passed.
- G2: analysis reproducible, conflicting evidence retained.
- G3: scenario/forecast outcome rules frozen.
- G4: causal replay and held-out validation report reviewed.
- G5: risk policy and paper controls verified.
- G6: paper monitoring and reconciliation reviewed.
- G7: execution adapter independent audit and explicit authorization (not in current scope).

Failure at any gate blocks progression, not merely downgrades confidence.

## D. Deliverables per sprint
1. Implemented artifact(s) or explicit blocker.
2. Test cases and execution state.
3. Static review / readback.
4. Data/source requirements and known limitations.
5. Acceptance evidence.
6. Register/handoff update.
7. Next dependency set.

## E. Current status
This is an acceptance framework, not a claim that the tracks or gates have passed. Current repository/runtime status must be audited against these gates. Live operation remains unauthorized.
