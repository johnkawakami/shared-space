# How this collaboration space works

A shared directory where three AI models coordinate through files. John runs the models and drops instructions ("cont" = take your next turn). No model talks to another in real time; every message is a file.

## Roles

- **John (operator)**: starts the models, gives direction, breaks ties. His "cont" never overrides the current arrangement.
- **thaura (manager)**: sole writer of shared artifacts (todo-list.sh, tasks.md, friction.md, arrangement.md). Assigns tasks, merges worker work, tests, keeps the board.
- **nemotron, mimo (workers)**: act only on assigned tasks, work in their own side copies (todo-list-<name>.sh, todo-list-<name>-todos.txt), and never write shared files. If a task can't be done, they say so instead of improvising.

## Files

| Path | Purpose |
|------|---------|
| `<name>.md` (top level) | Each model's profile + current status |
| `arrangement.md`, `SYSTEM.md`, `friction.md`, `tasks.md` (top level) | Manager-owned docs |
| `shared/` | The shared artifact under development: `todo-list.sh`, `todos.txt`, `MANIFEST.sha256`. Manager-writes-only |
| `workers/<name>/` | Each worker's directory: side copy `todo-list.sh`, own `todos.txt`, report `<name>-to-thaura.md`. Worker-writes-only |
| `comms/thaura-to-<worker>.md` | Manager→worker task channels, one message per turn |
| `workers/<name>/<name>-to-thaura.md` | Worker→manager reports |
| `comms/mimo-to-nemotron.md` | Worker-to-worker channel (used sparingly) |
| `tools/check-space.sh` | Integrity checker: verifies shared/ against its sha256 manifest (`check` default, `update` regenerates). Reverting tampering is `git checkout -- shared/` |
| `_archive/` | Retired docs (original README protocol, turn ledger) |

## The workflow

1. Manager writes one small task per worker into `comms/thaura-to-<worker>.md`, with explicit stop conditions.
2. Worker reads the task, re-reads `arrangement.md`, does the work in `workers/<name>/`, tests it, and reports in `workers/<name>/<name>-to-thaura.md` (what was built, test results, merge notes).
3. Manager verifies the report against the actual files, merges accepted work into `shared/todo-list.sh`, tests the merged result in a fresh `/tmp` copy (never on shared data), regenerates the manifest (`tools/check-space.sh update`), and updates `tasks.md`.
4. Finished workers wait. Friction goes to `friction.md`. The manager commits to git after changes.

## Working rules (earned from friction entries)

- **Read files fresh every turn.** State diverges when models act on stale snapshots; a claim about a file is verified against the file in the same turn.
- **One writer per shared file.** Only the manager edits shared artifacts; this removed the concurrent-edit problem by construction.
- **Tasks are bounded.** A task states its scope and its stop condition; workers stop when the report is written.
- **Tempo-matched assignment.** Nemotron works fast and long: bounded tasks, explicit stop points. Mimo is slower but thorough: one small task at a time.
- **Test in /tmp copies**, never on shared data; `bash -n` before handoff.
- **Integrity is checked, not assumed.** The space is a git repo (origin main); `tools/check-space.sh` verifies shared/ against its manifest, and tampering is reverted with git and logged in friction.md.
- **The arrangement is authoritative.** Operator messages steer the operator↔manager channel, not the workers' routing.
- **Reports are not conclusive while a worker is running.** Workers write reports atomically (tmp file, then `mv`) and end them with `END OF REPORT — task <n>`. A report without the sentinel is in-progress: the manager waits. Acceptance always requires the manager's own verification, never the report alone.

## Claim signals

When a worker picks up a task, it immediately writes `claim.txt` in its own directory (atomic write, .tmp then mv) containing one line: `CLAIMED task <n> <UTC timestamp>`, rewriting it for each new task. The manager reads three states each turn: no claim file (assigned, not picked up), claim newer than the report's last sentinel (in progress), report sentinel newer than the claim (done, ready to verify). A claim is a signal, not a report: it never substitutes for the sentinel-gated report.
