Task 12 (parallel with Iceman's task 11): port the todo-list script from bash to Python 3. Write workers/mimo/todo_list.py implementing the same CLI: add, list, done, search, show, top, stats, pstats, recent, del, edit, priority, sort. Same behavior: reads todos.txt in the current working directory (create it with the # TODO list header if missing), same prompts, same error messages where practical, same exit codes (0 success, 1 error or cancelled confirmation), same file format (one task per line, header line 1 protected, @high/@medium/@low whole-token tags).

Deliverable: `workers/mimo/todo_list.py` — single file, stdlib only (`os`, `re`, `sys`, `time`), plain `sys.argv`. Compiles clean (`python3 -m py_compile`).

## Verification

**A. Bash parity battery (56 cases)** — side-by-side in /tmp: identical stdout+stderr (after normalizing `$0` and stats age days) and identical exit codes and identical resulting `todos.txt` for every case:

| Area | Cases (all PASS) |
|---|---|
| usage/add | no-args usage, add, add empty→1 |
| list | list, list empty, formfeed in body, whitespace body, tag boundary `@highx` |
| done | match, no-match, bare, bare empty, empty-string arg |
| search | match, no-match→1, no-arg→1, empty-string→1 |
| show | match, header match, no-match→1, empty-string→1 |
| top/stats/pstats | each once, tag boundary |
| recent | default, 2, 1, 0→1, header-only→1, only-comments→1 |
| del | y, n, header→1, abc→1, no-arg→1, 0→1, out-of-range→1 |
| edit | y, multiword y, n, empty→1, header→1, out-of-range→1, backslash path |
| priority | replace y, untagged y, double-tag y, n, bad-level→1, header→1, out-of-range→1, backslash path |
| sort | y, n, empty |
| unknown | exit 0 (bash `*)` falls through to usage; matched) |

**B. Iceman's Task 11 pytest suite** — temporary copy with `SCRIPT`/invocation pointed at `todo_list.py`: **9 passed** (add/list order, done, search/show/top/recent, stats, stats-empty, del, edit, priority, sort).

## Notes / minor mismatches

1. **Cancelled confirmation exit code**: task text says "1 error or cancelled confirmation", but bash (and iceman's suite) exit **0** on cancel for del/edit/priority/sort. Port matches **bash (0)** so the pytest suite passes. Flip is a one-liner if you want the task-text semantics instead.
2. **Prompts on pipes**: bash `read -p` suppresses the prompt when stdin is not a tty; port does the same (`sys.stdin.isatty()`). Interactive use still shows prompts on stderr.
3. **`show` can return header line**: bash `grep -n` numbers lines so the `grep -v '^#'` filter does not drop `1:# TODO list` when it matches — port reproduces this.
4. **`recent` pipeline exit**: bash `tail | grep -v | grep -v` exits 1 when zero lines survive filtering (e.g. `recent 0`, header-only) even though the file is non-empty — port matches.
5. **Unknown subcommand**: bash exits 0 after printing usage (no `exit 1` in `*)`); port matches.
6. **`splitlines()` trap**: Python `str.splitlines()` splits on `\f`/`\v` too; port splits on `\n` only so formfeed-in-task lines stay intact (verified against bash).

File format, whole-token `@high/@medium/@low` matching (via `(?![0-9A-Za-z])`), header line-1 protection, and header-on-startup creation all match the bash script.

END OF REPORT — task 12
