"""Single local review-only runner for the integrated shadow cycle.

All optional cross-domain inputs are local JSON snapshots. No network, broker
mutation, order submission, or live execution is performed by this CLI.
"""
from __future__ import annotations
import argparse
import json
from datetime import datetime,timezone
from pathlib import Path
from .runtime_shadow_cycle import run_runtime_shadow_cycle
from .settings import settings
from .mt5_adapter import _safe_symbol


def _reject_json_constant(value):
    raise ValueError(f"non-standard JSON constant is not accepted: {value}")


def _reject_duplicate_json_keys(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key is not accepted: {key}")
        result[key]=value
    return result


def _load_runtime_json(path, *, label, expected):
    if not path:
        return None
    target=Path(path).expanduser()
    try:
        with target.open("r",encoding="utf-8") as handle:
            value=json.load(handle,parse_constant=_reject_json_constant,object_pairs_hook=_reject_duplicate_json_keys)
    except (OSError,UnicodeError,json.JSONDecodeError,ValueError) as exc:
        raise ValueError(f"{label} input cannot be read as strict JSON: {type(exc).__name__}: {exc}") from exc
    if expected=="mapping" and not isinstance(value,dict):
        raise ValueError(f"{label} must contain a JSON object")
    if expected=="list" and not isinstance(value,list):
        raise ValueError(f"{label} must contain a JSON array")
    if expected=="calendar" and not isinstance(value,(dict,list)):
        raise ValueError(f"{label} must contain a JSON object envelope or array")
    return value


def main(argv=None):
    p=argparse.ArgumentParser(prog="miat-shadow-run")
    p.add_argument("--symbol",required=True)
    p.add_argument("--timeframes",default="M15,H1,H4,D1")
    p.add_argument("--as-of",default=None)
    p.add_argument("--market-data-root",default=None)
    p.add_argument("--output",default=None)
    p.add_argument("--event-calendar-json",default=None,help="Local verified event calendar JSON; a clean PASS requires source/source_as_of/max_source_age_seconds/complete and events array")
    p.add_argument("--event-price-rows-json",default=None,help="Local event-aligned OHLC observations JSON array")
    p.add_argument("--portfolio-snapshot-json",default=None,help="Local JSON object: observed_at, max_age_seconds, account_equity, positions, limits")
    p.add_argument("--portfolio-stress-json",default=None,help="Local JSON object: observed_at, max_age_seconds, exposures, scenarios")
    p.add_argument("--candidate-risk-inputs-json",default=None,help="Local JSON wrapper referencing a hashed snapshot package and explicit risk-control file")
    p.add_argument("--paper-orders-db",default=None,help="Optional read-only order-intent SQLite journal for paper performance in the runtime packet")
    p.add_argument("--paper-execution-journal-db",default=None,help="Optional read-only paper execution event journal paired with --paper-orders-db")
    p.add_argument("--paper-valuation-input-json",default=None,help="Optional explicit PIT instrument/FX valuation evidence for paper outcomes")
    p.add_argument("--methodology-evidence-json",default=None,help="Local source-backed methodology evidence JSON array")
    p.add_argument("--indicator-evidence-json",default=None,help="Local observed TradingView indicator outputs; preserved as evidence only, never interpreted as votes/signals")
    p.add_argument("--forecast-templates-json",default=None,help="Explicit forecast-template/0.1.0 records with frozen horizon and measurable evaluation rule")
    p.add_argument("--invoke-local-model",action="store_true",help="Opt-in local-only Ollama reasoner; output remains advisory and cannot alter risk/decision gates")
    p.add_argument("--local-model",default=None,help="Installed Ollama model tag, e.g. a locally available Qwen or DeepSeek tag")
    p.add_argument("--local-reasoner-endpoint",default="http://127.0.0.1:11434/api/generate")
    p.add_argument("--local-reasoner-timeout-seconds",type=float,default=180)
    a=p.parse_args(argv)
    tfs=tuple(x.strip().upper() for x in a.timeframes.split(",") if x.strip())
    if not tfs:
        p.error("at least one timeframe is required")
    cutoff=a.as_of or datetime.now(timezone.utc).isoformat()
    try:
        event_calendar=_load_runtime_json(a.event_calendar_json,label="event calendar",expected="calendar")
        event_price_rows=_load_runtime_json(a.event_price_rows_json,label="event price rows",expected="list")
        portfolio_snapshot=_load_runtime_json(a.portfolio_snapshot_json,label="portfolio snapshot",expected="mapping")
        portfolio_stress=_load_runtime_json(a.portfolio_stress_json,label="portfolio stress",expected="mapping")
        if a.candidate_risk_inputs_json:
            from .runtime_candidate_risk_input_loader import load_runtime_candidate_risk_inputs
            try:
                candidate_risk_inputs=load_runtime_candidate_risk_inputs(
                    a.candidate_risk_inputs_json,as_of=cutoff,instrument=a.symbol)
            except (OSError,ValueError,TypeError,KeyError) as exc:
                # Preserve the review cycle but fail the candidate-risk gate closed.
                candidate_risk_inputs={"_loader_error":f"{type(exc).__name__}: {exc}"}
        else:
            candidate_risk_inputs=None
        methodology_evidence=_load_runtime_json(a.methodology_evidence_json,label="methodology evidence",expected="list")
        indicator_evidence_records=_load_runtime_json(a.indicator_evidence_json,label="indicator evidence",expected="list")
        forecast_templates=_load_runtime_json(a.forecast_templates_json,label="forecast templates",expected="list")
        paper_valuation_input=_load_runtime_json(a.paper_valuation_input_json,label="paper valuation input",expected="mapping")

        if portfolio_snapshot is not None:
            required={"observed_at","max_age_seconds","account_equity","positions","limits"}
            missing=sorted(required.difference(portfolio_snapshot))
            if missing:
                raise ValueError("portfolio snapshot missing required fields: "+", ".join(missing))
        if portfolio_stress is not None:
            required={"observed_at","max_age_seconds","exposures","scenarios"}
            missing=sorted(required.difference(portfolio_stress))
            if missing:
                raise ValueError("portfolio stress snapshot missing required fields: "+", ".join(missing))

        data_root=Path(a.market_data_root).expanduser() if a.market_data_root else None
        packet=run_runtime_shadow_cycle(
            symbol=a.symbol,timeframes=tfs,as_of=cutoff,market_data_root=data_root,
            event_calendar=event_calendar,event_price_rows=event_price_rows,
            methodology_evidence=methodology_evidence,
            indicator_evidence_records=indicator_evidence_records,
            forecast_templates=forecast_templates,
            portfolio_positions=portfolio_snapshot.get("positions") if portfolio_snapshot else None,
            portfolio_equity=portfolio_snapshot.get("account_equity") if portfolio_snapshot else None,
            portfolio_limits=portfolio_snapshot.get("limits") if portfolio_snapshot else None,
            portfolio_observed_at=portfolio_snapshot.get("observed_at") if portfolio_snapshot else None,
            portfolio_max_age_seconds=portfolio_snapshot.get("max_age_seconds") if portfolio_snapshot else None,
            portfolio_stress_exposures=portfolio_stress.get("exposures") if portfolio_stress else None,
            portfolio_stress_scenarios=portfolio_stress.get("scenarios") if portfolio_stress else None,
            portfolio_stress_observed_at=portfolio_stress.get("observed_at") if portfolio_stress else None,
            portfolio_stress_max_age_seconds=portfolio_stress.get("max_age_seconds") if portfolio_stress else None,
            candidate_risk_inputs=candidate_risk_inputs,
            paper_orders_db=a.paper_orders_db,
            paper_execution_journal_db=a.paper_execution_journal_db,
            paper_valuation_input=paper_valuation_input,
            invoke_local_model=a.invoke_local_model,local_model=a.local_model,
            local_reasoner_endpoint=a.local_reasoner_endpoint,
            local_reasoner_timeout_seconds=a.local_reasoner_timeout_seconds,
        )
        out=Path(a.output).expanduser() if a.output else settings.data_dir/"runtime_shadow_cycle"/_safe_symbol(a.symbol)/"latest-review.json"
        out.parent.mkdir(parents=True,exist_ok=True)
        serialized=json.dumps(packet,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+"\n"
        temporary=out.with_suffix(out.suffix+".tmp")
        temporary.write_text(serialized,encoding="utf-8")
        temporary.replace(out)
        print(json.dumps({"status":packet.get("status"),"instrument":packet.get("instrument"),"as_of":packet.get("as_of"),"packet_hash":packet.get("packet_hash"),"packet_path":str(out),"candidate_admission":packet.get("cycle_gate_summary",{}).get("candidate_admission"),"local_reasoner_status":packet.get("local_reasoner_result",{}).get("status"),"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},indent=2))
        return 0 if packet.get("status")=="REVIEW_ONLY_READY" else 2
    except (ValueError,TypeError,OverflowError,OSError,KeyError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"FAILED","error":f"{type(exc).__name__}: {exc}","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False},indent=2))
        return 1


if __name__=="__main__":
    raise SystemExit(main())
