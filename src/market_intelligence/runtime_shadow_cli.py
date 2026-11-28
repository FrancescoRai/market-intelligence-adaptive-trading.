"""Compatibility entrypoint delegating to the canonical integrated runner."""
from __future__ import annotations


def main(argv=None):
    from .runtime_shadow_runner_cli import main as run_canonical_shadow_cycle
    return run_canonical_shadow_cycle(argv)


if __name__=="__main__":
    raise SystemExit(main())
