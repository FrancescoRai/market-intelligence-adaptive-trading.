"""Integrated packet-to-risk-review workflow. No execution; fail-closed."""
from __future__ import annotations
import json, hashlib
from pathlib import Path
from .runtime_completion_audit import audit_runtime_packet
from .runtime_explicit_config_snapshot_review import review_snapshot_with_explicit_config
from .runtime_risk_review_artifact_store import persist_review_artifact, verify_review_artifact

def run_packet_risk_completion(*, packet_path, snapshot_path, controls_path, archive_dir, account_scope=None, recorded_at=None):
    base={"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    try:
        packet=json.loads(Path(packet_path).read_text(encoding="utf-8"))
    except Exception as exc:
        return {**base,"status":"BLOCKED","reason_codes":["PACKET_READ_FAILURE"],"error_type":type(exc).__name__}
    if not isinstance(packet,dict):
        return {**base,"status":"BLOCKED","reason_codes":["PACKET_NOT_OBJECT"]}
    if any(packet.get(k) is not False for k in ("execution_authorized","order_submission_allowed","live_trading_enabled")):
        return {**base,"status":"BLOCKED","reason_codes":["PACKET_EXECUTION_FLAGS_NOT_DISABLED"]}
    claimed=packet.get("packet_hash")
    if not isinstance(claimed,str) or len(claimed)!=64:
        return {**base,"status":"BLOCKED","reason_codes":["PACKET_HASH_MISSING_OR_INVALID"]}
    core={k:v for k,v in packet.items() if k!="packet_hash"}
    try:
        actual=hashlib.sha256(json.dumps(core,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()
    except Exception as exc:
        return {**base,"status":"BLOCKED","reason_codes":["PACKET_CANONICALIZATION_FAILURE"],"error_type":type(exc).__name__}
    if actual!=claimed:
        return {**base,"status":"BLOCKED","reason_codes":["PACKET_HASH_MISMATCH"]}
    completion=audit_runtime_packet(packet)
    if completion.get("status")!="REVIEW_COMPLETE":
        return {**base,"status":"BLOCKED","reason_codes":["PACKET_COMPLETION_AUDIT_INCOMPLETE"],"completion_audit":completion}
    decision=packet.get("decision_assessment")
    if not isinstance(decision,dict) or decision.get("classification")!="TRADE_CANDIDATE":
        return {**base,"status":"BLOCKED","reason_codes":["PACKET_DECISION_NOT_CANDIDATE"],"completion_audit":completion}
    review=review_snapshot_with_explicit_config(snapshot_path=snapshot_path,controls_path=controls_path,decision=decision,expected_account_scope=account_scope)
    review["packet_hash"]=packet.get("packet_hash")
    review["packet_completion_status"]=completion.get("status")
    review["packet_completion_percentage"]=completion.get("completion_percentage")
    review["workflow_schema"]="packet-risk-completion/0.1.0"
    review.update(base)
    persisted=persist_review_artifact(archive_dir,review,recorded_at=recorded_at)
    verification=verify_review_artifact(persisted["path"]) if persisted.get("path") else {"status":"INVALID"}
    return {**review,"artifact_persistence":persisted,"artifact_verification":verification,
            "workflow_status":"REVIEW_ARCHIVED_AND_VERIFIED" if verification.get("status")=="VALID" else "ARCHIVE_VERIFICATION_FAILED",
            "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
