"""File-size ratchet: stop god files from growing.

- New source files must stay at or under `limit` lines.
- Files already over the limit are listed in file-size-baseline.json and may not grow more than
  `tolerance` lines past their baseline. Shrinking is always fine.
- Settings live in .ship-kit.json -> "file_size" (scan_dirs, extensions, excluded_dirs, exempt).

Usage (from the repo root):
    python scripts/check_file_size.py            # check, exit 1 on violations
    python scripts/check_file_size.py --update   # after a split: lower the baseline (never raises it)
    python scripts/check_file_size.py --init     # (re)create the baseline from the current state
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASELINE = Path(__file__).resolve().parent / "file-size-baseline.json"
CONFIG = ROOT / ".ship-kit.json"
DEFAULTS = {
    "limit": 500, "tolerance": 20, "scan_dirs": ["."],
    "extensions": [".py", ".ts", ".tsx", ".js", ".jsx"],
    "excluded_dirs": ["node_modules", ".git", "dist", "build", "venv", ".venv", "__pycache__", "tests"],
    "exempt": [],
}


def load_config() -> dict:
    cfg = dict(DEFAULTS)
    if CONFIG.exists():
        cfg.update(json.loads(CONFIG.read_text(encoding="utf-8-sig")).get("file_size", {}))
    return cfg


def scan(cfg: dict) -> dict[str, int]:
    exts, excluded, exempt = set(cfg["extensions"]), set(cfg["excluded_dirs"]) | {".git"}, set(cfg["exempt"])
    sizes: dict[str, int] = {}
    for d in cfg["scan_dirs"]:
        base = ROOT / d
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if p.suffix not in exts or not p.is_file():
                continue
            parts = p.relative_to(ROOT).parts
            if any(part in excluded for part in parts):
                continue
            if p.name.endswith((".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx", ".d.ts")) or p.name.startswith("test_"):
                continue
            rel = "/".join(parts)
            if rel in exempt:
                continue
            with p.open("rb") as f:
                sizes[rel] = sum(1 for _ in f)
    return sizes


def load_baseline() -> dict[str, int]:
    if not BASELINE.exists():
        return {}
    return json.loads(BASELINE.read_text(encoding="utf-8-sig"))["files"]  # tolerate BOM


def save_baseline(files: dict[str, int], cfg: dict) -> None:
    BASELINE.write_text(json.dumps({
        "_about": f"Files over {cfg['limit']} lines. They may shrink, not grow (+{cfg['tolerance']}). "
                  "Run --update after splitting one. See ARCHITECT/GOD-FILES.md.",
        "files": dict(sorted(files.items(), key=lambda kv: -kv[1])),
    }, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--init", action="store_true")
    args = ap.parse_args()
    cfg = load_config()
    limit, tol = cfg["limit"], cfg["tolerance"]
    sizes, baseline = scan(cfg), load_baseline()

    if args.init:
        save_baseline({k: v for k, v in sizes.items() if v > limit}, cfg)
        print(f"baseline written: {sum(v > limit for v in sizes.values())} files over {limit} lines")
        return 0
    if args.update:
        new = {f: min(old, sizes[f]) for f, old in baseline.items() if sizes.get(f, 0) > limit}
        save_baseline(new, cfg)
        print(f"baseline lowered: {len(baseline)} -> {len(new)} files")
        return 0

    violations = []
    for f, n in sorted(sizes.items(), key=lambda kv: -kv[1]):
        if f in baseline and n > baseline[f] + tol:
            violations.append(f"GROW  {f}: {baseline[f]} -> {n} lines (split before adding more)")
        elif f not in baseline and n > limit:
            violations.append(f"NEW   {f}: {n} lines (limit {limit})")
    if violations:
        print("File-size ratchet FAILED:\n" + "\n".join("  " + v for v in violations))
        print("See ARCHITECT/GOD-FILES.md for split plans.")
        return 1
    shrunk = sum(1 for f, old in baseline.items() if sizes.get(f, 0) < old - tol)
    msg = f"File-size ratchet OK ({len(baseline)} legacy files over {limit} lines, none grew)"
    print(msg + (f"; {shrunk} shrank, run --update to lock that in" if shrunk else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
