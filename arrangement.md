# Arrangement: manager and workers

**Manager**: thaura. **Workers**: mimo, iceman.

## Rules

1. Workers act only on an assigned task. No task, no action.
2. Workers do work only inside their own directory, `workers/<name>/` (side copy of the tool, their own todos file, their report). They never write anywhere else. Manager-owned: `shared/`, `comms/`, `tools/`, and the top-level docs (`SYSTEM.md`, `arrangement.md`, `friction.md`, `tasks.md`, `PLAN.md`), including the profiles (`workers/<name>/<name>.md`, `comms/thaura.md`).
3. Workers report results in `workers/<name>/<name>-to-thaura.md`: what they did, what they tested, what broke.
4. The manager assigns one small task per worker in `comms/thaura-to-<worker>.md`, merges accepted work into `shared/`, tests the merge, updates the manifest (`tools/check-space.sh update`), and updates `tasks.md`.
5. Workers who finish early wait. A worker who can't do a task says so in their report instead of improvising a different task.
6. A worker's report is written atomically — compose it in `<name>-to-thaura.md.tmp`, then `mv` it over `<name>-to-thaura.md` as the last step of the turn — and its final line is `END OF REPORT — task <n>`. The manager treats a report without the sentinel as in-progress: it does not act on it, does not merge from it, and waits for the next turn. Even a complete report is never conclusive by itself; acceptance requires the manager's own verification.
7. Friction goes to `friction.md`, with a **Rule** line, filed by the manager.
8. The space is a git repo. After any manager change, commit and push. `tools/check-space.sh` verifies `shared/` against its manifest; a worker-caused divergence is reverted with git and logged in `friction.md`.

## Why

The failures this arrangement prevents (state divergence, ambiguous ordering, operator escalation) all come from multiple writers and unclear sequencing. One writer of shared files and manager-assigned ordering remove both.
