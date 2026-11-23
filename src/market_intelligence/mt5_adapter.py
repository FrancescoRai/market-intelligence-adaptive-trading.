"""Read-only MetaTrader 5 adapter for instrument metadata and OHLC bars."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

TIMEFRAMES = ("M1", "M5", "M15", "M30", "H1", "H4", "D1", "W1", "MN1")


class MT5Unavailable(RuntimeError):
    pass


class MT5Adapter:
    def __init__(self, terminal_path: str | None = None):
        try:
            import MetaTrader5 as mt5
        except ImportError as exc:
            raise MT5Unavailable(
                "Pacchetto MetaTrader5 non installato. Installa con: pip install -e ".[mt5]""
            ) from exc
        self.mt5 = mt5
        self.terminal_path = terminal_path
        self.connected = False

    def connect(self) -> None:
        ok = self.mt5.initialize(path=self.terminal_path) if self.terminal_path else self.mt5.initialize()
        if not ok:
            raise MT5Unavailable(f"Connessione MT5 non riuscita: {self.mt5.last_error()}")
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
            "login": getattr(account, "login", None),
            "currency": getattr(account, "currency", None),
        }

    def instrument_info(self, symbol: str):
        info = self.mt5.symbol_info(symbol)
        if info is None:
            raise ValueError(f"Simbolo non trovato in MT5: {symbol}")
        if not info.visible and not self.mt5.symbol_select(symbol, True):
            raise RuntimeError(f"Impossibile selezionare {symbol}: {self.mt5.last_error()}")
        return info

    def fetch_rates(self, symbol: str, timeframe: str, bars: int):
        import pandas as pd

        if timeframe not in TIMEFRAMES:
            raise ValueError(f"Timeframe non supportato: {timeframe}. Valori: {', '.join(TIMEFRAMES)}")
        if not 1 <= bars <= 500_000:
            raise ValueError("bars deve essere compreso tra 1 e 500000")
        info = self.instrument_info(symbol)
        tf = getattr(self.mt5, f"TIMEFRAME_{timeframe}")
        rates = self.mt5.copy_rates_from_pos(symbol, tf, 0, bars)
        if rates is None or len(rates) == 0:
            raise RuntimeError(f"Nessuna candela ricevuta per {symbol}: {self.mt5.last_error()}")
        frame = pd.DataFrame(rates)
        frame["time"] = pd.to_datetime(frame["time"], unit="s", utc=True)
        frame["symbol"] = symbol
        frame["timeframe"] = timeframe
        frame["source"] = "MT5_BROKER_CFD"
        frame["broker_server"] = self.account_context().get("server")
        frame = frame.sort_values("time").drop_duplicates(subset=["time"]).reset_index(drop=True)
        return info, frame


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def save_parquet(frame, directory: Path, symbol: str, timeframe: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    safe_symbol = "".join(c if c.isalnum() or c in "-_" else "_" for c in symbol)
    target_dir = directory / "ohlc" / safe_symbol / timeframe
    target_dir.mkdir(parents=True, exist_ok=True)
    first = frame["time"].iloc[0].strftime("%Y%m%dT%H%M%SZ")
    last = frame["time"].iloc[-1].strftime("%Y%m%dT%H%M%SZ")
    output = target_dir / f"{first}_{last}.parquet"
    frame.to_parquet(output, index=False)
    return output
