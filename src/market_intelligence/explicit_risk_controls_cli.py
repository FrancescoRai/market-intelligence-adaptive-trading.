"""Validate explicit operator risk controls without running a review."""
import argparse,json
from .explicit_risk_controls_loader import load_explicit_risk_controls
def main():
 p=argparse.ArgumentParser(prog="miat-validate-risk-controls");p.add_argument("path");p.add_argument("--account-scope")
 a=p.parse_args()
 try:r=load_explicit_risk_controls(a.path,expected_account_scope=a.account_scope)
 except Exception as exc:
  print(json.dumps({"status":"BLOCKED","reason_codes":["CONFIGURATION_INVALID"],"error_type":type(exc).__name__,"execution_authorized":False},indent=2));return 2
 print(json.dumps({k:v for k,v in r.items() if k not in ("policy","proposal","exposure_policy")}|{"policy":r["policy"].__dict__,"proposal":r["proposal"].__dict__,"exposure_policy":r["exposure_policy"].__dict__},indent=2,default=str))
 return 0
if __name__=="__main__":raise SystemExit(main())
