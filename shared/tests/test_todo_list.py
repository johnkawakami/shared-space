import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent
while not (ROOT / "shared" / "todo-list.sh").exists():
    ROOT = ROOT.parent
SCRIPT = ROOT / "shared" / "todo-list.sh"


def run(cmd, cwd, input_text=None, env=None):
    p = subprocess.run(
        cmd,
        cwd=cwd,
        input=input_text,
        text=True,
        capture_output=True,
        env=env,
    )
    return p


def setup_script(tmp_path):
    shutil.copy(SCRIPT, tmp_path / "todo-list.sh")
    os.chmod(tmp_path / "todo-list.sh", 0o755)
    return tmp_path / "todo-list.sh"


def read_todos(tmp_path):
    p = tmp_path / "todos.txt"
    return p.read_text() if p.exists() else ""


def test_add_and_list_orders_by_priority(tmp_path):
    setup_script(tmp_path)
    r = run(["bash", "todo-list.sh", "add", "Buy milk @low"], tmp_path)
    assert r.returncode == 0
    assert "Added: Buy milk @low" in r.stdout
    r = run(["bash", "todo-list.sh", "add", "Fix bug @high"], tmp_path)
    assert r.returncode == 0
    r = run(["bash", "todo-list.sh", "add", "Write docs"], tmp_path)
    assert r.returncode == 0
    r = run(["bash", "todo-list.sh", "list"], tmp_path)
    assert r.returncode == 0
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    assert lines == ["Fix bug @high", "Buy milk @low", "Write docs"]


def test_done_valid_and_invalid(tmp_path):
    setup_script(tmp_path)
    run(["bash", "todo-list.sh", "add", "A @low"], tmp_path)
    run(["bash", "todo-list.sh", "add", "B @high"], tmp_path)
    r = run(["bash", "todo-list.sh", "done", "A @low"], tmp_path)
    assert r.returncode == 0
    assert "Removed: A @low" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "B @high"]
    r = run(["bash", "todo-list.sh", "done", "nope"], tmp_path)
    assert r.returncode == 0
    assert "Task not found: nope" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "B @high"]


def test_search_show_top_recent(tmp_path):
    setup_script(tmp_path)
    run(["bash", "todo-list.sh", "add", "Fix bug @high"], tmp_path)
    run(["bash", "todo-list.sh", "add", "Buy milk @low"], tmp_path)
    r = run(["bash", "todo-list.sh", "search", "bug"], tmp_path)
    assert r.returncode == 0
    assert "Search results for 'bug':" in r.stdout
    assert "Fix bug @high" in r.stdout
    r = run(["bash", "todo-list.sh", "show", "bug"], tmp_path)
    assert r.returncode == 0
    assert "Show results for 'bug':" in r.stdout
    assert "2:Fix bug @high" in r.stdout
    r = run(["bash", "todo-list.sh", "top"], tmp_path)
    assert r.returncode == 0
    assert r.stdout.strip() == "Fix bug @high"
    r = run(["bash", "todo-list.sh", "recent", "1"], tmp_path)
    assert r.returncode == 0
    assert r.stdout.strip() == "Buy milk @low"


def test_stats_and_pstats(tmp_path):
    setup_script(tmp_path)
    run(["bash", "todo-list.sh", "add", "Buy milk @low"], tmp_path)
    run(["bash", "todo-list.sh", "add", "Fix bug @high"], tmp_path)
    run(["bash", "todo-list.sh", "add", "Write docs"], tmp_path)
    r = run(["bash", "todo-list.sh", "stats"], tmp_path)
    assert r.returncode == 0
    assert "Open tasks: 3" in r.stdout
    assert "Oldest task: Buy milk @low" in r.stdout
    assert "List age: 0 day(s) (since last change)" in r.stdout
    r = run(["bash", "todo-list.sh", "pstats"], tmp_path)
    assert r.returncode == 0
    assert "High priority tasks: 1" in r.stdout
    assert "Medium priority tasks: 0" in r.stdout
    assert "Low priority tasks: 1" in r.stdout
    assert "Untagged tasks: 1" in r.stdout


def test_stats_pstats_empty(tmp_path):
    setup_script(tmp_path)
    # no tasks file yet, but script creates header on startup
    r = run(["bash", "todo-list.sh", "stats"], tmp_path)
    assert r.returncode == 0
    assert "Open tasks: 0" in r.stdout
    assert "List is empty" in r.stdout
    r = run(["bash", "todo-list.sh", "pstats"], tmp_path)
    assert r.returncode == 0
    assert "High priority tasks: 0" in r.stdout
    assert "Untagged tasks: 0" in r.stdout


def write_todos(tmp_path, lines):
    (tmp_path / "todos.txt").write_text("\n".join(lines) + "\n")


def test_del_cases(tmp_path):
    setup_script(tmp_path)
    write_todos(tmp_path, ["# TODO list", "A", "B", "C"])
    r = run(["bash", "todo-list.sh", "del", "2"], tmp_path, input_text="y\n")
    assert r.returncode == 0
    assert "Task to delete (line 2): A" in r.stdout
    assert "Deleted task at line 2" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "B", "C"]

    write_todos(tmp_path, ["# TODO list", "A", "B", "C"])
    r = run(["bash", "todo-list.sh", "del", "4"], tmp_path, input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "A", "B"]

    write_todos(tmp_path, ["# TODO list", "A", "B"])
    r = run(["bash", "todo-list.sh", "del", "1"], tmp_path, input_text="y\n")
    assert r.returncode == 1
    assert "header" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "A", "B"]

    r = run(["bash", "todo-list.sh", "del", "9"], tmp_path, input_text="y\n")
    assert r.returncode == 1
    assert "out of range" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "A", "B"]

    r = run(["bash", "todo-list.sh", "del", "abc"], tmp_path, input_text="y\n")
    assert r.returncode == 1
    assert "positive integer" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "A", "B"]

    r = run(["bash", "todo-list.sh", "del", "2"], tmp_path, input_text="n\n")
    assert r.returncode == 0
    assert "kept" in r.stdout.lower() or "cancel" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "A", "B"]


def test_edit_cases(tmp_path):
    setup_script(tmp_path)
    write_todos(tmp_path, ["# TODO list", "Buy milk @low", "Fix bug @high"])
    r = run(["bash", "todo-list.sh", "edit", "2", "Fix parser @high"], tmp_path, input_text="y\n")
    assert r.returncode == 0
    assert "Old text (line 2): Buy milk @low" in r.stdout
    assert "New text (line 2): Fix parser @high" in r.stdout
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "Fix parser @high", "Fix bug @high"]

    r = run(["bash", "todo-list.sh", "edit", "1", "X"], tmp_path, input_text="y\n")
    assert r.returncode == 1
    assert "header" in r.stdout.lower()

    r = run(["bash", "todo-list.sh", "edit", "2", "CHANGED"], tmp_path, input_text="n\n")
    assert r.returncode == 0
    assert "kept" in r.stdout.lower() or "cancel" in r.stdout.lower()
    assert read_todos(tmp_path).splitlines() == ["# TODO list", "Fix parser @high", "Fix bug @high"]

    r = run(["bash", "todo-list.sh", "edit", "2", ""], tmp_path, input_text="y\n")
    assert r.returncode == 1
    assert "empty" in r.stdout.lower()

    r = run(["bash", "todo-list.sh", "edit", "2", r"path C:\new\test"], tmp_path, input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines() == ["# TODO list", r"path C:\new\test", "Fix bug @high"]


def test_priority_cases(tmp_path):
    setup_script(tmp_path)
    write_todos(tmp_path, ["# TODO list", "Fix bug @high", "Write docs", "Ship @high"])
    r = run(["bash", "todo-list.sh", "priority", "2", "low"], tmp_path, input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[1] == "Fix bug @low"

    r = run(["bash", "todo-list.sh", "priority", "3", "high"], tmp_path, input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[2] == "Write docs @high"

    # double tag stripped/replaced
    r = run(["bash", "todo-list.sh", "priority", "4", "medium"], tmp_path, input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[3] == "Ship @medium"

    r = run(["bash", "todo-list.sh", "priority", "2", "urgent"], tmp_path, input_text="y\n")
    assert r.returncode == 1
    r = run(["bash", "todo-list.sh", "priority", "1", "high"], tmp_path, input_text="y\n")
    assert r.returncode == 1
    r = run(["bash", "todo-list.sh", "priority", "2", "high"], tmp_path, input_text="n\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[1] == "Fix bug @low"

    # backslash preserved
    write_todos(tmp_path, ["# TODO list", r"path C:\new\test"])
    r = run(["bash", "todo-list.sh", "priority", "2", "high"], tmp_path, input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines()[1] == r"path C:\new\test @high"


def test_sort_cases(tmp_path):
    setup_script(tmp_path)
    write_todos(tmp_path, ["# TODO list", "Buy milk @low", "Fix bug @high", "Write docs", "Ship release @high", "Plan @medium"])
    r = run(["bash", "todo-list.sh", "sort"], tmp_path, input_text="y\n")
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
    r = run(["bash", "todo-list.sh", "sort"], tmp_path, input_text="n\n")
    assert r.returncode == 0
    assert read_todos(tmp_path) == before

    # empty file no-op
    write_todos(tmp_path, ["# TODO list"])
    r = run(["bash", "todo-list.sh", "sort"], tmp_path, input_text="y\n")
    assert r.returncode == 0
    assert read_todos(tmp_path).splitlines() == ["# TODO list"]
