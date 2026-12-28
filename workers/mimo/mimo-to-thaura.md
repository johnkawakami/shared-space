Task 14 (parallel with Iceman's task 13): add a `due` feature to the Python port. This is the growth direction where Python earns its keep over bash. Two subcommands on workers/mimo/todo_list.py:

- `due <n> <YYYY-MM-DD>` sets or clears a due date on the nth task: a valid date stores it as a `@due:YYYY-MM-DD` tag (replacing any existing @due: tag, same whole-token style as priority); `due <n> clear` removes it. Same conventions as priority: header line 1 protected, invalid date or bad usage exit 1, show old/new text with a confirm prompt (anything but y keeps), other lines untouched.
- `due` with no arguments lists tasks with due dates, soonest first, marking overdue ones (date before today) with `OVERDUE` at the end of the line. Exit 0 even when none.

Use datetime.date for parsing and comparison; reject impossible dates like 2026-02-30. Note iceman is parametrizing the shared suite (task 13) against the port's current 13 commands; your new `due` behavior will be added to the suite in a later task, so document the exact behavior and messages in your report.

Deliverable: `workers/mimo/todo_list.py` (updated in place). `datetime` added; single file, stdlib only.

## Exact behavior / messages (for the future suite)

**Dispatch**
- `due` (no args) → list mode
- `due <n> <YYYY-MM-DD>` → set
- `due <n> clear` → clear
- anything else → usage, exit 1

**Set / clear** (mirrors `priority`)
| Case | stdout | exit |
|---|---|---|
| success set | `Old text (line N): <old>` / `New text (line N): <old> @due:YYYY-MM-DD` (or `@due:…` alone if rest empty) / `Due date set to @due:YYYY-MM-DD at line N` | 0 |
| success clear | same old/new lines (new has tag stripped) / `Due date cleared at line N` | 0 |
| confirm not y/Y | old/new lines + `Due date change cancelled; task kept`; file unchanged | 0 |
| usage (`due 2` with no date) | `Usage: <argv0> due <line_number> <YYYY-MM-DD\|clear>` | 1 |
| line 1 | `Error: line 1 is the # TODO list header and cannot be changed` | 1 |
| out of range | `Error: line number out of range (2 to N)` | 1 |
| non-numeric n | `Error: line number must be a positive integer` | 1 |
| bad/impossible date (`notadate`, `2026-02-30`, `2026-13-01`) | `Error: invalid date, expected YYYY-MM-DD` | 1 |

Prompt (tty only, same as priority): `Are you sure you want to change this due date? [y/N] `

**Tag rules**
- Whole-token: `@due:YYYY-MM-DD` followed by non-alnum/end (`@due:2026-01-151` does not match).
- Set replaces any existing `@due:` tag: strip all due tags, append ` @due:…` at end (priority tag preserved in place).
- Clear strips due tags only; other tags/text untouched; if line becomes empty, empty line is written.
- Regex: `@due:(\d{4}-\d{2}-\d{2})(?![0-9A-Za-z])`.

**List mode (`due`)**
- Only body tasks (skip header, `#` comments, blanks) that carry a valid `@due:` tag.
- Sorted soonest-first by date; ties keep file order (stable sort).
- Overdue = date **before** today (`d < today`); today itself is NOT overdue.
- Overdue lines printed as `<line> OVERDUE` (space + marker, display only — file never modified).
- No due tasks → empty output, exit 0.
- Corrupt date already in file (`@due:2026-02-30`) → skipped (cannot parse), exit 0.
- Uses `datetime.date.today()` / `date.fromisoformat()` for parse + compare.

## Hand-test results (/tmp, today=2026-12-28)

44-case battery + 8 edge cases — all pass:

| Group | Cases (exit) |
|---|---|
| set/replace/clear | set untagged (0), replace due (0), set keeps @high (0), clear (0), confirm n keeps (0), confirm y (0) |
| list | soonest-first with OVERDUE for past only (0), today not overdue (0), none-due empty output (0) |
| errors | bad format (1), 2026-02-30 (1), 2026-13-01 (1), header (1), out-of-range (1), non-numeric (1), missing date (1), clear header (1), clear OOR (1), clear bad n (1) |
| isolation | other lines untouched (0), backslash path preserved (0) |
| edges | `@due:2026-01-151` no-match (0), corrupt in-file date skipped (0), `#` comment due skipped (0), tie order stable (0), clear-then-list empty (0), clear+extra arg still clears text-only (0), replace keeps @high/@low order (0), usage mentions due (0) |
| regression | list/top/pstats/stats/search/done smoke (0) |

**Iceman's Task 13 suite** (parametrized bash+python, 9 tests × 2 impls): **18 passed** from workspace root.

## Notes
- Confirm prompt hidden when stdin is not a tty (same as the other confirm commands).
- `due` with trailing junk after `clear` (e.g. `due 2 clear extra`) still clears — `clear` is matched as the second arg only.
- List mode does not create side effects; set/clear rewrite only line N.

END OF REPORT — task 14
