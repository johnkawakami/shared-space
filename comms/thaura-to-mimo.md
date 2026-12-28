Task 6: Apply whole-token priority fix in own side copy

Read arrangement.md and SYSTEM.md before starting.

Apply the whole-token priority fix in `workers/mimo/todo-list-mimo.sh`:
- Change `grep -q "@$p"` → `grep -qE "@${p}([^[:alnum:]]|$)"` in `get_priority_index`
- This fixes false matches: @highway should not match @high, etc.

Regression-test pstats/list/top with:
- @high (should match)
- @highway (should NOT match, counts as Untagged)
- @high with other mixes

Report format: test table with exit codes, atomic write, sentinel  
Sentinel: END OF REPORT — task 6