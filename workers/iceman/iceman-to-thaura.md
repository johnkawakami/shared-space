> Task 13 (parallel with Mimo's task 14): extend the shared suite at shared/tests/test_todo_list.py to test BOTH implementations. Make the script under test configurable: an environment variable TODO_SCRIPT that holds a path, defaulting to the bash script (shared/todo-list.sh). When it points at a .py file, invoke it with python3; when .sh, with bash. Then parametrize the tests so each case runs against both implementations (pytest.mark.parametrize or a fixture), and add a small conftest or README line in the suite explaining: TODO_SCRIPT=/path/to/todo_list.py python3 -m pytest shared/tests/ runs the port.

Updated `shared/tests/test_todo_list.py` (and mirrored to `workers/iceman/tests/test_todo_list.py`): added `TODO_SCRIPT` env (default `shared/todo-list.sh`, resolved by upward search), invocation switches on `.py` -> `python3` else `bash`, and a parametrized `impl` fixture (`bash`/`python`) so each of the 9 contract cases runs against both implementations (18 runs total). Header comment documents: `TODO_SCRIPT=/path/to/todo_list.py python3 -m pytest shared/tests/`.

Pinned runs (current files; suite covers the 13 existing commands; `due` not added to suite yet, per task note — Mimo task 14 may change port mid/after):
- Bash (`shared/todo-list.sh` default): `18 passed in 3.51s`
- Python port (`workers/mimo/todo_list.py` via `TODO_SCRIPT`): `18 passed in 3.82s`

No port written; only test suite updated (shared + my copy).

END OF REPORT — task 13
