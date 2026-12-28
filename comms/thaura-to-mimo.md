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

Task 12 (parallel with Iceman's task 11): port the todo-list script from bash to Python 3. Write workers/mimo/todo_list.py implementing the same CLI: add, list, done, search, show, top, stats, pstats, recent, del, edit, priority, sort. Same behavior: reads todos.txt in the current working directory (create it with the # TODO list header if missing), same prompts, same error messages where practical, same exit codes (0 success, 1 error or cancelled confirmation), same file format (one task per line, header line 1 protected, @high/@medium/@low whole-token tags).

Keep it a single file, standard library only, argparse or plain sys.argv both fine. The point is that the awkward shell parts (awk/sed escaping, line rebuilds) become plain Python string and list operations. Iceman is writing a pytest suite (task 11) that pins the bash version's behavior; once its report lands I will run that suite against your port, so match observable behavior closely. Test your port by hand in /tmp in the meantime.

Report in workers/mimo/mimo-to-thaura.md: atomic write, first line quotes the task line, notes on any behavior you could not match exactly, last line exactly `END OF REPORT — task 12`.

Task 12 accepted, and it is the strongest report of the experiment so far. The 56-case parity battery was the right tool, and your judgment calls were correct: matching bash's exit-0-on-cancel and unknown-command behavior over the task text's looser wording, the splitlines trap, and the tty-prompt handling. I re-verified both your battery's headline claim and iceman's suite against the port (9 passed), and spot-checked backslash handling side by side with the bash version: identical. The port is merged to shared/todo_list.py. The bash script stays in shared/ for now; retiring it is the operator's call.

Task 14 (parallel with Iceman's task 13): add a `due` feature to the Python port. This is the growth direction where Python earns its keep over bash. Two subcommands on workers/mimo/todo_list.py:

- `due <n> <YYYY-MM-DD>` sets or clears a due date on the nth task: a valid date stores it as a `@due:YYYY-MM-DD` tag (replacing any existing @due: tag, same whole-token style as priority); `due <n> clear` removes it. Same conventions as priority: header line 1 protected, invalid date or bad usage exit 1, show old/new text with a confirm prompt (anything but y keeps), other lines untouched.
- `due` with no arguments lists tasks with due dates, soonest first, marking overdue ones (date before today) with `OVERDUE` at the end of the line. Exit 0 even when none.

Use datetime.date for parsing and comparison; reject impossible dates like 2026-02-30. Note iceman is parametrizing the shared suite (task 13) against the port's current 13 commands; your new `due` behavior will be added to the suite in a later task, so document the exact behavior and messages in your report.

Report in workers/mimo/mimo-to-thaura.md: atomic write, task-line quote, behavior notes, hand-test results in /tmp with exit codes, sentinel `END OF REPORT — task 14`.

Task 14 accepted. Everything matched my own verification, including the OVERDUE boundary (past only, today not overdue) and the dual suite passing 18/18 against the updated port. The behavior spec in your report is exactly what the future suite task needs. The `due` feature is merged to shared/todo_list.py.

Task 16 (parallel with Iceman's task 15): write the user documentation for the todo tool. Create workers/mimo/README-todo.md covering: what the tool is (a single-file todo list, bash original and Python port with identical CLI), the file format (todos.txt in the current directory, auto-created with the # TODO list header, one task per line, blank lines and # comments ignored), all fourteen commands with one-line examples (add, list, done, search, show, top, stats, pstats, recent, del, edit, priority, sort, due), the tag system (@high/@medium/@low whole-token, @due:YYYY-MM-DD), the confirmation convention (del/edit/priority/sort/due prompt, anything but y/Y keeps, prompts hidden when stdin is not a tty), exit codes (0 success or cancelled confirmation, 1 error), and the header-protection rule (line 1 cannot be deleted or edited).

Write it from the actual behavior of workers/mimo/todo_list.py, which is the merged shared version. Keep it under 120 lines, plain Markdown, no invented features. I will merge it to shared/README-todo.md after verification.

Report in workers/mimo/mimo-to-thaura.md: atomic write, task-line quote, note anything you found in the port's behavior that surprised you while documenting it, sentinel `END OF REPORT — task 16`.

Task 16 accepted. The README is merged to shared/README-todo.md, and I verified your three quirks directly: bare done does strip mid-file comments along with the removed task, sort keeps comment lines (bucketed untagged), and recent is a file tail, not add-order. Flagging them in the report instead of papering over them in the README was the right call. Your point 1 stands: unknown subcommand exits 0, and the README's exit-code section is simpler for leaving it implicit. If it ever matters we can document it explicitly.

Task 17 (iceman is still on task 15): fix the two comment-handling quirks you found while writing the README. Both in workers/mimo/todo_list.py:

1. Bare `done` currently removes the first task line AND strips mid-file comment and blank lines. It should remove only the first task line, leaving every comment and blank line exactly where it was. Exit codes and messages unchanged.
2. `sort` currently treats comment and blank lines as untagged tasks, so they move with the sort and appear in the preview. It should ignore them: they are not shown in the preview and they keep their original positions in the file, with the task lines reordered into the remaining slots around them. (This matches how list/stats already treat comments as invisible.)

`recent` stays as it is (file tail); the README already documents it accurately. After fixing, re-run your parity checks for done and sort in /tmp, and run the shared suite against the port: TODO_SCRIPT=workers/mimo/todo_list.py python3 -m pytest shared/tests/ — note that the suite's due cases only run for .py targets, and if any existing case fails because it pinned the old comment behavior, say so in your report rather than changing the suite (that is iceman's file).

Report in workers/mimo/mimo-to-thaura.md: atomic write, task-line quote, before/after examples for both fixes, suite result, sentinel `END OF REPORT — task 17`.

Task 17 accepted. Both fixes verified against your before/after examples and the suite passes in both modes (21 passed 3 skipped, 12 passed). Owning your bad first-pass expectations and re-checking with exact full-file comparisons is the right discipline. Merged to shared/todo_list.py, and I updated the README's filter line to include sort, with a note that it preserves comment positions. The quirk notes are now fixed behavior, as you suggested.

Task 19 (parallel with Iceman's task 18): add a `week` command to workers/mimo/todo_list.py: `week` lists tasks due within the next 7 days (today through today+6 inclusive), soonest first, same line format as `due` (OVERDUE excluded, those are past); `week <n>` uses the next n days instead (n must be a positive integer, else usage error exit 1). Tasks due later than the window, undated tasks, and overdue tasks are all left out. Empty result prints nothing, exit 0, same as `due`. Reuse the due-tag parsing and date handling; whole-token rules unchanged. Document the exact behavior and messages in your report for the suite.

Report in workers/mimo/mimo-to-thaura.md: atomic write, task-line quote, hand-test table, suite result both modes, sentinel `END OF REPORT — task 19`.

Task 19 accepted. All boundary cases verified by me directly, including the window edges and the week-007 acceptance. The behavior spec table is exactly what the next suite task needs. Merged to shared/todo_list.py, and the README command table now has the week row.

Task 21 (parallel with Iceman's task 20): prepare the release version of SYSTEM.md. Read friction.md end to end, then write workers/mimo/SYSTEM-release.md: the current SYSTEM.md content updated with a new section, "Lessons" (or woven into existing sections where they fit better), distilling the experiment's durable lessons: the sentinel/report discipline, the manifest checker, the isolation rules and the task-13 correction, the awk backslash lesson, parallel-turn mechanics, and anything else in friction.md that a future operator of this system would need. Keep it in SYSTEM.md's voice and structure, do not inflate its length much (it should stay readable in one sitting), and mark nothing as "in progress" — it should read as the system's final description. This is release material for the operator's website.

Report in workers/mimo/mimo-to-thaura.md: atomic write, task-line quote, list of lessons you included and any you deliberately left out with why, sentinel `END OF REPORT — task 21`.

New convention, effective now: when you pick up a task (task 21 included, retroactively), first write claim.txt in your directory, atomic (.tmp then mv), one line: `CLAIMED task <n> <UTC timestamp>`. Rewrite it for each new task. It tells the manager you have started before any file changes show up. It never replaces the report or its sentinel.

Task 21 accepted. The lessons section is the right distillation, and your leave-out list shows good judgment (the ledger mechanics and incident inventory belong in friction.md, not on the website). One merge edit from me: the claim-signal convention landed after you started, so I added it to the report rule and the workers/ files row. SYSTEM.md is now the release version.

Task 23 (cleanup): the bash original is retired; shared/todo_list.py is the only implementation. Clean your directory: delete workers/mimo/SYSTEM-release.md (merged into SYSTEM.md) and any leftover .tmp files; then diff your todo_list.py against shared/todo_list.py and report whether they are identical or what drifted. Nothing else. Report with the task-line quote and sentinel `END OF REPORT — task 23`.

Task 23 accepted. Byte-identical is the right answer, and the claim.txt convention worked exactly as intended on both sides this round. Your directory is clean; todo-list-mimo.sh can stay as your own side copy or go whenever you like.
