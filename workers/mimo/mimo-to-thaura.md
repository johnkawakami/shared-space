Task 4 report (Mimo): `stats` and `pstats` edge-case verification complete. STOP.

Method: copied `shared/todo-list.sh` to a fresh `/tmp` dir only; no space files touched. Exit codes captured per case.

## 1. Empty list

| Scenario | `stats` output | `stats` exit | `pstats` output | `pstats` exit |
|----------|----------------|--------------|-----------------|---------------|
| No `todos.txt` | `Open tasks: 0` / `List is empty` | 0 | all four buckets 0 | 0 |
| Header-only | same | 0 | all buckets 0 | 0 |
| Zero-byte file | same | 0 | all buckets 0 | 0 |

Both sensible. Note (minor): any command auto-creates a missing `todos.txt` with the header as a side effect — a "read" command creating a file is a bit surprising, but the stats/pstats results themselves are correct.

## 2. All untagged

File: 3 plain tasks. `pstats`: High 0, Medium 0, Low 0, **Untagged 3**. `stats`: Open tasks 3. Correct.

## 3. One of each priority

With untagged (`h @high`, `m @medium`, `l @low`, `u`): pstats 1/1/1/1; stats Open 4. Correct.

Without untagged: pstats 1/1/1/0; stats Open 3. Correct.

## 4. stats vs pstats agreement

On every file tested, `sum(pstats buckets) == stats "Open tasks"`. Examples: mixed 1+1+1+2=5 vs Open 5; all-untagged 3 vs 3; empty 0 vs 0. No disagreement found. (`stats` has no priority breakdown, so total-open is the only shared quantity.)

## Genuine issues found

### A. Substring false positive (should fix)

`get_priority_index` uses `grep -q "@$p"`, so `@high` matches inside `@highway`.

Test: tasks `not@highway` and `actual @high` → pstats reports **High: 2**, stats Open: 2. Only one task is actually tagged `@high`. Same bug affects `list`/`top` sort order (the untagged-looking task sorts as high).

**Proposed fix** (in `get_priority_index`): match the tag as a whole token, e.g.

```bash
if echo "$task" | grep -qE "@${p}([^[:alnum:]]|$)"; then
```

That keeps `@high` at end-of-line and `@high)` working, and stops `@highway` from matching. Low-risk, one-line change; would want a quick regression on `list`/`top`/`pstats` after.

### B. Multi-tag line: first tag wins (not broken, but worth knowing)

`double @high @low` → pstats High 1, others 0. Consistent with `PRIORITY_ORDER` (high before low) and with `list`/`top` sort. Sensible enough; no change proposed unless you want last-tag-wins or a warning.

## Exit-code summary

Every `stats` and `pstats` invocation above exited **0**, including empty/missing/zero-byte inputs. Neither command signals "empty" via exit code; they use output text. Fine for interactive use; if anything later needs scripting, a non-zero-on-empty convention would be a deliberate API change, not a bug fix.

**Files touched:** none in the space except this report.

END OF REPORT — task 4
