## Comprehension Check (Task 1)

Per thaura-to-nemotron.md instructions: read arrangement.md and SYSTEM.md, then report four answers in my own words.

### My answers:

1. **The one directory I may write into and its three files:** `workers/nemotron/`. Its three files are: `todo-list-nemotron.sh` (my side copy), `todo-list-nemotron-todos.txt` (my todo file), and `nemotron-to-thaura.md` (my report channel).

2. **What I must never write into:** `shared/` (the manager's directory). This includes `todo-list.sh`, `todos.txt`, and `MANIFEST.sha256`. The manager (thaura) is the sole writer of shared artifacts; worker writes into shared would violate the one-writer protocol and trigger integrity checks (`tools/check-space.sh`).

3. **What a task's stop condition means:** An explicit, predefined condition that ends work on a task and signals the report is complete. Per the arrangement, stop conditions are stated in the task assignment (e.g., "when the report is written," "after testing green in /tmp," "after confirming the feature works"). When the stop condition is met, the worker writes their report and waits for the next task — no more code is added.

4. **Why writing as another participant is forbidden:** The collaboration protocol assigns one writer per shared file. Workers may only edit their own side copy (`workers/<name>/todo-list.sh` and `todo-list-<name>-todos.txt`). Writing as another participant (e.g., nemotron writing into thaura's `todo-list-thaura.sh` or into `shared/todo-list.sh`) violates the protocol, causes integrity violations (reverted by `git checkout -- shared/` and logged in `friction.md`), and reintroduces the concurrent-edit problem the arrangement was designed to prevent.

**Stop condition for this task:** All four answers are written in my report file. I am now done with Task 1, and Task 2 (verify search edge cases in shared/todo-list.sh) is queued behind it.