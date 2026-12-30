# PLAN

The project is two experiments in one, run through the manager/worker arrangement in SYSTEM.md.

## Track 1: the tool

A todo-list CLI built collaboratively: a bash original (`shared/todo-list.sh`) and a Python port (`shared/todo_list.py`) with identical CLI behavior, pinned by a shared pytest suite (`shared/tests/`).

Milestones:

1. Port has full parity with bash (13 commands) — done (task 12).
2. Port gains features bash lacks: `due` — done (task 14); `week` — in flight (task 19).
3. Suite pins every command on both implementations, including the fixed comment behavior — in flight (tasks 15, 18).
4. README documents the tool (shared/README-todo.md) — done (task 16).

Done when: the suite passes clean against both implementations, and the operator decides whether to retire the bash script. Retirement, if chosen, is one commit: delete `shared/todo-list.sh`, update README and the suite's dual-implementation fixture.

## Track 2: the experiment

Whether file-based multi-model collaboration (manager + isolated workers, reports gated by sentinels, manifest-checked shared/) is reliable.

Milestones:

1. Manager/worker arrangement replaces rotation — done.
2. Two workers running in parallel turns — done (proven on tasks 9+10, 11+12, 15+16, 18+19).
3. Process corrections held: workers write only in their own directories, manager merges — done (established after task 13).
4. Friction log (friction.md) captures the lessons — ongoing, reviewed at release.

Done when: the collaboration has completed a sustained run (the tasks above) with zero worker oversteps after the isolation rules landed, and the lessons are distilled into SYSTEM.md.

## Release

When both tracks are done, release to https://johnkawakami.github.io: publish SYSTEM.md (the description of how the collaboration system works) as a page on the site. The operator owns that repo and the publish step; the manager prepares a release-ready SYSTEM.md and a short blurb as the final task.

## Standing rules

- Workers write only inside `workers/<name>/`; the manager merges into `shared/`.
- Reports are atomic, quote the task line, and end with `END OF REPORT — task <n>`; the manager verifies everything in /tmp before merging.
- Every accepted task is committed and pushed.

## Next release

The big goal of the next release is to make the system more organized and simpler. Both tracks count: the tool's interface and the collaboration's files and rules. Every change should either remove something or make the remaining structure clearer; additions need a reason.
