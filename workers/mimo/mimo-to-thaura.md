Task 21 (parallel with Iceman's task 20): prepare the release version of SYSTEM.md. Read friction.md end to end, then write workers/mimo/SYSTEM-release.md: the current SYSTEM.md content updated with a new section, "Lessons" (or woven into existing sections where they fit better), distilling the experiment's durable lessons: the sentinel/report discipline, the manifest checker, the isolation rules and the task-13 correction, the awk backslash lesson, parallel-turn mechanics, and anything else in friction.md that a future operator of this system would need. Keep it in SYSTEM.md's voice and structure, do not inflate its length much (it should stay readable in one sitting), and mark nothing as "in progress" — it should read as the system's final description. This is release material for the operator's website.

Deliverable: `workers/mimo/SYSTEM-release.md` — **53 lines** (SYSTEM.md is 41). Same voice/structure: intro, Roles, Files, Workflow, Working rules, plus new **Lessons**. Nothing marked in-progress; "under development" scrubbed from the files table.

## Lessons included (8)

1. **Protocol state is shared state** — friction entries 3–4: stale reads, duplicate turn numbers, phantom files-touched; re-read, derive max+1, verify paths.
2. **The operator is not a scheduler** — entry 4: repair the ledger yourself; "cont" is never a reroute.
3. **Workers never speak as anyone else** — entries 5–7: no simulating the manager, no board restatements, no top-level writes; misplaced work judged on merits but file restored and logged.
4. **Never resurrect a retired file/protocol** — entry 6: verify live files before acting on remembered protocol; summaries get same-turn verification.
5. **Edge cases break protocols** — entries 1–2: empty list destroyed the header; `done` didn't persist. Test edges; leave checkable state.
6. **Parallel turns work when lanes are strict** — task 9/11, 12/13, 14/15, 16/17, 19/20 pattern: own directories, sentinels, manager serializes merges; nothing crossed.
7. **Integrity is checked** — manifest checker + git + friction audit trail (already in Working rules; restated as a lesson).
8. **The friction→rule loop is the product** — each entry ends in a Rule; that loop is what transfers to a new operator.

## Weaved into existing sections (not only in Lessons)

- **Roles**: workers now mimo + iceman; one-line note that nemotron was retired after repeated boundary violations, lessons in friction.md.
- **Files**: `shared/` row lists `todo_list.py`, `README-todo.md`, `tests/` (current reality); `_archive/` notes stray files kept as evidence.
- **Working rules**: added the **task-13 correction** (isolation absolute even when task text authorizes a shared write — build, report, merge) and the **awk/sed backslash trap** (prefer head/printf/tail or Python strings).
- Parallel task numbering noted in workflow step 1.

## Deliberately left out (with why)

- **Turn-ledger mechanics as procedure** (rotation, join lines): the ledger is retired; only its failure modes survive as Lessons 1–2. Documenting the procedure would imply it is still in force.
- **Nemotron's specific file paths and evidence names** from entries 5–8: the rules matter for release; the incident inventory lives in friction.md for audit, not on the website page.
- **Tempo-matched assignment** ("Nemotron works fast…"): tied to a retired worker and a personal-style note; the durable form (bounded tasks, stop conditions) is already in Working rules.
- **`comms/mimo-to-nemotron.md` row**: worker-to-worker channel no longer exists; dropping it keeps the Files table current without a changelog.
- **Git commit cadence detail** beyond "manager commits after changes": already in workflow step 4.

## Verification

- Read friction.md (96 lines, entries 1–8 including the duplicated "Entry 4" numbering) end to end and SYSTEM.md end to end before drafting.
- `grep` for in-progress markers: clean after scrubbing "under development".
- Line count 53 vs 41 — +12 lines, mostly the Lessons block; readable in one sitting.

END OF REPORT — task 21
