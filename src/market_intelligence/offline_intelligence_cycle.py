"""Single offline intelligence cycle over existing local OHLC Parquet.

Composes acquisition-free context, conditional scenarios, thesis, outlook and
artifact lineage into one inspectable operational packet. No network, MT5 or
order execution.
"""
from __future__ import annotations
import json
from pathlib import Path
from datetime import datetime, timezone
from .offline_parquet_review_workflow import run_offline_parquet_review
from .market_outlook_engine import build_market_outlook
from .artifact_lineage import build_lineage_manifest, verify_lineage_manifest
from .settings import settings\nfrom .mt5_adapter import _safe_symbol

DEFAULT_HORIZONS=[
 {"horizon":"intraday","timeframe":"M15","monitor_conditions":[],"invalidation_conditions":[]},
 {"horizon":"short_term","timeframe":"H1","monitor_conditions":[],"invalidation_conditions":[]},
 {"horizon":"swing","timeframe":"H4","monitor_conditions":[],"invalidation_conditions":[]},
 {"horizon":"macro_structure","timeframe":"D1","monitor_conditions":[],"invalidation_conditions":[]},
]

def _persist(root:Path, name:str, payload:dict)->Path:
 root.mkdir(parents=True,exist_ok=True)
 path=root/(name+".json")
 content=json.dumps(payload,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n"
 if path.exists():
  if path.read_text(encoding="utf-8")!=content:raise FileExistsError(f"artifact collision: {path}")
 else:
  tmp=path.with_suffix(".json.tmp");tmp.write_text(content,encoding="utf-8");tmp.replace(path)
 return path

def run_offline_intelligence_cycle(*,symbol:str,timeframes:tuple[str,...]=("M15","H1","H4","D1"),as_of:str|None=None,horizons:list[dict]|None=None)->dict:
 base=run_offline_parquet_review(symbol=symbol,timeframes=timeframes,as_of=as_of)
 data=settings.data_dir
 # Retrieve persisted thesis and context by content hashes returned by base workflow.
 thesis=json.loads(Path(base["thesis_snapshot"]).read_text(encoding="utf-8"))
 context=json.loads(Path(base["context_snapshot"]).read_text(encoding="utf-8"))
 scenarios=json.loads(Path(base["scenario_snapshot"]).read_text(encoding="utf-8"))
 outlook=build_market_outlook(thesis,horizons or DEFAULT_HORIZONS,as_of=base["as_of"])
 safe_symbol=_safe_symbol(symbol)\n outlook_path=_persist(data/"offline_outlook"/safe_symbol,outlook["outlook_hash"],outlook)
 artifacts=[\n  {"artifact_id":"context","role":"context","path":base["context_snapshot"],"schema_version":context.get("schema_version"),"observed_at":base["as_of"]},\n  {"artifact_id":"scenarios","role":"scenario","path":base["scenario_snapshot"],"parent_artifact_ids":["context"],"schema_version":scenarios.get("schema_version"),"observed_at":base["as_of"]},\n  {"artifact_id":"thesis","role":"other","path":base["thesis_snapshot"],"parent_artifact_ids":["context","scenarios"],"schema_version":thesis.get("schema_version"),"observed_at":base["as_of"]},\n  {"artifact_id":"outlook","role":"other","path":str(outlook_path),"parent_artifact_ids":["thesis"],"schema_version":outlook.get("schema_version"),"observed_at":base["as_of"]},\n ]\n if base.get("review_path") and Path(base["review_path"]).is_file():\n  artifacts.append({"artifact_id":"review","role":"review","path":base["review_path"],"parent_artifact_ids":["context","scenarios"],"schema_version":"review-report","observed_at":base["as_of"]})\n lineage=build_lineage_manifest(instrument=symbol,as_of=base["as_of"],artifacts=artifacts)\n # Avoid assuming report_path is a file if the bridge has not persisted it.
 checks=verify_lineage_manifest(lineage,verify_files=True)
 lineage_path=_persist(data/"offline_lineage"/safe_symbol,lineage["manifest_hash"],lineage)
 cycle={"schema_version":"offline-intelligence-cycle/0.1.0","instrument":symbol,"as_of":base["as_of"],"source_mode":"LOCAL_PARQUET_OFFLINE","review":base,"thesis":thesis,"outlook":outlook,"outlook_path":str(outlook_path),"lineage_manifest":lineage,"lineage_path":str(lineage_path),"lineage_verification":checks,"status":"COMPOSED_REQUIRES_RUNTIME_VALIDATION","live_trading_enabled":False,"execution_authorized":False,"limitations":["Thesis remains heuristic and non-probabilistic.","Outlook cards do not claim price targets or calibrated odds.","Data sourcing is offline Parquet only; macro/news/intermarket/positioning/sentiment integrations are not yet unified.","Artifact lineage includes only successfully materialized artifacts; the review report is referenced separately if no path is available."]}
 return cycle
