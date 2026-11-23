# REGISTRO UFFICIALE DI AVANZAMENTO
Ultimo aggiornamento: 2026-11-23  
Stato complessivo: **FASE 0 — consolidamento documentale**.

## Regole
Aggiornare questo file a ogni sessione, anche senza modifiche al codice. Associare ogni modifica a file e commit verificabili. Non marcare come testato ciò che è soltanto progettato o letto staticamente.

## Stato iniziale
| Area | Stato | Nota |
|---|---|---|
| Repository privato | Verificato | Branch main |
| Master Architecture | Baseline v0.3 | Da confrontare con tutte le fonti |
| Pacchetto 00–10 | Consolidamento iniziale | Non è ancora audit di completezza |
| Prompt Master | Baseline v0.3 | Governance e continuità |
| Specifica completa | Baseline v0.3 | Requisiti end-to-end |
| Contratti JSON/API/DB | Non iniziati | Bloccanti per implementazione |
| Codice applicativo | Non iniziato | Non autorizzato in questa fase |
| Test/backtest | Non iniziati | Nessuna CI/Actions |

## 2026-11-23 — Repository e baseline documentale
- Obiettivo: predisporre fonte centrale per documenti, codice e continuità tra chat.
- Repository: `FrancescoRai/market-intelligence-adaptive-trading.` (privato), branch `main`.
- File previsti nella baseline: README, Master Architecture, Pacchetto Documentale, Prompt Master, Specifica Completa, Registro e Handoff.
- Decisioni: repository privato; commit diretti; no PR/Actions; local-first; no live senza validazione/autorizzazione; Risk Engine deterministico; LLM event-driven.
- Verifiche: repository, proprietario, visibilità e branch verificati via GitHub. Contenuti documentali da confrontare con le fonti originali.
- Non eseguito: sviluppo, installazione, test, backtest, validazione quantitativa o trading live.
- Limite: la baseline è un consolidamento sintetico, non la trascrizione completa delle specifiche sorgenti.

## Decision log
| ID | Decisione | Stato |
|---|---|---|
| D-001 | Repository privato come fonte di verità | Approvata |
| D-002 | Commit diretti su main, senza PR | Approvata |
| D-003 | No GitHub Actions/CI | Approvata |
| D-004 | Local-first e zero-cost-first | Approvata |
| D-005 | XAUUSD e Nasdaq CFD iniziali | Approvata |
| D-006 | MT5 primo adapter | Approvata |
| D-007 | Risk Engine deterministico separato dall'AI | Approvata |
| D-008 | No live senza validazione e autorizzazione | Approvata |
| D-009 | SQLite + Parquet + DuckDB | Provvisoria |

## Template obbligatorio per ogni sessione
### YYYY-MM-DD — Titolo
- Obiettivo:
- Stato iniziale / commit:
- Attività:
- File creati/modificati:
- Decisioni:
- Verifiche eseguite:
- Verifiche non eseguite:
- Problemi/rischi/dipendenze:
- Commit:
- Stato finale:
- Prossima azione:
