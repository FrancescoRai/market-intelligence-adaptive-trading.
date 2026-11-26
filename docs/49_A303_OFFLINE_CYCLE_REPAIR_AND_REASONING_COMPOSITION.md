# A-303 — Riparazione ciclo offline e composizione Hypothesis Reasoning

## Implementazione
- Riparato il sorgente `offline_intelligence_cycle.py`: le sequenze newline erroneamente serializzate come testo letterale rendevano il file invalido Python.
- Riscritto il compositore in forma leggibile e con serializzazione JSON atomica/immutabile.
- Il ciclo ora include nel packet il context e gli scenari completi, oltre a thesis, outlook e lineage.
- Composizione condizionale di `compare_hypotheses` quando il context persistito contiene un evidence graph valido.
- Predisposte due ipotesi direzionali di base, non probabilistiche e non decisioni di trading; supporto configurazione ipotesi override.
- Nessuna esecuzione, test, CI, Actions o live trading.

## Limiti
- Il graph embedded nel context deve rispettare il contratto del reasoner (nodes, as_of, available_at e source_collection/payload). Se non disponibile, reasoning è esplicitamente NOT_AVAILABLE.
- Le definizioni di default sono illustrative e potrebbero non coincidere con il naming delle collection del graph; non interpretare un output unresolved come conclusione di mercato.
- Runtime e compatibilità contrattuale non verificati.

Commit: `2aa316466137e381341451a76cbb50f3e1f5e3eb`, `f7be1f6554d1c1bd3d2ca4fd9c1b7fb45d415ae4`.
