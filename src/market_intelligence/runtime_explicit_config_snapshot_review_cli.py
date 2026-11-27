"""CLI for review using explicit risk config and a decision JSON file."""
import argparse,json\nfrom pathlib import Path
from .runtime_explicit_config_snapshot_review import review_from_files
def main():
 p=argparse.ArgumentParser(prog="miat-risk-review-snapshot-config");p.add_argument("--snapshot",required=True);p.add_argument("--controls",required=True);p.add_argument("--decision",required=True);p.add_argument("--account-scope");p.add_argument("--archive-dir",default=None);p.add_argument("--recorded-at",default=None)
 a=p.parse_args()
 r=review_from_files(snapshot_path=a.snapshot,controls_path=a.controls,decision_path=a.decision,expected_account_scope=a.account_scope)
 if a.archive_dir:\n  from .runtime_risk_review_artifact_store import persist_review_artifact\n  r["artifact_persistence"]=persist_review_artifact(a.archive_dir,r,recorded_at=a.recorded_at)\n print(json.dumps({k:v for k,v in r.items() if k not in ("risk_review",)},indent=2,default=str))
 return 0 if r.get("status")=="PASS_FOR_SHADOW_REVIEW" else 2
if __name__=="__main__":raise SystemExit(main())
