"""Auditable registry for external research repositories; references only, no code ingestion."""
from __future__ import annotations
import hashlib,json
SCHEMA="research-reference-registry/0.1.0"
REQUIRED=("reference_id","repository_url","pattern","target_workstream","review_status","limitations")
STATUSES=("UNREVIEWED","REVIEWED","ADOPTED","REJECTED","DEFERRED")
def build_reference_entry(*,reference_id,repository_url,pattern,target_workstream,review_status="UNREVIEWED",limitations=(),license_status="UNVERIFIED",review_notes=""):
    if review_status not in STATUSES: raise ValueError("invalid review status")
    values={"schema_version":SCHEMA,"reference_id":reference_id,"repository_url":repository_url,"pattern":pattern,"target_workstream":target_workstream,"review_status":review_status,"limitations":list(limitations),"license_status":license_status,"review_notes":review_notes}
    values["reference_hash"]=hashlib.sha256(json.dumps(values,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return values
def validate_reference_registry(entries):
    issues=[]; seen=set()
    if not isinstance(entries,list): return {"status":"INVALID","issues":["ENTRIES_NOT_LIST"],"count":0}
    for i,e in enumerate(entries):
        if not isinstance(e,dict): issues.append({"index":i,"issue":"ENTRY_NOT_OBJECT"}); continue
        for key in REQUIRED:
            value=e.get(key)
            if key=="limitations":
                if not isinstance(value,list) or any(not isinstance(x,str) or not x.strip() for x in value): issues.append({"index":i,"issue":"INVALID_LIMITATIONS"})
            elif not isinstance(value,str) or not value.strip():
                issues.append({"index":i,"issue":"MISSING_"+key.upper()})
        rid=e.get("reference_id")
        if rid in seen: issues.append({"index":i,"issue":"DUPLICATE_REFERENCE_ID"})
        seen.add(rid)
        if e.get("review_status") not in STATUSES: issues.append({"index":i,"issue":"INVALID_REVIEW_STATUS"})
        if e.get("review_status")=="ADOPTED" and e.get("license_status") not in ("VERIFIED_COMPATIBLE","OWN_LICENSE_REVIEWED"): issues.append({"index":i,"issue":"ADOPTION_LICENSE_NOT_REVIEWED"})
    return {"status":"VALID" if not issues else "INVALID","count":len(entries),"issues":issues}
