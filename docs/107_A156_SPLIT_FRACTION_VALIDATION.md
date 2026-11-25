# A-156 — Validazione robusta delle frazioni di replay split

Review statica del split cronologico ha identificato una lacuna: valori NaN/Infinity o booleani nelle frazioni potevano bypassare la validazione ordinaria e produrre eccezioni non controllate o split non validi.

- Validazione ora rifiuta frazioni non numeriche, booleani e valori non finiti prima dei controlli di range.
- Test regressione aggiunti per NaN, Infinity e boolean.
- La divisione train/validation/test resta cronologica e senza randomizzazione; nessuna ottimizzazione è autorizzata.
- Test NON ESEGUITI (runtime locale non disponibile).
