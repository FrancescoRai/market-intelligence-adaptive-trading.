# A-082 — Persistenza atomica del briefing

Review statica dell'integrazione A-080 ha trovato che il briefing veniva scritto direttamente sul file finale. La CLI ora scrive un file temporaneo con JSON strict (no NaN/Infinity) e sostituisce il target atomicamente, riducendo il rischio di snapshot parziale in caso di interruzione.

Durante la review è stato inoltre corretto il wiring CLI introdotto nella prima commit A-080: il blocco import/assembly deve essere codice multilinea Python, non sequenze di escape letterali.

Non eseguiti import, CLI, runtime o test.
