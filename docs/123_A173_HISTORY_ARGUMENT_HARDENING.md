# A-173 — History CLI argument hardening

`market-review-history` rifiuta `--limit` negativo (exit code 2), zero produce una lista vuota e numeri positivi limitano il risultato. Test aggiunto, non eseguito.