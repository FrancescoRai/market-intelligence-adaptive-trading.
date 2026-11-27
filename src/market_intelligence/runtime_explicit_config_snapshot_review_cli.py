"""CLI for review using explicit risk config and a decision JSON file."""
import argparse,json
from .runtime_explicit_config_snapshot_review import review_from_files
def main():
 p=argparse.ArgumentParser(prog="miat-risk-review-snapshot-config");p.add_argument("--snapshot",required=True);p.add_argument("--controls",required=True);p.add_argument("--decision",required=True);p.add_argument("--account-scope")
 a=p.parse_args()
 r=review_from_files(snapshot_path=a.snapshot,controls_path=a.controls,decision_path=a.decision,expected_account_scope=a.account_scope)
 print(json.dumps({k:v for k,v in r.items() if k not in ("risk_review",)},indent=2,default=str))
 return 0 if r.get("status")=="PASS_FOR_SHADOW_REVIEW" else 2
if __name__=="__main__":raise SystemExit(main())
