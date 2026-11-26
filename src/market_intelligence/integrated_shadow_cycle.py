"""A-312 review-only cycle composition and content-addressed persistence."""
import hashlib,json,os
from pathlib import Path
from .decision_risk_bridge import build_bridge
from .outcome_metrics import calculate_metrics
from .adaptive_review import aggregate_by_dimension
from .feedback_guard import assess_feedback
def _canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def run_cycle(bundle:dict)->dict:
 if not isinstance(bundle,dict):raise ValueError("bundle must be object")
 allowed={"as_of","review","risk_observation","decision_observation","closed_observations","feedback_meta","feedback_thresholds"};extra=set(bundle)-allowed
 if extra:raise ValueError("unknown bundle keys: "+",".join(sorted(extra)))
 bridge=build_bridge(as_of=bundle.get("as_of",""),review=bundle.get("review",{}),risk_observation=bundle.get("risk_observation",{}),decision_observation=bundle.get("decision_observation"))
 obs=bundle.get("closed_observations",[]);metrics=calculate_metrics(obs);groups=aggregate_by_dimension(obs,"methodology") if obs else {"status":"EMPTY","group_count":0,"groups":[]}
 meta=bundle.get("feedback_meta",{});meta={k:meta[k] for k in ("causal_valid","point_in_time_clean","reconciled") if k in meta}\n guard=assess_feedback({**metrics,**meta,"group_count":groups.get("group_count",0)},**bundle.get("feedback_thresholds",{}))
 packet={"schema_version":"integrated-shadow-cycle/0.1.0","bridge":bridge,"outcome_metrics":metrics,"methodology_review":groups,"feedback_guard":guard,"execution_authorized":False,"live_trading_enabled":False,"limitations":["Review-only cycle; no broker action or adaptive parameter changes."]}
 packet["packet_hash"]=hashlib.sha256(_canon(packet).encode()).hexdigest();return packet
def persist_cycle(packet:dict,root:str|Path)->Path:
 if not isinstance(packet,dict) or packet.get("schema_version")!="integrated-shadow-cycle/0.1.0":raise ValueError("invalid packet")
 expected=hashlib.sha256(_canon({k:v for k,v in packet.items() if k!="packet_hash"}).encode()).hexdigest()
 if packet.get("packet_hash")!=expected:raise ValueError("packet hash mismatch")
 p=Path(root)/f"{expected}.json";p.parent.mkdir(parents=True,exist_ok=True);data=_canon(packet)+"\n"
 if p.exists():
  if p.read_text(encoding="utf-8")!=data:raise FileExistsError("content-address collision")
  return p
 temp=p.with_suffix(".tmp")
 with temp.open("xb") as f:f.write(data.encode());f.flush();os.fsync(f.fileno())
 temp.replace(p);return p
