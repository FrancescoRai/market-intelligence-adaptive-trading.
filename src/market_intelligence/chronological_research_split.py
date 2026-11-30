"""A418 chronological research split manifest validator (pure, no data execution)."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json

def _dt(v):
    if not isinstance(v,str): raise ValueError("ISO timestamp required")
    x=datetime.fromisoformat(v.replace("Z","+00:00"))
    if x.tzinfo is None or x.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return x.astimezone(timezone.utc)

def build_chronological_split_manifest(*,dataset_fingerprint,periods,embargo_seconds=0):
    if not isinstance(dataset_fingerprint,str) or len(dataset_fingerprint)!=64: raise ValueError("dataset fingerprint required")
    if not isinstance(periods,list) or len(periods)<2: raise ValueError("at least two chronological periods required")
    if isinstance(embargo_seconds,bool) or not isinstance(embargo_seconds,int) or embargo_seconds<0: raise ValueError("embargo_seconds must be nonnegative integer")
    rows=[]; previous_end=None
    for i,p in enumerate(periods):
        if not isinstance(p,dict): raise ValueError("period must be object")
        label=p.get("label")
        if not isinstance(label,str) or not label.strip(): raise ValueError("period label required")
        start,end=_dt(p.get("start")), _dt(p.get("end"))
        if end<=start: raise ValueError("period end must follow start")
        if previous_end is not None and start<=previous_end: raise ValueError("period overlap or nonchronological ordering")
        if previous_end is not None and (start-previous_end).total_seconds()<embargo_seconds: raise ValueError("embargo gap too short")
        rows.append({"label":label,"start":start.isoformat(),"end":end.isoformat(),"role":p.get("role","UNSPECIFIED")})
        previous_end=end
    payload={"schema_version":"chronological-research-split/0.1.0","dataset_fingerprint":dataset_fingerprint,
      "periods":rows,"embargo_seconds":embargo_seconds,"chronological":True,"random_shuffling":False,
      "status":"MANIFEST_ONLY","validation_claim":"NOT_ESTABLISHED","research_only":True,
      "learning_enabled":False,"trading_authorized":False,"execution_authorized":False}
    payload["manifest_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
    return payload
