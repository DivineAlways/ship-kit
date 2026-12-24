"""ship-kit installer (Python 3.9+, stdlib only).

    python install.py <project-dir>          copy templates into a project (never overwrites)
    python install.py --user                 install scout/verifier/reviewer agents + /ship-kit skill to ~/.claude
    python install.py <project-dir> --user   both
    python install.py <project-dir> --dry-run
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
TEMPLATES = KIT / "templates"
SKIP = {"__pycache__", ".pytest_cache"}


def copy_tree(src: Path, dst: Path, dry: bool) -> tuple[list[str], list[str]]:
    created, skipped = [], []
    for p in sorted(src.rglob("*")):
        if p.is_dir() or any(part in SKIP for part in p.parts):
            continue
        rel = p.relative_to(src)
        target = dst / rel
        if target.exists():
            skipped.append(str(rel))
            continue
        created.append(str(rel))
        if not dry:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
    return created, skipped


def report(title: str, created: list[str], skipped: list[str]) -> None:
    print(f"\n{title}")
    for c in created:
        print(f"  + {c}")
    for s in skipped:
        print(f"  = {s}  (exists, left untouched)")
    if not created and not skipped:
        print("  (nothing)")


def main() -> int:
    ap = argparse.ArgumentParser(description="Install ship-kit into a project and/or ~/.claude")
    ap.add_argument("project", nargs="?", help="target project directory")
    ap.add_argument("--user", action="store_true", help="install agents + /ship-kit skill into ~/.claude")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if not args.project and not args.user:
        ap.print_help()
        return 2

    if args.project:
        proj = Path(args.project).resolve()
        if not proj.is_dir():
            print(f"not a directory: {proj}")
            return 2
        c, s = copy_tree(TEMPLATES, proj, args.dry_run)
        report(f"Project files -> {proj}", c, s)
        # merge evals results into .gitignore without clobbering
        gi = proj / ".gitignore"
        line = "evals/results/"
        if not args.dry_run and (not gi.exists() or line not in gi.read_text(encoding="utf-8", errors="ignore")):
            with gi.open("a", encoding="utf-8") as f:
                f.write(("\n" if gi.exists() and gi.read_text(encoding="utf-8", errors="ignore")[-1:] not in ("", "\n") else "") + line + "\n")
            print(f"  ~ .gitignore (+ {line})")

    if args.user:
        home = Path.home() / ".claude"
        c1, s1 = copy_tree(KIT / "claude" / "agents", home / "agents", args.dry_run)
        c2, s2 = copy_tree(KIT / "claude" / "skills", home / "skills", args.dry_run)
        report(f"User agents + skill -> {home}", c1 + c2, s1 + s2)
        if not args.dry_run:
            (home / "ship-kit-path").write_text(str(KIT), encoding="utf-8")

    print("\nNext: open the project in Claude Code and run /ship-kit  (or fill in AGENTS.md and .ship-kit.json by hand).")
    if args.dry_run:
        print("(dry run: nothing was written)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
