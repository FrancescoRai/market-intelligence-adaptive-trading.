"""A424 descriptive aggregation of paper journal portfolio state; no PnL/execution."""
from __future__ import annotations
import hashlib,json
from decimal import Decimal,InvalidOperation

def summarize_paper_portfolio(snapshot):
    base={"schema_version":"paper-portfolio-summary/0.1.0","read_only":True,"execution_authorized":False,"trading_authorized":False,"live_trading_enabled":False}
    if not isinstance(snapshot,dict) or snapshot.get("status") not in {"SNAPSHOT_READY"}:
        return {**base,"status":"NOT_AVAILABLE","reason":"VALID_SNAPSHOT_REQUIRED","trade_count":0,"groups":[]}
    trades=snapshot.get("trades")
    if not isinstance(trades,list): return {**base,"status":"BLOCKED","reason":"TRADES_NOT_ARRAY","trade_count":0,"groups":[]}
    groups={}
    malformed=0
    for t in trades:
        if not isinstance(t,dict) or t.get("status") not in {"OPEN","CLOSED"}: malformed+=1; continue
        key=(str(t.get("instrument","UNSPECIFIED")),str(t.get("side","UNSPECIFIED")),str(t.get("status")))
        g=groups.setdefault(key,{"instrument":key[0],"side":key[1],"status":key[2],"count":0,"trade_ids":[],"aggregate_size":"0","closed_outcome_r_sum":None})
        g["count"]+=1;g["trade_ids"].append(str(t.get("trade_id")))
        try:
            d=Decimal(str(t.get("size")))
            if not d.is_finite() or d<=0: raise ValueError()
            g["aggregate_size"]=str(Decimal(g["aggregate_size"])+d)
        except (ValueError,TypeError,InvalidOperation): malformed+=1
        if key[2]=="CLOSED":
            try:
                r=Decimal(str(t.get("outcome_r")))
                if not r.is_finite(): raise ValueError()
                prev=Decimal(g["closed_outcome_r_sum"] or "0")
                g["closed_outcome_r_sum"]=str(prev+r)
            except (ValueError,TypeError,InvalidOperation): malformed+=1
    result=[groups[k] for k in sorted(groups)]
    packet={**base,"status":"SUMMARY_READY" if malformed==0 else "PARTIAL","trade_count":len(trades),"group_count":len(result),"malformed_trade_count":malformed,"groups":result,"limitations":["Aggregate size is a journal quantity, not broker exposure or risk.","Closed outcome-R sum is descriptive and is not P&L, expectancy, or validated performance."]}
    packet["summary_hash"]=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return packet
