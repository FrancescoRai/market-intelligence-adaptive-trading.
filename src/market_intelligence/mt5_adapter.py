"""Read-only MetaTrader 5 adapter for broker OHLC data."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
import os

TIMEFRAMES = ("M1", "M5", "M15", "M30", "H1", "H4", "D1", "W1", "MN1")
TIMEFRAME_SECONDS = {
    "M1": 60, "M5": 300, "M15": 900, "M30": 1800,
    "H1": 3600, "H4": 14400, "D1": 86400, "W1": 604800, "MN1": 2592000,
}
SOURCE = "MT5_BROKER_CFD"
MAX_INCREMENTAL_BARS = 500_000
MT5_INITIALIZE_TIMEOUT_MS = 15_000


class MT5Unavailable(RuntimeError):
    """Sanitized MT5 connection failure suitable for CLI and UI reporting."""

    def __init__(self, message: str, *, error_code: int | None = None):
        super().__init__(message)
        self.error_code = error_code


MT5_ERROR_CATEGORIES = {
    -1: ("GENERIC_FAILURE", "MT5 ha rifiutato la richiesta."),
    -2: ("INVALID_PARAMETERS", "I parametri di connessione MT5 non sono validi."),
    -3: ("RESOURCE_FAILURE", "MT5 non dispone delle risorse necessarie."),
    -4: ("HISTORY_NOT_FOUND", "Lo storico richiesto non è disponibile."),
    -5: ("VERSION_UNSUPPORTED", "La versione dell'integrazione MT5 non è compatibile."),
    -6: ("AUTHORIZATION_FAILED", "Autorizzazione MT5 non riuscita; il codice non identifica la causa."),
    -7: ("METHOD_UNSUPPORTED", "Il terminale MT5 non supporta questa operazione."),
    -8: ("AUTOTRADING_DISABLED", "Il terminale MT5 segnala l'autotrading disabilitato."),
    -10000: ("IPC_FAILURE", "Errore IPC interno tra Python e MT5."),
    -10001: ("IPC_SEND_FAILED", "Invio IPC a MT5 non riuscito."),
    -10002: ("IPC_RECEIVE_FAILED", "Risposta IPC da MT5 non ricevuta."),
    -10003: ("IPC_INITIALIZATION_FAILED", "Inizializzazione IPC di MT5 non riuscita."),
    -10005: ("IPC_TIMEOUT", "Timeout IPC durante la connessione a MT5."),
}


def classify_mt5_error(error: object) -> tuple[int | None, str, str]:
    """Map vendor last_error output to a stable, non-sensitive diagnostic."""
    code = error[0] if isinstance(error, (tuple, list)) and error else None
    if isinstance(code, bool) or not isinstance(code, int):
        return None, "UNKNOWN_FAILURE", "MT5 non ha fornito un codice errore interpretabile."
    category, message = MT5_ERROR_CATEGORIES.get(
        code, ("UNKNOWN_FAILURE", "MT5 non ha completato la connessione.")
    )
    return code, category, message


class MT5Adapter:
    def __init__(self, terminal_path: str | None = None):
        try:
            import MetaTrader5 as mt5
        except ImportError as exc:
            raise MT5Unavailable(
                'MetaTrader5 non installato. Installa con: pip install -e ".[mt5]"'
            ) from exc
        self.mt5 = mt5
        self.terminal_path = terminal_path
        self.connected = False

    def connect(self) -> None:
        options = {"timeout": MT5_INITIALIZE_TIMEOUT_MS}
        if self.terminal_path:
            options["path"] = self.terminal_path
        ok = self.mt5.initialize(**options)
        if not ok:
            code, category, message = classify_mt5_error(self.mt5.last_error())
            raise MT5Unavailable(f"Connessione MT5 non riuscita ({category}): {message}", error_code=code)
        self.connected = True

    def close(self) -> None:
        if self.connected:
            self.mt5.shutdown()
            self.connected = False

    def account_context(self) -> dict:
        terminal = self.mt5.terminal_info()
        account = self.mt5.account_info()
        return {
            "terminal_connected": bool(terminal and terminal.connected),
            "terminal_name": getattr(terminal, "name", None),
            "company": getattr(account, "company", None),
            "server": getattr(account, "server", None),
            "currency": getattr(account, "currency", None),
        }

    def instrument_info(self, symbol: str):
        info = self.mt5.symbol_info(symbol)
        if info is None:
            raise ValueError(f"Simbolo non trovato in MT5: {symbol}")
        if not info.visible and not self.mt5.symbol_select(symbol, True):
            raise RuntimeError(f"Impossibile selezionare {symbol}: {self.mt5.last_error()}")
        return info

    def read_risk_snapshots(
        self,
        symbol: str,
        *,
        account_scope: str,
        tick_value_metadata_by_symbol: dict[str, tuple[str, str]] | None = None,
    ):
        """Read account, instrument and open-position state without trading side effects."""
        if not self.connected:
            raise MT5Unavailable("MT5 non connesso: risk snapshots non acquisiti")

        from .risk_snapshots import (
            build_account_snapshot,
            build_instrument_risk_snapshot,
            build_open_position_snapshot,
        )

        observed_at = utc_now()
        account = self.mt5.account_info()
        raw_positions = self.mt5.positions_get()
        positions = tuple(raw_positions) if raw_positions is not None else None

        requested_symbols = {symbol}
        if positions is not None:
            requested_symbols.update(
                position_symbol
                for position in positions
                if isinstance((position_symbol := getattr(position, "symbol", None)), str)
                and position_symbol
            )
        instrument_info = {
            item: self.mt5.symbol_info(item)
            for item in sorted(requested_symbols)
        }
        received_at = utc_now()

        broker = getattr(account, "company", None) if account is not None else None
        server = getattr(account, "server", None) if account is not None else None
        common = {
            "source": SOURCE,
            "broker": broker,
            "server": server,
            "account_scope": account_scope,
            "observed_at": observed_at,
            "received_at": received_at,
            "freshness_status": "UNKNOWN",
        }

        buy_type = getattr(self.mt5, "POSITION_TYPE_BUY", None)
        sell_type = getattr(self.mt5, "POSITION_TYPE_SELL", None)
        if buy_type is None or sell_type is None:
            raise MT5Unavailable("Costanti MT5 POSITION_TYPE_BUY/SELL non disponibili")

        account_snapshot = build_account_snapshot(account, **common)

        def tick_metadata(item: str) -> tuple[str | None, str | None]:
            metadata = (tick_value_metadata_by_symbol or {}).get(item)
            if metadata is None:
                return None, None
            if not isinstance(metadata, tuple) or len(metadata) != 2:
                raise ValueError(
                    f"Tick-value metadata non valido per {item}: attesa tupla (currency, unit)"
                )
            currency, unit = metadata
            if not isinstance(currency, str) or not currency.strip():
                raise ValueError(f"Tick-value currency non verificata per {item}")
            if not isinstance(unit, str) or not unit.strip():
                raise ValueError(f"Tick-value unit non verificata per {item}")
            return currency, unit

        instrument_snapshots = tuple(
            build_instrument_risk_snapshot(
                info,
                symbol=item,
                tick_value_currency=tick_metadata(item)[0],
                tick_value_unit=tick_metadata(item)[1],
                **common,
            )
            for item, info in instrument_info.items()
        )
        exposure_snapshot = build_open_position_snapshot(
            positions, buy_type=buy_type, sell_type=sell_type, **common
        )
        return account_snapshot, instrument_snapshots, exposure_snapshot

    def fetch_rates(self, symbol: str, timeframe: str, bars: int,
                    last_closed_bar_time: str | None = None):
        import pandas as pd

        if timeframe not in TIMEFRAMES:
            raise ValueError(f"Timeframe non supportato: {timeframe}. Valori: {', '.join(TIMEFRAMES)}")
        if not 1 <= bars <= MAX_INCREMENTAL_BARS:
            raise ValueError(f"bars deve essere compreso tra 1 e {MAX_INCREMENTAL_BARS}")
        info = self.instrument_info(symbol)
        tf = getattr(self.mt5, f"TIMEFRAME_{timeframe}")
        requested = bars
        incremental = last_closed_bar_time is not None and timeframe in TIMEFRAME_SECONDS
        if incremental:
            cursor = pd.Timestamp(last_closed_bar_time)
            if cursor.tzinfo is None:
                cursor = cursor.tz_localize("UTC")
            else:
                cursor = cursor.tz_convert("UTC")
            elapsed = max(0, (pd.Timestamp.now(tz="UTC") - cursor).total_seconds())
            estimated = int(elapsed // TIMEFRAME_SECONDS[timeframe]) + 4
            requested = min(MAX_INCREMENTAL_BARS, max(4, estimated))
        # MT5 position 0 is the still-forming candle; position 1 starts at the latest closed bar.
        rates = self.mt5.copy_rates_from_pos(symbol, tf, 1, requested)
        if rates is None or len(rates) == 0:
            raise RuntimeError(f"Nessuna candela chiusa ricevuta per {symbol}: {self.mt5.last_error()}")
        frame = pd.DataFrame(rates)
        frame["time"] = pd.to_datetime(frame["time"], unit="s", utc=True)
        frame["symbol"] = symbol
        frame["timeframe"] = timeframe
        frame["source"] = SOURCE
        frame["broker_server"] = self.account_context().get("server")
        if frame["time"].duplicated().any():
            raise ValueError("MT5 feed returned duplicate bar timestamps; batch rejected before canonicalization")
        if not frame["time"].is_monotonic_increasing:
            raise ValueError("MT5 feed returned non-ascending bar timestamps; batch rejected before canonicalization")
        if incremental:
            # Re-fetch a small overlap so a just-updated last bar is reconciled safely.
            overlap_start = cursor - pd.Timedelta(seconds=2 * TIMEFRAME_SECONDS[timeframe])
            frame = frame.loc[frame["time"] >= overlap_start].reset_index(drop=True)
        return info, frame, {
            "incremental": incremental,
            "requested_from_terminal": requested,
            "cursor_lag_may_be_truncated": bool(incremental and requested == MAX_INCREMENTAL_BARS),
            "timeframe_duration_seconds": TIMEFRAME_SECONDS.get(timeframe),
        }


def gap_candidates(frame, timeframe: str) -> list[dict]:
    """Report suspicious timestamp jumps; not a market-session-aware gap verdict."""
    import pandas as pd

    seconds = TIMEFRAME_SECONDS.get(timeframe)
    if seconds is None or len(frame) < 2:
        return []
    times = pd.to_datetime(frame["time"], utc=True).sort_values().reset_index(drop=True)
    candidates = []
    for previous, current in zip(times.iloc[:-1], times.iloc[1:]):
        delta = (current - previous).total_seconds()
        if delta <= seconds * 1.5:
            continue
        # A Friday-to-Monday/weekend closure is not reported as a candidate.
        if previous.weekday() == 4 and current.weekday() in (0, 1):
            continue
        candidates.append({
            "previous_bar": previous.isoformat(),
            "next_bar": current.isoformat(),
            "elapsed_seconds": int(delta),
            "expected_interval_seconds": seconds,
            "classification": "GAP_CANDIDATE_REQUIRES_SESSION_CALENDAR",
        })
    return candidates


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_symbol(symbol: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in symbol)


def save_parquet(frame, directory: Path, symbol: str, timeframe: str) -> list[Path]:
    """Merge overlapping downloads into daily Parquet partitions, atomically."""
    import pandas as pd

    if frame.empty:
        return []
    written: list[Path] = []
    frame = frame.copy()
    frame["time"] = pd.to_datetime(frame["time"], utc=True)
    frame["partition_date"] = frame["time"].dt.strftime("%Y-%m-%d")
    base = directory / "ohlc" / _safe_symbol(symbol) / timeframe
    for day, incoming in frame.groupby("partition_date", sort=True):
        folder = base / f"date={day}"
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / "bars.parquet"
        if target.exists():
            previous = pd.read_parquet(target)
            combined = pd.concat([previous, incoming.drop(columns=["partition_date"])], ignore_index=True)
        else:
            combined = incoming.drop(columns=["partition_date"])
        combined["time"] = pd.to_datetime(combined["time"], utc=True)
        combined = combined.sort_values("time").drop_duplicates(subset=["time"], keep="last")
        temp = target.with_suffix(".parquet.tmp")
        combined.to_parquet(temp, index=False)
        os.replace(temp, target)
        written.append(target)
    return written
