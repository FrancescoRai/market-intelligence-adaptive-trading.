"""Opt-in local-only model invocation adapter for Ollama-compatible endpoints."""
from __future__ import annotations
import json,urllib.request,urllib.error
from urllib.parse import urlparse
from .local_agent_analysis_pipeline import prepare_local_agent_request,validate_local_agent_response

def invoke_local_model(perception,*,model,endpoint="http://127.0.0.1:11434/api/generate",timeout_seconds=120):
 if not isinstance(model,str) or not model.strip():return {"status":"BLOCKED","reason":"MODEL_NAME_REQUIRED","execution_authorized":False}
 req=prepare_local_agent_request(perception)
 parsed=urlparse(endpoint)
 if parsed.scheme!="http" or parsed.hostname not in {"localhost","127.0.0.1","::1"} or parsed.username or parsed.password:
  return {"schema_version":"local-model-invocation/0.1.0","model":model,"status":"BLOCKED","reason":"LOCAL_LOOPBACK_ENDPOINT_REQUIRED","execution_authorized":False,"order_submission_allowed":False}
 body={"model":model,"prompt":req["system_brief"],"stream":False,"format":"json","options":{"temperature":0.2}}
 result={"schema_version":"local-model-invocation/0.1.0","model":model,"status":"BLOCKED","execution_authorized":False,"order_submission_allowed":False}
 try:
  data=json.dumps(body).encode();request=urllib.request.Request(endpoint,data=data,headers={"Content-Type":"application/json"},method="POST")
  with urllib.request.urlopen(request,timeout=max(5,int(timeout_seconds))) as response:raw=json.loads(response.read().decode("utf-8"))
  output=json.loads(raw.get("response","")); validation=validate_local_agent_response(output,evidence_ids=req.get("evidence_ids"))
  result.update(status="RESPONSE_RECEIVED",analysis=output,validation=validation,model_response_metadata={k:raw.get(k) for k in ("model","created_at","done","total_duration","prompt_eval_count","eval_count") if k in raw})
  if validation.get("status")!="VALIDATED_REVIEW_ONLY":result["status"]="RESPONSE_REJECTED"
 except Exception as exc:result.update(status="BLOCKED",reason="LOCAL_MODEL_CALL_FAILED",error_type=type(exc).__name__)
 return result
