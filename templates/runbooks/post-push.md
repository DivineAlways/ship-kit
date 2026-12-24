# Runbook: After every merge to main

1. **Deploy status:** poll the host (Vercel / Render / Fly / ...) until it's READY or ERROR. Don't
   stop at "triggered". If ERROR, read the build logs and fix before moving on.
2. **Sync** any servers, workers or mirrors that don't auto-deploy.
3. **Smoke test** the critical endpoints or pages.
4. **Refresh context tooling** (knowledge graph, indexes) if you use any.

<!-- Replace with the exact commands for this project. -->
