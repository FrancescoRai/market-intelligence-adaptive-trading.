"""Evidence-grounded methodology rule-card library; extraction must be reviewed."""
from __future__ import annotations
import hashlib,json,re
from pathlib import Path
SCHEMA="methodology-rule-card/0.1.0"
def _canonical(d):
 return json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
def validate_rule_card(card):
 if not isinstance(card,dict): raise ValueError("card must be object")
 out=dict(card);out.pop("card_hash",None);out["schema_version"]=SCHEMA
 for k in ("card_id","methodology","title","source_document","source_sha256","source_location","definition","conditions","invalidation","limitations"):
  if not out.get(k): raise ValueError(f"{k} required")
 if not isinstance(out["conditions"],list) or not isinstance(out["invalidation"],list) or not isinstance(out["limitations"],list): raise ValueError("conditions/invalidation/limitations must be lists")
 status=out.get("review_status","UNREVIEWED")
 if status not in {"UNREVIEWED","REVIEWED","REJECTED"}: raise ValueError("unsupported review_status")
 if not isinstance(out.get("tags",[]),list): raise ValueError("tags must be list")
 if not isinstance(out.get("data_requirements",[]),list): raise ValueError("data_requirements must be list")
 out["review_status"]=status
 out["card_hash"]=hashlib.sha256(_canonical(out).encode()).hexdigest()
 return out
def persist_rule_card(root,card):
 validated=validate_rule_card(card); directory=Path(root)
 directory.mkdir(parents=True,exist_ok=True); path=directory/(validated["card_id"]+".json")
 payload=_canonical(validated)+"\n"
 if path.exists():
  if path.read_text(encoding="utf-8")!=payload: raise FileExistsError("rule card ID immutable; use a new ID for revisions")
 else:
  tmp=path.with_suffix(".tmp");tmp.write_text(payload,encoding="utf-8");tmp.replace(path)
 return path
def retrieve_rule_cards(root,*,methodology:str|None=None,tags:tuple[str,...]=(),reviewed_only:bool=False,limit:int=100):
 if limit<1 or limit>1000: raise ValueError("limit must be 1..1000")
 base=Path(root); results=[]
 if not base.exists(): return {"schema_version":"rule-card-retrieval/0.1.0","count":0,"cards":[]}
 for path in sorted(base.glob("*.json")):
  card=json.loads(path.read_text(encoding="utf-8")); checked=validate_rule_card(card)
  if checked["card_hash"]!=card.get("card_hash"): raise ValueError("card hash mismatch")
  if methodology and card.get("methodology","").lower()!=methodology.lower(): continue
  if tags and not set(tags).issubset(set(card.get("tags",[]))): continue
  if reviewed_only and card.get("review_status")!="REVIEWED": continue
  results.append(card)
 return {"schema_version":"rule-card-retrieval/0.1.0","count":len(results[:limit]),"cards":results[:limit],"retrieval":"exact methodology/tag filter; no semantic similarity implied"}
