"""Opt-in, loopback-only Ollama invocation with bounded strict JSON handling."""
from __future__ import annotations

import json
import math
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from .local_agent_analysis_pipeline import prepare_local_agent_request, validate_local_agent_response

MAX_RESPONSE_BYTES = 8 * 1024 * 1024
MAX_SCHEMA_REPAIR_ATTEMPTS = 1
DEFAULT_NUM_CTX = 4096
DEFAULT_NUM_PREDICT = 768


class _RejectRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, "local model redirects are disabled", headers, fp)


def _reject_constant(value):
    raise ValueError(f"non-standard JSON constant is not accepted: {value}")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key is not accepted: {key}")
        result[key] = value
    return result


def _validate_endpoint(endpoint):
    if not isinstance(endpoint, str) or not endpoint.strip():
        raise ValueError("local model endpoint required")
    parsed = urlparse(endpoint)
    if (parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "::1"}
            or parsed.username or parsed.password or parsed.query or parsed.fragment
            or parsed.path != "/api/generate"):
        raise ValueError("local model endpoint must be plain HTTP loopback /api/generate")
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError("invalid local model endpoint port") from exc
    if port is not None and not 1 <= port <= 65535:
        raise ValueError("invalid local model endpoint port")


def _blocked(reason, *, error_type=None):
    result = {"schema_version": "local-model-invocation/0.5.0", "status": "BLOCKED",
              "reason": reason, "execution_authorized": False,
              "order_submission_allowed": False, "live_trading_enabled": False}
    if error_type:
        result["error_type"] = error_type
    return result


def invoke_local_model(perception, *, model, endpoint="http://127.0.0.1:11434/api/generate",
                       timeout_seconds=120):
    if not isinstance(model, str) or not model.strip():
        return _blocked("MODEL_NAME_REQUIRED")
    if (isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float))
            or not math.isfinite(float(timeout_seconds)) or timeout_seconds <= 0):
        return _blocked("INVALID_TIMEOUT")
    try:
        _validate_endpoint(endpoint)
    except ValueError as exc:
        return _blocked("LOCAL_LOOPBACK_ENDPOINT_REQUIRED", error_type=type(exc).__name__)
    try:
        req = prepare_local_agent_request(perception)
        prompt = req["system_brief"]
    except (TypeError, ValueError, KeyError) as exc:
        return _blocked("INVALID_LOCAL_MODEL_REQUEST", error_type=type(exc).__name__)

    try:
        opener = build_opener(ProxyHandler({}), _RejectRedirects())
    except (TypeError, ValueError) as exc:
        return _blocked("LOCAL_TRANSPORT_SETUP_FAILED", error_type=type(exc).__name__)

    deadline = time.monotonic() + float(timeout_seconds)
    for attempt in range(MAX_SCHEMA_REPAIR_ATTEMPTS + 1):
        try:
            body = {"model": model.strip(), "prompt": prompt, "stream": False,
                    "format": "json", "options": {"temperature": 0,
                    "num_ctx": DEFAULT_NUM_CTX, "num_predict": DEFAULT_NUM_PREDICT}}
            encoded = json.dumps(body, ensure_ascii=False, allow_nan=False).encode("utf-8")
            request = Request(endpoint, data=encoded,
                              headers={"Content-Type": "application/json", "Accept": "application/json"},
                              method="POST")
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return _blocked("LOCAL_MODEL_CALL_TIMEOUT", error_type="TimeoutError")
            with opener.open(request, timeout=remaining) as response:
                raw_bytes = response.read(MAX_RESPONSE_BYTES + 1)
            if len(raw_bytes) > MAX_RESPONSE_BYTES:
                return _blocked("PROVIDER_RESPONSE_TOO_LARGE")
            envelope = json.loads(raw_bytes.decode("utf-8"), parse_constant=_reject_constant,
                                  object_pairs_hook=_unique_object)
        except TimeoutError as exc:
            return _blocked("LOCAL_MODEL_CALL_TIMEOUT", error_type=type(exc).__name__)
        except (URLError, HTTPError, OSError, UnicodeDecodeError) as exc:
            return _blocked("LOCAL_MODEL_CALL_FAILED", error_type=type(exc).__name__)
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            return _blocked("INVALID_PROVIDER_ENVELOPE", error_type=type(exc).__name__)
        if not isinstance(envelope, dict) or not isinstance(envelope.get("response"), str):
            return _blocked("INVALID_PROVIDER_ENVELOPE")

        try:
            output = json.loads(envelope["response"], parse_constant=_reject_constant,
                                object_pairs_hook=_unique_object)
        except (TypeError, ValueError, json.JSONDecodeError) as exc:
            if attempt < MAX_SCHEMA_REPAIR_ATTEMPTS and time.monotonic() < deadline:
                prompt += ("\n\nSCHEMA REPAIR ATTEMPT: The previous response was invalid JSON. "
                           "Regenerate the complete response as one valid JSON object following FINAL RESPONSE CONTRACT exactly. "
                           "Keep every field concise, do not add fields, and do not invent evidence IDs.")
                continue
            return _blocked("INVALID_REASONER_JSON", error_type=type(exc).__name__)
        validation = validate_local_agent_response(
            output,
            evidence_ids=req.get("evidence_ids"),
            required_news_evidence_ids=req.get("required_news_evidence_ids"),
            observations_available=req.get("observations_available",False),
        )
        metadata = {key: envelope[key] for key in
            ("model", "created_at", "done", "total_duration", "prompt_eval_count", "eval_count")
            if key in envelope}
        if validation.get("status") == "VALIDATED_REVIEW_ONLY":
            return {"schema_version": "local-model-invocation/0.5.0",
                    "model": model.strip(), "status": "RESPONSE_RECEIVED",
                    "analysis": output, "validation": validation,
                    "model_response_metadata": metadata, "schema_repair_attempts": attempt,
                    "execution_authorized": False, "order_submission_allowed": False,
                    "live_trading_enabled": False}
        if attempt < MAX_SCHEMA_REPAIR_ATTEMPTS:
            if time.monotonic() >= deadline:
                return {"schema_version": "local-model-invocation/0.5.0",
                        "model": model.strip(), "status": "RESPONSE_REJECTED", "analysis": output,
                        "validation": validation, "model_response_metadata": metadata,
                        "schema_repair_attempts": attempt, "reason": "REPAIR_TIMEOUT_BUDGET_EXHAUSTED",
                        "execution_authorized": False, "order_submission_allowed": False,
                        "live_trading_enabled": False}
            # Echo only validator error codes, never untrusted model text or IDs.
            error_codes = sorted({str(error).split(":", 1)[0] for error in validation.get("errors", [])})
            prompt += ("\n\nSCHEMA REPAIR ATTEMPT: The previous response failed validation with these error codes: "
                       + json.dumps(error_codes) + ". Regenerate the complete response from the original evidence pack. "
                       "Follow FINAL RESPONSE CONTRACT exactly; do not add fields, omit required fields, invent evidence IDs, "
                       "or include any authorization/execution instruction. If evidence is insufficient, explicitly say "
                       "INSUFFICIENT_DATA and list missing data plus a no-trade condition.")
            continue
        return {"schema_version": "local-model-invocation/0.5.0",
                "model": model.strip(), "status": "RESPONSE_REJECTED", "analysis": output,
                "validation": validation, "model_response_metadata": metadata,
                "schema_repair_attempts": attempt, "execution_authorized": False,
                "order_submission_allowed": False, "live_trading_enabled": False}
