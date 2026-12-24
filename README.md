# ship-kit

A drop-in workflow that makes any project **agent-ready**: coding agents start every run with
the right context, work on small files with clear boundaries, verify deterministically, and
open PRs a human merges. Every lesson gets written down so the next run is smarter.

It combines two things:
- a production system proven on a real platform: blast-radius maps, an incident log, ADRs, a test
  gate that throws out failing agent changes, agent-only PR branches, blueprints and runbooks
- the agentic-coding playbook: a lean AGENTS.md, cheap read-only scout subagents, a file-size ratchet
  against god files, and evals that measure agent pass rate on your own past bugs

## Install into a project

```bash
python /path/to/ship-kit/install.py /path/to/your-project          # project files
python /path/to/ship-kit/install.py --user                          # scout/verifier/reviewer agents + /ship-kit skill into ~/.claude
```

Existing files are never overwritten. The installer lists what it created and what it skipped.
Then open the project in Claude Code and run **`/ship-kit`**. It maps the project with scouts and
fills in AGENTS.md, the commands, `.ship-kit.json` and the ratchet baseline.

## What you get

| Piece | File(s) | Why |
|---|---|---|
| **Warm start** | `AGENTS.md`, `CLAUDE.md` | One short rulebook every agent reads first. Map, exact commands, rules, definition of done. |
| **Context discipline** | `scout` agent (user-level) | Cheap read-only exploration that returns `file:line` pointers, not file dumps. |
| **Architecture first** | `scripts/check_file_size.py`, `ARCHITECT/GOD-FILES.md` | Ratchet: big files can't grow, no new file over 500 lines. Split plans live in the doc. |
| **Blast radius** | `ARCHITECT/BLAST-RADIUS.md` | Per component: what it owns, what breaks if it fails, how you'd notice, how to recover. |
| **Decisions** | `ARCHITECT/ADR/` | Architecture Decision Records. Check them before changing anything big. |
| **Ship checklist** | `ARCHITECT/PRODUCTION-READINESS.md` | Tiered pre-deploy checklist (every deploy / backend / money / schema / env). |
| **Deterministic gate** | `scripts/gate.py`, `.ship-kit.json` | Runs typecheck → lint → tests → ratchet and fails on any error. Used by agents, CI and pre-push. |
| **CI** | `.github/workflows/ship-kit.yml` | Runs the gate on every PR. |
| **Agent PR rules** | AGENTS.md "Agent branch rules" | Agents push only to `agent/*` branches; a human merges. |
| **Blueprints** | `blueprints/` | YAML recipes for repeat tasks: deterministic steps + agent steps + gate. |
| **Runbooks** | `runbooks/` | Operational detail and incident playbooks, loaded on demand instead of bloating CLAUDE.md. |
| **Write down what works** | `ARCHITECT/INCIDENT-LOG.md`, `docs/lessons.md` | Caught/prevented/resolved incidents; agent failure modes and tricks. |
| **Evals** | `evals/` | Replay real past bugs against the agent; track pass rate and cost over time. |
| **Domain skills** | `skills/` | Patterns specific to your stack (DB conventions, payment rules, ...). |

## The workflow

See [`docs/WORKFLOW.md`](docs/WORKFLOW.md): **Map → Plan → Build → Verify → Ship → Learn**, plus
the out-of-loop mode where agents open PRs on their own.

## Layout of this repo

```
install.py            installer (python 3.9+, stdlib only)
templates/            files copied into a project
claude/agents/        scout, verifier, reviewer  (installed to ~/.claude/agents with --user)
claude/skills/        /ship-kit skill             (installed to ~/.claude/skills with --user)
docs/WORKFLOW.md      the lifecycle
```
