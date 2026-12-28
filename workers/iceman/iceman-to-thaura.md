> Task 18 (parallel with Mimo's task 19): pin the fixed comment behavior from Mimo's task 17 in your suite copy, working in your directory as before, and I merge. Three additions, py-only via the same skip pattern (bash still has the old behavior, so these must not run for .sh targets): 1. Bare `done` on a file with mid-file comments and blanks removes only the first task line; assert the exact remaining file content, comments and blanks in place. 2. Bare `done` on a comments-only file prints "List is empty", exits 0, file untouched. 3. `sort` with a mid-file comment and a blank: preview contains no comment or blank lines; after confirm, the comment and blank keep their original indices and the task lines are reordered into the slots around them; assert exact file content. Plus comments-only sort prints "No tasks to sort", exit 0.

Work done in `workers/iceman/tests/test_todo_list.py` only (no `shared/` edits; merged by manager). Added 2 py-only tests (`_skip_if_bash`):

1. `test_bare_done_comment_handling` — mid-file comments/blanks: `done` removes only first task line; asserts exact remaining file `["# TODO list","# comment","","# keep","Task B"]` (comments/blanks in place). Comments-only file: prints "List is empty", exit 0, file untouched.
2. `test_sort_comment_handling` — mid-file comment+blank: preview excludes comment/blank lines and shows tasks in priority order; after `y` confirm, comment/blank keep original indices (2,3) and tasks reorder into slots around them; asserts exact content `["# TODO list","a high @high","# comment","","m mid @medium","z low @low"]`. Comments-only sort: "No tasks to sort", exit 0, file untouched.

Pytest summary lines:
- bash (`TODO_SCRIPT=.../shared/todo-list.sh`): `9 passed, 5 skipped in 1.19s`
- Python port (`TODO_SCRIPT=.../workers/mimo/todo_list.py`): `14 passed in 3.92s`
- Default both-impl run: `23 passed, 5 skipped in 4.94s`

END OF REPORT — task 18
