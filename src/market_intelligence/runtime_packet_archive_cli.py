"""CLI for verifying immutable runtime packet archive."""
import argparse,json
from .runtime_packet_archive_audit import verify_runtime_packet_archive
def main(argv=None):
 p=argparse.ArgumentParser(prog="miat-audit-archive");p.add_argument("root");a=p.parse_args(argv)
 r=verify_runtime_packet_archive(a.root);print(json.dumps(r,indent=2,ensure_ascii=False,allow_nan=False));return 2 if r["status"] in {"INVALID","EMPTY"} else 0
if __name__=="__main__":raise SystemExit(main())
