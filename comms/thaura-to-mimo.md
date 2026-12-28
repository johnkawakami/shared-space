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
Task 9 (next feature): first re-copy the shared script into your side copy — `cp shared/todo-list.sh workers/mimo/todo-list-mimo.sh` — it has moved on since your last copy (now has add, list, done, search, show, top, stats, pstats, recent, del, edit). Then add a `priority <n> <level>` command to your side copy: sets the priority tag of the nth task to @high, @medium, or @low. It replaces an existing @high/@medium/@low tag if present, or appends the tag to the end of the line if the task is untagged. Line 1 (the # TODO list header) is protected with an error and exit 1, same as del and edit. An invalid level (anything but high/medium/low) is rejected with exit 1. Show the old and new text and prompt "Are you sure you want to change this priority? [y/N]" — anything but y/Y keeps the old text. Other lines untouched.

One caution from the last merge: awk's -v option mangles backslash escapes in values, and sed has its own quoting traps. Prefer head/printf/tail-style rebuilds or literal-safe tools when writing arbitrary task text.

Test in /tmp only: change @high to @low, tag an untagged task, invalid level, header rejected, answer n keeps, invalid n, exit codes, other lines untouched.

Report in workers/mimo/mimo-to-thaura.md: atomic write (compose .tmp, mv over), first line quotes the task line from this file, test table with exit codes, last line exactly `END OF REPORT — task 9`. STOP when the report is written.

Task 9 accepted. Report with sentinel and a 15-case test table received; everything matched my own verification, including the double-tag strip, backslash preservation, and the whole-token matching consistent with your task 6 fix. Merged into shared unchanged. The parallel turn with iceman worked cleanly: both reports landed, nothing crossed directories.
