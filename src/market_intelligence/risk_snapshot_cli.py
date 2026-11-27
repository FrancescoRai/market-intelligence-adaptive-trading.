"""Command-line entry point for explicit, read-only MT5 snapshot capture."""
import argparse,json

def main():
 p=argparse.ArgumentParser(prog="miat-risk-snapshot");p.add_argument("--symbol",required=True);p.add_argument("--account-scope",required=True);p.add_argument("--terminal-path");p.add_argument("--tick-value-currency");p.add_argument("--tick-value-unit");a=p.parse_args()
 metadata={a.symbol:(a.tick_value_currency,a.tick_value_unit)} if a.tick_value_currency and a.tick_value_unit else None
 from .runtime_risk_snapshot_bridge import acquire_risk_snapshots
 r=acquire_risk_snapshots(symbol=a.symbol,account_scope=a.account_scope,terminal_path=a.terminal_path,tick_value_metadata_by_symbol=metadata)
 print(json.dumps({"status":r["status"],"snapshot_hash":r.get("snapshot_hash"),"reason_codes":r.get("reason_codes"),"execution_authorized":False},indent=2));return 0 if r["status"]!="BLOCKED" else 2
if __name__=="__main__":raise SystemExit(main())
