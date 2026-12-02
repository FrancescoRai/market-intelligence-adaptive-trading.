"""Integrated packet -> pre-risk gate -> risk review -> final audit -> archive. Review-only."""
from __future__ import annotations
import json, hashlib
from pathlib import Path
from .runtime_completion_audit import audit_packet_pre_risk_readiness, audit_runtime_packet
from .runtime_explicit_config_snapshot_review import review_snapshot_with_explicit_config
from .runtime_risk_review_artifact_store import persist_review_artifact, verify_review_artifact

def run_packet_risk_completion(*, packet_path, snapshot_path, controls_path, archive_dir, account_scope=None, recorded_at=None):
    base={"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    try: packet=json.loads(Path(packet_path).read_text(encoding="utf-8"))
    except Exception as exc:return {**base,"status":"BLOCKED","reason_codes":["PACKET_READ_FAILURE"],"error_type":type(exc).__name__}
    if not isinstance(packet,dict):return {**base,"status":"BLOCKED","reason_codes":["PACKET_NOT_OBJECT"]}
    if any(packet.get(k) is not False for k in ("execution_authorized","order_submission_allowed","live_trading_enabled")):return {**base,"status":"BLOCKED","reason_codes":["PACKET_EXECUTION_FLAGS_NOT_DISABLED"]}
    claimed=packet.get("packet_hash")
    if not isinstance(claimed,str) or len(claimed)!=64:return {**base,"status":"BLOCKED","reason_codes":["PACKET_HASH_MISSING_OR_INVALID"]}
    core={k:v for k,v in packet.items() if k!="packet_hash"}
    try:actual=hashlib.sha256(json.dumps(core,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()
    except Exception as exc:return {**base,"status":"BLOCKED","reason_codes":["PACKET_CANONICALIZATION_FAILURE"],"error_type":type(exc).__name__}
    if actual!=claimed:return {**base,"status":"BLOCKED","reason_codes":["PACKET_HASH_MISMATCH"]}
    decision=packet.get("decision_assessment")
    if not isinstance(decision,dict) or decision.get("classification")!="TRADE_CANDIDATE":return {**base,"status":"BLOCKED","reason_codes":["PACKET_DECISION_NOT_CANDIDATE"]}
    readiness=audit_packet_pre_risk_readiness(packet)
    if readiness.get("status")!="PRE_RISK_READY":return {**base,"status":"BLOCKED","reason_codes":["PACKET_PRE_RISK_READINESS_INCOMPLETE"],"pre_risk_audit":readiness}
    review=review_snapshot_with_explicit_config(snapshot_path=snapshot_path,controls_path=controls_path,decision=decision,expected_account_scope=account_scope)
    review={**review,**base}
    final_packet=dict(packet)
    final_packet["risk_review"]={"status":review.get("status"),"reason_codes":review.get("reason_codes",[]),"snapshot_hash":review.get("snapshot_hash"),"config_hash":review.get("config_hash")}
    sealed_core={k:v for k,v in final_packet.items() if k!="packet_hash"}
    final_packet["packet_hash"]=hashlib.sha256(json.dumps(sealed_core,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()
    final_audit=audit_runtime_packet(final_packet)
    review["packet_hash"]=final_packet["packet_hash"]
    review["pre_risk_readiness"]=readiness
    review["final_completion_audit"]=final_audit
    review["packet_completion_status"]=final_audit.get("status")
    review["packet_completion_percentage"]=final_audit.get("completion_percentage")
    review["workflow_schema"]="packet-risk-completion/0.2.0"
    if review.get("status")!="PASS_FOR_SHADOW_REVIEW" or final_audit.get("status")!="REVIEW_COMPLETE":
        return {**review,"status":"BLOCKED","reason_codes":review.get("reason_codes",[])+["FINAL_COMPLETION_AUDIT_INCOMPLETE"],"workflow_status":"NOT_ARCHIVED"}
    try:
        persisted=persist_review_artifact(archive_dir,review,recorded_at=recorded_at)
    except Exception as exc:
        return {**review,**base,"status":"BLOCKED","reason_codes":list(review.get("reason_codes",[]))+["REVIEW_ARTIFACT_PERSISTENCE_FAILURE"],"error_type":type(exc).__name__,"workflow_status":"ARCHIVE_FAILED"}
    verification=verify_review_artifact(persisted["path"]) if persisted.get("path") else {"status":"INVALID"}
    if verification.get("status")!="VALID":
        return {**review,**base,"status":"BLOCKED","reason_codes":list(review.get("reason_codes",[]))+["REVIEW_ARTIFACT_VERIFICATION_FAILURE"],"artifact_persistence":persisted,"artifact_verification":verification,"workflow_status":"ARCHIVE_VERIFICATION_FAILED"}
    return {**review,"artifact_persistence":persisted,"artifact_verification":verification,"workflow_status":"REVIEW_ARCHIVED_AND_VERIFIED",**base}
