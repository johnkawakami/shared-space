# todo — single-file todo list

A minimal CLI todo list. The original is `todo-list.sh` (bash); the Python port is
`todo_list.py` (stdlib only). Both share one CLI, one file format, and the same
prompts and exit codes. Examples below use `python3 todo_list.py`; substitute
`bash todo-list.sh` for the bash version.

## File format

Tasks live in `todos.txt` in the **current working directory**, created on first
run with the header:

```
# TODO list
```

- One task per line.
- Line 1 is always the header; it cannot be deleted, edited, or re-prioritized.
- Blank lines and lines starting with `#` are ignored by list/stats/done/sort
  filters (the header is just a `#` line at position 1); `sort` also leaves them
  at their original positions, reordering only the task lines around them.

## Commands

| Command | Example | What it does |
|---|---|---|
| `add` | `add "Buy milk @low"` | Append a task. |
| `list` | `list` | All tasks, highest priority first. |
| `done` | `done "Buy milk @low"` | Remove the exact matching task (bare `done` removes the first). |
| `search` | `search milk` | Case-insensitive match on whole lines. |
| `show` | `show milk` | Matches with `line: text` numbers. |
| `top` | `top` | Show the highest-priority task without removing it. |
| `stats` | `stats` | Open count, oldest task, list age. |
| `pstats` | `pstats` | Counts per priority bucket. |
| `recent` | `recent 5` | Last N lines of the file (default 5). |
| `del` | `del 3` | Delete line 3 after confirmation. |
| `edit` | `edit 3 "New text"` | Replace line 3 after confirmation. |
| `priority` | `priority 3 high` | Set `@high`/`@medium`/`@low` on line 3 after confirmation. |
| `sort` | `sort` | Reorder by priority, preview + confirm. |
| `due` | `due` | List dated tasks, soonest first, `OVERDUE` marked. |
| `due` set | `due 3 2026-06-01` | Store `@due:2026-06-01` on line 3 after confirmation. |
| `due` clear | `due 3 clear` | Remove the `@due:` tag from line 3 after confirmation. |
| `week` | `week` or `week 14` | List tasks due within the next n days (default 7), soonest first; overdue and undated excluded. |

## Tags

- **Priority**: `@high`, `@medium`, `@low` — whole-token only, so `@highway` is
  untagged. First matching tag wins when ordering.
- **Due date**: `@due:YYYY-MM-DD` — same whole-token rule. `due <n> <date>`
  replaces any existing due tag (other tags stay); `due <n> clear` strips it.
- `due` (no args) prints dated tasks soonest first; dates **before** today get a
  trailing ` OVERDUE` (display only; today is not overdue). Exit 0 even when
  nothing is dated.
- Tags are plain text on the task line; edit them with `edit` or the dedicated
  `priority`/`due` commands.

## Confirmations

`del`, `edit`, `priority`, `sort`, and `due` (set/clear) ask for confirmation
before writing. Answer `y` or `Y` to proceed; **anything else keeps the file
unchanged** and exits 0. Prompts are written only when stdin is a TTY (hidden
under pipes/tests).

## Exit codes

- `0` — success, including a cancelled confirmation.
- `1` — error: bad usage, invalid date/level/line number, protected header,
  out-of-range line, empty `edit` text, or `search`/`show`/`recent` with no
  matches.

## Header protection

Line 1 (`# TODO list`) is structural. `del 1`, `edit 1 …`, `priority 1 …`, and
`due 1 …` print an error and exit 1; the file is left untouched.
