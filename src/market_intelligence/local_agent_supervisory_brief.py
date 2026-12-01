"""Grounded supervisory brief for local MIATS AI; operational conscience as policy, not sentience."""
from __future__ import annotations
import hashlib,json
SCHEMA="local-agent-supervisory-brief/0.1.0"
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def build_supervisory_brief(*,perception,consciousness,learning_context=None,order_intents=None,portfolio_state=None,operator_objectives=None):
 if not isinstance(perception,dict) or not isinstance(consciousness,dict):raise ValueError("perception and operational packet required")
 if perception.get("cutoff") and consciousness.get("as_of") and perception["cutoff"]!=consciousness["as_of"]:raise ValueError("cutoff mismatch")
 instrument=perception.get("instrument") or consciousness.get("instrument")
 cutoff=perception.get("cutoff") or consciousness.get("as_of")
 posture=consciousness.get("system_posture","UNKNOWN")
 constraints={"posture":posture,"blockers":consciousness.get("blockers",[]),"warnings":consciousness.get("warnings",[]),"capabilities":consciousness.get("capabilities",{}),"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 brief={"schema_version":SCHEMA,"instrument":instrument,"as_of":cutoff,"supervisory_constraints":constraints,"perception":perception,"historical_learning_context":learning_context,"order_intents":order_intents or [],"portfolio_state":portfolio_state,"operator_objectives":operator_objectives or [],
 "mandate":["Maintain a coherent view of the market, not merely a signal.","Separate source fact, observation, interpretation, hypothesis, forecast and unknown.","Compare competing scenarios and state triggers, invalidations, evidence quality and time horizons.","Inspect multi-timeframe, macro, cross-asset, positioning, volatility, liquidity, methodology and event context when present; identify unavailable domains rather than fabricating.","Track candidate and order-intent lifecycles as administrative state only; never imply an order was submitted or filled unless explicitly verified in supplied records.","Use historical feedback only as contextual evidence; do not silently change methodology, thresholds or risk settings.","Explicitly consider no-trade, defer, cancel and reassess dispositions as legitimate.","Surface contradictions, missing evidence, stale inputs, temporal inconsistencies and potential biases.","Propose the next highest-value analysis or operational task with rationale; avoid repetitive micro-tasks.","Do not invent prices, sources, outcomes, fills, probabilities, broker capabilities or account state."],
 "output_structure":["executive_market_state","facts_and_evidence","cross_domain_interpretation","primary_hypothesis","alternative_hypotheses","scenario_set_with_triggers_and_invalidations","forecast_review","candidate_and_order_intent_review","portfolio_and_exposure_context","no_trade_or_abstention_conditions","data_and_knowledge_gaps","uncertainties_and_conflicts","what_changes_the_view","priority_next_actions","operator_escalations"],
 "decision_rule":"If system posture is BLOCKED, diagnose blockers and produce analysis only; do not recommend transition to paper activation. LIMITED posture must prominently disclose missing/stale domains. COHERENT is not a trade signal and never grants execution permission.",
 "ai_role":"Advisory analysis and supervisory coordination. Deterministic system controls and the human operator retain authority.",
 "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 brief["brief_hash"]=_hash(brief);return brief
