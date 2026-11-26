"""Explicit local MT5 read-only acquisition, context, scenarios and review."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import json

from .mt5_adapter import MT5Adapter, SOURCE, save_parquet
from .settings import settings
from .integrated_market_context_pipeline import build_integrated_market_context, persist_integrated_market_context
from .conditional_scenario_candidates import build_conditional_scenario_candidates
from .context_review_bridge import review_context_scenario_bundle

DEFAULT_TIMEFRAMES = ("M15", "H1", "H4", "D1")


def run_local_readonly_market_review(*, symbol: str, timeframes: tuple[str, ...] = DEFAULT_TIMEFRAMES, bars_per_timeframe: int = 1500, terminal_path: str | None = None, persist_bars: bool = True) -> dict:
    if not isinstance(symbol, str) or not symbol.strip():
        raise ValueError("symbol required")
    if not timeframes or len(set(timeframes)) != len(timeframes):
        raise ValueError("unique timeframes required")
    if bars_per_timeframe < 100:
        raise ValueError("bars_per_timeframe must be >= 100")
    settings.ensure_directories()
    as_of = datetime.now(timezone.utc).isoformat()
    adapter = MT5Adapter(terminal_path or settings.mt5_terminal_path)
    fetched, metadata = {}, {}
    account_context = {}
    try:
        adapter.connect()
        account_context = adapter.account_context()
        broker = account_context.get("company")
        for tf in timeframes:
            _, frame, info = adapter.fetch_rates(symbol, tf, bars_per_timeframe)
            frame = frame.loc[frame["time"] <= as_of].copy()
            if frame.empty:
                raise RuntimeError(f"No bars visible at cutoff for {symbol} {tf}")
            fetched[tf], metadata[tf] = frame, info
            if persist_bars:
                save_parquet(frame, settings.market_data_dir, symbol, tf)
    finally:
        adapter.close()
    context = build_integrated_market_context(fetched, instrument=symbol, source=SOURCE, broker=broker, as_of=as_of)
    context_path = persist_integrated_market_context(context, settings.data_dir / "market_context" / symbol)
    scenarios = build_conditional_scenario_candidates(context, as_of=as_of)
    scenario_root = settings.data_dir / "scenario_candidates" / symbol
    scenario_root.mkdir(parents=True, exist_ok=True)
    scenario_file = scenario_root / (scenarios["bundle_hash"] + ".json")
    encoded = json.dumps(scenarios, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\\n"
    if scenario_file.exists():
        if scenario_file.read_text(encoding="utf-8") != encoded:
            raise FileExistsError("scenario snapshot collision or tampering")
    else:
        temp = scenario_file.with_suffix(".json.tmp")
        temp.write_text(encoded, encoding="utf-8")
        temp.replace(scenario_file)
    review = review_context_scenario_bundle(context, scenarios, as_of=as_of, output_dir=settings.data_dir / "review_reports" / symbol)
    return {
        "schema_version": "local-readonly-review/0.1.0", "instrument": symbol, "as_of": as_of,
        "broker_context": account_context,
        "bars": {tf: {"rows": len(frame), "first": frame["time"].iloc[0].isoformat(), "last": frame["time"].iloc[-1].isoformat(), "acquisition": metadata[tf]} for tf, frame in fetched.items()},
        "context_snapshot": str(context_path), "context_hash": context["bundle_hash"],
        "scenario_snapshot": str(scenario_file), "scenario_hash": scenarios["bundle_hash"],
        "review_report_hash": review.get("report_hash"), "review_status": review.get("status"),
        "review_blockers": review.get("blockers"), "review_report_path": review.get("report_path"),
        "execution_authorized": False, "order_submission_allowed": False, "live_trading_enabled": False,
        "limitations": ["Explicit invocation only; MT5 terminal connection is the sole external acquisition.", "Only closed bars are acquired; external macro/news/positioning/sentiment feeds are not fetched.", "No orders or execution requests are made.", "Review is not predictive-performance or profitability evidence."],
    }
