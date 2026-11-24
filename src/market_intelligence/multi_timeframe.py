"""Point-in-time multi-timeframe context assembly without majority voting."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def build_multi_timeframe_context(
    timeframe_frames: dict[str, pd.DataFrame],
    *,
    as_of: str,
    structure_events: dict[str, pd.DataFrame] | None = None,
) -> dict:
    """Select only bars whose close was observable by as_of.

    MT5 OHLC timestamps are candle opens. A bar's close becomes observable
    at the next bar open; the final row in a supplied frame is therefore
    excluded unless a later bar timestamp is present in that same frame.
    """
    clock = pd.Timestamp(as_of)
    clock = clock.tz_localize("UTC") if clock.tzinfo is None else clock.tz_convert("UTC")
    timeframe_states = {}
    directional_views = []

    for timeframe, source in sorted(timeframe_frames.items()):
        required = {"time", "open", "high", "low", "close"}
        if missing := sorted(required.difference(source.columns)):
            raise ValueError(f"{timeframe}: missing columns {', '.join(missing)}")
        data = source.copy()
        data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
        if data["time"].isna().any() or data["time"].duplicated().any():
            raise ValueError(f"{timeframe}: invalid or duplicate timestamps")
        data = data.sort_values("time").reset_index(drop=True)
        data["available_at"] = data["time"].shift(-1)
        known = data.loc[data["available_at"].notna() & (data["available_at"] <= clock)]
        if known.empty:
            timeframe_states[timeframe] = {
                "status": "INSUFFICIENT_DATA",
                "reason": "No completed bar is provably available at as_of",
            }
            continue
        row = known.iloc[-1]
        direction = "UNKNOWN"
        latest_event = None
        event_frame = (structure_events or {}).get(timeframe, pd.DataFrame())
        if not event_frame.empty and {"event_time", "structure_event"}.issubset(event_frame.columns):
            events = event_frame.copy()
            events["event_time"] = pd.to_datetime(events["event_time"], utc=True, errors="coerce")
            events = events.loc[events["event_time"] <= clock].sort_values("event_time")
            if not events.empty:
                latest_event = events.iloc[-1]
                direction = str(latest_event.get("resulting_trend") or "UNKNOWN")
        regime = str(row.get("regime", "UNKNOWN"))
        state = {
            "status": "AVAILABLE",
            "bar_open_time": row["time"].isoformat(),
            "bar_available_at": row["available_at"].isoformat(),
            "ohlc": {
                "open": float(row["open"]), "high": float(row["high"]),
                "low": float(row["low"]), "close": float(row["close"]),
            },
            "regime": regime,
            "structure_direction": direction,
            "directional_efficiency": (
                float(row["directional_efficiency"])
                if pd.notna(row.get("directional_efficiency")) else None
            ),
            "volatility_ratio": (
                float(row["volatility_ratio"])
                if pd.notna(row.get("volatility_ratio")) else None
            ),
            "latest_structure_event": (
                {
                    "event_time": pd.Timestamp(latest_event["event_time"]).isoformat(),
                    "structure_event": str(latest_event["structure_event"]),
                } if latest_event is not None else None
            ),
        }
        timeframe_states[timeframe] = state
        if direction in ("BULLISH", "BEARISH"):
            directional_views.append((timeframe, direction))

    unique_directions = sorted({direction for _, direction in directional_views})
    if not directional_views:
        alignment = "INSUFFICIENT_DIRECTIONAL_EVIDENCE"
    elif len(unique_directions) == 1:
        alignment = "CONSISTENT_DIRECTIONAL_EVIDENCE"
    else:
        alignment = "CONFLICTING_TIMEFRAME_EVIDENCE"

    return {
        "schema_version": "0.2.0",
        "as_of": clock.isoformat(),
        "method": "POINT_IN_TIME_NO_LOOKAHEAD_NO_MAJORITY_VOTE",
        "alignment": alignment,
        "directional_evidence": [
            {"timeframe": timeframe, "direction": direction}
            for timeframe, direction in directional_views
        ],
        "timeframes": timeframe_states,
        "limitations": [
            "A timeframe contributes only after a subsequent bar open proves the prior bar close.",
            "Missing or stale timeframe data is not inferred from another timeframe.",
            "Directional alignment reports agreement or conflict; it does not vote or select a trade direction.",
        ],
    }


def write_multi_timeframe_context(context: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(context, indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )
    temporary.replace(path)
