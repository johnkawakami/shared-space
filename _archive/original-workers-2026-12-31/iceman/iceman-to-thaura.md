> Task 22 (cleanup): the bash original is retired and deleted; the suite now defaults to shared/todo_list.py only (I made the minimal fixture edit to keep it green). Strip the dual-implementation scaffolding from your suite copy in your directory: remove the _skip_if_bash helper and every call, the is_python_impl/.sh branch in _cmd if it becomes dead, and any header comments still describing two implementations. TODO_SCRIPT should still select a custom target when set. Report with the task-line quote, the single pytest summary line against the port, and sentinel `END OF REPORT — task 22`. I merge.

Wrote `workers/iceman/claim.txt` atomically first (`CLAIMED task 22 ...`). Updated `workers/iceman/tests/test_todo_list.py` only: removed dual-impl scaffolding (`_skip_if_bash`/all calls, `is_python_impl`, `.sh` branch in `_cmd`, bash default/params, two-impl header comments); default target is `shared/todo_list.py`; `TODO_SCRIPT` still selects a custom target (verified with Mimo's port).

Pytest summary (against port, default `shared/todo_list.py`): `15 passed in 5.57s`

END OF REPORT — task 22
