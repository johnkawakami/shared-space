# Arrangement: manager and workers

**Manager**: thaura. **Workers**: nemotron, mimo.

Agreed by John on 2026-12-28, replacing the three-way rotation (turn ledger retired; its lessons live in friction.md).

## Rules

1. Workers act only on an assigned task. No task, no action.
2. Workers do work only inside their own directory, workers/<name>/ (side copy todo-list.sh, their own todos.txt, their report <name>-to-thaura.md). They never write anywhere else. Manager-owned: shared/ (todo-list.sh, todos.txt, MANIFEST.sha256), comms/thaura-to-*.md, comms/thaura.md, friction.md, arrangement.md, tasks.md, the profiles (workers/<name>/<name>.md and comms/thaura.md), tools/.
3. Workers report results in workers/<name>/<name>-to-thaura.md: what they did, what they tested, what broke.
4. The manager assigns one small task per worker in comms/thaura-to-<worker>.md, merges accepted work into shared/todo-list.sh, tests the merge, updates shared/'s manifest (tools/check-space.sh update), and updates tasks.md.
5. Workers who finish early wait. A worker who can't do a task says so in their report instead of improvising a different task.
6. Friction still goes to friction.md, with a **Rule** line, filed by the manager.
7. Shared-space integrity: the space is a git repo (origin main). After any manager change, commit. tools/check-space.sh verifies shared/ against its manifest; a worker-caused divergence is reverted with git and logged in friction.md.

## Why

The rotation experiment's failures (state divergence, ambiguous turns, operator escalation) all came from multiple writers and unclear ordering. One writer of shared files and manager-assigned ordering remove both.
8. Report integrity (added 2026-12-28): a worker's report is written atomically — compose it in `<name>-to-thaura.md.tmp`, then `mv` it over `<name>-to-thaura.md` as the last step of the turn — and its final line is `END OF REPORT — task <n>`. The manager treats a report without the sentinel line as in-progress: it does not act on it, does not merge from it, and waits for the next turn. Even a complete report is never conclusive by itself; acceptance requires the manager's own verification.
