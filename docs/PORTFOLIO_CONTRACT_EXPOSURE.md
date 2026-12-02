# Portfolio Contract Exposure — A408

## Finalità

Aggregare esposizioni del portafoglio in modo esplicito per contratto e valuta, in modalità read-only per shadow/paper review. Il modulo non calcola stop-risk, margine, VaR, PnL o autorizzazione ordini.

## Modelli supportati in questa versione

- FOREX: quantity × contract_size produce unità della valuta base firmate; la corrispondente esposizione quote è l'opposto delle unità base moltiplicate per il mark. Side LONG/BUY è positivo sulla base, SHORT/SELL negativo.
- LINEAR_CFD: quantity × contract_size × mark produce nozionale firmato nella quote currency. È un delta-equivalent notional per ranking/concentrazione, non un valore di liquidazione.
- Altri calculation mode vengono rifiutati. Non si deduce il modello dal nome simbolo.

Ogni contract spec e mark deve fornire esplicitamente quality_status=VALID e freshness_status=FRESH; non sono applicati default impliciti. La contract spec deve inoltre fornire calculation_mode, valute richieste, contract_size, observed_at, source e snapshot_id. Il mark deve avere prezzo positivo, timestamp, source e snapshot_id. Simboli duplicati dopo normalizzazione, dati futuri/stale, valute non ISO a tre lettere o provenienza incompleta bloccano.

## Posizioni e ordini

- Le posizioni aperte esterne arrivano in open_positions_snapshot: status VALID, quality_status VALID, freshness_status FRESH, query_status SUCCESS, coverage COMPLETE, complete true, observed_at, source, snapshot_id, positions_count coerente e lista positions. In alternativa è richiesta open_positions_verified_absent=true. Una lista vuota non prova assenza.
- Gli Order Intent vengono proiettati con OrderIntentEventStore al cutoff richiesto.
- Il paper execution journal viene verificato tramite hash chain quando esistono stati paper che possono avere acceptance/fill; un order store con soli intent DRAFT/REVIEWED non necessita di un journal di esecuzione. I fill ENTRY_FILL validi e disponibili al cutoff diventano quantità di posizione paper aperta.
- Per PAPER_PARTIAL, la quantità filled è una posizione e solo la quantità residua resta pending. Il totale ordine non è aggiunto una seconda volta.
- PAPER_CLOSED è bloccato finché non esiste una riconciliazione verificabile delle uscite; non si assume che uno stato amministrativo abbia chiuso davvero l'esposizione.
- Ordini broker pendenti sono una fonte distinta: occorre uno snapshot completo e fresco con status=VALID, quality_status=VALID, freshness_status=FRESH, complete=true, observed_at, source, snapshot_id, orders_count coerente e remaining_quantity/provenance per ogni ordine; in alternativa broker_pending_orders_verified_absent=true. Un array vuoto senza attestazione complete non è sufficiente.

## Conversione valutaria

La conversione a valuta conto usa esclusivamente FX snapshot espliciti, diretti o inversi, con source, snapshot_id, timestamp, qualità e freschezza. Coppie FX duplicate/ambigue e tassi mancanti/stale bloccano il totale convertito. Nessuna conversione implicita o tasso inventato.

Il risultato espone anche evidence_coverage per distinguere COMPLETE_SNAPSHOT, EXPLICIT_VERIFIED_ABSENCE, INVALID_SNAPSHOT e NOT_PROVIDED. Tutte e tre le coperture (posizioni, paper orders, broker pending) devono essere provate prima di PASS_FOR_REVIEW. Ogni exposure record conserva mark_snapshot_id e contract_spec_snapshot_id; i record paper conservano l'hash di ogni ENTRY_FILL.

Output distinti:
- open_net / open_gross
- pending_net / pending_gross
- combined_net / combined_gross
- equivalente valuta conto netto e lordo

Il lordo somma il valore assoluto delle gambe per valuta prima della conversione; il netto mantiene segno e compensazioni. Gli ordini pendenti sono valutati al mark corrente (notional indicativo), non al prezzo limite/trigger; non rappresentano margine richiesto o una stima del fill. Per il Forex un’esposizione long può avere netto equivalente vicino a zero a cambio invariato pur mantenendo nozionale lordo elevato.

## Integrazione

La funzione build_multi_asset_intelligence accetta il blocco opzionale portfolio_contract_inputs. Se il calcolo è bloccato o incompleto, la shortlist multi-asset viene deferita e il batch assume stato LIMITED; l’evidenza di correlazione resta rappresentata separatamente dall’evidenza di portafoglio.

## Limiti

La versione non gestisce strumenti inverse/quanto, conversione di PnL, tick value per stop-risk, margine, hedge-netting broker-specifico, swap, commissioni già capitalizzate, opzioni/futures con greche, posizioni short borrow, né exit paper. I dati raw open_positions non sono accettati senza il relativo envelope completo; per dichiarare zero posizioni serve open_positions_verified_absent=true. Per ogni posizione il timestamp, source e snapshot_id possono essere ereditati dall'envelope soltanto se non forniti a livello di riga. I CFD sono trattati solo col modello LINEAR_CFD esplicitamente dichiarato. I test sono authored ma non eseguiti nel runtime Windows.
