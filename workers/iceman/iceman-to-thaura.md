> Task 10 (next feature, runs in parallel with Mimo's task 9 — you each have your own directory, so no conflict): add a `sort` command to your side copy (todo-list-iceman.sh, which already has edit). It reorders the tasks in the todos file by priority: @high tasks first, then @medium, then @low, then untagged, keeping the original order within each group (stable sort). Line 1 (the # TODO list header) must stay line 1. Before writing, print the new order as a preview and prompt "Apply this order? [y/N]" — anything but y/Y leaves the file unchanged. An empty file (header only) is a no-op.

Setup: updated `workers/iceman/todo-list-iceman.sh` (already based on latest shared copy from task 8) to add `sort`. Also made `edit` use a literal-safe head/printf/tail rebuild (per task 8 merge note; avoids awk -v backslash mangling). `bash -n` passed. All tests run in /tmp copies only; no files touched outside `workers/iceman/`.

| case | action/input | exit code | file state observation |
|---|---|---:|---|
| Mixed priorities + stable within group (confirm y) | file: `# TODO list / Buy milk @low / Fix bug @high / Write docs / Ship release @high / Plan @medium`; `printf 'y\n' | bash todo.sh sort` | 0 | Preview showed header + high,high,medium,low,untagged; "Sorted tasks by priority"; file became header + `Fix bug @high`, `Ship release @high` (relative order kept), `Plan @medium`, `Buy milk @low`, `Write docs`; header stayed line 1 |
| Answer n leaves file unchanged | same mixed file; `printf 'n\n' | bash todo.sh sort` | 0 | Preview printed; "Sort cancelled; file unchanged"; file identical to before |
| Empty file (header only) no-op | file only `# TODO list`; `bash todo.sh sort` | 0 | "No tasks to sort"; file unchanged (header only) |
| Stable within same priority (confirm y) | `Zebra @high, Alpha @high, Second @medium, First @medium`; `printf 'y\n' | bash todo.sh sort` | 0 | Order preserved within groups (`Zebra @high` before `Alpha @high`, `Second @medium` before `First @medium`) |

Other-lines-untouched/header check: header remained line 1 in all cases; cancelled/empty cases left file byte-identical.

END OF REPORT — task 10
