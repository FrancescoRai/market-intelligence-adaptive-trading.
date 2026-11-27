"""Optional local Ollama adapter. Network access is restricted to configured local endpoint."""
from __future__ import annotations
import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from urllib.parse import urlparse
from .local_reasoner_contract import validate_reasoner_response
DEFAULT_ENDPOINT="http://127.0.0.1:11434/api/generate"
def invoke_local_reasoner(request_packet:dict, *, model:str, endpoint:str=DEFAULT_ENDPOINT, timeout_seconds:float=45.0, evidence_ids:set[str]|None=None)->dict:
    if not isinstance(request_packet,dict) or not isinstance(request_packet.get("request"),dict):
        raise ValueError("request packet must contain request envelope")
    if not isinstance(model,str) or not model.strip(): raise ValueError("model name required")
    parsed_endpoint=urlparse(endpoint)
    if parsed_endpoint.scheme!="http" or parsed_endpoint.hostname not in ("127.0.0.1","localhost","::1"):
        raise ValueError("local reasoner endpoint must resolve to loopback")
    prompt=json.dumps(request_packet,ensure_ascii=False,sort_keys=True)
    body={"model":model,"prompt":prompt,"stream":False,"format":"json","options":{"temperature":0}}
    req=Request(endpoint,data=json.dumps(body).encode("utf-8"),headers={"Content-Type":"application/json"},method="POST")
    try:
        with urlopen(req,timeout=timeout_seconds) as response:
            raw=response.read().decode("utf-8")
    except (URLError,HTTPError,TimeoutError,OSError) as exc:
        return {"status":"PROVIDER_UNAVAILABLE","error_type":type(exc).__name__,"execution_authorized":False,"live_trading_enabled":False}
    try:
        payload=json.loads(raw); answer=payload.get("response")
    except Exception as exc:
        return {"status":"INVALID_PROVIDER_ENVELOPE","error_type":type(exc).__name__,"execution_authorized":False}
    try:
        parsed=json.loads(answer) if isinstance(answer,str) else answer
    except json.JSONDecodeError:
        return {"status":"INVALID_REASONER_JSON","execution_authorized":False,"live_trading_enabled":False}
    validation=validate_reasoner_response(parsed,evidence_ids=evidence_ids or set())
    return {"status":"VALIDATED" if validation["valid"] else "REJECTED_VALIDATION","model":model,"response":parsed,"validation":validation,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
