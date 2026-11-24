# 39 — Risk Input Snapshots: Account, Instrument & Open Exposure

**Stato:** contratto dati per acquisizione read-only; specifica iniziale, non implementazione runtime.

**Dipendenza:** `docs/38_RISK_ENGINE_POSITION_SIZING_CONTRACT.md`.

## 1. Obiettivo

Definire i tre input snapshot da cui il Risk Engine potrà leggere lo stato effettivo del conto, le caratteristiche monetarie dello strumento e l'esposizione già aperta. I tre snapshot sono distinti perché hanno identità, frequenza di aggiornamento, semantica e failure mode differenti.

Nessun dato può essere sostituito da:
- zero quando è assente;
- un valore precedente senza dichiararlo STALE;
- un valore teorico derivato da contract size senza conversione verificata;
- una stima AI o una deduzione metodologica.

Tutti i record sono immutabili. Un aggiornamento crea un nuovo snapshot e non modifica quello precedente.

## 2. Envelope comune

Ogni snapshot deve avere:
- `schema_name`, `schema_version`;
- `snapshot_id` stabile e deterministico rispetto a contenuto canonico e identità della sorgente, oppure UUID accompagnato da payload hash;
- `source` e `source_api` (es. MT5 Python package);
- `broker`, `server`, `account_scope` non identificativo;
- `observed_at` UTC (istante della lettura locale);
- `source_time` se la sorgente fornisce un timestamp proprio;
- `received_at` UTC;
- `freshness_status`: FRESH, STALE, UNKNOWN;
- `quality_status`: VALID, PARTIAL, INVALID;
- `missing_fields`, `warnings`, `raw_payload_hash`;
- `normalizer_version`.

Non registrare password, token, account login o altri segreti. Se serve distinguere un account, usare un identificatore pseudonimo locale non reversibile e non condividere il valore originario. I raw payload possono contenere identificativi personali: la loro conservazione deve essere minimizzata e sanitizzata.

## 3. AccountSnapshot

### Campi obbligatori
- `account_currency`: valuta conto dichiarata dal broker;
- `balance`;
- `equity`;
- `margin_used`;
- `margin_free`;
- `margin_level_percent`, nullable solo se non fornito;
- `leverage`, nullable se non fornito;
- envelope comune.

### Semantica
- Valori monetari sono espressi nella valuta conto, salvo campo esplicitamente documentato diversamente.
- `equity` non è intercambiabile con `balance`.
- `margin_free` non è una stima di buying power ricostruita localmente.
- Campo mancante e valore zero sono distinti.
- `account_info() is None` è errore/assenza di snapshot, non un conto a zero.
- La valuta conto deve essere non vuota e stabile per lo snapshot.
- Il Risk Gate deve applicare una soglia di freshness configurata; non esiste un TTL universale fissato qui.

### Mappatura MT5 candidata (da verificare sul terminale e package target)
- `currency` → account_currency;
- `balance` → balance;
- `equity` → equity;
- `margin` → margin_used;
- `margin_free` → margin_free;
- `margin_level` → margin_level_percent;
- `leverage` → leverage.

La mappatura non dichiara che i campi siano già acquisiti dal runtime. Login e nome account non sono necessari al calcolo e non devono essere inclusi nei record pubblicati.

## 4. InstrumentRiskSnapshot

Identità:
- broker/server e simbolo esatto;
- tipo/descrizione strumento e valute base/profit/margin quando disponibili;
- timestamp osservazione e envelope comune.

Specifiche di prezzo e perdita:
- `point`, `digits`;
- `trade_tick_size`;
- `trade_tick_value` raw, conservato solo come campo raw;
- `trade_tick_value_profit`;
- `trade_tick_value_loss`;
- `tick_value_currency` e semantica/unità esplicita, se verificabili;
- `contract_size`.

Vincoli volume:
- `volume_min`;
- `volume_max`;
- `volume_step`;
- eventuale `volume_limit`, se fornito e con semantica documentata.

Altri campi utili:
- `trade_mode`;
- `trade_calc_mode`;
- `currency_profit`;
- `currency_margin`;
- `currency_base`.

### Regole
- Non rinominare il generico `trade_tick_value` in loss-side value.
- Conservare separatamente raw broker fields e normalized fields.
- Il campo loss-side è utilizzabile solo dopo aver confermato semantica, unità, valuta e comportamento per il simbolo/broker. Se la valuta non è direttamente la valuta conto, occorre un conversion snapshot point-in-time indipendente e verificato; fino ad allora il sizing è INSUFFICIENT_DATA.
- Tick size, volume min/max/step devono essere positivi e coerenti.
- Un cambio nelle specifiche dello strumento produce un nuovo snapshot/versione; non retro-applicare le nuove specifiche a decisioni passate.
- `symbol_info() is None` o simbolo non selezionabile significa snapshot INVALID/assente.

### Mappatura MT5 candidata (da verificare)
`symbol_info()` espone proprietà quali `trade_tick_size`, `trade_tick_value`, `trade_tick_value_profit`, `trade_tick_value_loss`, `volume_min`, `volume_max`, `volume_step`, `contract_size`, `currency_profit`, `currency_margin` e `currency_base`. La disponibilità effettiva e la semantica vanno registrate per il terminale e simbolo osservati.

## 5. OpenPositionExposureSnapshot

### Envelope e completezza
- `account_snapshot_id` correlato;
- `positions_query_status`: SUCCESS, ERROR, UNKNOWN;
- `positions_count`;
- `positions`: elenco completo restituito dalla query;
- `observed_at` e freshness;
- `coverage`: COMPLETE oppure PARTIAL.

Un risultato query valido con zero posizioni è `SUCCESS + COMPLETE + positions_count=0`. Una query fallita/None non può essere trasformata in lista vuota. La completezza è necessaria prima di calcolare rischio aggregato.

### Campi per posizione
- `position_ticket` (identificativo operativo broker, non segreto; accesso ristretto);
- `symbol`;
- `side` normalizzato da tipo broker;
- `volume`;
- `price_open`;
- `price_current`, se fornito;
- `stop_loss`, nullable ma la nullità deve restare esplicita;
- `take_profit`, nullable;
- `profit`, `swap`, `commission` se disponibili e con valuta dichiarata;
- `time_opened`, `time_update`;
- `magic` e `comment` solo se necessari, sanitizzati e non trattati come prova di provenienza affidabile;
- riferimenti a InstrumentRiskSnapshot compatibile.

### Regole di rischio
- Posizione senza stop: rischio potenziale non limitato dal modello stop-based; non assegnare rischio zero. Il Risk Gate restituisce INSUFFICIENT_DATA/REQUIRES_HUMAN_REVIEW o blocca nuove esposizioni secondo policy esplicita.
- Stop presente ma lato errato, prezzo mancante o specifica strumento stale: posizione non valutabile, non ignorabile.
- Non dedurre rischio residuo dal P&L corrente.
- Commissioni e swap già contabilizzati non vanno aggiunti una seconda volta; il contratto di costo deve specificare se il valore è per posizione, per lotto, round-turn o già incluso.
- Netting/hedging e aggregazione per simbolo devono essere dichiarati; non sommare esposizioni opposte come se fossero sempre indipendenti o sempre compensabili.
- La query deve distinguere posizioni da ordini pendenti. Gli ordini pendenti richiedono un futuro PendingOrderExposureSnapshot separato prima di un Risk Gate completo.

### Mappatura MT5 candidata
`positions_get()` può restituire una sequenza di posizioni oppure `None` in caso di errore. Il risultato vuoto valido è distinto da `None`. Proprietà da mappare e verificare includono ticket, type, symbol, volume, price_open, price_current, sl, tp, profit, swap, time e time_update. Commission e altri costi non devono essere presunti disponibili nella struttura posizione.

## 6. Coerenza temporale tra snapshot

Account, instrument e open exposure non sono atomici per definizione. Il Risk Gate deve:
1. conservare separatamente gli `observed_at`;
2. applicare limiti massimi di età per tipo snapshot;
3. imporre una finestra massima di skew temporale tra i tre snapshot;
4. rifiutare snapshot provenienti da broker/server/account scope differenti;
5. acquisire un nuovo set se il mercato/posizione cambia durante la valutazione;
6. collegare la decisione ai tre ID immutabili effettivamente usati.

Nessuna soglia temporale viene inventata in questa specifica: deve essere una policy esplicita, versionata e approvata.

## 7. Errori e stati

Distinguere almeno:
- SOURCE_UNAVAILABLE;
- QUERY_FAILED;
- FIELD_MISSING;
- FIELD_INVALID;
- STALE_SNAPSHOT;
- CROSS_SNAPSHOT_SKEW;
- IDENTITY_MISMATCH;
- PARTIAL_POSITION_COVERAGE;
- UNSUPPORTED_CURRENCY_CONVERSION;
- INSTRUMENT_SPEC_UNVERIFIED.

Nessun errore di acquisizione deve essere rappresentato come account senza posizioni o esposizione zero.

## 8. Test deterministici da scrivere

- account_info None vs valori numerici zero;
- currency mancante;
- balance/equity/margin missing e non finite;
- instrument fields raw distinti da normalized;
- tick_value_loss assente o non verificato;
- volume grid incoerente;
- positions_get None vs tuple vuota;
- query posizioni parziale/fallita;
- posizione senza SL;
- SL sul lato errato;
- mismatch symbol/broker/server/account;
- snapshot stale e skew temporale;
- netting/hedging semantics;
- campi costi mancanti/non disponibili;
- nessun login/password/token nel payload persistito;
- immutabilità e correlazione degli snapshot.

I test si scrivono ma non si eseguono senza autorizzazione esplicita.

## 9. Sequenza di implementazione

1. Verificare versione package MT5 e campi documentati/effettivamente disponibili senza operazioni di trading.
2. Aggiungere funzioni adapter esclusivamente read-only per acquisire account, symbol risk spec e positions.
3. Normalizzare con schema versionato, conservando raw/normalized separati e provenance.
4. Definire persistenza append-only e retention minimizzata; non sovrascrivere gli snapshot.
5. Scrivere test deterministici per i casi §8.
6. Solo dopo, collegare gli snapshot al Risk Engine e al contratto di position sizing docs/38.
7. Pending orders, conversioni valutarie e cost model completo restano dipendenze separate prima di un Risk Gate end-to-end.

Nessun ordine, modifica posizione, test eseguito, replay, backtest, CI o deployment è autorizzato da questo documento.


## 10. Normalizzazione del sentinel MT5 per SL/TP

Nel payload MT5 un campo `sl` o `tp` pari a zero può rappresentare l'assenza del livello, non un prezzo effettivo. Il normalizer deve conservare il valore raw e pubblicare separatamente:
- `stop_loss_raw`, `stop_loss`, `stop_loss_status`;
- `take_profit_raw`, `take_profit`, `take_profit_status`.

Stati: `SET` quando il livello è valorizzato e valido, `NOT_SET` quando il raw broker field è il sentinel zero, `UNKNOWN` quando il campo è assente o non interpretabile. Un livello `NOT_SET` o `UNKNOWN` non può essere trattato come stop protettivo. La distinzione evita di trasformare un'assenza in un prezzo zero o in rischio nullo.

Il modulo puro `src/market_intelligence/risk_snapshots.py` implementa la normalizzazione iniziale senza connessione MT5 o persistenza. I test in `tests/test_risk_snapshots.py` sono scritti e NON eseguiti.


## 11. Mappatura MT5: proprietà effettive e valuta tick

La documentazione ufficiale MetaQuotes per Python `symbol_info()` restituisce una named tuple con le proprietà dello strumento; l'esempio ufficiale mostra `trade_tick_value`, `trade_tick_value_profit`, `trade_tick_value_loss`, `trade_tick_size`, `trade_contract_size`, `volume_min/max/step` e le valute base/profit/margin. La proprietà del contract size è quindi `trade_contract_size`, non `contract_size`.

La documentazione MQL5 avverte inoltre che il tick value è normalmente nella valuta del conto, ma alcuni simboli possono essere configurati per usare la valuta base. Non è quindi sicuro assegnare automaticamente la valuta conto a tutti i simboli.

Fonti:
- MetaQuotes Python `symbol_info()`: https://www.mql5.com/en/docs/python_metatrader5/mt5symbolinfo_py
- MetaQuotes MQL5 Book, sezione Symbol properties: https://www.mql5.com/en/book/automation/symbols/symbols_point_tick

Conseguenze per il normalizer:
- usa `trade_contract_size` per produrre il campo normalizzato `contract_size`;
- conserva separati `trade_tick_value`, `trade_tick_value_profit` e `trade_tick_value_loss`;
- richiede metadati espliciti e verificati `tick_value_currency` e `tick_value_unit`; se assenti, lo snapshot resta PARTIAL e non può alimentare il sizing;
- l'adapter non presume che tick value sia nella valuta conto: accetta una mappa per simbolo fornita da una configurazione verificata. Una valuta diversa dalla valuta conto richiede conversione point-in-time prima del sizing.

Il metodo `MT5Adapter.read_risk_snapshots()` acquisisce account, posizioni e specifiche di tutti i simboli presenti nelle posizioni, oltre al simbolo richiesto. È read-only e richiede connessione già aperta. Non viene invocato in questa tranche.
