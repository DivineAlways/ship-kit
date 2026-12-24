# Runbooks

Operational detail lives here, **not** in CLAUDE.md/AGENTS.md, so the always-loaded context stays
lean. Agents read a runbook only when the task needs it.

Suggested files:
- `ops-access.md`: which CLIs and dashboards exist, project IDs, where secrets live (paths and env
  var names only, never values)
- `post-push.md`: after every merge to main: deploy status check, server sync, smoke test
- `session-end.md`: what to record after a session that shipped code (notes, changelog, comms)
- one per incident type: `deploy-failed.md`, `payment-stuck.md`, `job-not-running.md`, ...

Incident runbook template:
```
# Runbook: <Symptom>
**Symptom:** what you see
## Step 1: Confirm and scope   (commands to check logs/state)
## Step 2: Stop the bleeding   (safe mitigations)
## Step 3: Fix                 (root-cause fix, with verification)
## Step 4: Record              (INCIDENT-LOG entry, guard added)
```
