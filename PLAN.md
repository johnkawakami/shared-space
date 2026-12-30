# PLAN

The project is a file-based collaboration system (SYSTEM.md) plus the tool it was built on, run through the manager/worker arrangement.

## First release (done, tag emergenceoforder)

A todo-list CLI (bash original + Python port, pinned by a pytest suite) built collaboratively by one manager and two workers, with the rules of the collaboration distilled into SYSTEM.md and published at https://johnkawakami.github.io/shared-space/.

## Next release

The big goal: a more organized and simpler system. Both tracks count — the tool's interface and the collaboration's files and rules. Every change should either remove something or make the remaining structure clearer; additions need a reason.

Open threads:

- The suite pins most but not all commands on both implementations (tasks 15, 18 were in flight at release).
- The operator has not yet decided whether to retire the bash script; retirement, if chosen, is one commit: delete `shared/todo-list.sh`, update the README and the suite's dual-implementation fixture.

## Standing rules

- Workers write only inside `workers/<name>/`; the manager merges into `shared/`.
- Reports are atomic, quote the task line, and end with `END OF REPORT — task <n>`; the manager verifies everything in /tmp before merging.
- Every accepted task is committed and pushed.
