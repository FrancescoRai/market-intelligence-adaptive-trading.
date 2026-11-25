# A-075 — Initial Balance Extension Tracker

**Stato:** implementazione pubblicata; test aggiunti, non eseguiti.

## Scopo
Misurare le estensioni del range IB dopo la finestra IB, usando soltanto barre OHLC completate. Il modulo produce livelli estensione sopra IB High e sotto IB Low e registra se il range osservato li ha raggiunti.

## Implementazione
- `src/market_intelligence/initial_balance_extensions.py`
- `tests/test_initial_balance_extensions.py`

Multipli configurabili (default 0.5, 1.0, 1.5, 2.0):
- Up extension = IB High + (IB Range × multiple)
- Down extension = IB Low − (IB Range × multiple)

## Limiti
- Namespace `INITIAL_BALANCE_EXTENSION_OHLC`, observation basis `COMPLETED_OHLC_RANGE`.
- Solo IB con status `COMPLETE`.
- Le barre sono filtrate causalmente per available_at rispetto ad as_of.
- Rileva il raggiungimento del livello attraverso High/Low, non il percorso intrabar.
- Non misura acceptance/rejection, non deduce trend e non genera segnali.
- Nessuna integrazione automatica con Risk Engine o esecuzione.
- Test scritti ma non eseguiti in questa sessione.

## Prossimo passaggio
Integrare il tracker nella CLI, Evidence Graph e Market State solo dopo review di schema e call-site, poi implementare developing POC/value migration in tranche separate.
