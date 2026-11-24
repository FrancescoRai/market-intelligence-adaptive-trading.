# Configuration

Store non-secret configuration templates here. Never commit credentials or API tokens.



## Scenario definitions

- Copy `scenarios.example.json` and define explicit scenario rules; do not place secrets in config.
- `analyze-features --scenarios-config path/to/scenarios.json` evaluates configured scenarios against the point-in-time Evidence Graph.
- Rules use source collection, field path, operator (`eq`, `neq`, `in`, `gt`, `gte`, `lt`, `lte`) and expected value. Triggers and invalidations are separate.
- The example file is intentionally empty: no methodology-specific trigger is enabled until it is mapped to an approved source rule.
- `ACTIVE` means only that all configured trigger conditions matched; it is not a trade signal, probability or execution authorization.


### Scenario Engine — valutazione condizionale dichiarativa (24 novembre 2026)

- Aggiunto `src/market_intelligence/scenario_engine.py` con `evaluate_scenarios()`: valuta scenari definiti da configurazione contro nodi point-in-time dell'Evidence Graph.
- Ogni scenario dichiara ID, titolo, ipotesi BULLISH/BEARISH/NEUTRAL, timeframe, orizzonte, sorgenti obbligatorie, trigger e invalidazioni. Le condizioni usano campi espliciti e operatori controllati (`eq/neq/in/gt/gte/lt/lte`), senza `eval` o codice dinamico.
- Stati prodotti: `INSUFFICIENT_DATA`, `NOT_CONFIGURED`, `WAITING`, `WATCH`, `ACTIVE`, `INVALIDATED`. Se manca una sorgente usata da trigger/invalidation, il motore chiude su INSUFFICIENT_DATA.
- Il motore rifiuta evidenze future, richiede corrispondenza timeframe e non attribuisce probabilità, score, expected return o autorizzazione operativa.
- `config/scenarios.example.json` è intenzionalmente vuoto: nessuna regola metodologica è stata inventata. Configurazione opzionale tramite `analyze-features --scenarios-config`.
- CLI integra gli scenari in Market State; schema aggiornato a `0.7.0`. Test aggiunti in `tests/test_scenario_engine.py` e aggiornati test Market State/CLI, NON ESEGUITI.


### Multi-timeframe scenarios — schema 0.2.0

- scenario-config/0.1.0 remains supported for existing single-timeframe scenarios; scenario-config/0.2.0 enables explicit multi-timeframe definitions.
- A multi-timeframe definition uses timeframe=MULTI and a non-empty timeframes list.
- Every trigger/invalidation must declare its own timeframe. required_sources entries must be objects with source_collection and timeframe.
- analyze-mtf --scenarios-config path/to/scenarios.json evaluates the rules against the merged point-in-time Evidence Graph.
- Each condition is evaluated only against nodes from its declared timeframe. Missing timeframe/source yields INSUFFICIENT_DATA; a present source with no matching events remains an unmet condition, not contrary evidence.
- Trigger conditions are conjunctive. No timeframe vote, score, probability, confluence or execution approval is generated. Output schema: scenario-evaluation/0.2.0.


## Methodology Runtime config

Template: `config/methodologies.example.json` (intenzionalmente vuoto).

Le analisi `analyze-features` e `analyze-mtf` accettano `--methodologies-config`. Ogni regola JSON deve contenere un oggetto `rule` (con evidence_ids della fonte e status), una lista `predicates` (source_collection, field, operator, value, role e timeframe) e il perimetro supportato. Non aggiungere regole finché estratto, pagina, variante/autore e revisione non sono disponibili. I predicati multi-timeframe devono indicare il timeframe singolarmente.
