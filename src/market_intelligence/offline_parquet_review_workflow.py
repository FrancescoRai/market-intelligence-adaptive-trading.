"""Offline read-only review from local Parquet OHLC partitions."""
from __future__ import annotations
from datetime import datetime, timezone
import json
import pandas as pd

from .settings import settings
from .integrated_market_context_pipeline import build_integrated_market_context, persist_integrated_market_context
from .conditional_scenario_candidates import build_conditional_scenario_candidates
from .context_review_bridge import review_context_scenario_bundle
from .mt5_adapter import _safe_symbol
from .market_thesis_synthesis import synthesize_market_thesis


def _cutoff(value: str | None) -> str:
    parsed = datetime.fromisoformat((value or datetime.now(timezone.utc).isoformat()).replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("as_of must be timezone-aware")
    return parsed.astimezone(timezone.utc).isoformat()


def run_offline_parquet_review(*, symbol: str, timeframes: tuple[str, ...] = ("M15", "H1", "H4", "D1"), as_of: str | None = None) -> dict:
    if not isinstance(symbol, str) or not symbol.strip() or not timeframes or len(set(timeframes)) != len(timeframes):
        raise ValueError("symbol and unique timeframes required")
    cutoff = _cutoff(as_of)
    cutoff_ts = pd.Timestamp(cutoff)
    base = settings.market_data_dir / "ohlc" / _safe_symbol(symbol)
    frames, discovered = {}, {}
    for tf in timeframes:
        paths = sorted((base / tf).glob("date=*/bars.parquet"))
        if not paths:
            raise FileNotFoundError(f"No Parquet partitions for {symbol}/{tf}")
        data = pd.concat([pd.read_parquet(path) for path in paths], ignore_index=True)
        if "time" not in data:
            raise ValueError(f"Partition schema lacks time column: {symbol}/{tf}")
        data["time"] = pd.to_datetime(data["time"], utc=True, errors="coerce")
        data = data.loc[data["time"].notna() & (data["time"] <= cutoff_ts)].sort_values("time").drop_duplicates("time").reset_index(drop=True)
        if data.empty:
            raise ValueError(f"No bars visible by cutoff for {symbol}/{tf}")
        frames[tf] = data
        discovered[tf] = {"partition_count": len(paths), "row_count": len(data), "first": data["time"].iloc[0].isoformat(), "last": data["time"].iloc[-1].isoformat()}
    context = build_integrated_market_context(frames, instrument=symbol, source="LOCAL_PARQUET", as_of=cutoff)
    context_path = persist_integrated_market_context(context, settings.data_dir / "offline_context" / _safe_symbol(symbol))
    scenarios = build_conditional_scenario_candidates(context, as_of=cutoff)
    root = settings.data_dir / "offline_scenarios" / _safe_symbol(symbol)
    root.mkdir(parents=True, exist_ok=True)
    scen_path = root / (scenarios["bundle_hash"] + ".json")
    encoded = json.dumps(scenarios, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if scen_path.exists():
        if scen_path.read_text(encoding="utf-8") != encoded:
            raise FileExistsError("scenario snapshot collision or tampering")
    else:
        tmp = scen_path.with_suffix(".json.tmp")
        tmp.write_text(encoded, encoding="utf-8")
        tmp.replace(scen_path)
    thesis = synthesize_market_thesis(context, scenarios, as_of=cutoff)
    thesis_root = settings.data_dir / "offline_thesis" / _safe_symbol(symbol)
    thesis_root.mkdir(parents=True, exist_ok=True)
    thesis_path = thesis_root / (thesis["thesis_hash"] + ".json")
    thesis_encoded = json.dumps(thesis, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\\n"
    if thesis_path.exists():
        if thesis_path.read_text(encoding="utf-8") != thesis_encoded:
            raise FileExistsError("thesis snapshot collision or tampering")
    else:
        tmp = thesis_path.with_suffix(".json.tmp")
        tmp.write_text(thesis_encoded, encoding="utf-8")
        tmp.replace(thesis_path)
    review = review_context_scenario_bundle(context, scenarios, as_of=cutoff, output_dir=settings.data_dir / "offline_review_reports" / _safe_symbol(symbol))
    return {
        "schema_version": "offline-parquet-review/0.1.1", "instrument": symbol, "as_of": cutoff,
        "parquet_inventory": discovered, "context_hash": context["bundle_hash"], "context_snapshot": str(context_path),
        "scenario_hash": scenarios["bundle_hash"], "scenario_snapshot": str(scen_path), "thesis_hash": thesis["thesis_hash"], "thesis_snapshot": str(thesis_path), "thesis_bias": thesis["market_directional_bias"], "thesis_quality": thesis["evidence_quality_class"],
        "review_status": review.get("status"), "review_hash": review.get("report_hash"),
        "review_path": review.get("report_path"), "review_blockers": review.get("blockers"),
        "execution_authorized": False, "order_submission_allowed": False, "live_trading_enabled": False,
        "limitations": ["Reads only existing local Parquet; no MT5 or network acquisition.", "Review is not a forecast, signal, or profitability validation."],
    }
