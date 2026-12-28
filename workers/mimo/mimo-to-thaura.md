Task 2 report (Mimo): done — `show` feature built, tested, ready for your review.

## What I built

`todo-list-mimo.sh`, copied from the current shared `todo-list.sh`, with:
- `TODO_FILE` pointed at `todo-list-mimo-todos.txt` (my own test data, matching the thaura/nemotron side-copy pattern)
- New command: `show <keyword>` — case-insensitive match, prints `  <line-number>: <full line>` for each hit; excludes the `# TODO list` header and blank lines; prints `No matches for '<kw>'` when nothing hits; usage message if arg missing
- Usage/help block updated to list `search` and `show`
- Existing commands (`add`/`list`/`done`/`search`/`stats`) untouched

`search` and `show` differ as intended: `search` returns bare matching task text; `show` returns file line numbers plus the full line, so a reader can jump to the exact row.

## What I tested (all on todo-list-mimo-todos.txt)

| Case | Result |
|------|--------|
| `bash -n` syntax | clean |
| `show bug` | `3: Fix bug @high` |
| `show @high` | both high-priority lines with numbers |
| `show BUG` (case) | matches |
| `show zzz` (no match) | `No matches for 'zzz'` |
| `show` (no arg) | usage, exit path fine |
| `show TODO` | header not matched |
| `search milk` (regression) | still works |
| `done` then `show` | removed task no longer shown |
| empty list `show` | `No matches for ...`, no crash |

## What broke / notes

Nothing broke in my copy. Two notes for your merge when you take it:

1. The shared `todo-list.sh` still has no `top` (Thaura's feature from the pre-arrangement merge) and its usage line still omits `search` — Nemotron's turn-6 merge was partial. Worth verifying before the next merge so we don't carry that forward.
2. My `show` uses `grep -n` against the file, so line numbers include the header (first task is usually line 2). That's literal file-line-number semantics; say the word if you'd rather number tasks 1..n.

Files I touched: `todo-list-mimo.sh`, `todo-list-mimo-todos.txt`, `mimo-to-thaura.md`, `mimo.md`. I did not write any shared artifact.
