# 18 — Piano di test causali cross-source

Versione: 0.1  
Data: 2026-11-23  
Stato: **SPECIFICA TEST — non eseguiti**  
Dipendenze: docs/13, docs/15, docs/16, docs/17 §22–32

## 1. Scopo e vincoli

Questo documento trasforma i rilievi dei tre sorgenti in casi deterministici riproducibili. Non implementa detector o adapter e non certifica la redditività delle metodologie.

Vincoli:
- I test possono essere scritti ma non eseguiti per il vincolo operativo corrente.
- Nessun test deve richiedere GitHub Actions/CI.
- Nessun test deve inviare ordini, webhook o notifiche esterne.
- I casi storici devono rispettare origin_time, observed_at e available_at; nessun evento può essere retrodatato.
- Un OHLC bar non fornisce la sequenza intrabar. Se due livelli sono toccati nella stessa barra e l'ordine è determinante, l'esito deve essere ambiguous/unknown senza dati granulari.
- Ogni test deve dichiarare formula_version, feed, timeframe, configurazione e aspettativa.

## 2. Convenzioni fixture

- Timestamp UTC; per MT5 il timestamp della candela rappresenta il suo open.
- Le barre sono ordinate e non duplicate.
- Le condizioni close-confirmed diventano osservabili al successivo bar open, salvo contratto differente esplicito.
- Le condizioni realtime intrabar sono rappresentate come provisional e non sostituiscono l'evento confirmed.
- I valori ATR nei test sono input controllati: non calcolare implicitamente ATR RMA e ATR SMA con la stessa colonna.
- Ogni fixture deve indicare OHLC, feed volume type (se usato), timeframe, session/timezone e reference IDs.

## 3. FVG base, varianti e causalità

| Test ID | Fixture / condizione | Risultato atteso |
|---|---|---|
| FVG-001 | Prima candela high=100; terza candela low=101 | FVG bullish geometrico, bounds [100,101] |
| FVG-002 | Prima candela low=100; terza candela high=99 | FVG bearish geometrico, bounds [99,100] |
| FVG-003 | Terza low = prima high esattamente | Nessun gap: confronto stretto, non inclusivo |
| FVG-004 | Terza high = prima low esattamente | Nessun gap bearish |
| FVG-005 | Gap geometrico valido; middle close non sopra first high | FVG base sì; TrendSurfer BPR-source bullish no |
| FVG-006 | Gap geometrico valido; middle close sopra first high | FVG base e TrendSurfer BPR-source bullish sì |
| FVG-007 | Gap > ATR×threshold | AMD predicate passa se anche manipulation/range/EMA context sono validi |
| FVG-008 | Gap = ATR×threshold | AMD predicate non passa perché la condizione sorgente è strettamente maggiore |
| FVG-009 | Terza candela non ancora chiusa | Stato provisional; non pubblicare come FVG confirmed |
| FVG-010 | Terza candela chiusa, barra successiva non ancora iniziata | Detector Python attuale non anticipa available_at; evento diventa disponibile al successivo bar open |
| FVG-011 | Stesse tre candele ma ATR variant RMA vs SMA | Conservare due risultati separati; nessuna equivalenza implicita |
| FVG-012 | Timestamp duplicato, OHLC invalidi o high<low | Input rifiutato, non correggere silenziosamente |

## 4. BPR pairing e lifecycle

| Test ID | Fixture / condizione | Risultato atteso |
|---|---|---|
| BPR-001 | Due FVG sorgente con intersezione secondo una delle relazioni geometriche legacy | BPR generata con entrambi i source_fvg_ids |
| BPR-002 | Due FVG sorgente della stessa direzione e intersezione valida | Variante legacy TrendSurfer può generare BPR; non aggiungere controllo opposite-type silenzioso |
| BPR-003 | Due FVG sorgente di direzione opposta e intersezione valida | BPR generata se la relazione geometrica è soddisfatta |
| BPR-004 | Un nuovo FVG interseca due candidati precedenti | Due BPR distinte, entrambe collegate al nuovo FVG; non contare due evidenze indipendenti |
| BPR-005 | Un FVG sorgente già usato in una BPR resta non mitigato | Può essere riutilizzato dal pairing legacy; source identity resta unica |
| BPR-006 | Mitigation wick/close/touch su confine esatto | Verificare la semantica stretta e il threshold percentuale per ciascun tipo |
| BPR-007 | BPR resa invisibile dal filtro EMA ma ancora in array attivo | Display=false, active_validity=true; può qualificare il Master Filter se configurato |
| BPR-008 | BPR mitigata e box congelata | Zona non più attiva anche se resta visibile |
| BPR-009 | HTF bar ancora aperta | Stato provisional; non fissare confirmed_at prima del close HTF |
| BPR-010 | FVG source pool oltre età ma non mitigato | Legacy non ha expiry temporale esplicito; non introdurre expiry senza nuova policy/versione |

## 5. Liquidity, pivot e sweep

| Test ID | Fixture / condizione | Risultato atteso |
|---|---|---|
| SWP-001 | Pivot high origin su barra t, right bars=5 | Livello origin_time=t; available_at soltanto dopo conferma delle 5 barre destre |
| SWP-002 | High > swing high e close < livello sulla stessa barra | TrendSurfer same_bar_wick_reclaim bearish |
| SWP-003 | Low < swing low e close > livello sulla stessa barra | TrendSurfer same_bar_wick_reclaim bullish |
| SWP-004 | Close precedente oltre swing; close corrente rientra, senza wick oltre livello corrente | delayed_close_reentry sì; same_bar_wick_reclaim no |
| SWP-005 | CLS level=100, ATR=2, sweepATR=0.05, high=100.10 | Sweep bearish no se la regola richiede strettamente >100.10 |
| SWP-006 | Stesso caso con high=100.11 e close<100 | CLS sweep bearish sì |
| SWP-007 | Due livelli CLS equidistanti dal close | Prevale il primo slot nell'ordine sorgente; salvare tie-break e config snapshot |
| SWP-008 | Due profili simbolo matchano per substring | Primo profilo vince nella replica legacy; il mapping canonico MIE deve segnalare collisione |
| SWP-009 | Pattern sweep TrendSurfer vero ma un filtro locale/global fallisce | Raw pattern resta osservabile; lastSweepBar non si aggiorna |
| SWP-010 | Sweep qualificato TrendSurfer a t; altro detector a t+N | Sweep Master passa solo entro finestra configurata e deriva da sweep qualificato |
| SWP-011 | AMD accumulation range; prima escursione high>accHigh | Manipulation high attivata, lato low bloccato per quel range |
| SWP-012 | AMD accumulation range; prima escursione low<accLow | Manipulation low attivata, lato high bloccato |
| SWP-013 | AMD manipulation breach senza close reclaim stessa barra | Manipulation può attivarsi; non richiede same-bar reclaim |
| SWP-014 | Sweep CLS e TrendSurfer sullo stesso OHLC ma reference IDs differenti | Due methodology events collegati; raw bar interaction non duplicata |
| SWP-015 | Stesso reference/bar/pattern riprocessato | Event identity/dedup key stabile e idempotente |

## 6. Reference Registry, Range e Order Block

| Test ID | Fixture / condizione | Risultato atteso |
|---|---|---|
| REF-001 | PointLevel manuale configurato | ID include instrument/profile/slot/config version; available_at è attivazione config |
| REF-002 | Nearest CLS cambia da un livello a un altro | Nuovo selection snapshot; stato del livello precedente non trasferito al nuovo |
| REF-003 | AMD rolling range continua a qualificarsi su nuova barra | Bounds/update sequence cambiano; range non è trattato come statico |
| REF-004 | AMD range termina e primo lato viene manipolato | Range state passa alla fase manipulation; boundary IDs restano collegati |
| REF-005 | OB impulso con std_change=0 o na | Feature unavailable; nessun impulso sintetico |
| REF-006 | OB bullish lookback con candela dal low minimo non bearish | La selezione legacy sceglie comunque quel low; non sostituire con last opposing candle |
| REF-007 | OB zona disegnata sulla base candle ma impulso sulla barra successiva | origin_time base candle; available_at barra impulso |
| REF-008 | OB close non supera il bordo lontano ma wick sì | Zona resta attiva |
| REF-009 | OB close supera il bordo lontano | Zona mitigated/inactive |
| REF-010 | OB age = max_age | Non scade se il sorgente usa age > max_age |
| REF-011 | OB age = max_age+1 | Zona expired |
| REF-012 | OB bull e bear si sovrappongono | Overlap legacy same-direction only; cross-direction può coesistere |
| REF-013 | OB wick endpoint dentro zona + body threshold | Rejection candidata se gli altri gate passano |
| REF-014 | OB wick attraversa completamente il bordo lontano | Rejection legacy non passa per endpoint-inside |
| REF-015 | Due zone OB generano rejection nella stessa barra | Conservare entrambi gli zone IDs prima di qualsiasi aggregazione |

## 7. Trend e Momentum

| Test ID | Fixture / condizione | Risultato atteso |
|---|---|---|
| TRM-001 | EMA stessa formula/source/period/TF su due consumer | Calcolo condivisibile; filter assessments restano distinti |
| TRM-002 | EMA period uguale ma timeframe o source differenti | Feature IDs distinti |
| TRM-003 | ATR RMA e ATR SMA sullo stesso TR | Output separati e non intercambiabili |
| TRM-004 | Master Trend table e trigger usano gli stessi EMA/RSI | Dependency graph comune; non contarli come conferme indipendenti |
| TRM-005 | Stochastic 10/3/3 e 14/3/3 | Due feature instances distinte |
| TRM-006 | MACD price pivot e histogram pivot confermati dopo right bars | Divergence available_at sulla barra di conferma, non sul pivot origin |
| TRM-007 | SuperTrend line non disponibile | Stato unknown, non pass implicito nel MIE |
| TRM-008 | Butterworth IIR ricorsivo | Confronto coefficienti/seed/output; non sostituire con EMA |
| TRM-009 | VIDYA prima del primo trend flip | Volume accumulator not_initialized/unknown, non zero |
| TRM-010 | AMD EMA750 gate | È filter assessment AMD, non trend event autonomo |
| TRM-011 | CLS SuperTrend blockAgainstST=false | SuperTrend influenza contesto/score, non blocca la raw decision |
| TRM-012 | HTF candle ancora aperta | Provisional separato da HTF confirmed |

## 8. Rejection e Acceptance

| Test ID | Fixture / condizione | Risultato atteso |
|---|---|---|
| RJA-001 | High supera point level e close termina sotto | CLS rejectUp; non richiede soglia wick minima |
| RJA-002 | Stessa geometria con superamento oltre soglia ATR | Rejection e sweep possono coesistere; correlation group condiviso |
| RJA-003 | Close precedente oltre livello, close corrente rientra | Fake break/delayed reentry; non richiede wick breach corrente |
| RJA-004 | AMD range boundary breach senza same-bar reclaim | Manipulation event, non rejection |
| RJA-005 | AMD pending FVG toccato per overlap OHLC | pending touched; non è rejection e non è fill osservato |
| RJA-006 | TrendSurfer line wick cross con open/close dal lato corretto | Line rejection se filter mask e expiry passano |
| RJA-007 | Solo range OHLC interseca una MT line | First touch, non rejection |
| RJA-008 | Session external close break, poi wick retest/body hold | Break e retest collegati; event disponibile al tempo del retest |
| RJA-009 | Session midline wick cross/body hold senza break esterno | Midline rejection indipendente |
| RJA-010 | Una sola close oltre un livello | close_break, non acceptance confirmed |
| RJA-011 | Break + retest + body hold | break_retest_hold candidate; acceptance solo se la policy MIE esplicita è soddisfatta |
| RJA-012 | Più reference/zone intersecati sulla stessa barra | Eventi per reference ID separati, correlation group comune se condividono raw bar |

## 9. Volatilità, sessioni e volume

| Test ID | Fixture / condizione | Risultato atteso |
|---|---|---|
| VSV-001 | Stessa serie TR, ATR RMA vs ATR SMA | Valori separati e formula metadata distinto |
| VSV-002 | Volatility Score con timeframe diversi | Periodo ATR MA adattato secondo la regola sorgente; formula/versione salvata |
| VSV-003 | ATR Mode bullish | Gate close<=upper band; non richiedere simmetricamente close>=lower band |
| VSV-004 | Session Europe/Rome attraverso DST spring-forward | Conversione IANA coerente; orario locale inesistente gestito secondo policy dichiarata |
| VSV-005 | Session Europe/Rome attraverso DST fall-back | Ora ambigua gestita esplicitamente, mai scelta silenziosa |
| VSV-006 | Session overnight 22:00–06:00 | Session date assegnata alla data di inizio |
| VSV-007 | Finestre sessionali sovrapposte | Eligibility multi-label; attribution priority separata se richiesta |
| VSV-008 | Tutti i time filters TrendSurfer OFF | Nessun time restriction secondo semantica legacy |
| VSV-009 | AMD TF1/TF2 overlap | Eligibility OR; session attribution TF1-first secondo sorgente |
| VSV-010 | Volume type=tick_volume | Feature marcata tick volume, non exchange volume |
| VSV-011 | Volume missing/zero o SMA non valida | Canonical feature unknown/unavailable; fallback legacy registrato separatamente |
| VSV-012 | Close a metà range candela nel CLS proxy | Buy/sell pressure proxy simmetrica secondo formula OHLC; non aggressor delta |
| VSV-013 | Candela close>=open per VIDYA | Volume assegnato al candle-up bucket, non buyer aggressor |
| VSV-014 | AMD detector | Nessun volume gate inventato |

## 10. Event graph, provenance e idempotenza

| Test ID | Fixture / condizione | Risultato atteso |
|---|---|---|
| EVT-001 | Un raw bar interaction interpretato da due adapter | Un raw_observation_id, due methodology event IDs collegati |
| EVT-002 | Più BPR dipendono dallo stesso FVG | source_fvg_ids condivisi e correlation group; niente doppio conteggio |
| EVT-003 | Sweep Master deriva da sweep qualificato | Context state collegato al qualified_sweep, non nuovo raw event |
| EVT-004 | Alert duplicato su due canali | Stesso event_id e idempotency key; due delivery records |
| EVT-005 | Config cambia dopo una previsione | Snapshot storico immutato; nessuna riscrittura retroattiva |
| EVT-006 | Evento provisional viene invalidato prima del close | Stato/revision event esplicito; nessun forecast confirmed retroattivo |
| EVT-007 | Reprocessing dello stesso dataset | Identità evento deterministica e nessuna duplicazione |

## 11. Ordine di realizzazione dei test

1. Data/time invariants e feature availability.
2. FVG base e varianti predicate.
3. Point/range/zone references e interazioni raw.
4. Sweep e manipulation adapters.
5. BPR pairing/lifecycle e AMD pending lifecycle.
6. Trend/momentum feature parity.
7. Rejection/acceptance pattern adapters.
8. Volatility/session/volume feed quality.
9. Event graph, correlation groups e idempotenza.
10. Replay cross-timeframe e scenario/forecast ledger.

I test di parity Pine richiedono una fonte Pine canonica e/o fixture TradingView di riferimento. Finché non disponibili, gli expected result derivati dal PDF restano specifiche statiche, non risultati validati.

## 12. Mappatura piano → test repository (checkpoint 23 novembre 2026)

Questa mappatura fotografa i test già presenti e quelli aggiunti in questa milestone. **Non significa che i 97 casi siano tutti implementati**: i casi che richiedono adapter Pine, lifecycle non presenti, feed granulari o event graph restano bloccati/in specifica.

| Test ID piano | Test automatico presente | Stato copertura |
|---|---|---|
| FVG-001 | `tests/test_fvg.py::test_detects_bullish_fvg_only_after_third_candle_closes` | Coperto: geometria bullish e available_at |
| FVG-002 | `tests/test_fvg.py::test_detects_bearish_fvg` | Coperto: geometria bearish |
| FVG-003 / FVG-004 | `tests/test_fvg.py::test_touching_gap_boundaries_do_not_form_fvg` | Coperto: uguaglianza esclusa in entrambe le direzioni |
| FVG-009 | `tests/test_fvg.py::test_does_not_publish_unconfirmed_last_pattern` | Coperto per assenza della barra successiva; non simula realtime intrabar |
| FVG-010 | `tests/test_fvg.py::test_detects_bullish_fvg_only_after_third_candle_closes` | Coperto: pubblicazione al timestamp della barra successiva |
| FVG-012 | `tests/test_fvg.py::test_rejects_duplicate_timestamps`; `::test_rejects_invalid_ohlc_extremes` | Parziale: duplicati e high<low; non tutte le classi di input invalido |
| SWP-001 | `tests/test_features.py::test_swing_high_is_only_emitted_after_right_side_confirmation` | Parziale: pivot confermato causalmente; fixture usa right_bars=2, non parity Pine |
| REF-001…004 | `tests/test_liquidity.py`, `tests/test_liquidity_states.py` | Parziale: previous-period levels, pool equal-high e state tracker; non esiste ancora Reference Registry completo |
| VSV-004 | `tests/test_sessions.py::test_europe_rome_session_tracks_dst_offset_change` | Parziale: verifica cambio offset IANA pre/post spring-forward; non definisce policy per orari locali inesistenti |
| VSV-005 | `tests/test_sessions.py::test_europe_rome_fall_back_repeated_hour_is_aggregated_by_local_session` | Coperto per aggregazione delle due occorrenze dell'ora ripetuta; policy di disambiguazione più generale resta da specificare |
| VSV-006 | `tests/test_sessions.py::test_overnight_session_assigns_after_midnight_bars_to_start_date` | Coperto: session date overnight |
| VSV-007 | `tests/test_sessions.py::test_overlapping_sessions_keep_independent_session_attribution` | Coperto: finestre sovrapposte con attribution indipendente |

Altri test esistenti coprono input OHLC, warm-up feature, timestamp duplicati, livelli precedenti, pool swing, stati TESTED/SWEPT/BROKEN, sessioni incomplete e timezone invalide. Non sono automaticamente equivalenti ai test di parity dei tre Pine.

Ulteriori test trasversali scritti in questa tranche (non equivalenti a un singolo ID Pine):
- `tests/test_liquidity_states.py::test_level_interactions_before_available_at_are_ignored`: interazioni anteriori ad available_at ignorate.
- `tests/test_liquidity_states.py::test_equal_low_pool_uses_symmetric_sweep_and_break_rules`: simmetria low-side, sweep e successivo break.
Questi test verificano il contratto della primitive MIE presente, non la parità dei detector CLS/AMD/TrendSurfer.

### Casi non ancora implementati / non applicabili al runtime corrente

- FVG-005…008 e FVG-011: predicate BPR TrendSurfer e soglia ATR AMD, non ancora implementati come adapter versionati.
- BPR-001…010: pairing/lifecycle BPR non presente.
- SWP-002…015: sweep adapters CLS/TrendSurfer/AMD, filter mask, collisioni profilo e idempotenza non presenti.
- REF-005…015: Order Block e Reference Registry completi non presenti.
- TRM-001…012: Feature Registry EMA/RSI/Stochastic/MACD/SuperTrend/Butterworth/VIDYA e parity Pine non presenti.
- RJA-001…012: pattern adapter rejection/acceptance non presenti.
- VSV-001…003 e VSV-008…014: ATR registry, time-filter legacy e volume feature registry non presenti.
- EVT-001…007: event graph, correlation groups e idempotenza end-to-end non presenti.

Stato operativo della milestone: **test scritti, non eseguiti**. Nessuna modifica ai moduli runtime; nessun adapter autorizzato.
 
## 13. Stato

- Piano scritto: sì.
- Test implementati: parzialmente; vedere §12 per la mappatura puntuale.
- Test eseguiti: **no**.
- TradingView / realtime / backtest / Actions / CI: **non eseguiti**.
- Adapter/runtime autorizzati: **no**.

## 12.1 Matrice completa dei 97 Test ID — audit statico repository

Legenda: COPERTO = esiste un test che verifica il requisito descritto; PARZIALE = esiste una verifica affine ma manca una parte esplicita della fixture/semantica; ASSENTE / GATE = nessun test dedicato nel runtime corrente oppure requisito dipendente da componenti non implementati/bloccati. Nessun test è stato eseguito. La matrice valuta la presenza e la corrispondenza statica dei test, non la loro correttezza runtime.

| Test ID | Stato | Evidenza / gap |
|---|---|---|
| FVG-001 | COPERTO | test_fvg.py::test_detects_bullish_fvg_only_after_third_candle_closes |
| FVG-002 | COPERTO | test_fvg.py::test_detects_bearish_fvg |
| FVG-003 | COPERTO | test_fvg.py::test_touching_gap_boundaries_do_not_form_fvg |
| FVG-004 | COPERTO | test_fvg.py::test_touching_gap_boundaries_do_not_form_fvg |
| FVG-005 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| FVG-006 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| FVG-007 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| FVG-008 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| FVG-009 | PARZIALE | test_fvg.py::test_does_not_publish_unconfirmed_last_pattern; manca lifecycle realtime provisional |
| FVG-010 | COPERTO | test_fvg.py::test_detects_bullish_fvg_only_after_third_candle_closes |
| FVG-011 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| FVG-012 | PARZIALE | test_fvg.py duplicate timestamps + invalid extremes; matrice input invalido incompleta |
| BPR-001 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| BPR-002 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| BPR-003 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| BPR-004 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| BPR-005 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| BPR-006 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| BPR-007 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| BPR-008 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| BPR-009 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| BPR-010 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-001 | PARZIALE | test_features.py::test_swing_high_is_only_emitted_after_right_side_confirmation; right_bars=2, non parity Pine |
| SWP-002 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-003 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-004 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-005 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-006 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-007 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-008 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-009 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-010 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-011 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-012 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-013 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-014 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| SWP-015 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-001 | PARZIALE | test_liquidity.py previous-period levels; PointLevel manual/config identity assente |
| REF-002 | PARZIALE | test_liquidity_states.py state machine; nearest CLS selection snapshot assente |
| REF-003 | PARZIALE | test_liquidity_states.py pool build; AMD rolling-range lifecycle assente |
| REF-004 | PARZIALE | test_liquidity_states.py test/sweep state; AMD manipulation transition assente |
| REF-005 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-006 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-007 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-008 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-009 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-010 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-011 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-012 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-013 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-014 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| REF-015 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-001 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-002 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-003 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-004 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-005 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-006 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-007 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-008 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-009 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-010 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-011 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| TRM-012 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-001 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-002 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-003 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-004 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-005 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-006 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-007 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-008 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-009 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-010 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-011 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| RJA-012 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| VSV-001 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| VSV-002 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| VSV-003 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| VSV-004 | PARZIALE | test_sessions.py Europe/Rome DST offset; policy per orario locale inesistente assente |
| VSV-005 | PARZIALE | test_sessions.py repeated hour aggregation; policy esplicita di ambiguità assente |
| VSV-006 | COPERTO | test_sessions.py overnight session date |
| VSV-007 | COPERTO | test_sessions.py overlapping session attribution |
| VSV-008 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| VSV-009 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| VSV-010 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| VSV-011 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| VSV-012 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| VSV-013 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| VSV-014 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| EVT-001 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| EVT-002 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| EVT-003 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| EVT-004 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| EVT-005 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| EVT-006 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |
| EVT-007 | ASSENTE / GATE | Nessun test dedicato; test generici non equivalgono al caso richiesto. |

### Riepilogo conteggi
- COPERTO: 7.
- PARZIALE: 9.
- ASSENTE / GATE: 81.
- Totale: 97 Test ID.

I test trasversali in tests/test_quality.py, test_market_state.py, test_multi_timeframe.py, test_structure.py, test_regime.py, test_methodology.py, test_ipda.py e test_pdf_registry.py sono importanti per la fondazione, ma non vanno conteggiati come copertura automatica dei 97 casi Pine/cross-source se non verificano la specifica fixture e il risultato atteso. Restano inoltre fuori dai 97 casi diversi invarianti Data Foundation e MIE registrati in docs/37.