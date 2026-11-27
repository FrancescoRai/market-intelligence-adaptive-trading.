"""Describe directional consistency among decision/evidence timeframe snapshots."""
import hashlib,json
SCHEMA="decision-cross-timeframe-consistency/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def compare_timeframe_biases(bias_by_timeframe):
 valid={str(k):v for k,v in (bias_by_timeframe or {}).items() if v in {"BULLISH","BEARISH"}}
 bull=sum(v=="BULLISH" for v in valid.values());bear=sum(v=="BEARISH" for v in valid.values());n=len(valid)
 p={"schema_version":SCHEMA,"timeframe_count":n,"bias_by_timeframe":valid,"bullish_count":bull,"bearish_count":bear,"agreement_ratio":max(bull,bear)/n if n else None,"conflict_ratio":min(bull,bear)/n if n else None,"state":"NO_DIRECTIONAL_DATA" if not n else "CONSISTENT" if bull==0 or bear==0 else "MIXED"}
 p["comparison_hash"]=_hash(p);return p
