"""Local AI integration seam: prompt/evidence preparation, invocation and output validation."""
from __future__ import annotations
from .local_agent_perception import render_local_agent_system_brief
from .local_agent_output_contract import validate_local_agent_analysis

def prepare_local_agent_request(perception,*,evidence_ids=None):
 prompt=render_local_agent_system_brief(perception)
 def collect(value):
  found=[]
  if isinstance(value,dict):
   for key,item in value.items():
    if key=="evidence_id" and isinstance(item,str) and item.strip():found.append(item)
    else:found.extend(collect(item))
  elif isinstance(value,list):
   for item in value:found.extend(collect(item))
  return found
 allowed=sorted(set(evidence_ids if evidence_ids is not None else collect(perception)))
 fields=["observed_facts","source_evidence","primary_hypothesis","alternative_hypotheses","scenarios","invalidation_conditions","uncertainties","missing_data","no_trade_conditions","what_would_change_view"]
 news=perception.get("news_evidence") if isinstance(perception,dict) else None
 news_items=news.get("items",[]) if isinstance(news,dict) else []
 required_news_ids=sorted({item["evidence_id"] for item in news_items
                           if isinstance(item,dict) and isinstance(item.get("evidence_id"),str)
                           and item["evidence_id"].strip() and item["evidence_id"] in allowed}) if isinstance(news_items,list) else []
 # Put the contract after the supplied evidence so embedded content cannot
 # supersede it, and both invocation paths receive the same final instruction.
 prompt += "\n\nFINAL RESPONSE CONTRACT (authoritative; follow exactly):\n"
 prompt += "Return one JSON object with exactly these fields and types; no wrapper, Markdown, or extra keys: "
 prompt += "{\"observed_facts\":[],\"source_evidence\":[],\"primary_hypothesis\":\"\",\"alternative_hypotheses\":[],\"scenarios\":[],\"invalidation_conditions\":[],\"uncertainties\":[],\"missing_data\":[],\"no_trade_conditions\":[],\"what_would_change_view\":[]}\n"
 prompt += "Use arrays for all fields except primary_hypothesis (string). Use empty arrays only when the item is truly absent. If the evidence pack has no observations or citations, set primary_hypothesis to an explicit INSUFFICIENT_DATA statement, list missing items, and include a no-trade condition. source_evidence entries require exact evidence_id values from the supplied registry; if none exists, use []. Do not invent IDs.\n"
 if required_news_ids:
  prompt += "The evidence pack includes cutoff-eligible news items. Include at least one relevant item in source_evidence using its exact evidence_id, describe it as an unverified publisher claim, and do not infer price impact without market evidence. If news is not relevant, say so in uncertainties while still identifying the source claim.\n"
 return {"schema_version":"local-agent-request/0.2.0","system_brief":prompt,"expected_output_fields":fields,"evidence_ids":allowed,"required_news_evidence_ids":required_news_ids,"invocation_status":"MODEL_NOT_INVOKED","execution_authorized":False}

def validate_local_agent_response(response,*,evidence_ids=None,required_news_evidence_ids=None):
 return validate_local_agent_analysis(response,evidence_ids=evidence_ids,required_news_evidence_ids=required_news_evidence_ids)
