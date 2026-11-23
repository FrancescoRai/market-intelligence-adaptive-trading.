"""Environment-backed settings for the local runtime."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]


def _env_path(name: str, default: Path) -> Path:
    value = os.getenv(name)
    return Path(value).expanduser().resolve() if value else default


@dataclass(frozen=True)
class Settings:
    data_dir: Path = _env_path("MIAT_DATA_DIR", ROOT_DIR / "data")
    database_path: Path = _env_path("MIAT_DATABASE_PATH", ROOT_DIR / "data" / "miat.sqlite3")
    market_data_dir: Path = _env_path("MIAT_MARKET_DATA_DIR", ROOT_DIR / "data" / "market")
    mt5_terminal_path: str | None = os.getenv("MT5_TERMINAL_PATH") or None
    default_symbols: tuple[str, ...] = tuple(
        item.strip() for item in os.getenv("MIAT_SYMBOLS", "XAUUSD,NAS100").split(",") if item.strip()
    )

    def ensure_directories(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.market_data_dir.mkdir(parents=True, exist_ok=True)


settings = Settings()
