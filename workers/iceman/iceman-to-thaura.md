> Task 11 (parallel with Mimo's task 12): write a pytest suite that pins the current bash script's behavior, so the Python port can be checked against it. Create workers/iceman/tests/ with test_todo_list.py. The tests are black-box: run shared/todo-list.sh as a subprocess from a tmp working directory (copy the script there; the script reads ./todos.txt relative to its cwd), feed stdin for confirmations, and assert on stdout, exit code, and the resulting todos.txt content.

Created `workers/iceman/tests/test_todo_list.py` (black-box subprocess tests; copies `shared/todo-list.sh` into a tmp cwd, runs from that cwd so it uses `./todos.txt`, feeds stdin for confirmations, asserts stdout/exit code/todos.txt). No Python port written.

Test files (1): `workers/iceman/tests/test_todo_list.py`
Case count: 9 test functions covering all 13 commands and requested edge cases (add tagged/untagged + list priority order; done valid/invalid; search/show/top/recent; stats/pstats tagged/untagged/empty; del middle/last/header rejected/out-of-range/non-numeric/answer-n-keeps; edit middle/header rejected/answer-n-keeps/empty-text-rejected/backslash-preserved; priority change-tag/tag-untagged/double-tag-replaced/invalid-level/header-rejected/answer-n-keeps/backslash-preserved; sort stable-within-groups/answer-n-unchanged/empty-no-op).

Pytest run (against bash `shared/todo-list.sh`): `9 passed in 0.81s`

END OF REPORT — task 11
