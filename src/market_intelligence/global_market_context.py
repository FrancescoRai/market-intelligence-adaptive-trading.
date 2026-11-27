"""Point-in-time global market context aggregator from normalized local domain snapshots.

This is a deterministic integration layer, not a directional prediction model.
It keeps domain coverage, freshness, provenance and conflicts explicit.
"""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json
from pathlib import Path

DOMAINS = ("equities", "rates", "central_banks", "macro", "options", "positioning",
           "intermarket", "news_geopolitics", "sentiment", "commodities", "crypto")
SCHEMA_VERSION = "global-market-context/0.1.0"

def _utc(value):
    if not isinstance(value, str): raise ValueError("timestamp must be ISO string")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timestamp must be timezone-aware")
    return dt.astimezone(timezone.utc)

def _hash(payload):
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),
      ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def load_domain_snapshots(root: Path, as_of: str):
    cutoff=_utc(as_of); domains={}; issues=[]
    for domain in DOMAINS:
        folder=root/domain
        files=sorted(folder.glob("*.json")) if folder.exists() else []
        records=[]
        for path in files:
            try:
                payload=json.loads(path.read_text(encoding="utf-8"))
                items=payload.get("observations",[]) if isinstance(payload,dict) else None
                if not isinstance(items,list): raise ValueError("observations must be a list")
                for item in items:
                    if not isinstance(item,dict): raise ValueError("observation must be object")
                    available=_utc(item.get("available_at"))
                    observed=_utc(item.get("observed_at"))
                    if available>cutoff: continue
                    if not isinstance(item.get("values"),dict): raise ValueError("values must be object")
                    records.append({"observation_id":item.get("observation_id"),
                        "source":item.get("source"),"observed_at":observed.isoformat(),
                        "available_at":available.isoformat(),"values":item["values"],
                        "provenance":item.get("provenance",path.name)})
            except (OSError,ValueError,TypeError,json.JSONDecodeError) as exc:
                issues.append({"domain":domain,"file":path.name,"error":str(exc)})
        records.sort(key=lambda x:(x["available_at"],str(x["source"]),str(x["observation_id"])))
        domains[domain]={"status":"AVAILABLE" if records else "NOT_AVAILABLE",
                         "count":len(records),"records":records,
                         "latest_available_at":records[-1]["available_at"] if records else None}
    total=sum(x["count"] for x in domains.values())
    payload={"schema_version":SCHEMA_VERSION,"as_of":cutoff.isoformat(),
       "domains":domains,"coverage":{"configured_domains":len(DOMAINS),
       "available_domains":sum(1 for x in domains.values() if x["count"]),
       "observation_count":total,"missing_domains":[d for d,x in domains.items() if not x["count"]],
       "issues":issues},"status":"AVAILABLE" if total else "INSUFFICIENT_DATA",
       "limitations":["Snapshots are locally supplied; no external feeds are fetched here.",
       "Coverage is not a confidence score or market-direction vote.",
       "Records after as_of are excluded based on available_at."]}
    payload["context_hash"]=_hash(payload)
    return payload

def build_global_market_context(root: Path, *, as_of: str):
    return load_domain_snapshots(Path(root),as_of)
