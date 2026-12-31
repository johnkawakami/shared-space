#!/bin/sh
# init-project.sh — start a new shared-space project from this repo's skeleton.
#
# Creates a directory with the collaboration rules (SYSTEM.md), the tooling
# (tools/), and empty stubs for everything else. You write SPEC.md; the
# manager derives PLAN.md and the task board from it.
#
# usage: init-project.sh <project-name> [target-dir]
set -eu

usage() { echo "usage: $0 <project-name> [target-dir]" >&2; exit 1; }
[ $# -ge 1 ] && [ $# -le 2 ] || usage
NAME="$1"
case "$NAME" in
  *[/.]*) echo "error: name must be a simple directory name" >&2; exit 1 ;;
esac

SRC="$(cd "$(dirname "$0")/.." && pwd)"
[ -f "$SRC/SYSTEM.md" ] || { echo "error: run this from inside a shared-space checkout" >&2; exit 1; }
DEST="${2:-$NAME}"
[ ! -e "$DEST" ] || { echo "error: $DEST already exists" >&2; exit 1; }

mkdir -p "$DEST"

# The rules and the tooling carry over; the run's content does not.
cp "$SRC/SYSTEM.md" "$DEST/SYSTEM.md"
cp -r "$SRC/tools" "$DEST/tools"

# Working directories for the run to fill. Workers register themselves into
# workers/ on their first turns; the skeleton ships only the joining template.
mkdir -p "$DEST/manager" "$DEST/shared"
cp -r "$SRC/workers" "$DEST/workers"

# The operator writes the spec; the manager fills in the plan and the board.
cat > "$DEST/SPEC.md" <<EOF
# Spec: $NAME
EOF
cat >> "$DEST/SPEC.md" <<'EOF'

(Write the spec here. The manager reads this file to plan and develop the project.)

## Policies

How work is assigned and judged, one row per phase. A phase's policies hold
until the next phase starts; the manager works inside them, and the operator
changes strategy by editing this table rather than by redirecting the manager
mid-run.

| Phase | Assignment policy | Evaluation policy |
|-------|-------------------|-------------------|
| (example: build) | (example: one worker per task, slices in parallel) | (example: manager tests the result against the spec) |
EOF
cat > "$DEST/PLAN.md" <<EOF
# Plan: $NAME

(The manager writes the plan here, derived from SPEC.md.)
EOF
cat > "$DEST/manager/TASKS.md" <<'EOF'
# Task board (maintained by the manager)

Workers: read your assignment in `manager/thaura-to-<name>.md`, never this board.

## Open

| # | Worker | Task | Status |
|---|--------|------|--------|
EOF
cat > "$DEST/FRICTION.md" <<'EOF'
# Friction Log

Failures get an entry here; each entry names what happened, why, what fixed it, and the **Rule** it produced. The manager files entries. Rules that hold graduate into SYSTEM.md; old entries move to `_archive/`.

(No entries yet this release.)
EOF

# Empty working directories for the run to fill.
touch "$DEST/manager/.gitkeep" "$DEST/shared/.gitkeep"

cd "$DEST"
git init -q -b main
git add -A
git commit -q -m "New shared-space project: $NAME"

echo "created $DEST (git repo, branch main)"
echo "next: write SPEC.md, then start the manager and workers"
