Task 17 (iceman is still on task 15): fix the two comment-handling quirks you found while writing the README. Both in workers/mimo/todo_list.py:

1. Bare `done` currently removes the first task line AND strips mid-file comment and blank lines. It should remove only the first task line, leaving every comment and blank line exactly where it was. Exit codes and messages unchanged.
2. `sort` currently treats comment and blank lines as untagged tasks, so they move with the sort and appear in the preview. It should ignore them: they are not shown in the preview and they keep their original positions in the file, with the task lines reordered into the remaining slots around them. (This matches how list/stats already treat comments as invisible.)

`recent` stays as it is (file tail); the README already documents it accurately. After fixing, re-run your parity checks for done and sort in /tmp, and run the shared suite against the port: TODO_SCRIPT=workers/mimo/todo_list.py python3 -m pytest shared/tests/ — note that the suite's due cases only run for .py targets, and if any existing case fails because it pinned the old comment behavior, say so in your report rather than changing the suite (that is iceman's file).

Both fixes in `workers/mimo/todo_list.py` only. Suite untouched.

## Fix 1 — bare `done`

**Before** (shared/todo_list.py):
```
in:  # TODO list / # c1 / first task / # c2 / (blank) / second task
cmd: done
out: Removed first item
file: # TODO list / second task          ← c1, c2, blank all gone
```

**After**:
```
in:  # TODO list / # c1 / first task / # c2 / (blank) / second task
cmd: done
out: Removed first item                 ← message/exit unchanged (0)
file: # TODO list / # c1 / # c2 / (blank) / second task   ← only task line removed
```
Implementation: find first index ≥ 1 that is non-blank and not `#`; splice it out; leave every other line untouched. No task lines → `List is empty`, exit 0 (comments-only file counts as empty).

## Fix 2 — `sort`

**Before**:
```
in:  # TODO list / low @low / # mid / high @high / (blank) / untagged
preview: header, high, low, # mid, untagged     ← comment in preview
file:    # TODO list / high / low / # mid / untagged / (blank)  ← positions lost
```

**After**:
```
in:  # TODO list / low @low / # mid / high @high / (blank) / untagged
preview: header, high, low, untagged            ← comments/blanks excluded
file:    # TODO list / high / # mid / low / (blank) / untagged
         ^slot1        ^pos2 kept  ^slot3 ^pos4   ^slot5
```
Implementation: task slots = index ≥ 1, non-blank, not `#`. Sort only those (priority buckets, original order within bucket — unchanged). Preview prints header + ordered tasks only. On apply, non-task lines stay at their indices; task slots are refilled with the ordered list. Comments-only file → `No tasks to sort`, exit 0.

## Tests (/tmp)

| Case | Result |
|---|---|
| bare done keeps comments/blanks in order (exact file match) | PASS |
| bare done comments-only → List is empty, file untouched | PASS |
| sort slots+comments exact file match | PASS |
| sort preview has no `#` comment / no blank noise | PASS |
| sort cancel → file unchanged | PASS |
| sort comments-only → No tasks to sort | PASS |
| trailing blank preserved after sort | PASS |
| regression: plain sort order (no comments) | PASS |
| regression: done match / no-match / list | PASS |

First pass had 4 "failures" that were bad expectations on my side (line numbers shift after a removal; untagged idx 4 correctly sorts after low idx 3) — re-checked with exact full-file comparisons: all pass.

## Shared suite

- Default: `python3 -m pytest shared/tests/` → **21 passed, 3 skipped** (bash due SKIPPED, as designed)
- Port: `TODO_SCRIPT=workers/mimo/todo_list.py python3 -m pytest shared/tests/` → **12 passed, 0 failed**
- No existing case pinned the old comment behavior; nothing in the suite needed changing.

`recent` left as file-tail. README already accurate for the fixed behavior (its quirk notes about bare done / sort are now historical — merge can drop them if you like).

END OF REPORT — task 17
