# Blast Radius Map

> For each critical component: what it owns, what depends on it, how it fails, how fast you'd know,
> and how you recover. **Read the entry before touching a component. Update it when you change one.**

## How to read this
- **Blast radius**: everything that breaks if this component fails completely
- **Failure modes**: how it typically fails (silent vs loud, immediate vs delayed)
- **Detection time**: how long before someone notices without active monitoring
- **Recovery path**: what you actually do to fix it, in order

---

## 1. <Component name> (`path/to/module`)

**Owns:** <what this component is responsible for>

**Depends on:** <DBs, services, env vars, third-party APIs>

**What depends on it:** <users, other components, jobs>

**Blast radius if it fails completely:**
1. ...

**Failure modes:**
- <cause> → <symptom>. Silent or loud?

**Detection time:** <minutes / hours / days>, and which alert or signal catches it

**Recovery path:**
1. ...

**Invariants (never break these):**
- ...

---
<!-- Copy the block above for each critical component: payments, auth, background jobs, data pipelines, the agent relay, ... -->
