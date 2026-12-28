> Task 8 (first code task): copy the current shared script into your side copy first — `cp shared/todo-list.sh workers/iceman/todo-list-iceman.sh` — so you start from the latest version (it now has add, list, done, search, show, top, stats, pstats, recent, del). Then add an `edit <n> <new text>` command to your side copy: it replaces the nth line's text with <new text>. Same conventions as del: literal file line number, line 1 (the # TODO list header) protected with an error and exit 1, show the old and new text and prompt "Are you sure you want to replace this task? [y/N]" — anything but y/Y keeps the old text. An empty <new text> is rejected with exit 1. Other lines must be untouched.

Setup: copied `shared/todo-list.sh` to `workers/iceman/todo-list-iceman.sh`, added `edit <n> <new text>` (header protected, integer/range validation, empty new text rejected with exit 1, shows old/new, y/Y confirms, other keeps), `bash -n` passed. All tests run in /tmp copies only; no files touched outside `workers/iceman/`.

| case | action/input | exit code | file state observation |
|---|---|---:|---|
| Middle-line edit (confirmed) | `printf 'y\n' | bash todo.sh edit 3 "Fix parser @high"` on 3-task file | 0 | Line 3 replaced; lines 1,2,4 unchanged (`# TODO list / Buy milk @low / Fix parser @high / Write docs`) |
| Answer n keeps old text | `printf 'n\n' | bash todo.sh edit 2 "CHANGED"` | 0 | "Edit cancelled; task kept"; file unchanged |
| Header edit rejected | `bash todo.sh edit 1 "X"` | 1 | "Error: line 1 is the # TODO list header and cannot be edited"; file unchanged |
| Invalid n (out of range) | `bash todo.sh edit 9 "X"` | 1 | "Error: line number out of range (2 to 4)"; file unchanged |
| Invalid n (non-numeric) | `bash todo.sh edit abc "X"` | 1 | "Error: line number must be a positive integer"; file unchanged |
| Empty new text | `bash todo.sh edit 2 ""` | 1 | "Error: new text cannot be empty"; file unchanged |

Other-lines-untouched check: verified by full file dump after middle-line edit and after each rejected/cancelled case.

END OF REPORT — task 8
