"""Unified read-only cognition workflow composing context, review, thesis and outlook.

All input artifacts are caller supplied and frozen. No fetch, trade or execution.
"""
from __future__ import annotations
import hashlib,json
from .market_review import build_market_review
from .market_thesis_synthesis import synthesize_market_thesis
from .market_outlook_engine import build_market_outlook

SCHEMA="cognition-workflow/0.1.0"

def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def build_cognition_workflow(context_snapshot,evidence_graph,scenario_definitions=None,hypothesis_definitions=None,outlook_horizons=None):
 if not isinstance(context_snapshot,dict) or not isinstance(evidence_graph,dict):raise ValueError("context and graph objects required")
 if context_snapshot.get("instrument")!=evidence_graph.get("instrument") or context_snapshot.get("as_of")!=evidence_graph.get("as_of"):raise ValueError("context and evidence graph must share instrument and cutoff")
 review=build_market_review(evidence_graph,scenario_definitions or [],context_snapshot,hypothesis_definitions)
 thesis=synthesize_market_thesis(context_snapshot,review.get("scenarios"),as_of=evidence_graph["as_of"])
 outlook=build_market_outlook(thesis,outlook_horizons,as_of=evidence_graph["as_of"]) if outlook_horizons else None
 payload={"schema_version":SCHEMA,"instrument":evidence_graph["instrument"],"as_of":evidence_graph["as_of"],"review":review,"thesis":thesis,"outlook":outlook,"component_status":{"review":"COMPOSED","thesis":"COMPOSED","outlook":"COMPOSED" if outlook else "NOT_CONFIGURED"},"risk":"NOT_ASSESSED","execution":"DISABLED","live_trading_enabled":False,"input_fingerprint":_hash({"context":context_snapshot,"graph":evidence_graph,"scenario_definitions":scenario_definitions or [],"hypothesis_definitions":hypothesis_definitions or [],"outlook_horizons":outlook_horizons})}
 payload["workflow_hash"]=_hash(payload)
 return payload
