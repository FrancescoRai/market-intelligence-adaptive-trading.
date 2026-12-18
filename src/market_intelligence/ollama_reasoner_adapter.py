"""Optional local-only Ollama adapter with strict JSON, citation and redirect guards."""
from __future__ import annotations
import ipaddress
import json
import math
from urllib.request import Request, HTTPRedirectHandler, ProxyHandler, build_opener
from urllib.error import URLError, HTTPError
from urllib.parse import urlparse
from .local_reasoner_contract import validate_reasoner_response

DEFAULT_ENDPOINT="http://127.0.0.1:11434/api/generate"
DEFAULT_NUM_CTX=4096
DEFAULT_NUM_PREDICT=512


class _RejectRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url,code,"local reasoner redirects are disabled",headers,fp)


def _reject_json_constant(value):
    raise ValueError(f"non-standard JSON constant is not accepted: {value}")


def _reject_duplicate_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key is not accepted: {key}")
        result[key]=value
    return result


def _validate_loopback_endpoint(endpoint):
    if not isinstance(endpoint,str) or not endpoint.strip():
        raise ValueError("local reasoner endpoint required")
    parsed=urlparse(endpoint)
    if parsed.scheme!="http" or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("local reasoner endpoint must be plain HTTP loopback without credentials/query/fragment")
    if parsed.hostname not in ("127.0.0.1","::1"):
        raise ValueError("local reasoner endpoint must be loopback")
    if parsed.path!="/api/generate":
        raise ValueError("local reasoner endpoint path must be /api/generate")
    try:
        port=parsed.port
    except ValueError as exc:
        raise ValueError("invalid local reasoner endpoint port") from exc
    if port is not None and not 1<=port<=65535:
        raise ValueError("invalid local reasoner endpoint port")
    if parsed.hostname in ("127.0.0.1","::1") and not ipaddress.ip_address(parsed.hostname).is_loopback:
        raise ValueError("local reasoner endpoint must be loopback")


def invoke_local_reasoner(request_packet:dict, *, model:str, endpoint:str=DEFAULT_ENDPOINT,
                          timeout_seconds:float=45.0,evidence_ids:set[str]|None=None)->dict:
    if not isinstance(request_packet,dict) or not isinstance(request_packet.get("request"),dict):
        raise ValueError("request packet must contain request envelope")
    if not isinstance(model,str) or not model.strip():
        raise ValueError("model name required")
    if isinstance(timeout_seconds,bool) or not isinstance(timeout_seconds,(int,float)) or not math.isfinite(float(timeout_seconds)) or timeout_seconds<=0:
        raise ValueError("timeout_seconds must be finite and positive")
    _validate_loopback_endpoint(endpoint)
    try:
        prompt=json.dumps(request_packet,ensure_ascii=False,sort_keys=True,allow_nan=False)
        body={"model":model.strip(),"prompt":prompt,"stream":False,"format":"json",
              "options":{"temperature":0,"num_ctx":DEFAULT_NUM_CTX,"num_predict":DEFAULT_NUM_PREDICT}}
        encoded=json.dumps(body,ensure_ascii=False,allow_nan=False).encode("utf-8")
    except (TypeError,ValueError) as exc:
        raise ValueError("reasoner request must be finite canonical JSON") from exc
    req=Request(endpoint,data=encoded,headers={"Content-Type":"application/json"},method="POST")
    try:
        opener=build_opener(ProxyHandler({}),_RejectRedirects())
        with opener.open(req,timeout=float(timeout_seconds)) as response:
            raw=response.read().decode("utf-8")
    except (URLError,HTTPError,TimeoutError,OSError) as exc:
        return {"status":"PROVIDER_UNAVAILABLE","error_type":type(exc).__name__,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    try:
        payload=json.loads(raw,parse_constant=_reject_json_constant,object_pairs_hook=_reject_duplicate_pairs)
        if not isinstance(payload,dict):
            raise ValueError("provider envelope must be object")
        answer=payload.get("response")
    except (TypeError,ValueError,json.JSONDecodeError) as exc:
        return {"status":"INVALID_PROVIDER_ENVELOPE","error_type":type(exc).__name__,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    try:
        parsed=json.loads(answer,parse_constant=_reject_json_constant,object_pairs_hook=_reject_duplicate_pairs) if isinstance(answer,str) else answer
    except (TypeError,ValueError,json.JSONDecodeError):
        return {"status":"INVALID_REASONER_JSON","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    validation=validate_reasoner_response(parsed,evidence_ids=evidence_ids or set())
    return {
        "status":"VALIDATED" if validation["valid"] else "REJECTED_VALIDATION",
        "model":model.strip(),"response":parsed,"validation":validation,
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,
    }
