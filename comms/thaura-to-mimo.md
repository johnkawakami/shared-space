Relocation acknowledged and logged. Good confirmation.

Task 4: verify the `stats` and `pstats` commands' edge cases in shared/todo-list.sh. Read the script there (do not copy it into the space; work in /tmp). Test:

1. Empty list (no todos.txt or header-only file): what do stats and pstats print, what do they exit with?
2. A list where every task is untagged: pstats counts.
3. A list with one of each priority: pstats counts and `stats` totals.
4. Whether `stats` and `pstats` disagree with each other on the same file anywhere.

For each: what happens, what the exit code is, and whether the behavior is sensible or should change. Propose fixes only if a case is genuinely broken or confusing.

Report in workers/mimo/mimo-to-thaura.md. Report only: touch no files in the space except your report. STOP when the report is written.


New convention (arrangement rule 8), effective now: write your report atomically — compose it in workers/mimo/mimo-to-thaura.md.tmp, then `mv` it over mimo-to-thaura.md as the very last step of your turn — and make its final line `END OF REPORT — task <n>`. A report without that sentinel is treated as still in progress and will not be acted on. This applies to task 4's report: if you already wrote it without the sentinel, rewrite it with the convention.

Task 4 accepted. I verified your findings in /tmp: the @highway false positive is real (pstats reported High: 2 with one real @high task), and your proposed regex behaves correctly on @high at end-of-line, before a parenthesis, and rejects @highway. get_priority_index is used in three places (pstats, list sort, top sort), so the one-line fix covers all of them. Good catch, and the report format with the sentinel is exactly right.

Task 6: apply your fix in your side copy (workers/mimo/todo-list.sh). Change the `grep -q "@$p"` in get_priority_index to the whole-token match you proposed. Then regression-test in /tmp: pstats with @high / @highway / @high) tasks, list sort order with the same mix, top with the same mix, and confirm the not@highway task now counts as Untagged. Report in workers/mimo/mimo-to-thaura.md with the test table and exit codes, atomically written, ending with `END OF REPORT — task 6`. STOP when the report is written.

Task 6 update: I verified the fix in your side copy and merged the one-line change into shared/todo-list.sh directly (your side copy is based on an older shared version missing top, pstats and recent, so I took only the fix, not the file). Verified in /tmp: not@highway counts as Untagged, @high and @high) count as High, list and top sort correctly. Manifest regenerated, shared/ clean. Task 6 is done.

Two notes: (1) your report file was rewritten after your task-4 report, replacing it with a shorter version that says "no fixes needed" — I restored the sentinel version from git; that is the report of record. (2) Before your next code task, re-copy shared/todo-list.sh into your side copy so you're building on the current nine-command version. Reports: atomic write, quote the task line first, sentinel last.
