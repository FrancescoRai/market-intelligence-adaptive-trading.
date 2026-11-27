"""CLI for review-only risk evaluation from snapshot and explicit controls."""
import argparse,json
from pathlib import Path
from .runtime_risk_controls_file_bridge import review_snapshot_with_controls_file
def main():
 p=argparse.ArgumentParser(prog="miat-review-risk-package")
 p.add_argument("snapshot");p.add_argument("controls");p.add_argument("decision_json")
 p.add_argument("--account-scope",required=True)
 a=p.parse_args()
 try:
  decision=json.loads(Path(a.decision_json).read_text(encoding="utf-8"))
  result=review_snapshot_with_controls_file(snapshot_path=a.snapshot,controls_path=a.controls,expected_account_scope=a.account_scope,decision=decision)
 except Exception as exc:
  result={"status":"BLOCKED","reason_codes":["CLI_INPUT_INVALID"],"error_type":type(exc).__name__,"execution_authorized":False,"order_submission_allowed":False}
 print(json.dumps(result,indent=2,default=str))
 return 0 if result.get("status")=="PASS_FOR_SHADOW_REVIEW" else 2
if __name__=="__main__":raise SystemExit(main())
