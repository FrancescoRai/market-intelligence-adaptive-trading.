"""Batch replay evaluator and transparent summary; research-only."""
from __future__ import annotations
from .causal_replay import replay_trade, ReplayError
from .paper_metrics import evaluate_closed_paper_results

class ReplayLabError(ValueError):pass

def evaluate_replay_batch(*,setups,candle_map):
    if not isinstance(setups,list) or not setups:raise ReplayLabError("setups list required")
    if not isinstance(candle_map,dict):raise ReplayLabError("candle_map required")
    outputs=[]
    for setup in setups:
        if not isinstance(setup,dict):raise ReplayLabError("setup invalid")
        ident=setup.get("setup_id")
        if not isinstance(ident,str) or not ident:raise ReplayLabError("setup_id required")
        candles=candle_map.get(ident)
        if not isinstance(candles,list):raise ReplayLabError("candles missing for setup")
        try:
            result=replay_trade(side=setup.get("side"),entry=setup.get("entry"),stop=setup.get("stop"),target=setup.get("target"),candles=candles,entry_at=setup.get("entry_at"),costs_r=setup.get("costs_r",0))
        except ReplayError as exc:raise ReplayLabError(f"{ident}: {exc}") from exc
        result["setup_id"]=ident
        outputs.append(result)
    closed=sorted([{"status":"CLOSED","closed_at":x["exit_time"],"outcome_r":x["net_r"]} for x in outputs if x["status"]=="CLOSED"],key=lambda x:x["closed_at"])
    metrics=evaluate_closed_paper_results(closed)
    return {"schema":"replay-lab/0.1","setups_count":len(outputs),"closed_count":len(closed),"open_count":len(outputs)-len(closed),"results":outputs,"metrics":{"total":metrics.total,"wins":metrics.wins,"losses":metrics.losses,"breakeven":metrics.breakeven,"win_rate":str(metrics.win_rate) if metrics.win_rate is not None else None,"expectancy_r":str(metrics.expectancy_r) if metrics.expectancy_r is not None else None,"profit_factor":str(metrics.profit_factor) if metrics.profit_factor is not None else None,"max_drawdown_r":str(metrics.max_drawdown_r) if metrics.max_drawdown_r is not None else None},"trading_authorized":False,"validation_claim":"NOT_ESTABLISHED"}
