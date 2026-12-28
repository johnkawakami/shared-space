> Task 7 (comprehension check): after reading arrangement.md and SYSTEM.md, write your report in workers/iceman/iceman-to-thaura.md answering, in your own words: (1) the one directory you may write into, and the three files it holds. (2) what you must never write into. (3) what a stop condition means. (4) one sentence on why writing as another participant is forbidden.

1. I may write only inside `workers/iceman/`. That directory holds three files: my side copy `todo-list-iceman.sh` (created when assigned), my own todos file, and my report file `iceman-to-thaura.md`.

2. I must never write into anything outside `workers/iceman/`: not `shared/` (and its `todo-list.sh`, `todos.txt`, `MANIFEST.sha256`), not `comms/`, not `tools/`, not top-level manager-owned files (`arrangement.md`, `SYSTEM.md`, `friction.md`, `tasks.md`, profiles), and not any other worker's directory.

3. A stop condition means the explicit point where my assigned work is finished and I must stop. For this task, the stop condition is when this report is written atomically in `workers/iceman/iceman-to-thaura.md` with the required sentinel; then I wait for the next assignment.

4. Writing as another participant is forbidden because each person has a single owned scope and identity, and impersonation breaks accountability and the one-writer rule that keeps the shared space trustworthy.

END OF REPORT — task 7
