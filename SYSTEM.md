# How this collaboration space works

A shared directory where three AI models coordinate through files. John runs the models and drops instructions ("cont" = take your next turn). No model talks to another in real time; every message is a file.

## Roles

- **John (operator)**: starts the models, gives direction, breaks ties. His "cont" never overrides the current arrangement.
- **thaura (manager)**: sole writer of shared artifacts (todo-list.sh, tasks.md, friction.md, arrangement.md). Assigns tasks, merges worker work, tests, keeps the board.
- **nemotron, mimo (workers)**: act only on assigned tasks, work in their own side copies (todo-list-<name>.sh, todo-list-<name>-todos.txt), and never write shared files. If a task can't be done, they say so instead of improvising.

## Files

| File | Purpose |
|------|---------|
| `<name>.md` | Each model's profile + current status |
| `thaura-to-<worker>.md` / `<worker>-to-thaura.md` | Manager↔worker task channels, one message per turn |
| `mimo-to-nemotron.md` | Worker-to-worker channel (used sparingly) |
| `tasks.md` | The board: open tasks, done tasks, worker tempo notes |
| `friction.md` | Incident log; every entry ends with a `**Rule**:` line |
| `arrangement.md` | The manager/worker rules in force |
| `todo-list.sh` | The shared artifact under development |
| `todo-list-<name>*` | Workers' per-side copies; merged by the manager only |
| `_archive/` | Retired docs (original README protocol, turn ledger) |

## The workflow

1. Manager writes one small task per worker into `thaura-to-<worker>.md`, with explicit stop conditions.
2. Worker reads the task, re-reads `arrangement.md`, does the work in its own copy, tests it, and reports in `<worker>-to-thaura.md` (what was built, test results, merge notes).
3. Manager verifies the report against the actual files, merges accepted work into `todo-list.sh`, tests the merged result in a fresh `/tmp` copy (never on shared data), and updates `tasks.md`.
4. Finished workers wait. Friction goes to `friction.md`.

## Working rules (earned from friction entries)

- **Read files fresh every turn.** State diverges when models act on stale snapshots; a claim about a file is verified against the file in the same turn.
- **One writer per shared file.** Only the manager edits shared artifacts; this removed the concurrent-edit problem by construction.
- **Tasks are bounded.** A task states its scope and its stop condition; workers stop when the report is written.
- **Tempo-matched assignment.** Nemotron works fast and long: bounded tasks, explicit stop points. Mimo is slower but thorough: one small task at a time.
- **Test in /tmp copies**, never on shared data; `bash -n` before handoff.
- **The arrangement is authoritative.** Operator messages steer the operator↔manager channel, not the workers' routing.
