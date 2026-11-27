"""Deterministic market-vision summary of integrated multi-timeframe context."""
from __future__ import annotations
import hashlib,json

def build_market_vision(context,*,as_of=None):
 tfs=context.get("timeframes",{}) if isinstance(context,dict) else {}; observations=[];missing=[];regimes={}
 for tf,block in sorted(tfs.items()):
  regime=block.get("latest_regime","UNKNOWN");features=block.get("features",[]);latest=features[-1] if features else {};swings=block.get("confirmed_swings",[])
  if not latest:missing.append(tf)
  observations.append({"timeframe":tf,"regime":regime,"latest_available_bar":block.get("latest_available_bar"),"latest_feature_observation":latest,"confirmed_swing_count":len(swings),"latest_confirmed_swings":swings[-4:]})
  if regime not in ("UNKNOWN",None):regimes[str(regime)]=regimes.get(str(regime),0)+1
 consensus=max(regimes,key=regimes.get) if regimes else "UNKNOWN";agreement=regimes.get(consensus,0)/len(observations) if observations else 0
 payload={"schema_version":"market-vision/0.1.0","instrument":context.get("instrument"),"as_of":as_of or context.get("as_of"),"context_status":context.get("status"),"timeframe_observations":observations,"regime_distribution":regimes,"dominant_regime_label":consensus,"regime_label_agreement_ratio":agreement,"missing_or_empty_timeframes":missing,"multi_timeframe_regime_conflict":len(regimes)>1,"data_quality":context.get("quality"),"continuity":context.get("continuity"),"multi_timeframe_context":context.get("multi_timeframe_context"),"limitations":["Regime agreement is descriptive only and is not a directional probability.","Market-vision interpretation inherits context feature limitations and cutoff constraints.","No execution or trade recommendation."]}
 payload["vision_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,default=str).encode()).hexdigest();payload["execution_authorized"]=False
 return payload
