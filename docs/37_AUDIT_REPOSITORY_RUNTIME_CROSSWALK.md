# 37 — Audit repository: documentazione ↔ runtime ↔ test

Data: 2026-11-23  
Stato: **AUDIT IN CORSO — tranche 1, inventario statico**  
Branch esaminato: `main`  
Tree SHA esaminato: `6bc23b63aef5134ad1efb7a9d63d6cbcecea97be`

## 1. Scopo e metodo

Questo documento registra il confronto iniziale tra struttura reale della repository, moduli Python, test presenti e vincoli documentali. Non è una certificazione funzionale né un audit completo di ogni requisito.

Metodo applicato:
- lettura dell'albero GitHub del branch `main`;
- lettura statica dei 17 moduli in `src/market_intelligence/`;
- lettura statica dei 13 file di test presenti;
- confronto mirato con README, docs/11, docs/14, docs/17, docs/18, docs/25, docs/31, docs/33 e Registro/Handoff;
- nessun import, test, replay, backtest, CI/Actions o accesso al terminale broker.

## 2. Inventario runtime rilevato

Sono presenti 17 moduli Python applicativi:

| Modulo | Responsabilità osservabile | Stato rispetto alla visione |
|---|---|---|
| `cli.py` | CLI status, MT5 check, sync OHLC, analyze features, analyze MTF | Orchestrazione locale iniziale; non è orchestratore end-to-end |
| `settings.py` | Percorsi e configurazione runtime | Fondazione |
| `mt5_adapter.py` | Connessione MT5 e download barre chiuse | Adapter dati read-only, non adapter metodologico |
| `quality.py` | Validazione OHLC/provenance minima | Fondazione |
| `storage.py` | SQLite: strumenti, sync, cursori, snapshot Market State | Storage operativo iniziale; non Evidence Registry |
| `features.py` | Feature quantitative OHLC | Primitive quantitative limitate |
| `structure.py` | Swing e structure breaks | Primitive causali iniziali |
| `liquidity.py` | Previous-period levels, swing pools e stati | Primitive/reference parziali; non Reference Registry completo |
| `sessions.py` | Session levels timezone-aware | Primitive sessionali |
| `regime.py` | Regime euristico | Label provvisorie, non regime calibrato |
| `market_state.py` | Snapshot versionato | Stato iniziale, direction/session UNKNOWN |
| `multi_timeframe.py` | Contesto MTF point-in-time | Contesto descrittivo, non Scenario Engine |
| `fvg.py` | Geometria FVG base | Isolato dalla CLI e dal Market State |
| `ipda.py` | Classificazione IRL/ERL rispetto a dealing range esplicito | Isolato dalla pipeline |
| `methodology.py` | Ontologia e contratti di metodologia | Seed UNMAPPED; non Router adattivo |
| `knowledge.py` | Record documentali/evidenze minimi | Non Knowledge Acquisition/Retrieval completo |
| `pdf_registry.py` | Hash e metadati PDF | Non ingestione, OCR, estrazione o review semantica |

## 3. Inventario test rilevato

Sono presenti 13 file e 61 funzioni `test_*` (conteggio statico dei nomi, non esecuzione):

- `test_features.py`: 4
- `test_fvg.py`: 6
- `test_ipda.py`: 3
- `test_liquidity.py`: 4
- `test_liquidity_states.py`: 6
- `test_market_state.py`: 3
- `test_methodology.py`: 4
- `test_multi_timeframe.py`: 4
- `test_pdf_registry.py`: 3
- `test_quality.py`: 12
- `test_regime.py`: 2
- `test_sessions.py`: 7
- `test_structure.py`: 3

La mappatura normativa resta quella di docs/18 §12: i test coprono solo una parte dei 97 casi descritti. La presenza di test non significa che siano stati eseguiti o che la logica sia validata su Pine/replay.

## 4. Disallineamenti e rilievi statici da approfondire

### A-001 — Import mancante potenziale nella CLI

In `cli.py`, il ramo `--sessions-config` usa `Path(args.sessions_config)`, ma nel modulo non risulta un import di `Path`. Il problema è circoscritto al percorso di esecuzione dell'opzione; non è stato eseguito per rispettare il divieto di test/import. Classificazione: **POTENZIALE DIFETTO STATICO, da confermare in una correzione mirata**.

### A-002 — Livelli sessionali non inclusi nello snapshot Market State

La CLI costruisce `all_reference_levels` concatenando previous-period levels e session levels, ma il valore non viene consumato successivamente. `build_market_state()` riceve `previous_levels`, mentre session levels sono scritti separatamente. Occorre decidere in base al contratto se lo snapshot deve includere entrambi, preservando tipo e provenienza, oppure se la separazione è intenzionale. Classificazione: **DISALLINEAMENTO DI FLUSSO DA RISOLVERE**.

### A-003 — FVG e IPDA non integrati

`fvg.py` e `ipda.py` sono presenti e hanno test dedicati, ma non risultano invocati dai comandi CLI né incorporati nel Market State. Il loro stato è primitive candidate isolate, non funzionalità end-to-end.

### A-004 — Market State deliberatamente incompleto

Lo snapshot conserva regime euristico, OHLC, feature, swing, struttura e livelli/liquidity. Direction e session restano UNKNOWN; interpretations e scenarios sono liste vuote. Non è quindi lo Scenario Intelligence richiesto dai documenti 11, 14 e 17.

### A-005 — Storage non equivale a Evidence Registry

SQLite contiene strumenti, sync runs/cursors e snapshot Market State. Non è ancora presente il modello condiviso richiesto per evidence atomiche, epistemic class, source registry, event identity, parent/dependency graph, supersedes/corrects, correlation group, lifecycle, immutable configuration snapshot e PIT dependency closure.

### A-006 — Knowledge/PDF registry è solo una base

I moduli esistenti non realizzano il flusso docs/31: acquisizione controllata, estrazione per pagina, OCR/figure, review umana, knowledge records versionati, retrieval ibrido, graph e collegamento alle evidenze operative. Il censimento degli 86 PDF non equivale ad assimilazione.

### A-007 — Assenza dei motori macro/intermarket/news/forecast

Nell'albero runtime attuale non risultano moduli dedicati a macro release/event calendar, geopolitica/news con revisioni, intermarket snapshots, positioning/COT/options, historical analogs, scenario engine, forecast ledger, research/calibration, briefing/alerts o adaptive methodology router. Sono requisiti documentali, non componenti implementati.

### A-008 — Risk ed execution engine non presenti nel runtime

La specifica richiede Risk Engine deterministico, indipendente dall'AI, con default no-trade e kill switch. Nell'albero runtime esaminato non risultano moduli risk, sizing, order/execution o portfolio exposure. L'assenza è coerente con il perimetro read-only iniziale; non va colmata introducendo trading live prematuramente.

## 5. Gate metodologico: nessun adapter Pine autorizzato

Docs/17 §32.4 dichiara il gate pre-adapter NON CHIUSO e vieta modifiche runtime/adapter fino alla review complessiva. Docs/18 §12 conferma copertura test parziale e non eseguita.

Di conseguenza non si implementano ora:
- adapter TrendSurfer, AMD o Contrarian;
- BPR pairing/lifecycle;
- sweep qualification specifiche dei tre Pine;
- order block/rejection/acceptance metodologici;
- trend/momentum parity (EMA/RSI/Stochastic/MACD/SuperTrend/VIDYA/Butterworth);
- volume/ATR registry metodologici.

La priorità è completare audit, chiudere decisioni e definire contratti condivisi prima di autorizzare questi moduli.

## 6. Backlog di audit e realizzazione — ordine proposto, subordinato ai gate

1. **Audit qualità Data Foundation**: MT5, OHLC quality, timestamp/availability, gap recovery, storage atomico, cursor, simbolo/broker/session metadata.
2. **Audit pipeline MIE esistente**: features, swings, structure, liquidity, sessions, regime, Market State e MTF; ricostruire dipendenze e flussi reali.
3. **Risoluzione A-001/A-002**: solo dopo conferma del contesto e aggiornamento dei test deterministici; nessuna esecuzione test in questa fase.
4. **Contratti canonici**: Source Registry, Evidence Registry, event identity, epistemic class, provenance, dependency/correlation graph, PIT closure e lifecycle.
5. **Market Reference Registry**: livelli, zone, range, VWAP/Profile e riferimenti istituzionali con feed, venue, sessione, unità e available_at.
6. **Knowledge Acquisition**: Source Registry e pipeline di ingestione/review del corpus.
7. **Macro/news/geopolitical/intermarket/positioning**: specifiche e capability data-first; nessuna inferenza senza feed disponibile.
8. **Scenario Engine e Forecast Ledger**: solo dopo Evidence Registry e snapshot point-in-time affidabili.
9. **Review complessiva docs/13–17 e gate pre-adapter**.
10. **Adapter metodologici e integrazione** solo dopo approvazione formale del gate.

## 7. Regole di qualità per ogni modifica futura

Ogni cambiamento deve:
- risolvere un requisito o un difetto tracciato, non aggiungere codice per volume;
- indicare input, output, unità, timezone, source/feed, origin_time, observed_at e available_at ove applicabili;
- distinguere OBSERVED, SOURCE_CLAIM, DERIVED, ESTIMATED, INFERRED, HYPOTHESIS, NARRATIVE e UNKNOWN;
- preservare lineage, dipendenze e correlation groups; evitare double counting;
- gestire missing/stale/ambiguous come stati espliciti, mai come valori inventati;
- essere deterministico dove richiesto e indipendente dall'AI per risk/safety-critical;
- avere test deterministici scritti e mappati, ma non eseguiti finché resta il vincolo;
- aggiornare README, Registro e Handoff quando cambia lo stato reale;
- non dichiarare validazione empirica, parity Pine, edge o prontezza live senza prove.

## 8. Limiti di questa tranche

- Audit statico dell'albero runtime e dei test, non review completa riga-per-riga di tutti i moduli e documenti.
- Non sono stati eseguiti import, test, lint, replay, backtest, GitHub Actions/CI o operazioni MT5.
- Nessuna modifica ai moduli runtime.
- Gate pre-adapter docs/17 §32.4: **NON CHIUSO**.
- Stato complessivo: **AUDIT IN CORSO**.
