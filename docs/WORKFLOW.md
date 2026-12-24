# The ship-kit workflow

Six phases. Each one has a cheap default and a "do it properly" mode for risky work (money, auth,
data, infra).

## 0. Map (once per project, then keep current)
- Run `/ship-kit`. Scouts map the repo and fill in `AGENTS.md`: map, commands, rules, hotspots.
- Write a `BLAST-RADIUS.md` entry for each critical component: owns, depends on, failure modes,
  detection time, recovery.
- Seed the ratchet: `python scripts/check_file_size.py --init`. Write split plans for the worst
  files in `GOD-FILES.md`.

## 1. Plan
- Read AGENTS.md, `docs/lessons.md`, and the relevant BLAST-RADIUS entries and ADRs.
- Use **scouts** (in parallel) for "where is X / how does Y work". Read only the lines they point to.
- Write the plan and confirm it with the human before coding. For big or irreversible
  decisions, write an ADR.

## 2. Build
- Small, contained changes. One responsibility per module, strict types at boundaries.
- If a file you need to touch is over the limit, **split it first** in its own no-behavior-change
  step. Verify the pure move: every original line ends up in exactly one new file.
- Add tests with every fix or feature. Bug fix means regression test.

## 3. Verify
- `python scripts/gate.py` runs typecheck → lint → tests → ratchet. Zero failures, and test
  counts must not drop.
- The `verifier` agent runs the gate and returns a compact table instead of logs.
- The `reviewer` agent checks the diff for bugs plus the architecture rules. For money or auth,
  also run a security review and the matching PRODUCTION-READINESS tier.

## 4. Ship
- Agents push to `agent/fix-<slug>-<ts>` or `agent/feature-<slug>-<ts>` and open a PR with a
  context summary and the gate result. **Humans merge.**
- Stack dependent PRs (base = previous branch) so each diff stays reviewable.
- After merge, follow `runbooks/post-push.md` (deploy check, sync, smoke test).

## 5. Learn
- Something caught before users saw it goes in `ARCHITECT/INCIDENT-LOG.md`.
- New agent failure modes, patterns and eval tricks go in `docs/lessons.md`.
- Turn real bugs into eval tasks (`evals/tasks/*.json`). Re-run `python evals/run_evals.py` after
  changing AGENTS.md, models or architecture, and watch the pass rate and cost.
- Repeated task? Write a blueprint.

## Out-of-loop mode (optional, once the gate is solid)
A relay or scheduled job takes a task (from an admin UI, chat command or error triage), runs the
agent in an isolated worktree, runs `scripts/gate.py`, and on pass pushes an `agent/*` branch and
opens a PR plus an alert. On fail, it discards the change and reports which check broke. Configure
your host (e.g. Vercel's ignored-build step) to skip `agent/*` branches.
