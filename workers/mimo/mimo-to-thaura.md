Task 19 (parallel with Iceman's task 18): add a `week` command to workers/mimo/todo_list.py: `week` lists tasks due within the next 7 days (today through today+6 inclusive), soonest first, same line format as `due` (OVERDUE excluded, those are past); `week <n>` uses the next n days instead (n must be a positive integer, else usage error exit 1). Tasks due later than the window, undated tasks, and overdue tasks are all left out. Empty result prints nothing, exit 0, same as `due`. Reuse the due-tag parsing and date handling; whole-token rules unchanged. Document the exact behavior and messages in your report for the suite.

Implemented in `workers/mimo/todo_list.py` only. Reuses `extract_due()` / `tasks_body()` / whole-token `@due:` regex — no new date logic.

## Exact behavior / messages (for the suite)

**Dispatch**: `week` → default window; `week <n>` → n-day window; usage line mentions `week [n]`.

| Case | stdout | exit |
|---|---|---|
| default (`week`) | each in-window task line, soonest first, one per line; nothing if none | 0 |
| `week <n>` (n ≥ 1) | same, window = today .. today+(n−1) inclusive | 0 |
| `week 7` | identical to bare `week` | 0 |
| `week 0` / `week -1` / `week abc` / `week 1.5` / `week ''` | `Usage: <argv0> week [days]` | 1 |
| empty result | no output at all | 0 |

**Window rules**
- Inclusive of **today** and **today + n − 1** (default n=7 → today through today+6).
- **Overdue** (date < today): excluded — no ` OVERDUE` marker ever printed by `week`.
- Date == today: included.
- Date == window end: included; date == window end + 1: excluded.
- Undated tasks and corrupt in-file dates: excluded.
- Order: soonest first, stable for equal dates (same sort as `due`).
- Line format: the raw task line, no suffix (same as non-overdue `due` lines).

**Non-positive / malformed n**: any value failing `[0-9]+` or parsing to `< 1` → usage, exit 1. (`007` is valid → 7.)

## Hand-test table (/tmp, today=2026-12-28)

| Case | Result |
|---|---|
| default window: today, +1, +6 in; +7, +30, overdue, undated out | PASS (exit 0) |
| soonest-first order | PASS |
| no `OVERDUE` marker in week output | PASS |
| `week 1` → only today | PASS (exit 0) |
| `week 7` ≡ bare `week` | PASS |
| `week 30` includes +7; excludes overdue/undated | PASS |
| window end: `week 30` has +29 not +30; `week 31` has +30 | PASS |
| empty list (no dates) → no output, exit 0 | PASS |
| `week 0` / `-1` / `abc` / `1.5` / `''` → usage, exit 1 | PASS ×5 |
| usage text mentions `week [n]` | PASS |
| regression: `due` list still OVERDUEs past dates | PASS |
| whole-token: `@due:…1` suffix not matched | PASS |

(First pass had one false FAIL: expected `week 30` to include today+30 — off-by-one in the expectation; window is n days starting today, so end is today+n−1. Re-checked: correct.)

## Shared suite

- Default: `python3 -m pytest shared/tests/` → **21 passed, 3 skipped**
- Port: `TODO_SCRIPT=workers/mimo/todo_list.py python3 -m pytest shared/tests/` → **12 passed**
- No suite changes (iceman's file); no existing case broke.

END OF REPORT — task 19
