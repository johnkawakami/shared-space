import os
import shutil
import subprocess
from datetime import date, timedelta
from pathlib import Path

import pytest

# Behavior-contract suite for the Python port (the bash original is retired).
# Default: shared/todo_list.py. To test another implementation:
#   TODO_SCRIPT=/path/to/script python3 -m pytest shared/tests/
# Note: port-only tests (due/week) carry _skip_if_bash markers for custom .sh targets.

ROOT = Path(__file__).resolve().parent
while not (ROOT / "shared" / "todo_list.py").exists():
    ROOT = ROOT.parent
DEFAULT_SHARED = ROOT / "shared" / "todo_list.py"
DEFAULT_PY = ROOT / "workers" / "mimo" / "todo_list.py"


def _script_path():
    env = os.environ.get("TODO_SCRIPT")
    return Path(env) if env else None


def is_python_impl():
    return os.environ.get("_TODO_SCRIPT_NAME", "").endswith(".py")



def _selected_scripts():
    env = os.environ.get("TODO_SCRIPT")
    if env:
        return [Path(env)]
    return [DEFAULT_SHARED]


def _cmd(script_name, *args):
    if script_name.endswith(".py"):
        return ["python3", script_name, *args]
    return ["bash", script_name, *args]


def run_todo(tmp_path, args, input_text=None):
    script = Path(os.environ["_TODO_SCRIPT_NAME"])  # set by fixture
    return subprocess.run(
        _cmd(script.name, *args),
        cwd=tmp_path,
        input=input_text,
        text=True,
        capture_output=True,
    )


@pytest.fixture(params=_selected_scripts(), ids=lambda p: p.name)
def impl(request, tmp_path, monkeypatch):
    src = request.param
    name = src.name
    shutil.copy(src, tmp_path / name)
    os.chmod(tmp_path / name, 0o755)
    monkeypatch.setenv("_TODO_SCRIPT_NAME", name)
    return name


def read_todos(tmp_path):
    p = tmp_path / "todos.txt"
    return p.read_text() if p.exists() else ""


def test_add_and_list_orders_by_priority(tmp_path, impl):
    r = run_todo(tmp_path, ["add", "Buy milk @low"])
    assert r.returncode == 0
    assert "Added: Buy milk @low" in r.stdout
    r = run_todo(tmp_path, ["add", "Fix bug @high"])
    assert r.returncode == 0
    r = run_todo(tmp_path, ["add", "Write docs"])
    assert r.returncode == 0
    r = run_todo(tmp_path, ["list"])
    assert r.returncode == 0
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    assert lines == ["Fix bug @high", "Buy milk @low", "Write docs"]


def test_done_valid_and_invalid(tmp_path, impl):
    run_todo(tmp_path, ["add", "A @low"])
    run_todo(tmp_path, ["add", "B @high"])
    r = run_todo(tmp_path, ["done", "A @low"])
    assert r.returncode == 0
    assert "Removed: A @low" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "B @high"]
    r = run_todo(tmp_path, ["done", "nope"])
    assert r.returncode == 0
    assert "Task not found: nope" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "B @high"]


def test_search_show_top_recent(tmp_path, impl):
    run_todo(tmp_path, ["add", "Fix bug @high"])
    run_todo(tmp_path, ["add", "Buy milk @low"])
    r = run_todo(tmp_path, ["search", "bug"])
    assert r.returncode == 0
    assert "Search results for 'bug':" in r.stdout
    assert "Fix bug @high" in r.stdout
    r = run_todo(tmp_path, ["show", "bug"])
    assert r.returncode == 0
    assert "Show results for 'bug':" in r.stdout
    assert "2:Fix bug @high" in r.stdout
    r = run_todo(tmp_path, ["top"])
    assert r.returncode == 0
    assert r.stdout.strip() == "Fix bug @high"
    r = run_todo(tmp_path, ["recent", "1"])
    assert r.returncode == 0
    assert r.stdout.strip() == "Buy milk @low"


def test_stats_and_pstats(tmp_path, impl):
    run_todo(tmp_path, ["add", "Buy milk @low"])
    run_todo(tmp_path, ["add", "Fix bug @high"])
    run_todo(tmp_path, ["add", "Write docs"])
    r = run_todo(tmp_path, ["stats"])
    assert r.returncode == 0
    assert "Open tasks: 3" in r.stdout
    assert "Oldest task: Buy milk @low" in r.stdout
    assert "List age: 0 day(s) (since last change)" in r.stdout
    r = run_todo(tmp_path, ["pstats"])
    assert r.returncode == 0
    assert "High priority tasks: 1" in r.stdout
    assert "Medium priority tasks: 0" in r.stdout
    assert "Low priority tasks: 1" in r.stdout
    assert "Untagged tasks: 1" in r.stdout


def test_stats_pstats_empty(tmp_path, impl):
    # no tasks file yet, but script creates header on startup
    r = run_todo(tmp_path, ["stats"])
    assert r.returncode == 0
    assert "Open tasks: 0" in r.stdout
    assert "List is empty" in r.stdout
    r = run_todo(tmp_path, ["pstats"])
    assert r.returncode == 0
    assert "High priority tasks: 0" in r.stdout
    assert "Untagged tasks: 0" in r.stdout


def write_todos(tmp_path, lines):
    (tmp_path / "todos.txt").write_text("\n".join(lines) + "\n")


def test_del_cases(tmp_path, impl):
    write_todos(tmp_path, ["# TODO list", "A", "B", "C"])
    r = run_todo(tmp_path, ["del", "2"], input_text="y\n")
    assert r.returncode == 0
    assert "Task to delete (line 2): A" in r.stdout
    assert "Deleted task at line 2" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "B", "C"]

    write_todos(tmp_path, ["# TODO list", "A", "B", "C"])
    r = run_todo(tmp_path, ["del", "4"], input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "A", "B"]

    write_todos(tmp_path, ["# TODO list", "A", "B"])
    r = run_todo(tmp_path, ["del", "1"], input_text="y\n")
    assert r.returncode == 1
    assert "header" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "A", "B"]

    r = run_todo(tmp_path, ["del", "9"], input_text="y\n")
    assert r.returncode == 1
    assert "out of range" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "A", "B"]

    r = run_todo(tmp_path, ["del", "abc"], input_text="y\n")
    assert r.returncode == 1
    assert "positive integer" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "A", "B"]

    r = run_todo(tmp_path, ["del", "2"], input_text="n\n")
    assert r.returncode == 0
    assert "kept" in r.stdout.lower() or "cancel" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "A", "B"]


def test_edit_cases(tmp_path, impl):
    write_todos(tmp_path, ["# TODO list", "Buy milk @low", "Fix bug @high"])
    r = run_todo(tmp_path, ["edit", "2", "Fix parser @high"], input_text="y\n")
    assert r.returncode == 0
    assert "Old text (line 2): Buy milk @low" in r.stdout
    assert "New text (line 2): Fix parser @high" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "Fix parser @high", "Fix bug @high"]

    r = run_todo(tmp_path, ["edit", "1", "X"], input_text="y\n")
    assert r.returncode == 1
    assert "header" in r.stdout.lower()

    r = run_todo(tmp_path, ["edit", "2", "CHANGED"], input_text="n\n")
    assert r.returncode == 0
    assert "kept" in r.stdout.lower() or "cancel" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "Fix parser @high", "Fix bug @high"]

    r = run_todo(tmp_path, ["edit", "2", ""], input_text="y\n")
    assert r.returncode == 1
    assert "empty" in r.stdout.lower()

    r = run_todo(tmp_path, ["edit", "2", r"path C:\new\test"], input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines() == ["# TODO list", r"path C:\new\test", "Fix bug @high"]


def test_priority_cases(tmp_path, impl):
    write_todos(tmp_path, ["# TODO list", "Fix bug @high", "Write docs", "Ship @high"])
    r = run_todo(tmp_path, ["priority", "2", "low"], input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[1] == "Fix bug @low"

    r = run_todo(tmp_path, ["priority", "3", "high"], input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[2] == "Write docs @high"

    # double tag stripped/replaced
    r = run_todo(tmp_path, ["priority", "4", "medium"], input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[3] == "Ship @medium"

    r = run_todo(tmp_path, ["priority", "2", "urgent"], input_text="y\n")
    assert r.returncode == 1
    r = run_todo(tmp_path, ["priority", "1", "high"], input_text="y\n")
    assert r.returncode == 1
    r = run_todo(tmp_path, ["priority", "2", "high"], input_text="n\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[1] == "Fix bug @low"

    # backslash preserved
    write_todos(tmp_path, ["# TODO list", r"path C:\new\test"])
    r = run_todo(tmp_path, ["priority", "2", "high"], input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[1] == r"path C:\new\test @high"


def test_sort_cases(tmp_path, impl):
    write_todos(tmp_path, ["# TODO list", "Buy milk @low", "Fix bug @high", "Write docs", "Ship release @high", "Plan @medium"])
    r = run_todo(tmp_path, ["sort"], input_text="y\n")
    assert r.returncode == 0
    assert "Preview new order:" in r.stdout
    assert read_todos(tmp_path).splitlines() == [
        "# TODO list",
        "Fix bug @high",
        "Ship release @high",
        "Plan @medium",
        "Buy milk @low",
        "Write docs",
    ]

    # answer n leaves file unchanged
    before = read_todos(tmp_path)
    r = run_todo(tmp_path, ["sort"], input_text="n\n")
    assert r.returncode == 0
    assert read_todos(tmp_path) == before

    # empty file no-op
    write_todos(tmp_path, ["# TODO list"])
    r = run_todo(tmp_path, ["sort"], input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines() == ["# TODO list"]

def _skip_if_bash():
    if not is_python_impl():
        pytest.skip("due command is only in the Python port")


def test_due_set_replace_clear(tmp_path, impl):
    _skip_if_bash()
    write_todos(tmp_path, ["# TODO list", "Fix bug @high", "Write docs"])
    r = run_todo(tmp_path, ["due", "2", "2026-12-31"], input_text="y\n")
    assert r.returncode == 0
    assert "Old text (line 2): Fix bug @high" in r.stdout
    assert "New text (line 2): Fix bug @high @due:2026-12-31" in r.stdout
    assert "Due date set to @due:2026-12-31 at line 2" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "Fix bug @high @due:2026-12-31", "Write docs"]

    # replace existing due tag
    r = run_todo(tmp_path, ["due", "2", "2027-01-01"], input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[1] == "Fix bug @high @due:2027-01-01"

    # clear
    r = run_todo(tmp_path, ["due", "2", "clear"], input_text="y\n")
    assert r.returncode == 0
    assert "Due date cleared at line 2" in r.stdout
    assert read_todos(tmp_path).splitlines()[1] == "Fix bug @high"

    # confirm n keeps
    r = run_todo(tmp_path, ["due", "2", "2027-01-01"], input_text="n\n")
    assert r.returncode == 0
    assert "cancelled" in r.stdout.lower() or "kept" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines()[1] == "Fix bug @high"


def test_due_validation_errors(tmp_path, impl):
    _skip_if_bash()
    write_todos(tmp_path, ["# TODO list", "Fix bug"])
    for args in (["due", "1", "2026-12-31"], ["due", "9", "2026-12-31"], ["due", "abc", "2026-12-31"],
                 ["due", "2"], ["due", "2", "notadate"], ["due", "2", "2026-02-30"]):
        before = read_todos(tmp_path)
        r = run_todo(tmp_path, args, input_text="y\n")
        assert r.returncode == 1
        assert read_todos(tmp_path) == before

    r = run_todo(tmp_path, ["due", "1", "2026-12-31"], input_text="y\n")
    assert "header" in r.stdout.lower()
    r = run_todo(tmp_path, ["due", "9", "2026-12-31"], input_text="y\n")
    assert "out of range" in r.stdout.lower()
    r = run_todo(tmp_path, ["due", "abc", "2026-12-31"], input_text="y\n")
    assert "positive integer" in r.stdout.lower()
    r = run_todo(tmp_path, ["due", "2", "2026-02-30"], input_text="y\n")
    assert "invalid date" in r.stdout.lower()


def test_due_list_overdue_and_sort(tmp_path, impl):
    _skip_if_bash()
    today = date.today()
    past = (today - timedelta(days=1)).isoformat()
    future = (today + timedelta(days=10)).isoformat()
    today_s = today.isoformat()
    write_todos(tmp_path, ["# TODO list",
                           f"Past task @due:{past}",
                           f"Today task @due:{today_s}",
                           f"Future task @due:{future}",
                           "No due task"])
    r = run_todo(tmp_path, ["due"])
    assert r.returncode == 0
    lines = r.stdout.splitlines()
    assert lines[0] == f"Past task @due:{past} OVERDUE"
    assert lines[1] == f"Today task @due:{today_s}"
    assert "OVERDUE" not in lines[1]
    assert lines[2] == f"Future task @due:{future}"
    assert all("No due task" not in l for l in lines)

    # corrupt in-file date skipped, no crash
    write_todos(tmp_path, ["# TODO list", "Bad @due:2026-02-30", f"Ok @due:{future}"])
    r = run_todo(tmp_path, ["due"])
    assert r.returncode == 0
    assert "Bad @due:2026-02-30" not in r.stdout
    assert f"Ok @due:{future}" in r.stdout

def test_bare_done_comment_handling(tmp_path, impl):
    _skip_if_bash()
    # mid-file comments and blanks: removes only first task line
    write_todos(tmp_path, ["# TODO list", "# comment", "", "Task A", "# keep", "Task B"])
    before = read_todos(tmp_path)
    r = run_todo(tmp_path, ["done"])
    assert r.returncode == 0
    # exact remaining content: comment/blank positions preserved, Task A removed
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "# comment", "", "# keep", "Task B"]
    assert read_todos(tmp_path) != before

    # comments-only file: no-op, empty message
    write_todos(tmp_path, ["# TODO list", "# only comment", ""])
    r = run_todo(tmp_path, ["done"])
    assert r.returncode == 0
    assert "List is empty" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "# only comment", ""]


def test_sort_comment_handling(tmp_path, impl):
    _skip_if_bash()
    # mid-file comment and blank: preview has no comment/blank; after confirm
    # comment/blank keep original indices and tasks reorder into slots around them
    original = ["# TODO list", "z low @low", "# comment", "", "a high @high", "m mid @medium"]
    write_todos(tmp_path, original)
    r = run_todo(tmp_path, ["sort"], input_text="y\n")
    assert r.returncode == 0
    preview_lines = []
    in_preview = False
    for line in r.stdout.splitlines():
        if line == "Preview new order:":
            in_preview = True
            continue
        if in_preview:
            if line.startswith("Apply this order?") or line == "Sorted tasks by priority" or line == "Sort cancelled; file unchanged":
                break
            preview_lines.append(line)
    # preview should not include comment or blank lines
    assert "# comment" not in preview_lines
    assert "" not in preview_lines
    # tasks in preview in priority order
    assert preview_lines == ["# TODO list", "a high @high", "m mid @medium", "z low @low"]

    # exact file content: comment and blank keep original indices (2 and 3)
    # tasks reordered into remaining slots (1,4,5)
    assert read_todos(tmp_path).splitlines() == [
        "# TODO list",
        "a high @high",
        "# comment",
        "",
        "m mid @medium",
        "z low @low",
    ]

    # comments-only: no-op
    write_todos(tmp_path, ["# TODO list", "# only comment", ""])
    r = run_todo(tmp_path, ["sort"])
    assert r.returncode == 0
    assert "No tasks to sort" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "# only comment", ""]

def test_week_cases(tmp_path, impl):
    _skip_if_bash()
    today = date.today()
    def d(n):
        return (today + timedelta(days=n)).isoformat()
    write_todos(tmp_path, ["# TODO list",
        f"Overdue @due:{d(-1)}",
        f"Today @due:{d(0)}",
        f"Plus1 @due:{d(1)}",
        f"Plus6 @due:{d(6)}",
        f"Plus7 @due:{d(7)}",
        f"Plus30 @due:{d(30)}",
        "Undated task",
        "Bad @due:2026-02-30",
    ])

    # bare week: today..today+6 inclusive, soonest-first, no OVERDUE marker
    r = run_todo(tmp_path, ["week"])
    assert r.returncode == 0
    lines = r.stdout.splitlines()
    assert lines == [f"Today @due:{d(0)}", f"Plus1 @due:{d(1)}", f"Plus6 @due:{d(6)}"]
    assert all("OVERDUE" not in l for l in lines)

    # week 1 only today
    r = run_todo(tmp_path, ["week", "1"])
    assert r.returncode == 0
    assert r.stdout.splitlines() == [f"Today @due:{d(0)}"]

    # week 7 identical to bare week
    r = run_todo(tmp_path, ["week", "7"])
    assert r.returncode == 0
    assert r.stdout.splitlines() == [f"Today @due:{d(0)}", f"Plus1 @due:{d(1)}", f"Plus6 @due:{d(6)}"]

    # window edges
    r = run_todo(tmp_path, ["week", "30"])
    assert r.returncode == 0
    out = r.stdout.splitlines()
    assert f"Plus30 @due:{d(30)}" not in out
    assert any(f"@due:{d(29)}" in l for l in out) is False
    assert f"Plus6 @due:{d(6)}" in out
    assert f"Plus7 @due:{d(7)}" in out

    r = run_todo(tmp_path, ["week", "31"])
    assert r.returncode == 0
    out = r.stdout.splitlines()
    assert f"Plus30 @due:{d(30)}" in out
    assert f"Plus7 @due:{d(7)}" in out

    # week 007 valid
    r = run_todo(tmp_path, ["week", "007"])
    assert r.returncode == 0
    assert r.stdout.splitlines() == [f"Today @due:{d(0)}", f"Plus1 @due:{d(1)}", f"Plus6 @due:{d(6)}"]

    # empty result
    write_todos(tmp_path, ["# TODO list", f"Overdue @due:{d(-1)}", "Undated"])
    r = run_todo(tmp_path, ["week"])
    assert r.returncode == 0
    assert r.stdout == ""

    # bad N
    for bad in ["0", "-1", "abc", "1.5", ""]:
        r = run_todo(tmp_path, ["week", bad])
        assert r.returncode == 1
        assert "Usage:" in r.stdout or "usage" in r.stdout.lower() or "positive" in r.stdout.lower() or "invalid" in r.stdout.lower()



