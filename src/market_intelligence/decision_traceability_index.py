"""Point-in-time index from evidence source/methodology to immutable decisions."""
from datetime import datetime, timezone


def _utc(value):
    if not isinstance(value,str) or not value.strip(): raise ValueError("timezone-aware timestamp required")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None or dt.utcoffset() is None: raise ValueError("timezone-aware timestamp required")
    return dt.astimezone(timezone.utc)


def build_decision_traceability_index(records,*,cutoff):
    target=_utc(cutoff);index={};skipped=0;skipped_refs=0
    for decision in records or []:
        if not isinstance(decision,dict):
            skipped+=1;continue
        try: decision_at=_utc(decision.get("decision_at") or decision.get("as_of"))
        except (TypeError,ValueError):
            skipped+=1;continue
        if decision_at>target:
            skipped+=1;continue
        information_cutoff=decision.get("information_cutoff") or decision.get("decision_at")
        try: info_at=_utc(information_cutoff)
        except (TypeError,ValueError):
            skipped+=1;continue
        did=decision.get("decision_id")
        for ref in decision.get("evidence_refs",[]) or []:
            if not isinstance(ref,dict):
                skipped_refs+=1;continue
            try: available=_utc(ref.get("available_at"))
            except (TypeError,ValueError):
                skipped_refs+=1;continue
            if available>info_at or available>target:
                skipped_refs+=1;continue
            key=str(ref.get("source_id") or ref.get("source_group") or ref.get("methodology") or "UNSPECIFIED")
            index.setdefault(key,[]).append({"decision_id":did,"ref_id":ref.get("ref_id"),
                "methodology":ref.get("methodology"),"source":ref.get("source"),
                "available_at":available.isoformat()})
    for key in index:
        index[key].sort(key=lambda row:(row["available_at"],str(row.get("decision_id")),str(row.get("ref_id"))))
    return {"schema_version":"decision-traceability-index/0.2.0","cutoff":target.isoformat(),
        "sources":index,"skipped_records":skipped,"skipped_references":skipped_refs,
        "causal_claims":False,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
