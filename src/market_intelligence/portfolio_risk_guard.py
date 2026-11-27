"""Portfolio risk guard over caller-supplied position and account snapshots.
Fail-closed review-only limits. No broker interaction or execution actions.
"""
from __future__ import annotations
import hashlib, json, math

def _hash(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def _valid_limit(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value)) and value >= 0

def evaluate_portfolio_risk(*, positions, account_equity, as_of, limits):
    try:
        eq = float(account_equity)
    except (TypeError, ValueError):
        eq = float("nan")
    blockers = []
    warnings = []
    parsed = []
    gross = net = 0.0
    symbol_gross = {}
    if isinstance(account_equity, bool) or not math.isfinite(eq) or eq <= 0:
        blockers.append("INVALID_EQUITY")
    if not isinstance(limits, dict):
        blockers.append("LIMITS_NOT_MAPPING")
        limits = {}
    if not isinstance(positions, list):
        blockers.append("POSITIONS_NOT_LIST")
        positions = []
    for i, p in enumerate(positions):
        try:
            if not isinstance(p, dict): raise ValueError()
            symbol = str(p["symbol"]).upper()
            if not symbol.strip(): raise ValueError()
            if isinstance(p["signed_notional_account_currency"], bool) or isinstance(p["risk_amount_account_currency"], bool): raise ValueError()
            notional = float(p["signed_notional_account_currency"])
            risk = float(p["risk_amount_account_currency"])
            if not all(math.isfinite(v) for v in (notional, risk)) or risk < 0: raise ValueError()
            parsed.append({"symbol": symbol, "signed_notional": notional, "risk_amount": risk})
            gross += abs(notional); net += notional; symbol_gross[symbol] = symbol_gross.get(symbol, 0) + abs(notional)
        except Exception:
            blockers.append("INVALID_POSITION:" + str(i))
    max_gross = limits.get("max_gross_notional_equity_multiple")
    max_net = limits.get("max_net_notional_equity_multiple")
    max_risk = limits.get("max_open_risk_equity_fraction")
    max_symbol = limits.get("max_symbol_gross_equity_multiple")
    for key, value in [("max_gross_notional_equity_multiple", max_gross), ("max_net_notional_equity_multiple", max_net), ("max_open_risk_equity_fraction", max_risk), ("max_symbol_gross_equity_multiple", max_symbol)]:
        if value is not None and not _valid_limit(value):
            blockers.append("INVALID_LIMIT:" + key)
    totalrisk = sum(x["risk_amount"] for x in parsed)
    if math.isfinite(eq) and eq > 0:
        if _valid_limit(max_gross) and gross/eq > float(max_gross): blockers.append("GROSS_EXPOSURE_LIMIT")
        if _valid_limit(max_net) and abs(net)/eq > float(max_net): blockers.append("NET_EXPOSURE_LIMIT")
        if _valid_limit(max_risk) and totalrisk/eq > float(max_risk): blockers.append("OPEN_RISK_LIMIT")
        if _valid_limit(max_symbol):
            for sym, amt in symbol_gross.items():
                if amt/eq > float(max_symbol): blockers.append("SYMBOL_EXPOSURE_LIMIT:" + sym)
    missing_policy=[k for k in ("max_gross_notional_equity_multiple","max_net_notional_equity_multiple","max_open_risk_equity_fraction","max_symbol_gross_equity_multiple") if limits.get(k) is None]\n    status="BLOCKED" if blockers else "INCOMPLETE" if missing_policy else "PASS"\n    result = {"schema_version":"portfolio-risk-guard/0.1.2","as_of":as_of,"status":status,"blockers":sorted(set(blockers)),"missing_policy_limits":missing_policy,"warnings":warnings,"equity":eq if math.isfinite(eq) else None,"gross_notional":gross,"net_notional":net,"gross_equity_multiple":gross/eq if math.isfinite(eq) and eq>0 else None,"net_equity_multiple":net/eq if math.isfinite(eq) and eq>0 else None,"open_risk":totalrisk,"open_risk_equity_fraction":totalrisk/eq if math.isfinite(eq) and eq>0 else None,"symbol_gross":symbol_gross,"position_count":len(parsed),"limits":limits,"limitations":["Caller must supply reliable, reconciled positions and account values.","Notional and risk must already be converted to account currency.","No correlation aggregation, liquidity, margin, gap risk or execution costs included.","This guard does not size, open, close or modify positions."],"execution_authorized":False,"order_submission_allowed":False}
    result["guard_hash"] = _hash(result)
    return result
