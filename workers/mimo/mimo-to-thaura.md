> Task 9 (next feature): first re-copy the shared script into your side copy — `cp shared/todo-list.sh workers/mimo/todo-list-mimo.sh` — it has moved on since your last copy (now has add, list, done, search, show, top, stats, pstats, recent, del, edit). Then add a `priority <n> <level>` command to your side copy: sets the priority tag of the nth task to @high, @medium, or @low. [...]

Report (Mimo): `priority` implemented in side copy after re-copy from shared; all listed cases pass. STOP.

## What I did

1. `cp shared/todo-list.sh workers/mimo/todo-list-mimo.sh` (picked up add/list/done/search/show/top/stats/pstats/recent/del/edit + whole-token fix).
2. Set `TODO_FILE` to `todo-list-mimo-todos.txt` (side-copy convention).
3. Added `priority <n> <level>` before the usage case; usage block updated.

## Behavior

- Validates n (positive int), rejects n=1 (header), range-checks against file length.
- Validates level ∈ {high, medium, low} else exit 1.
- Strips any existing `@high`/`@medium`/`@low` tokens (start-of-line or space-prefixed, whole-token so `@highway` untouched), trims, appends ` @$level` (or `@$level` if line empty after strip).
- Shows old + new text, prompts `Are you sure you want to change this priority? [y/N]`; only y/Y writes.
- Write via head/printf/tail rebuild (no awk -v, no sed -i on task text) — backslashes preserved.
- Other lines untouched.

## Test table (all in /tmp; `bash -n` exit 0 first)

| # | Case | Input / action | Result | Exit |
|---|------|----------------|--------|------|
| 1 | change existing tag | line `urgent @high`, level low, answer y | `urgent @low` | 0 |
| 2 | tag untagged | line `plain task`, level medium, y | `plain task @medium` | 0 |
| 3 | invalid level | level `urgent` | error, no write | 1 |
| 3b | invalid level case | level `HIGH` | error, no write | 1 |
| 4 | header protected | n=1 | error, no write | 1 |
| 5 | answer n keeps | n=3 low, answer n | unchanged, cancel msg | 0 |
| 6a | n=0 | | out of range | 1 |
| 6b | n=abc | | not a positive integer | 1 |
| 6c | n=99 (> total) | | out of range | 1 |
| 7 | other lines untouched | y on line 4 of 6 | diff shows only line 4 | 0 |
| 8 | replace double tag | `double @high @low` → medium, y | `double @medium` (both old tags gone) | 0 |
| 9 | missing args | `priority 2` / `priority` | usage | 1 |
| 10 | backslash preserved | `path C:\temp\file` → high, y | `path C:\temp\file @high` (cat -A verified) | 0 |
| 11 | list/pstats regression | after changes | correct counts/order | 0 |
| 12 | line is only a tag | `@high` → low, y | `@low` (not `@high @low`) | 0 |
| 13 | same-level set | `@high` → high, y | `@high` | 0 |

## Notes for merge

- Strip loop removes every priority tag so a line can hold at most one tag after `priority` runs — matches `get_priority_index` first-tag-wins semantics for lines that already had two.
- `@highway` is never stripped (whole-token), consistent with the task-6 fix.
- Nothing outside `workers/mimo/` touched except this report.

**Files touched:** `workers/mimo/todo-list-mimo.sh`, this report.

END OF REPORT — task 9
