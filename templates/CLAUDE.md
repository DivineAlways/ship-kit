# CLAUDE.md

@AGENTS.md
@docs/lessons.md

Claude-specific workflow. Shared rules are in AGENTS.md (imported above). Operational detail lives
in `runbooks/` and is read on demand. Keep this file lean.

| When you need to... | Read |
|---|---|
| access infra / find IDs (never paste secrets here) | `runbooks/ops-access.md` |
| finish a push (deploy check, sync, smoke test) | `runbooks/post-push.md` |
| end a session where code shipped | `runbooks/session-end.md` |
| handle an incident | `runbooks/<incident>.md` |

## Start of every session
1. Read the `ARCHITECT/BLAST-RADIUS.md` entry and any ADR for the component you'll touch.
2. Check `docs/lessons.md` for known traps.

## Keep the context small
- For "where is X / how does Y work", use the `scout` agent, in parallel for independent
  questions. Read only the lines it points to. Never read god files whole.
- Use `verifier` to run `scripts/gate.py` and get a compact pass/fail table.

## Change workflow
1. Plan, and confirm with the user before coding. Write an ADR for big decisions.
2. Run the gate **before** coding to get a baseline.
3. Build in small steps with tests. If a file is over the limit, split it first (verified pure move).
4. Run the gate **after**. Counts must not drop.
5. `reviewer` agent, plus security review for money, auth or data.
6. Push to an `agent/*` branch and open a PR. Then `runbooks/post-push.md` after merge.
7. Write down what you learned (INCIDENT-LOG / lessons).
