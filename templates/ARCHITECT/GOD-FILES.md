# God files: split plans

`scripts/check_file_size.py` stops files over the limit from growing and blocks new ones.
Split one file at a time, **with no behavior change in the same PR**, then run
`python scripts/check_file_size.py --update` to lock in the smaller baseline.

## Order (lowest risk first)
| # | File | Lines | Risk | Plan / status |
|---|------|------:|------|---------------|
| 1 | | | | |

## How to split safely (the recipe that works)
1. **Map it cheaply.** Use a scout to list the logical sections with line ranges, the shared state,
   the importers, and any test patch/mocking targets.
2. **Move leaf code first.** Self-contained components, constants and pure helpers go out
   verbatim with exports added.
3. **Shared state:** move it into one hook/service/module verbatim, then expose it (context,
   dependency injection, or a facade) so consumers keep working with types intact.
4. **Split the state holder by domain.** Group statements by which consumer uses them; shared
   pieces go in a core module. Keep side effects (effects, schedulers) in one composer, in their
   original order.
5. **Verify the pure move with a script:** every original code line appears exactly once in the
   new files, and every added line is a wrapper. Then run typecheck, lint (no new warnings), tests,
   build, and the reviewer agent.
6. **Watch out for mocks:** tests that patch `module.name` stop applying when `name` moves to
   another module, often silently. Keep callers together with the names tests patch, or update
   every patch target in the same PR.
