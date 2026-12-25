"""Repo eval harness: run a coding agent against real past bugs and measure pass rate and cost.

Usage:
    python evals/run_evals.py [--only id1,id2] [--validate] [--keep] [--agent-cmd "..."]

The default agent command is Claude Code in headless mode. In --agent-cmd, {prompt} is replaced
with the task prompt (passed as a single argument).
"""
from __future__ import annotations

import argparse
import json
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
TASKS_DIR = EVALS_DIR / "tasks"
RESULTS_DIR = EVALS_DIR / "results"

DEFAULT_AGENT_CMD = [
    "claude", "-p", "{prompt}",
    "--output-format", "json",
    "--permission-mode", "acceptEdits",
]


def _find_git() -> str:
    """git may not be on PATH (common on Windows), so also try the standard install locations."""
    found = shutil.which("git")
    if found:
        return found
    for cand in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files (x86)\Git\cmd\git.exe",
                 str(Path.home() / "AppData/Local/Programs/Git/cmd/git.exe")):
        if Path(cand).exists():
            return cand
    sys.exit("git not found: install Git or add it to PATH")


GIT = _find_git()


def run(cmd, cwd, timeout=None, shell=False):
    if not shell and cmd and cmd[0] == "git":
        cmd = [GIT, *cmd[1:]]
    elif not shell and cmd and shutil.which(cmd[0]):
        cmd = [shutil.which(cmd[0]), *cmd[1:]]  # resolves claude.cmd etc. on Windows
    return subprocess.run(cmd, cwd=cwd, timeout=timeout, shell=shell,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def repo_root() -> Path:
    out = run(["git", "rev-parse", "--show-toplevel"], cwd=EVALS_DIR)
    if out.returncode != 0:
        sys.exit("evals must live inside a git repository")
    return Path(out.stdout.strip())


def load_tasks(only: set[str] | None) -> list[dict]:
    tasks = []
    for f in sorted(TASKS_DIR.glob("*.json")):
        t = json.loads(f.read_text(encoding="utf-8"))
        missing = {"id", "base_ref", "prompt", "check"} - t.keys()
        if missing:
            print(f"skip {f.name}: missing {sorted(missing)}")
            continue
        if only is not None:
            if t["id"] in only:
                tasks.append(t)
        elif t.get("enabled", True):
            tasks.append(t)
    return tasks


def make_worktree(root: Path, ref: str) -> Path:
    path = Path(tempfile.mkdtemp(prefix="eval-"))
    path.rmdir()  # git worktree add wants a non-existent dir
    out = run(["git", "worktree", "add", "--detach", str(path), ref], cwd=root)
    if out.returncode != 0:
        raise RuntimeError(f"worktree add failed: {out.stderr.strip()}")
    return path


def remove_worktree(root: Path, path: Path) -> None:
    run(["git", "worktree", "remove", "--force", str(path)], cwd=root)
    shutil.rmtree(path, ignore_errors=True)


def run_check(task: dict, wt: Path) -> tuple[bool, str]:
    # {evals} = this evals/ folder (current checkout), so hidden checks in evals/checks/ can run against an
    # old base_ref that doesn't contain them. The agent's worktree never sees them.
    cmd = task["check"].replace("{evals}", str(EVALS_DIR))
    cwd = wt / task.get("check_cwd", ".")
    try:
        out = run(cmd, cwd=cwd, timeout=task.get("check_timeout_sec", 600), shell=True)
    except subprocess.TimeoutExpired:
        return False, "check timed out"
    tail = (out.stdout + out.stderr).strip().splitlines()[-15:]
    return out.returncode == 0, "\n".join(tail)


def run_agent(task: dict, wt: Path, agent_cmd: list[str]) -> dict:
    cmd = [a.replace("{prompt}", task["prompt"]) for a in agent_cmd]
    try:
        out = run(cmd, cwd=wt, timeout=task.get("timeout_sec", 900))
    except subprocess.TimeoutExpired:
        return {"agent_error": "agent timed out", "cost_usd": None}
    info = {"cost_usd": None, "agent_exit": out.returncode}
    try:
        data = json.loads(out.stdout)
        info["cost_usd"] = data.get("total_cost_usd")
        info["turns"] = data.get("num_turns")
    except (json.JSONDecodeError, AttributeError):
        pass
    if out.returncode != 0:
        info["agent_error"] = out.stderr.strip()[-500:]
    return info


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated task ids (runs them even if disabled)")
    ap.add_argument("--validate", action="store_true", help="only confirm checks FAIL at base_ref")
    ap.add_argument("--keep", action="store_true", help="keep worktrees for inspection")
    ap.add_argument("--agent-cmd", help="custom agent command; {prompt} is substituted")
    args = ap.parse_args()

    root = repo_root()
    only = set(args.only.split(",")) if args.only else None
    tasks = load_tasks(only)
    if not tasks:
        sys.exit(f"no enabled tasks in {TASKS_DIR}")
    agent_cmd = shlex.split(args.agent_cmd) if args.agent_cmd else DEFAULT_AGENT_CMD

    results = []
    for t in tasks:
        print(f"[{t['id']}] ", end="", flush=True)
        start = time.time()
        wt = None
        res = {"id": t["id"]}
        try:
            wt = make_worktree(root, t["base_ref"])
            if args.validate:
                passed, tail = run_check(t, wt)
                res.update(valid=not passed, check_tail=tail)
                print("OK (fails at base)" if not passed else "INVALID: check already passes")
            else:
                res.update(run_agent(t, wt, agent_cmd))
                passed, tail = run_check(t, wt)
                res.update(passed=passed, check_tail=tail)
                cost = res.get("cost_usd")
                cost_s = f"${cost:.2f}" if isinstance(cost, (int, float)) else "$?"
                print(f"{'PASS' if passed else 'FAIL'}  {time.time() - start:.0f}s  {cost_s}")
        except Exception as e:  # keep going on per-task failures
            res.update(passed=False, error=str(e))
            print(f"ERROR {e}")
        finally:
            res["seconds"] = round(time.time() - start, 1)
            if wt is not None:
                if args.keep:
                    res["worktree"] = str(wt)
                else:
                    remove_worktree(root, wt)
        results.append(res)

    RESULTS_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_file = RESULTS_DIR / f"{'validate' if args.validate else 'run'}-{stamp}.json"
    out_file.write_text(json.dumps(results, indent=2), encoding="utf-8")

    if args.validate:
        ok = sum(1 for r in results if r.get("valid"))
        print(f"\nValid tasks: {ok}/{len(results)}   -> {out_file}")
    else:
        n_pass = sum(1 for r in results if r.get("passed"))
        costs = [r["cost_usd"] for r in results if isinstance(r.get("cost_usd"), (int, float))]
        total_s = sum(r["seconds"] for r in results)
        cost_s = f"${sum(costs):.2f}" if costs else "unknown"
        print(f"\nSummary: {n_pass}/{len(results)} passed ({100 * n_pass / len(results):.1f}%)  "
              f"cost: {cost_s}  elapsed: {total_s / 60:.1f}m   -> {out_file}")


if __name__ == "__main__":
    main()
