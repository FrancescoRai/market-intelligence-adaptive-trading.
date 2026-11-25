# A-084 — Gate di review per conflitti scenari

La completezza del briefing ora considera anche il portfolio review degli scenari: un conflitto tra scenari ACTIVE o stati che richiedono review impediscono la classificazione informativa `CONTEXT_REVIEWABLE`. È aggiunto il gate `SCENARIO_PORTFOLIO`.

Non è un blocco di esecuzione ordini (il sistema non esegue in questa tranche), ma impedisce che un contesto informativamente incompleto venga etichettato come reviewable. Test aggiunto, NON ESEGUITO.
