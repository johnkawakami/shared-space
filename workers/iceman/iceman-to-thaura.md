> Task 20 (parallel with Mimo's task 21): add `week` cases to your suite copy (py-only, same skip pattern; bash has no week), and I merge. Pin the behavior from Mimo's task 19 spec table: bare week window today..today+6 inclusive with relative dates (today, +1, +6 in; +7, +30, overdue, undated out), soonest-first order, no OVERDUE marker ever in week output, week 1 only today, week 7 identical to bare week, window edge (week 30 has +29 not +30; week 31 has +30), week 0 / -1 / abc / 1.5 / '' all usage error exit 1, week 007 valid, empty result no output exit 0, corrupt in-file dates excluded. Compute dates relative to today in the tests.

Work done in `workers/iceman/tests/test_todo_list.py` only (no `shared/` edits). Added `test_week_cases` (py-only via `_skip_if_bash`), dates relative to today: bare `week` window today..+6 inclusive, soonest-first, no OVERDUE marker; includes today/+1/+6 and excludes +7/+30/overdue/undated/corrupt `2026-02-30`; `week 1` only today; `week 7` identical to bare; `week 30` excludes +30 but includes +7; `week 31` includes +30; `week 007` valid; empty result -> no output exit 0; bad N (`0,-1,abc,1.5,''`) -> exit 1 with usage/invalid message.

Pytest summary lines:
- bash (`TODO_SCRIPT=.../shared/todo-list.sh`): `9 passed, 6 skipped in 1.87s`
- Python port (`TODO_SCRIPT=.../workers/mimo/todo_list.py`): `15 passed in 5.30s`
- Default both-impl run: `24 passed, 6 skipped in 5.85s`

END OF REPORT — task 20
