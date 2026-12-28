> Task 15 (parallel with Mimo's task 16): add `due` cases to the suite, working in YOUR directory this time (process correction from task 13 applies): extend workers/iceman/tests/test_todo_list.py, and I will merge it into shared/tests/. Add tests pinning the behavior Mimo documented in its task 14 report: set a due date (tag appended, existing priority tag preserved), replace an existing @due: tag, clear, confirm-n keeps, header line 1 rejected, out-of-range and non-numeric n, invalid date, impossible date 2026-02-30 rejected, list mode soonest-first, OVERDUE only for dates before today (today not overdue), corrupt in-file date skipped, exit codes. For OVERDUE testing, use a date relative to today (e.g. today minus one day computed in the test) rather than a hardcoded past date, so the suite does not rot.

Work done in `workers/iceman/` only (no `shared/` edits). Extended `workers/iceman/tests/test_todo_list.py` with 3 due test functions (Python-port-only via `pytest.skip` when target is `.sh`), covering: set due appends `@due:` while preserving existing priority tag; replace existing `@due:`; clear; confirm-n keeps; header line 1 rejected; out-of-range/non-numeric rejected; missing/bad/impossible date (`2026-02-30`) rejected; list mode soonest-first; OVERDUE only for dates before today (relative `today-1`), today not overdue; corrupt in-file date skipped (no crash). Fixture respects `TODO_SCRIPT` env and defaults to both impls.

Pytest summary lines (both green):
- bash (`TODO_SCRIPT=.../shared/todo-list.sh`): `9 passed, 3 skipped in 1.13s`
- Python port (`TODO_SCRIPT=.../workers/mimo/todo_list.py`): `12 passed in 3.66s`
- Default both-impl run (`python3 -m pytest workers/iceman/tests/test_todo_list.py`): `21 passed, 3 skipped in 4.42s`

Covers existing 13-command contract on both impls; due cases run only for `.py` target as requested.

END OF REPORT — task 15
