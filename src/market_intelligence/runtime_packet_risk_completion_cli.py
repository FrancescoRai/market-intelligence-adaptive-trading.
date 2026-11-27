"""CLI for packet + explicit risk config + verified snapshot + immutable archive."""
from __future__ import annotations
import argparse,json
from .runtime_packet_risk_completion import run_packet_risk_completion
def main(argv=None):
    p=argparse.ArgumentParser(prog="miat-packet-risk-complete")
    p.add_argument("--packet",required=True);p.add_argument("--snapshot",required=True);p.add_argument("--controls",required=True);p.add_argument("--archive-dir",required=True);p.add_argument("--account-scope");p.add_argument("--recorded-at")
    a=p.parse_args(argv)
    r=run_packet_risk_completion(packet_path=a.packet,snapshot_path=a.snapshot,controls_path=a.controls,archive_dir=a.archive_dir,account_scope=a.account_scope,recorded_at=a.recorded_at)
    print(json.dumps(r,indent=2,ensure_ascii=False,default=str))
    return 0 if r.get("workflow_status")=="REVIEW_ARCHIVED_AND_VERIFIED" and r.get("status")=="PASS_FOR_SHADOW_REVIEW" else 2
if __name__=="__main__":raise SystemExit(main())
