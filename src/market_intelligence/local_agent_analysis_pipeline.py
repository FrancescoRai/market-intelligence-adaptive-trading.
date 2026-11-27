"""Local AI integration seam: prompt/evidence preparation, invocation and output validation."""
from __future__ import annotations
from .local_agent_perception import render_local_agent_system_brief
from .local_agent_output_contract import validate_local_agent_analysis

def prepare_local_agent_request(perception,*,evidence_ids=None):
 prompt=render_local_agent_system_brief(perception)
 return {"schema_version":"local-agent-request/0.1.0","system_brief":prompt,"expected_output_fields":["observed_facts","source_evidence","primary_hypothesis","alternative_hypotheses","scenarios","invalidation_conditions","uncertainties","missing_data","no_trade_conditions","what_would_change_view"],"evidence_ids":list(evidence_ids or [x.get("evidence_id") for x in perception.get("knowledge_evidence",[]) if isinstance(x,dict)]),"invocation_status":"MODEL_NOT_INVOKED","execution_authorized":False}

def validate_local_agent_response(response,*,evidence_ids=None):
 return validate_local_agent_analysis(response,evidence_ids=evidence_ids)
