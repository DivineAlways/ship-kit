"""Deterministic gate: run every check in .ship-kit.json -> "gate", in order, and fail if any fails.

Used by agents (definition of done), CI, a pre-push hook, or an out-of-loop relay before it
commits. Checks with an empty "cmd" are reported as "not configured", never as passed.

Usage: python scripts/gate.py [--only Name,Name] [--keep-going]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated check names")
    ap.add_argument("--keep-going", action="store_true", help="run all checks even after a failure")
    args = ap.parse_args()

    cfg_path = ROOT / ".ship-kit.json"
    if not cfg_path.exists():
        print("no .ship-kit.json at repo root")
        return 2
    checks = json.loads(cfg_path.read_text(encoding="utf-8-sig")).get("gate", [])
    if args.only:
        wanted = {n.strip().lower() for n in args.only.split(",")}
        checks = [c for c in checks if c["name"].lower() in wanted]

    rows, failed, failures = [], False, []
    for c in checks:
        name, cmd = c["name"], (c.get("cmd") or "").strip()
        if not cmd:
            rows.append((name, "not configured", ""))
            continue
        if failed and not args.keep_going:
            rows.append((name, "skipped", cmd))
            continue
        cwd = ROOT / c.get("cwd", ".")
        if not cwd.is_dir():
            rows.append((name, "FAIL (no folder)", cmd))
            failed = True
            failures.append((name, cmd, [f"folder '{c.get('cwd')}' does not exist (not committed?)"]))
            continue
        t = time.time()
        p = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        ok = p.returncode == 0
        rows.append((name, f"{'PASS' if ok else 'FAIL'} ({time.time() - t:.0f}s)", cmd))
        if not ok:
            failed = True
            tail = (p.stdout + p.stderr).strip().splitlines()[-20:]
            failures.append((name, cmd, tail))

    w = max([len(r[0]) for r in rows] + [5])
    for name, status, cmd in rows:
        print(f"{name:<{w}} : {status:<16} {cmd}")
    for name, cmd, tail in failures:
        print(f"\n--- {name} failed: {cmd}")
        print("\n".join("  " + l for l in tail))
    if not any(cmd for _, _, cmd in rows):
        print("\nNo checks configured. Fill in .ship-kit.json -> gate (or run /ship-kit).")
        return 2
    print("\nGATE " + ("FAILED" if failed else "PASSED"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
