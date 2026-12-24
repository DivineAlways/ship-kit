# Production Readiness Checklist

> Run Tier 1 on every deploy. Run the other tiers when the change touches that area. For money, auth
> or data integrity, go through it literally, line by line.

## Tier 1: Every deploy
- [ ] `python scripts/gate.py` passes before and after the change, and test counts didn't drop
- [ ] Review done (`reviewer` agent / `/code-review`)
- [ ] No secrets in any changed file
- [ ] Deploy polled until it's ready or failed (not just "triggered"); see `runbooks/post-push.md`

## Tier 2: Backend / services
- [ ] Does this assume a single instance? If yes, use atomic claims (conditional update) or a lock
- [ ] Every DB write: what happens if it fails halfway?
- [ ] Every third-party call: is the response shape verified against a live response?
- [ ] Background or cron jobs: safe to run twice at the same time?
- [ ] New env vars added to every environment and documented

## Tier 3: Money, auth, or anything irreversible
- [ ] Trace the full path end to end (request → validation → side effect → record → notification)
- [ ] Read the BLAST-RADIUS entry for the affected component
- [ ] There's a test for this exact logic (write it first if not)
- [ ] If it fails silently, how long until someone notices? Is that acceptable?
- [ ] There's a compensating action if it fails halfway (e.g. external side effect done but DB not updated)

## Tier 4: Schema changes / migrations
- [ ] Migration reviewed before running it on prod
- [ ] Reversible? If not, document the recovery path
- [ ] Does it lock tables that hot paths or jobs read? Schedule it for low traffic
- [ ] Access policies (RLS, grants) still correct; generated types regenerated

## Tier 5: New environment variables
- [ ] Added to every environment (preview, prod, workers)
- [ ] The code fails loudly if it's missing, or the safe default is documented
