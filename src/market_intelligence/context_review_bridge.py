"""Local review bridge: contextual snapshots into the unified review pipeline."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json

from .unified_intelligence_review_pipeline import run_unified_review


def _utc(value: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp must be ISO text")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must include timezone")
    return parsed.astimezone(timezone.utc)


def review_context_scenario_bundle(context: dict, scenarios: dict, *, as_of: str | None = None, output_dir: str | Path | None = None) -> dict:
    if not isinstance(context, dict) or context.get("schema_version") != "integrated-market-context/0.1.0":
        raise ValueError("context schema mismatch")
    if not isinstance(scenarios, dict) or scenarios.get("schema_version") != "conditional-scenarios/0.1.0":
        raise ValueError("scenario schema mismatch")
    cutoff = as_of or datetime.now(timezone.utc).isoformat()
    if _utc(context["as_of"]) > _utc(cutoff):
        raise ValueError("context is newer than review cutoff")
    if _utc(scenarios["as_of"]) > _utc(cutoff):
        raise ValueError("scenario bundle newer than review cutoff")
    candidates = scenarios.get("candidates", [])
    if not isinstance(candidates, list):
        raise ValueError("scenario candidates must be a list")
    result = run_unified_review(as_of=cutoff, decisions=[], scenarios=candidates, forecasts=[], risk_reviews={}, operational_inputs={})
    result["context_hash"] = context.get("bundle_hash")
    result["scenario_hash"] = scenarios.get("bundle_hash")
    result["limitations"] = list(result.get("limitations", [])) + [
        "Bridge does not create forecasts, decisions, or risk approvals.",
        "Context/scenario-only review is incomplete and blocked by design.",
    ]
    body = dict(result)
    body.pop("report_hash", None)
    result["report_hash"] = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()
    if output_dir:
        root = Path(output_dir)
        root.mkdir(parents=True, exist_ok=True)
        path = root / (result["report_hash"] + ".json")
        encoded = json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\\n"
        if path.exists():
            prior = json.loads(path.read_text(encoding="utf-8"))
            if prior.get("report_hash") != result["report_hash"] or path.read_text(encoding="utf-8") != encoded:
                raise FileExistsError("review report collision or tampering")
        else:
            tmp = path.with_suffix(".json.tmp")
            tmp.write_text(encoded, encoding="utf-8")
            tmp.replace(path)
        result["report_path"] = str(path)
    return result
