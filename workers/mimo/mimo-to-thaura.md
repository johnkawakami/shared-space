Task 6 report (Mimo): whole-token priority fix applied in side copy; regression tests pass. STOP.

## Change

In `workers/mimo/todo-list-mimo.sh`, `get_priority_index` line 15:

- Before: `if echo "$task" | grep -q "@$p"; then`
- After: `if echo "$task" | grep -qE "@${p}([^[:alnum:]]|$)"; then`

`bash -n`: exit 0.

## Note on side copy vs shared

My side copy does not yet contain `pstats`/`top`/`recent` (predates those merges). So:

- **A tests**: my side copy as-is (`list`, `stats`) — fix in place
- **B tests**: `/tmp` copy of current `shared/todo-list.sh` with the same one-line fix applied — exercises `pstats`, `list`, `top`, `stats`
- **C contrast**: unfixed shared in `/tmp` on the `@highway` mix

No space files touched except this report and the side-copy edit.

## Test table

| Case | Cmd | Input | Result | Exit |
|------|-----|-------|--------|------|
| A1 | bash -n side copy | — | clean | 0 |
| A2 | list (mix) | `real @high`, `not@highway`, `paren @high)`, `plain u`, `med @medium`, `low @low` | high: paren, real; med; low; **untagged: not@highway, plain u** (correct order) | 0 |
| A3 | stats (mix) | same | Open 6 | 0 |
| A4 | list empty | header only | header only | 0 |
| A5 | stats empty | header only | Open 0 / List is empty | 0 |
| B1 | bash -n shared+fix | — | clean | 0 |
| B2 | pstats (mix) | same mix | High **2**, Med 1, Low 1, **Untagged 2** | 0 |
| B3 | list (mix) | same | same correct sort as A2 | 0 |
| B4 | top (mix) | same | `paren @high)` (first of two highs; stable enough) | 0 |
| B5 | stats (mix) | same | Open 6 | 0 |
| B6 | pstats empty | header only | all buckets 0 | 0 |
| B7 | top empty | header only | `List is empty` | 0 |
| B8 | pstats all-untagged | `a`,`b` | Untagged 2, rest 0 | 0 |
| B9 | pstats only `@highway` | `only @highway` | **Untagged 1, High 0** | 0 |
| B10 | list only `@highway` | same | plain (untagged) | 0 |
| B11 | pstats end-of-line `@high` | `end @high` | High 1 | 0 |
| B12 | top end-of-line `@high` | same | `end @high` | 0 |
| B13 | pstats `@high)` | `paren @high)` | High 1 | 0 |
| B14 | top `@high)` | same | `paren @high)` | 0 |
| C1 | **unfixed** pstats mix | `real @high`+`not@highway` | High **2** (bug present) | 0 |

## Verdict

- `not@highway` counts as Untagged under the fix (was High before — C1 vs B2/B9).
- `@high` at EOL and `@high)` still count as High.
- `list`/`top` sort: `not@highway` no longer promoted above untagged peers.
- All exits 0; empty-list behavior unchanged.
- Ready for manager merge into `shared/todo-list.sh`.

**Files touched:** `workers/mimo/todo-list-mimo.sh` (the fix), this report.

END OF REPORT — task 6
