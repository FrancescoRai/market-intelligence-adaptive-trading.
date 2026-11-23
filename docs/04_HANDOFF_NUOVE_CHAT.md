# HANDOFF — CONTINUITÀ TRA CHAT
Aggiornato: 2026-11-23

## Contesto
Sistema personale di Market Intelligence & Adaptive Trading per XAUUSD e Nasdaq CFD, local-first su Windows, MT5 primo adapter. Repository privato: `FrancescoRai/market-intelligence-adaptive-trading.`.

## Prima di riprendere
1. Leggere README e tutti i documenti in `docs/`.
2. Verificare ultimo commit su `main` e coerenza tra documenti e codice.
3. Leggere il registro fino all'ultima voce.
4. Non chiedere all'utente di ripetere decisioni già registrate.
5. Non iniziare codice se fase documentale/contratti non approvati.

## Stato corrente
- Repository privato creato e verificato.
- Baseline documentale iniziale inserita.
- Fase: consolidamento e audit delle fonti originali, definizione contratti.
- Nessun codice applicativo implementato in questa fase.
- Nessun test, backtest o trading live eseguito.

## Decisioni vincolanti
No PR, no branch di lavoro, no merge request, no GitHub Actions; commit diretti su main. Local-first e costi minimi. Risk Engine deterministico e non aggirabile. Nessun live senza validazione, shadow/paper e autorizzazione. LLM event-driven, non a ogni tick. Nessun majority vote. Non cambiare regole dopo una perdita. Forecast versionati e probabilità solo con definizione e calibrazione. Rispettare limiti dei dati CFD.

## Prossime attività
1. Confrontare puntualmente le specifiche originali disponibili con il consolidamento, conservando ogni requisito non ancora riportato.
2. Verificare se i due file sorgente relativi a Data Architecture/Local Runtime siano duplicati o documenti distinti.
3. Completare i documenti 01–08 con requisiti, input/output, failure modes, dipendenze e criteri di accettazione.
4. Definire contratti JSON, schemi DB, eventi e interfacce.
5. Solo dopo approvazione, pianificare implementazione locale.

## Prompt di ripresa
"Riprendi dal repository privato FrancescoRai/market-intelligence-adaptive-trading. Leggi README e tutti i documenti obbligatori, verifica branch main e registro. Rispetta il Prompt Master: nessuna PR, nessuna GitHub Actions e nessun codice finché fase documentale e contratti non sono approvati. Non ripetere attività già completate; aggiorna sempre Registro e Handoff."


## Pubblicazione iniziale GitHub — 2026-11-23
I documenti di baseline sono stati pubblicati nel repository privato sul branch main. README aggiornato; aggiunti .gitignore e segnaposto README per src/, config/ e tests/. Il codice applicativo non è stato avviato. Consultare il registro per i commit e i limiti della baseline.
