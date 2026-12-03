# Diagnosi connessione MT5

## Limite operativo

Il connettore MT5 di MIATS è solo di lettura. `mt5-check` controlla il canale Python/terminal e stampa stato e diagnostica tecnica; non legge né stampa broker, server, valuta, saldo o posizioni. Il controllo non invia ordini e non abilita l'autotrading.

## Codici gestiti

| Codice | Categoria MIATS | Significato | Passo successivo |
| ---: | --- | --- | --- |
| `-10005` | `IPC_TIMEOUT` | Python non ha ricevuto risposta IPC dal terminale entro il timeout. | Verificare che il terminale abbia completato l'avvio e ripetere una volta `mt5-check`. |
| `-6` | `AUTHORIZATION_FAILED` | MetaQuotes riporta un errore di autorizzazione; il codice non specifica la causa. | Verificare localmente sessione e configurazione del terminale; non inviare credenziali nei log o al repository. |
| `-10003` | `IPC_INITIALIZATION_FAILED` | L'inizializzazione del canale IPC non è riuscita. | Verificare percorso e installazione del terminale. |
| altro | categoria mappata oppure `UNKNOWN_FAILURE` | Errore d'integrazione MT5. | Conservare il solo codice numerico e consultare la documentazione MetaQuotes. |

La mappatura dei codici è allineata alla [documentazione ufficiale MetaQuotes `last_error`](https://www.mql5.com/en/docs/python_metatrader5/mt5lasterror_py). `initialize` usa un timeout massimo di 15 secondi, configurato esplicitamente come supportato dalla [documentazione MetaQuotes `initialize`](https://www.mql5.com/en/docs/python_metatrader5/mt5initialize_py). MIATS scarta il testo descrittivo del vendor perché può contenere dettagli ambientali. L'output CLI è JSON e non include credenziali o metadati del conto.

La protezione MT5 che blocca l'autotrading via Python deve restare attiva: MIATS necessita solo dell'accesso dati read-only e non richiede di abilitare operazioni Python.

## Verifica riproducibile

Da PowerShell, nella root del repository:

```powershell
python -m market_intelligence mt5-check
```

Exit code `0` significa connessione stabilita; `2` significa connessione non riuscita. In caso di connessione fallita, l'output include `error_code`, `error_category`, `data_access: NONE` e i flag di ordini/live impostati a `false`. Non mettere password o token nella command line, nei file di configurazione versionati o nei log.

## Esito ambiente verificato il 3 dicembre 2026

Il terminale è presente e il modulo Python è installato. Una prova ha restituito `-10005`; un retry ha restituito `-6` (autorizzazione non riuscita; causa non specificata). Non sono state chiamate funzioni account/posizioni e non sono state scaricate barre. Il processo MT5 avviato dal tentativo diagnostico è stato chiuso al termine. Il feed resta quindi **non verificato** e le analisi dipendenti da prezzi reali non vanno eseguite finché `mt5-check` non restituisce connessione valida.
