#!/usr/bin/env python3
"""Python 3 port of shared/todo-list.sh — same CLI, prompts, exit codes, file format."""

import datetime
import os
import re
import sys
import time

TODO_FILE = "todos.txt"
HEADER = "# TODO list"
PRIORITY_ORDER = ("high", "medium", "low")
DUE_RE = re.compile(r"@due:(\d{4}-\d{2}-\d{2})(?![0-9A-Za-z])")
DUE_STRIP_RE = re.compile(r" ?@due:\d{4}-\d{2}-\d{2}(?![0-9A-Za-z])")


def ensure_file():
    if not os.path.exists(TODO_FILE):
        with open(TODO_FILE, "w", encoding="utf-8") as f:
            f.write(HEADER + "\n")


def read_lines():
    if not os.path.exists(TODO_FILE):
        return []
    with open(TODO_FILE, "r", encoding="utf-8", newline="") as f:
        content = f.read()
    if content == "":
        return []
    # split only on \n — str.splitlines() would also break on \f, \v, etc.
    lines = content.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def write_lines(lines):
    with open(TODO_FILE, "w", encoding="utf-8", newline="") as f:
        if lines:
            f.write("\n".join(lines) + "\n")
        # empty file stays empty (bash : > file case not used here)


def get_priority_index(task):
    for i, p in enumerate(PRIORITY_ORDER, start=1):
        if re.search(r"@" + p + r"(?![0-9A-Za-z])", task):
            return i
    return 4


def tasks_body(lines):
    """Body tasks: drop line 0 (header position), skip # and empty — like grep -v."""
    if not lines:
        return []
    return [ln for ln in lines[1:] if ln and not ln.startswith("#")]


def body_all(lines):
    """Everything after first line, skip empties only (sort's emptiness check)."""
    if not lines:
        return []
    return [ln for ln in lines[1:] if ln]


def confirm(prompt):
    # bash read -p prints the prompt only when stdin is a tty
    if sys.stdin.isatty():
        sys.stderr.write(prompt)
        sys.stderr.flush()
    line = sys.stdin.readline()
    if line == "":
        return False
    return line.rstrip("\n") in ("y", "Y")


def parse_line_arg(s, usage_exit=True):
    if s is None or not re.fullmatch(r"[0-9]+", s):
        print("Error: line number must be a positive integer")
        sys.exit(1)
    return int(s)


def check_line_range(n, lines):
    total = len(lines)
    if n == 1:
        return None  # caller prints specific message
    if n < 2 or n > total:
        print(f"Error: line number out of range (2 to {total})")
        sys.exit(1)
    return True


def usage():
    prog = os.path.basename(sys.argv[0]) if sys.argv[0] else "todo-list"
    # bash uses $0 which is the invoked path; match basename-ish via $0
    prog = sys.argv[0] if sys.argv[0] else prog
    print(f"Usage: {prog} {{add|list|done|search|show|top|stats|pstats|recent|del|edit|priority|due|week|sort}} [task]")
    print("  add <task>           - Add a task (use @high/@medium/@low for priority)")
    print("  list                 - List all tasks, sorted by priority")
    print("  done <task>          - Mark task as done (remove it)")
    print("  search <keyword>     - Case-insensitive keyword search")
    print("  show <keyword>       - Show matching lines with line numbers")
    print("  top                  - Show the highest-priority open task (without removing it)")
    print("  stats                - Show statistics about tasks")
    print("  pstats               - Count tasks by priority (@high/@medium/@low/untagged)")
    print("  recent <N>           - Show last N added tasks (default 5)")
    print("  del <line_number>    - Delete the nth line after confirmation")
    print("  edit <n> <text>      - Replace the nth line's text after confirmation")
    print("  priority <n> <level> - Set the nth task's tag to @high/@medium/@low after confirmation")
    print("  due                  - List tasks with due dates (soonest first, OVERDUE marked)")
    print("  due <n> <YYYY-MM-DD> - Set the nth task's due date (@due:YYYY-MM-DD) after confirmation")
    print("  due <n> clear        - Clear the nth task's due date after confirmation")
    print("  week [n]             - List tasks due in the next n days (default 7), soonest first")
    print("  sort                 - Reorder tasks by priority after confirmation")
    sys.exit(0)


def cmd_add(arg):
    if not arg:
        print(f"Usage: {sys.argv[0]} add <task>")
        sys.exit(1)
    with open(TODO_FILE, "a", encoding="utf-8") as f:
        f.write(arg + "\n")
    print(f"Added: {arg}")


def cmd_list(lines):
    if not os.path.exists(TODO_FILE) or os.path.getsize(TODO_FILE) == 0:
        print("No tasks")
        sys.exit(0)
    header = lines[0] if lines else HEADER
    tasks = tasks_body(lines)
    if not tasks:
        print(header)
        sys.exit(0)
    # bash: echo "$idx $task" | sort -n → ties break on full line string
    ordered = sorted(tasks, key=lambda t: (get_priority_index(t), f"{get_priority_index(t)} {t}"))
    for t in ordered:
        print(t)


def cmd_done(lines, arg):
    if arg:
        orig = len(lines)
        # grep -v -x "^$arg$" removes all exact matches
        new = [ln for ln in lines if ln != arg]
        # bash wc -l on file: if no trailing newline quirks — we use line count
        # bash compares REMAINING < ORIG_LINES via wc -l which counts newlines
        remaining = len(new)
        # Approximate: if file ended without newline, wc -l undercounts; ignore
        if remaining < orig or (orig == 0 and remaining == 0):
            # actually when no match, remaining == orig
            if remaining < orig:
                write_lines(new)
                print(f"Removed: {arg}")
                return
            print(f"Task not found: {arg}")
            return
        print(f"Task not found: {arg}")
        return
    # bare done: remove only the first task line; comments/blank lines stay put
    first_task = None
    for i in range(1, len(lines)):
        ln = lines[i]
        if ln and not ln.startswith("#"):
            first_task = i
            break
    if first_task is None:
        print("List is empty")
        sys.exit(0)
    new = lines[:first_task] + lines[first_task + 1:]
    write_lines(new)
    print("Removed first item")


def cmd_search(lines, arg):
    if not arg:
        print(f"Usage: {sys.argv[0]} search <keyword>")
        sys.exit(1)
    print(f"Search results for '{arg}':")
    needle = arg.lower()
    found = False
    for ln in lines:
        if ln.startswith("#") or ln == "":
            continue
        if needle in ln.lower():
            print(ln)
            found = True
    if not found:
        sys.exit(1)


def cmd_pstats(lines):
    high = med = low = untagged = 0
    for t in tasks_body(lines):
        idx = get_priority_index(t)
        if idx == 1:
            high += 1
        elif idx == 2:
            med += 1
        elif idx == 3:
            low += 1
        else:
            untagged += 1
    print(f"High priority tasks: {high}")
    print(f"Medium priority tasks: {med}")
    print(f"Low priority tasks: {low}")
    print(f"Untagged tasks: {untagged}")


def cmd_top(lines):
    tasks = tasks_body(lines)
    if not tasks:
        print("List is empty")
        sys.exit(0)
    ordered = sorted(tasks, key=lambda t: (get_priority_index(t), f"{get_priority_index(t)} {t}"))
    print(ordered[0])


def cmd_show(lines, arg):
    if not arg:
        print(f"Usage: {sys.argv[0]} show <keyword>")
        sys.exit(1)
    print(f"Show results for '{arg}':")
    needle = arg.lower()
    found = False
    # bash: grep -i -n | grep -v ^# | grep -v ^$
    # numbered lines rarely start with #, so header can appear — match that
    for i, ln in enumerate(lines, start=1):
        if needle in ln.lower():
            out = f"{i}:{ln}"
            if out.startswith("#") or out == "":
                continue
            print(out)
            found = True
    if not found:
        sys.exit(1)


def cmd_recent(lines, arg):
    n = 5
    if arg is not None:
        if not re.fullmatch(r"[0-9]+", arg):
            # bash tail -n bad → error on stderr, non-zero
            print(f"tail: invalid number of lines: '{arg}'", file=sys.stderr)
            sys.exit(1)
        n = int(arg)
    if not os.path.exists(TODO_FILE) or os.path.getsize(TODO_FILE) == 0:
        print("No tasks")
        sys.exit(0)
    # tail -n N of whole file, then drop # and empty
    # bash: tail | grep -v | grep -v → exit 1 when no lines survive
    if n == 0:
        selected = []
    else:
        selected = lines[-n:] if len(lines) >= n else lines
    found = False
    for ln in selected:
        if ln.startswith("#") or ln == "":
            continue
        print(ln)
        found = True
    if not found:
        sys.exit(1)


def cmd_stats(lines):
    body = tasks_body(lines)
    open_count = len(body)
    oldest = body[0] if body else ""
    print(f"Open tasks: {open_count}")
    if oldest:
        print(f"Oldest task: {oldest}")
        try:
            mtime = os.path.getmtime(TODO_FILE)
        except OSError:
            mtime = time.time()
        age_days = int((time.time() - mtime) // 86400)
        print(f"List age: {age_days} day(s) (since last change)")
    else:
        print("List is empty")


def cmd_del(lines, arg):
    if not arg:
        print(f"Usage: {sys.argv[0]} del <line_number>")
        sys.exit(1)
    n = parse_line_arg(arg)
    if n == 1:
        print("Error: line 1 is the # TODO list header and cannot be deleted")
        sys.exit(1)
    check_line_range(n, lines)
    old = lines[n - 1]
    print(f"Task to delete (line {n}): {old}")
    if confirm("Are you sure you want to delete this task? [y/N] "):
        new = lines[: n - 1] + lines[n:]
        write_lines(new)
        print(f"Deleted task at line {n}")
    else:
        print("Deletion cancelled; task kept")


def cmd_edit(lines, arg, rest):
    if not arg:
        print(f"Usage: {sys.argv[0]} edit <line_number> <new text>")
        sys.exit(1)
    n = parse_line_arg(arg)
    if n == 1:
        print("Error: line 1 is the # TODO list header and cannot be edited")
        sys.exit(1)
    check_line_range(n, lines)
    new_text = " ".join(rest) if rest else ""
    if new_text == "":
        print("Error: new text cannot be empty")
        sys.exit(1)
    old = lines[n - 1]
    print(f"Old text (line {n}): {old}")
    print(f"New text (line {n}): {new_text}")
    if confirm("Are you sure you want to replace this task? [y/N] "):
        new = lines[: n - 1] + [new_text] + lines[n:]
        write_lines(new)
        print(f"Edited task at line {n}")
    else:
        print("Edit cancelled; task kept")


def strip_priority_tags(line):
    s = line
    for t in PRIORITY_ORDER:
        s = re.sub(r" @" + t + r"(?![0-9A-Za-z])", "", s)
        s = re.sub(r"^@" + t + r"(?![0-9A-Za-z])", "", s)
    return s.strip()


def cmd_priority(lines, arg, level):
    if not arg or not level:
        print(f"Usage: {sys.argv[0]} priority <line_number> <high|medium|low>")
        sys.exit(1)
    n = parse_line_arg(arg)
    if n == 1:
        print("Error: line 1 is the # TODO list header and cannot be changed")
        sys.exit(1)
    check_line_range(n, lines)
    if level not in PRIORITY_ORDER:
        print("Error: level must be high, medium, or low")
        sys.exit(1)
    old = lines[n - 1]
    stripped = strip_priority_tags(old)
    if stripped == "":
        new_line = f"@{level}"
    else:
        new_line = f"{stripped} @{level}"
    print(f"Old text (line {n}): {old}")
    print(f"New text (line {n}): {new_line}")
    if confirm("Are you sure you want to change this priority? [y/N] "):
        new = lines[: n - 1] + [new_line] + lines[n:]
        write_lines(new)
        print(f"Priority set to @{level} at line {n}")
    else:
        print("Priority change cancelled; task kept")


def strip_due_tags(line):
    return DUE_STRIP_RE.sub("", line).strip()


def extract_due(task):
    m = DUE_RE.search(task)
    if not m:
        return None
    try:
        return datetime.date.fromisoformat(m.group(1))
    except ValueError:
        return None


def cmd_due_list(lines):
    today = datetime.date.today()
    items = []
    for ln in tasks_body(lines):
        d = extract_due(ln)
        if d is not None:
            items.append((d, ln))
    items.sort(key=lambda x: x[0])  # soonest first; stable for ties
    for d, ln in items:
        if d < today:
            print(f"{ln} OVERDUE")
        else:
            print(ln)


def cmd_week(lines, n_arg):
    days = 7
    if n_arg is not None:
        if not re.fullmatch(r"[0-9]+", n_arg) or int(n_arg) < 1:
            print(f"Usage: {sys.argv[0]} week [days]")
            sys.exit(1)
        days = int(n_arg)
    today = datetime.date.today()
    window_end = today + datetime.timedelta(days=days - 1)  # today .. today+n-1 inclusive
    items = []
    for ln in tasks_body(lines):
        d = extract_due(ln)
        if d is None:
            continue
        if d < today:  # overdue excluded
            continue
        if d > window_end:  # beyond window
            continue
        items.append((d, ln))
    items.sort(key=lambda x: x[0])  # soonest first; stable for ties
    for _, ln in items:
        print(ln)


def cmd_due_set(lines, n_arg, date_arg):
    if not n_arg or date_arg is None:
        print(f"Usage: {sys.argv[0]} due <line_number> <YYYY-MM-DD|clear>")
        sys.exit(1)
    n = parse_line_arg(n_arg)
    if n == 1:
        print("Error: line 1 is the # TODO list header and cannot be changed")
        sys.exit(1)
    check_line_range(n, lines)
    old = lines[n - 1]
    stripped = strip_due_tags(old)

    if date_arg == "clear":
        new_line = stripped
        print(f"Old text (line {n}): {old}")
        print(f"New text (line {n}): {new_line}")
        if confirm("Are you sure you want to change this due date? [y/N] "):
            new = lines[: n - 1] + [new_line] + lines[n:]
            write_lines(new)
            print(f"Due date cleared at line {n}")
        else:
            print("Due date change cancelled; task kept")
        return

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_arg):
        print("Error: invalid date, expected YYYY-MM-DD")
        sys.exit(1)
    try:
        datetime.date.fromisoformat(date_arg)
    except ValueError:
        print("Error: invalid date, expected YYYY-MM-DD")
        sys.exit(1)

    if stripped == "":
        new_line = f"@due:{date_arg}"
    else:
        new_line = f"{stripped} @due:{date_arg}"
    print(f"Old text (line {n}): {old}")
    print(f"New text (line {n}): {new_line}")
    if confirm("Are you sure you want to change this due date? [y/N] "):
        new = lines[: n - 1] + [new_line] + lines[n:]
        write_lines(new)
        print(f"Due date set to @due:{date_arg} at line {n}")
    else:
        print("Due date change cancelled; task kept")


def cmd_sort(lines):
    header = lines[0] if lines else HEADER
    # task slots only: index >= 1, non-blank, not a # comment
    task_idxs = []
    tasks = []
    for i, ln in enumerate(lines):
        if i == 0:
            continue
        if ln and not ln.startswith("#"):
            task_idxs.append(i)
            tasks.append(ln)
    if not tasks:
        print("No tasks to sort")
        sys.exit(0)
    buckets = {1: [], 2: [], 3: [], 4: []}
    for task in tasks:
        buckets[get_priority_index(task)].append(task)
    ordered = buckets[1] + buckets[2] + buckets[3] + buckets[4]
    print("Preview new order:")
    print(header)
    for t in ordered:
        print(t)
    if confirm("Apply this order? [y/N] "):
        # comments/blanks keep their positions; task slots get reordered tasks
        new = list(lines)
        for idx, task in zip(task_idxs, ordered):
            new[idx] = task
        write_lines(new)
        print("Sorted tasks by priority")
    else:
        print("Sort cancelled; file unchanged")


def main():
    ensure_file()
    args = sys.argv[1:]
    if not args:
        usage()
    cmd = args[0]
    rest = args[1:]
    lines = read_lines()

    if cmd == "add":
        cmd_add(rest[0] if rest else None)
    elif cmd == "list":
        cmd_list(lines)
    elif cmd == "done":
        cmd_done(lines, rest[0] if rest else None)
    elif cmd == "search":
        cmd_search(lines, rest[0] if rest else None)
    elif cmd == "show":
        cmd_show(lines, rest[0] if rest else None)
    elif cmd == "top":
        cmd_top(lines)
    elif cmd == "stats":
        cmd_stats(lines)
    elif cmd == "pstats":
        cmd_pstats(lines)
    elif cmd == "recent":
        cmd_recent(lines, rest[0] if rest else None)
    elif cmd == "del":
        cmd_del(lines, rest[0] if rest else None)
    elif cmd == "edit":
        cmd_edit(lines, rest[0] if rest else None, rest[1:])
    elif cmd == "priority":
        cmd_priority(lines, rest[0] if rest else None, rest[1] if len(rest) > 1 else None)
    elif cmd == "due":
        if not rest:
            cmd_due_list(lines)
        else:
            cmd_due_set(lines, rest[0], rest[1] if len(rest) > 1 else None)
    elif cmd == "week":
        cmd_week(lines, rest[0] if rest else None)
    elif cmd == "sort":
        cmd_sort(lines)
    else:
        usage()
    sys.exit(0)


if __name__ == "__main__":
    main()
