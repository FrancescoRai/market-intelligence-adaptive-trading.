# 40 — Risk Snapshot Persistence: Append-only Capture Contract

**Stato:** contratto architetturale proposto; non implementato.  
**Dipendenze:** `docs/38_RISK_ENGINE_POSITION_SIZING_CONTRACT.md`, `docs/39_RISK_INPUT_SNAPSHOTS_CONTRACT.md`.  
**Vincolo:** nessuna migrazione SQLite/runtime persistence finché A-015 non è validato e autorizzato.

## 1. Obiettivo e confini

Definire come conservare nel tempo gli snapshot account, strumento e posizioni aperte, mantenendo:
- immutabilità e riproducibilità point-in-time;
- correlazione tra snapshot prodotti dalla stessa acquisizione;
- idempotenza delle ripetizioni di scrittura;
- rilevazione di collisioni o contenuti divergenti;
- provenienza, qualità, freshness e limiti di copertura;
- minimizzazione dei dati personali e operativi.

La persistenza è un registro storico, non un Risk Gate. Non calcola size, non approva trade e non autorizza operazioni MT5. Un record conservato non diventa automaticamente valido per una decisione.

## 2. Modello logico

Il modello separa due concetti.

### 2.1 Snapshot immutabile

Un record tipizzato per uno dei seguenti schema:
- `ACCOUNT` → AccountSnapshot;
- `INSTRUMENT_RISK` → InstrumentRiskSnapshot;
- `OPEN_POSITION_EXPOSURE` → OpenPositionExposureSnapshot.

Ogni snapshot conserva envelope e payload normalizzato secondo docs/39. Il payload raw broker completo non viene conservato per default: si conserva `raw_payload_hash` e soltanto i campi raw esplicitamente ammessi e sanitizzati. Login, password, token e identificativi non necessari non devono entrare nel payload persistito.

Chiave logica univoca: `(schema_name, schema_version, snapshot_id)`. Il payload hash è calcolato su una serializzazione canonica versionata, non su JSON arbitrario.

### 2.2 Capture group

Una capture rappresenta il risultato unitario di una chiamata di acquisizione e collega:
- esattamente un AccountSnapshot, se acquisito;
- esattamente un OpenPositionExposureSnapshot, se acquisito;
- uno o più InstrumentRiskSnapshot, se acquisiti;
- metadati dell'operazione di acquisizione e il suo esito complessivo.

La capture non dichiara atomicità della sorgente MT5: i diversi endpoint possono essere letti in istanti differenti. Conserva gli `observed_at` individuali e non li appiattisce in un unico timestamp. L'eventuale skew viene valutato da policy versionata nel Risk Gate.

La capture può essere `COMPLETE`, `PARTIAL` o `FAILED`. Questi stati descrivono la copertura dell'acquisizione, non la validità per il trading. Una capture parziale è conservabile per audit e diagnosi, ma non può soddisfare requisiti di completezza del Risk Gate.

## 3. Identità e hash

### 3.1 Snapshot identity

Il contratto docs/39 prevede un `snapshot_id` stabile e un `raw_payload_hash`. La persistenza richiede inoltre:
- `canonicalization_version`;
- `normalized_payload_hash` SHA-256;
- `schema_name` e `schema_version`;
- `normalizer_version`.

La serializzazione canonica deve specificare ordinamento delle chiavi, rappresentazione Decimal, timestamp UTC, null espliciti, enum, Unicode e trattamento dei campi opzionali. Non usare float binari come rappresentazione canonica di valori monetari. Il digest deve essere ricalcolabile dal payload normalizzato conservato.

Lo stesso snapshot logico ripresentato con stesso ID e stesso hash è una ripetizione idempotente. Stesso ID con hash diverso è una collisione/incoerenza: rifiutare l'intera scrittura, emettere errore auditabile e non aggiornare il record preesistente.

Non cambiare retroattivamente un normalizer per reinterpretare record vecchi. Ogni variazione semantica richiede una nuova versione di normalizer e, se cambia la forma/semantica del payload, una nuova schema version.

### 3.2 Capture identity

`capture_id` identifica una specifica acquisizione e non deve essere derivato dal solo timestamp. È deterministico sul manifest canonico che include:
- sorgente e API/adapter version;
- broker, server e account_scope pseudonimo;
- richiesta di acquisizione (incluso simbolo target, se presente);
- ID e hash degli snapshot membri effettivamente ottenuti;
- versione del manifest/canonicalizer.

L'ordine degli InstrumentRiskSnapshot nel manifest è deterministico (chiave broker/server/symbol/snapshot_id). Il manifest include gli stati di query e le mancanze, così una capture parziale non collide con una completa. Se due acquisizioni identiche in ogni campo canonico devono essere distinte per ragioni operative, aggiungere un acquisition nonce esplicito al contratto e non introdurre casualità nascosta.

Stesso `capture_id` e stesso manifest hash: retry idempotente. Stesso ID e manifest hash differente: conflitto, nessun overwrite.

## 4. Schema relazionale candidato

Lo schema SQLite futuro può essere composto da tre tabelle append-only:

### `risk_snapshots`
- `schema_name`, `schema_version`, `snapshot_id`;
- `normalized_payload_hash`, `raw_payload_hash`, `canonicalization_version`;
- `source`, `source_api`, `normalizer_version`;
- `broker`, `server`, `account_scope`;
- `observed_at`, `received_at`, `source_time`;
- `freshness_status`, `quality_status`;
- `payload_json` canonico;
- `created_at` (tempo di inserimento locale, distinto dal tempo di osservazione).

Primary key: `(schema_name, schema_version, snapshot_id)`. Nessun campo operativo deve essere aggiornato dopo l'inserimento.

### `risk_captures`
- `capture_id` primary key;
- `manifest_hash`, `canonicalization_version`;
- `source`, `source_api`, `adapter_version`;
- `broker`, `server`, `account_scope`;
- `requested_symbol`, nullable;
- `capture_status` (`COMPLETE`, `PARTIAL`, `FAILED`);
- `started_at`, `completed_at`;
- `failure_codes` e `warnings` in forma strutturata e sanitizzata;
- `created_at`.

### `risk_capture_members`
- `capture_id`;
- `schema_name`, `schema_version`, `snapshot_id`;
- `member_role` (`ACCOUNT`, `INSTRUMENT_RISK`, `OPEN_POSITION_EXPOSURE`);
- primary key composta che impedisce la duplicazione dello stesso membro;
- foreign key verso capture e snapshot.

Vincoli di integrità:
- un solo membro ACCOUNT e un solo membro OPEN_POSITION_EXPOSURE per capture;
- più membri INSTRUMENT_RISK ammessi, senza duplicati;
- exposure.account_snapshot_id deve riferirsi all'account snapshot membro della stessa capture quando entrambi esistono;
- ogni membro deve corrispondere a broker/server/account_scope della capture;
- simboli e snapshot ID devono essere coerenti con la richiesta e con i simboli delle posizioni, ma l'assenza di uno strumento deve restare esplicita come coverage PARTIAL;
- i riferimenti mancanti non si sostituiscono con record vuoti o valori zero.

Le regole non rappresentabili con CHECK/FOREIGN KEY devono essere validate prima dell'insert e coperte da test. La tabella membro non copia i payload: evita divergenza tra copie e consente il riuso di uno snapshot identico in più capture, se la policy lo permette.

## 5. Atomicità e idempotenza della scrittura

Una singola capture viene scritta in una transazione SQLite `BEGIN IMMEDIATE`:
1. validare schema/versione, canonical payload e digest di tutti i membri;
2. verificare identità broker/server/account_scope e correlazioni;
3. inserire snapshot mancanti;
4. per ogni snapshot già presente, confrontare hash e identità: stesso hash = riuso idempotente; hash diverso = conflitto;
5. inserire capture e manifest, oppure verificare la capture preesistente;
6. inserire i membri;
7. verificare i vincoli cardinalità e integrità;
8. commit soltanto se l'intero gruppo è coerente.

Qualsiasi errore annulla la transazione completa. Non lasciare snapshot orfani generati da una capture fallita. Una capture `FAILED` può essere registrata solo se esiste un manifest valido dell'esito e la sua registrazione è atomica; errori prima della costruzione del manifest devono essere riportati da un canale diagnostico distinto, senza inventare snapshot.

Retry:
- stessa capture e stessi contenuti: successo idempotente senza nuove righe;
- snapshot già esistente e identico, nuova capture: collegamento al record esistente;
- collisione snapshot o capture: rollback completo e errore esplicito;
- non usare `INSERT OR REPLACE`, `REPLACE INTO` o UPSERT che sovrascriva payload storici.

## 6. Immutabilità e protezione

La regola applicativa è append-only: nessun UPDATE o DELETE sui record di snapshot, capture e membership. L'implementazione dovrà aggiungere:
- trigger SQLite che rifiutino UPDATE/DELETE sulle tre tabelle;
- API storage dedicate all'append e alla lettura, senza metodo generico di modifica;
- verifiche d'integrità hash durante la lettura o audit periodico;
- transazioni atomiche e gestione esplicita degli errori di durability;
- backup coerenti e restore verificabile, senza alterare gli ID;
- protezione del file SQLite e dei backup tramite permessi locali e cifratura del dispositivo/volume, se disponibile.

I trigger non proteggono da un attore che può modificare direttamente il file o lo schema SQLite. Il threat model deve dichiarare questo limite. Non presentare l'append-only logico come WORM o prova crittografica contro un amministratore locale.

Correzioni e reinterpretazioni non modificano il record originario: producono un nuovo record con relazione esplicita `supersedes_snapshot_id` / `corrects_snapshot_id` in un futuro contratto versionato, mantenendo accessibile l'originale. Non introdurre tali campi finché non sono definite le regole di correzione.

## 7. Query e riproducibilità

Le query minime richieste:
- recupero snapshot per schema, account_scope, broker/server e intervallo `observed_at`;
- recupero capture e membri in ordine deterministico;
- ricerca capture per simbolo e stato di copertura;
- recupero esatto per snapshot_id e verifica hash;
- ricostruzione del set di input collegato a una decisione Risk Engine.

Le decisioni future devono memorizzare gli ID esatti degli snapshot, la policy ID/versione, il codice/versione del calcolo e gli eventuali conversion/cost snapshots usati. Non ricostruire una decisione storica interrogando lo "stato più recente".

Indice temporale su `(account_scope, schema_name, observed_at)`; indici aggiuntivi su capture membership e simbolo devono essere valutati sul volume reale. Non creare indici speculativi senza necessità misurata.

## 8. Retention, privacy e minimizzazione

Gli snapshot sono dati finanziari/operativi sensibili. Prima del runtime definire:
- retention e archiviazione per tipo;
- backup, restore e cancellazione sicura del supporto secondo policy;
- accesso locale e separazione per account_scope;
- pseudonimizzazione stabile con segreto locale protetto, mai login in chiaro;
- minimizzazione di ticket, commenti, magic e dettagli posizione;
- trattamento di dati broker grezzi e diagnostica;
- comportamento in caso di cambio broker/server/account.

La retention non autorizza la modifica selettiva di record storici. Se una policy legale o privacy richiede cancellazione, deve essere trattata come procedura amministrativa documentata, con impatto esplicito sulla completezza della storia; non simulare cancellazione mantenendo copie nascoste.

## 9. Freshness e validità decisionale

La persistenza non aggiorna freshness e non rende FRESH un record vecchio. Conserva gli stati originali e i timestamp. Le soglie TTL, lo skew massimo, la compatibilità broker/account e la completezza richiesta sono responsabilità di policy versionate del Risk Gate.

Una capture `COMPLETE` significa che il set richiesto è stato acquisito secondo il contratto di acquisizione; non significa che i valori siano economicamente verificati o idonei al sizing. Una capture con instrument metadata tick currency/unit mancanti resta parziale/non idonea.

## 10. Test deterministici richiesti (da scrivere, non eseguire)

- canonicalizzazione stabile di Decimal, timestamp, null, enum e Unicode;
- digest riproducibile e verifica alterazione payload;
- stesso snapshot ID/hash: idempotenza;
- stesso snapshot ID/hash diverso: conflitto e rollback;
- stesso capture ID/manifest: idempotenza;
- stesso capture ID/manifest diverso: conflitto e rollback;
- atomicità con failure injection dopo ciascun insert;
- capture con account/exposure mancanti e status PARTIAL/FAILED esplicito;
- cardinalità massima account/exposure;
- membership strumento multipla, ordinamento canonico e duplicati;
- mismatch broker/server/account_scope;
- exposure che riferisce account snapshot non membro;
- posizioni query ERROR vs SUCCESS/zero;
- trigger che rifiuta UPDATE e DELETE;
- nessun payload contenente login, password o token;
- round-trip read e verifica hash;
- restore/backup coerente, se incluso nella milestone.

I test non vengono eseguiti senza autorizzazione esplicita.

## 11. Dipendenze e sequenza vincolata

1. Review e approvazione di questo contratto.
2. Chiudere A-015 con autorizzazione esplicita a eseguire i test di migrazione e verifica controllata; fino ad allora nessuna modifica schema v4.
3. Definire eventuale schema SQLite v4 con tabelle e trigger sopra, senza accorpare la persistenza agli snapshot Market State.
4. Scrivere test storage deterministici e failure injection.
5. Solo dopo autorizzazione, eseguire i test mirati A-015 e quelli della nuova persistenza; non avviare CI/Actions.
6. Implementare un metodo storage atomico `record_risk_capture(...)` e query read-only; nessuna modifica/riscrittura storica.
7. Integrare la capture nell'orchestrazione read-only solo dopo test autorizzati e review.
8. Collegare gli ID a decisioni Risk Engine solo quando Risk Gate, cost model e policy freshness sono definiti.

## 12. Stato runtime e divieti

Al momento della stesura:
- i normalizzatori puri e `MT5Adapter.read_risk_snapshots()` esistono;
- l'adapter non persiste snapshot;
- A-015 resta non validato e A-016 bloccato;
- nessun test/import/lint/CI/Actions è stato eseguito in questa tranche;
- nessuna chiamata MT5 è stata effettuata.

Questo documento è una specifica, non una dichiarazione di implementazione. Non autorizza connessione MT5, letture broker, ordini, paper/live trading, migrazioni o test eseguiti.
