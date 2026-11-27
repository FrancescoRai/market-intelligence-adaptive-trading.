"""CLI to verify and reconstruct a persisted risk snapshot package, review-only."""
from __future__ import annotations
import argparse,json
from .risk_snapshot_package_loader import load_verified_risk_snapshot
def main():
 p=argparse.ArgumentParser(prog="miat-load-risk-snapshot");p.add_argument("path");p.add_argument("--account-scope");p.add_argument("--symbol")
 a=p.parse_args()
 r=load_verified_risk_snapshot(a.path,expected_account_scope=a.account_scope,expected_symbol=a.symbol)
 print(json.dumps({k:v for k,v in r.items() if k not in ("account","instruments","exposure_snapshot")},indent=2,default=str))
 return 0 if r["status"]=="SNAPSHOTS_RECONSTRUCTED_REVIEW_ONLY" else 2
if __name__=="__main__":raise SystemExit(main())
