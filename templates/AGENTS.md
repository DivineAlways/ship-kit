# AGENTS.md

Shared rules for every coding agent in this repo (Claude Code, Copilot, Codex, relay agents).
Claude-specific workflow lives in CLAUDE.md, and operational detail lives in `runbooks/`.
**Keep this file short (under ~150 lines), because it's loaded on every run.** Fill it in with `/ship-kit`.

## What this is
<!-- 2–3 sentences: what the project does and who uses it. -->

## Project map
| Path | Purpose |
|------|---------|
| `ARCHITECT/` | ADRs, BLAST-RADIUS, PRODUCTION-READINESS, INCIDENT-LOG, GOD-FILES |
| `runbooks/` | Ops tasks and incident playbooks (read on demand) |
| `skills/` | Domain patterns for this stack |
| `blueprints/` | YAML recipes for repeat tasks |
| `evals/` | Agent benchmark on real past bugs |
<!-- add the code folders -->

## Commands
<!-- Exact and copy-pasteable. These must match `.ship-kit.json` -> gate. Delete any you can't confirm. -->
- Install: ``
- Dev: ``
- Type check: ``
- Lint: ``
- Test: ``
- **Gate (run before calling anything done):** `python scripts/gate.py`
- File-size ratchet: `python scripts/check_file_size.py`
- Agent evals (slow, costs money, run on request): `python evals/run_evals.py`

## Architecture rules
- **No new file over 500 lines.** Existing big files may not grow (the ratchet enforces this).
  Split first, following `ARCHITECT/GOD-FILES.md`, in a separate no-behavior-change step.
- One module = one responsibility. Use other modules through their public interface, not internals.
- Pure logic (calculations, eligibility, formatting) goes into small testable functions.
- Validate and type data at every boundary (API bodies, DB rows, third-party responses).
- Keep changes contained. Read the component's `ARCHITECT/BLAST-RADIUS.md` entry before touching it.

## Hard rules
- Never hardcode secrets. Secrets come from env vars, and new vars are documented.
- **Verify live, never assume:** check real data, schemas and API responses before stating facts.
<!-- add domain invariants: money, auth, data integrity, concurrency (e.g. "jobs claim work atomically") -->

## Agent branch rules
- Agents never push to `main`. Use `agent/fix-<slug>-<timestamp>` or `agent/feature-<slug>-<timestamp>`.
- Every agent change opens a PR with a context summary and the gate result. A human merges it.
- Dependent changes are stacked PRs (base = the previous agent branch).

## Definition of done
1. `python scripts/gate.py` passes, and test counts didn't drop. Every fix or feature has a test.
2. A review has been done (the `reviewer` agent, plus security review for money, auth or data changes).
3. The matching `ARCHITECT/PRODUCTION-READINESS.md` tier has been checked.
4. Surprises are written down: `ARCHITECT/INCIDENT-LOG.md` (caught/prevented) or `docs/lessons.md`.
5. Big decisions are written as an ADR.
