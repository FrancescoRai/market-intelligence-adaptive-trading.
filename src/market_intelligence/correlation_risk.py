"""Correlation concentration review from explicit, aligned return observations.

This is a descriptive veto/review calculation, not a portfolio optimizer.
No correlation is inferred from missing or misaligned observations.
"""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Mapping, Sequence

@dataclass(frozen=True)
class CorrelationRiskResult:
    status: str
    reason_codes: tuple[str, ...]
    correlations: Mapping[str, Decimal]
    flagged_pairs: tuple[tuple[str, str, Decimal], ...]
    pair_risk_amounts: tuple[tuple[str, str, Decimal], ...]
    observation_count: int

def _decimal(value):
    if isinstance(value, bool) or value is None:
        return None
    try: d=Decimal(str(value))
    except (InvalidOperation,ValueError,TypeError): return None
    return d if d.is_finite() else None

def _pearson(xs, ys):
    n=len(xs)
    if n<2: return None
    mx=sum(xs)/n; my=sum(ys)/n
    dx=[x-mx for x in xs]; dy=[y-my for y in ys]
    vx=sum(x*x for x in dx); vy=sum(y*y for y in dy)
    if vx<=0 or vy<=0: return None
    return sum(x*y for x,y in zip(dx,dy))/(vx*vy).sqrt()

def assess_correlation_concentration(
    stop_risk_by_symbol: Mapping[str, Decimal],
    returns_by_symbol: Mapping[str, Sequence[Decimal]],
    *,
    threshold: Decimal = Decimal("0.80"),
    min_observations: int = 30,
) -> CorrelationRiskResult:
    reasons=[]
    t=_decimal(threshold)
    risks={}
    for symbol, raw in stop_risk_by_symbol.items():
        if not isinstance(symbol,str) or not symbol.strip():
            reasons.append("SYMBOL_INVALID"); continue
        value=_decimal(raw)
        if value is None or value<0: reasons.append("RISK_AMOUNT_INVALID")
        else: risks[symbol]=value
    if t is None or t<=0 or t>1: reasons.append("CORRELATION_THRESHOLD_INVALID")
    if isinstance(min_observations,bool) or not isinstance(min_observations,int) or min_observations<2:
        reasons.append("MIN_OBSERVATIONS_INVALID")
    if not risks: reasons.append("RISK_INPUTS_EMPTY")
    series={}
    for symbol in risks:
        raw=returns_by_symbol.get(symbol)
        if raw is None: reasons.append("RETURN_SERIES_MISSING"); continue
        vals=[_decimal(x) for x in raw]
        if any(v is None for v in vals): reasons.append("RETURN_SERIES_INVALID"); continue
        series[symbol]=vals
    lengths={len(v) for v in series.values()}
    if len(lengths)>1: reasons.append("RETURN_SERIES_LENGTH_MISMATCH")
    n=next(iter(lengths),0)
    if n<min_observations: reasons.append("OBSERVATION_COUNT_BELOW_MINIMUM")
    corr={}; flagged=[]; pairrisk=[]
    if not reasons:
        symbols=sorted(risks)
        for i,a in enumerate(symbols):
            for b in symbols[i+1:]:
                value=_pearson(series[a],series[b])
                if value is None:
                    reasons.append("CORRELATION_UNDEFINED"); continue
                corr[f"{a}|{b}"]=value
                if abs(value)>=t:
                    flagged.append((a,b,value))
                    pairrisk.append((a,b,risks[a]+risks[b]))
    status="INSUFFICIENT_DATA" if reasons else ("REVIEW_REQUIRED" if flagged else "NO_HIGH_CORRELATION_PAIRS")
    return CorrelationRiskResult(status,tuple(sorted(set(reasons))),corr,tuple(flagged),tuple(pairrisk),n)

def correlation_risk_to_dict(result: CorrelationRiskResult) -> dict:
    return {"schema_version":"correlation-concentration-review/0.1",
      "status":result.status,"reason_codes":list(result.reason_codes),
      "correlations":{k:str(v) for k,v in result.correlations.items()},
      "flagged_pairs":[{"symbols":[a,b],"correlation":str(c)} for a,b,c in result.flagged_pairs],
      "pair_risk_amounts":[{"symbols":[a,b],"combined_stop_risk":str(r)} for a,b,r in result.pair_risk_amounts],
      "observation_count":result.observation_count,
      "execution_authorized":False}
