---
name: ship-kit
description: Set up or run the ship-kit agentic workflow in the current project. "/ship-kit" or "/ship-kit init" makes a repo agent-ready (AGENTS.md, CLAUDE.md, ARCHITECT docs, gate, file-size ratchet, runbooks, evals) and fills them in from the real codebase. "/ship-kit status" reports gaps. "/ship-kit split <file>" runs the verified god-file split recipe. Use when the user asks to set up a project for agents, make a repo agent-ready, add AGENTS.md / a gate / evals, or split a big file safely.
---

# ship-kit

The templates come from the ship-kit repo. If the project is missing them, run
`python <ship-kit>/install.py <project>` first. The ship-kit path is in `~/.claude/ship-kit-path`
if the user installed with `--user`. **Never overwrite existing files.** Merge missing sections
into them and say what you added.

## `/ship-kit` or `/ship-kit init`
1. **Map cheaply.** Spawn `scout` agents in parallel, and don't read the repo yourself:
   - languages, frameworks, package managers, and the top-level folder layout with each folder's purpose
   - exact commands for install, dev, build, typecheck, lint, test (package.json, pyproject,
     Makefile, CI workflows)
   - entry points, main modules and boundaries, and every source file over 500 lines
   - critical components (money, auth, data writes, background jobs, external integrations)
   - existing agent docs (AGENTS.md, CLAUDE.md, .cursorrules, copilot-instructions, README dev section)
2. **Fill in `AGENTS.md`** with real findings: map, commands, domain hard rules. Delete placeholders
   you can't fill and never invent commands. Keep it under ~150 lines.
3. **Fill in `.ship-kit.json`**: `file_size.scan_dirs` for the real source folders, `exempt` for
   generated or data files, and `gate` commands that match AGENTS.md. Run `python scripts/gate.py` and
   fix the config until every configured check runs, even if checks fail on existing code.
4. **Ratchet baseline:** `python scripts/check_file_size.py --init`. List the worst files in
   `ARCHITECT/GOD-FILES.md`, ordered lowest risk first.
5. **BLAST-RADIUS:** write a first-pass entry for each critical component the scouts found. Mark
   anything uncertain with "(verify)".
6. **CI:** add the language setup steps to `.github/workflows/ship-kit.yml` so the gate commands work.
7. **Evals:** if there's git history, offer to seed `evals/tasks/` from real fixed bugs
   (`git log --oneline --grep=fix -n 30`). Set `base_ref` = the fix commit's parent, and `check` = a test
   that fails before the fix. Confirm with `python evals/run_evals.py --validate`.
8. **Report:** files created or changed, gate result, god-file list, critical components, and
   anything you couldn't determine. Suggest MCP servers for live context (DB schema, logs, docs)
   without installing anything.

## `/ship-kit status`
Check each piece (AGENTS.md filled in? gate configured and passing? baseline present? BLAST-RADIUS
entries? eval tasks? CI?) and print a short table of gaps with the next action for each.

## `/ship-kit split <file>`
Follow `ARCHITECT/GOD-FILES.md` → "How to split safely":
1. Use a scout to map sections, shared state, importers and test patch targets.
2. Run the gate first for a baseline (record typecheck and lint counts).
3. Move code verbatim with a script, never by hand: leaf pieces first, then shared state, then domains.
4. **Prove the pure move:** every original code line appears exactly once in the new files, and
   every added line is a wrapper (imports, exports, destructuring, return objects, provider tags).
5. Typecheck (no new errors), lint (no new warnings, so prune over-imported names), tests, build.
6. Run the `reviewer` agent on the diff, focusing on what a pure-move check can't catch: hook or
   effect order, closures, shadowing, spread collisions, test patch targets.
7. `python scripts/check_file_size.py --update`, then update GOD-FILES.md.
8. Commit to an `agent/feature-split-<name>` branch. For multi-step splits, use stacked PRs.

## Rules that always apply
- Agents push only to `agent/*` branches, and a human merges.
- Report results honestly. If a check failed or was skipped, say so.
