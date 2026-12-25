# Repo evals

A deterministic harness that measures how well a coding agent handles **real bugs from this
repo**. Start with 15–20 tasks drawn from actual past failures.

## How it works
For each task in `tasks/*.json`, `run_evals.py`:
1. creates a throwaway git worktree at `base_ref` (the commit *before* the real fix)
2. runs the agent (`claude -p <prompt>`) inside it
3. runs the task's `check` command, where exit code 0 means pass
4. records pass/fail, cost and time, then deletes the worktree

Results are printed and saved to `evals/results/<timestamp>.json`.

## Task format
```json
{
  "id": "short-name",
  "description": "what the real bug was",
  "base_ref": "<commit before the fix>",
  "prompt": "what you'd tell the agent, as a user would phrase it",
  "check": "command that fails before the fix and passes after",
  "check_cwd": "optional folder (relative to the repo) to run the check in",
  "timeout_sec": 900,
  "enabled": true
}
```

**Hidden checks.** The test that proves a fix usually didn't exist at `base_ref`. Put it in `evals/checks/<id>.py`
and call it as `python "{evals}/checks/<id>.py"`: `{evals}` becomes this folder in your current checkout, so the
check runs against the agent's worktree without the agent seeing it. Write checks against behavior (inputs →
outputs), not against the exact names the real fix used, unless the prompt names them.

**Make sure `check` fails at `base_ref`.** Otherwise the task measures nothing. Run
`python evals/run_evals.py --validate` to confirm that every enabled check fails before the agent runs.

## Usage
```
python evals/run_evals.py                  # all enabled tasks
python evals/run_evals.py --only id1,id2   # some tasks
python evals/run_evals.py --validate       # just confirm the checks fail at base_ref
python evals/run_evals.py --keep           # keep worktrees for inspection
```
Re-run after changing AGENTS.md, prompts, models or architecture to see if things got better.
