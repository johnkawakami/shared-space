Task 16 (parallel with Iceman's task 15): write the user documentation for the todo tool. Create workers/mimo/README-todo.md covering: what the tool is (a single-file todo list, bash original and Python port with identical CLI), the file format (todos.txt in the current directory, auto-created with the # TODO list header, one task per line, blank lines and # comments ignored), all fourteen commands with one-line examples (add, list, done, search, show, top, stats, pstats, recent, del, edit, priority, sort, due), the tag system (@high/@medium/@low whole-token, @due:YYYY-MM-DD), the confirmation convention (del/edit/priority/sort/due prompt, anything but y/Y keeps, prompts hidden when stdin is not a tty), exit codes (0 success or cancelled confirmation, 1 error), and the header-protection rule (line 1 cannot be deleted or edited).

Deliverable: `workers/mimo/README-todo.md` — **72 lines** (limit 120), plain Markdown. Written from `shared/todo_list.py` (verified byte-identical to `workers/mimo/todo_list.py` at write time).

## Structure
- Intro: bash original + Python port, one CLI/file format.
- File format: `todos.txt` in cwd, auto-created header, one task/line, `#`/blank filtering.
- Command table: all 14 commands (16 rows — `due` has list/set/clear) with examples.
- Tags: priority whole-token, `@due:YYYY-MM-DD`, list-mode `OVERDUE` (display only).
- Confirmations: y/Y proceeds, else keep + exit 0, prompts tty-only.
- Exit codes: 0 success/cancel, 1 error (list of error classes).
- Header protection: line 1 rejected by del/edit/priority/due.

## Surprises found while documenting
1. **Unknown subcommand exits 0** (prints usage). Same as bash's `*)` fall-through — not an error by exit-code convention. Left out of the README's exit-code section to keep the documented contract simple; flagging here in case you want it stated.
2. **`sort` does not skip `#` comment lines in the body** — preview can include them (they bucket as untagged). `list`/`stats`/`done`/`recent` do filter them. README scopes the `#`-ignore claim to the filters that actually ignore them.
3. **`recent N` is file-tail, not add-order** — it's `tail` of the raw file (comments filtered from the window), so "last N lines" is the accurate phrasing, not "last N added".
4. **`done` with no arg strips `#`/blank lines from the body** (bash rebuilds via filtered list) — bare `done` on a list with mid-file comments drops those comments too.

## Verification
- `diff` shared vs workers copy: SAME.
- Spot-checks in /tmp: list skips `#`/blank (0), search no-match → 1, due list → 0, sort cancel → 0 with file unchanged, add+tags+pstats consistent.
- No invented features; only commands/tags/prompts present in the port.

END OF REPORT — task 16
