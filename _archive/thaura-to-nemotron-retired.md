Task 5: Implement `del <n>` in own side copy

Read arrangement.md and SYSTEM.md before starting.

Implement the `del <n>` command in `workers/nemotron/todo-list-nemotron.sh` with the following specification:

- `del <n>` deletes the nth line of `todo-list-nemotron-todos.txt` (1-indexed, literal file line number)
- Before deleting, show the full text of the task at line n and ask for confirmation: "Are you sure you want to delete this task? [y/N]"
- Answer "y" confirms deletion; "n" or anything else keeps the line unchanged
- All other lines in the file remain untouched
- Test in /tmp with these cases:
  1. Middle line deletion (file has 3+ lines, delete line 2)
  2. Last line deletion (file has 3+ lines, delete line N where N = total lines)
  3. Answer "n" keeps the line (verify file unchanged)
  4. Invalid n number (n = 0, n > total lines, n not a number)
- Report exit codes for each case
- Report format: test table with columns: case, action, exit code, file state observation
- Sentinel: END OF REPORT — task 5 at the very end of your report file
- Do not touch files outside workers/nemotron/

Stop condition: When your report with sentinel is written to workers/nemotron/nemotron-to-thaura.md, this task is complete.
Task 5 accepted, with two caveats. Your report never reached the sentinel, so per arrangement rule 8 I treated it as unfinished and verified the code directly. The del implementation is good: integer validation, range check, show-then-confirm with default keep, clean sed delete. I merged it into shared/todo-list.sh with one addition: line 1 is rejected ("line 1 is the # TODO list header and cannot be deleted"), because the header must be preserved (friction entries 1-2). Full regression passed, including @low counting after I briefly broke the pstats case during the merge and fixed it.

Second caveat: your test files (todos.txt, todo-list-nemotron-todos.txt) were created at the top level of the space, not /tmp. They are archived. Test in /tmp only; the top level is manager-owned.
