#!/bin/bash
# Simple TODO list utility with priority support
TODO_FILE="todos.txt"

PRIORITY_ORDER="high medium low"

if [ ! -f "$TODO_FILE" ]; then
    echo "# TODO list" > "$TODO_FILE"
fi

get_priority_index() {
    local task="$1"
    local idx=1
    for p in $PRIORITY_ORDER; do
        if echo "$task" | grep -qE "@${p}([^[:alnum:]]|$)"; then
            echo $idx
            return
        fi
        idx=$((idx + 1))
    done
    echo 4
}

case "$1" in
    add)
        if [ -z "$2" ]; then
            echo "Usage: $0 add <task>"
            exit 1
        fi
        echo "$2" >> "$TODO_FILE"
        echo "Added: $2"
        ;;
    list)
        if [ ! -s "$TODO_FILE" ]; then
            echo "No tasks"
            exit 0
        fi
        # Read header and tasks separately
        HEADER=$(head -1 "$TODO_FILE")
        TASKS=$(tail -n +2 "$TODO_FILE" | grep -v "^#" | grep -v "^$")
        
        if [ -z "$TASKS" ]; then
            echo "$HEADER"
            exit 0
        fi
        
        # Sort tasks by priority (high=1, medium=2, low=3, no tag=4)
        echo "$TASKS" | while IFS= read -r task; do
            idx=$(get_priority_index "$task")
            echo "$idx $task"
        done | sort -n | sed 's/^[0-9] //'
        ;;
    done)
        if [ -n "$2" ]; then
            ORIG_LINES=$(wc -l < "$TODO_FILE")
            grep -v -x "^$2$" "$TODO_FILE" > "$TODO_FILE.tmp" && mv "$TODO_FILE.tmp" "$TODO_FILE"
            REMAINING=$(wc -l < "$TODO_FILE")
            if [ "$REMAINING" -lt "$ORIG_LINES" ]; then
                echo "Removed: $2"
            else
                echo "Task not found: $2"
                mv "$TODO_FILE.tmp" "$TODO_FILE" 2>/dev/null || true
            fi
        else
            # Remove first task, guarding the empty list; keep the header
            HEADER=$(head -1 "$TODO_FILE")
            FILTERED=$(tail -n +2 "$TODO_FILE" | grep -v "^#" | grep -v "^$")
            if [ -z "$FILTERED" ]; then
                echo "List is empty"
            else
                TEMP_FILE=$(mktemp)
                { echo "$HEADER"; echo "$FILTERED" | sed '1d'; } > "$TEMP_FILE"
                cat "$TEMP_FILE" > "$TODO_FILE"
                rm "$TEMP_FILE"
                echo "Removed first item"
            fi
        fi
        ;;
    search)
        if [ -z "$2" ]; then
            echo "Usage: $0 search <keyword>"
            exit 1
        fi
        echo "Search results for '$2':"
        grep -i "$2" "$TODO_FILE" | grep -v "^#" | grep -v "^$"
        ;;
    pstats)
        HIGH=0; MEDIUM=0; LOW=0; UNTAGGED=0
        TASKS=$(grep -v "^#" "$TODO_FILE" | grep -v "^$")
        if [ -n "$TASKS" ]; then
            while IFS= read -r task; do
                IDX=$(get_priority_index "$task")
                case "$IDX" in
                    1) HIGH=$((HIGH + 1)) ;;
                    2) MEDIUM=$((MEDIUM + 1)) ;;
                    3) LOW=$((LOW + 1)) ;;
                    *) UNTAGGED=$((UNTAGGED + 1)) ;;
                esac
            done <<< "$TASKS"
        fi
        echo "High priority tasks: $HIGH"
        echo "Medium priority tasks: $MEDIUM"
        echo "Low priority tasks: $LOW"
        echo "Untagged tasks: $UNTAGGED"
        ;;
    top)
        TASKS=$(tail -n +2 "$TODO_FILE" | grep -v "^#" | grep -v "^$")
        if [ -z "$TASKS" ]; then
            echo "List is empty"
            exit 0
        fi
        echo "$TASKS" | while IFS= read -r task; do
            idx=$(get_priority_index "$task")
            echo "$idx $task"
        done | sort -n | head -1 | sed 's/^[0-9] //'
        ;;
    show)
        if [ -z "$2" ]; then
            echo "Usage: $0 show <keyword>"
            exit 1
        fi
        echo "Show results for '$2':"
        grep -i -n "$2" "$TODO_FILE" | grep -v "^#" | grep -v "^$"
        ;;
    recent)
        if [ -z "$2" ]; then
            N=5
        else
            N="$2"
        fi
        if [ ! -s "$TODO_FILE" ]; then
            echo "No tasks"
            exit 0
        fi
        tail -n "$N" "$TODO_FILE" | grep -v "^#" | grep -v "^$"
        ;;
    stats)
        OPEN=$(grep -v "^#" "$TODO_FILE" | grep -v "^$" | wc -l)
        OLDEST=$(grep -v "^#" "$TODO_FILE" | grep -v "^$" | head -1)
        echo "Open tasks: $OPEN"
        if [ -n "$OLDEST" ]; then
            echo "Oldest task: $OLDEST"
            AGE_DAYS=$(( ( $(date +%s) - $(stat -c %Y "$TODO_FILE") ) / 86400 ))
            echo "List age: $AGE_DAYS day(s) (since last change)"
        else
            echo "List is empty"
        fi
        ;;
    del)
        if [ -z "$2" ]; then
            echo "Usage: $0 del <line_number>"
            exit 1
        fi
        re='^[0-9]+$'
        if ! echo "$2" | grep -qE "$re"; then
            echo "Error: line number must be a positive integer"
            exit 1
        fi
        n="$2"
        if [ "$n" -eq 1 ]; then
            echo "Error: line 1 is the # TODO list header and cannot be deleted"
            exit 1
        fi
        total_lines=$(wc -l < "$TODO_FILE")
        if [ "$n" -lt 2 ] || [ "$n" -gt "$total_lines" ]; then
            echo "Error: line number out of range (2 to $total_lines)"
            exit 1
        fi
        TASK_LINE=$(sed -n "${n}p" "$TODO_FILE")
        echo "Task to delete (line $n): $TASK_LINE"
        read -p "Are you sure you want to delete this task? [y/N] " confirm
        if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
            sed -i "${n}d" "$TODO_FILE"
            echo "Deleted task at line $n"
        else
            echo "Deletion cancelled; task kept"
        fi
        ;;
    edit)
        if [ -z "$2" ]; then
            echo "Usage: $0 edit <line_number> <new text>"
            exit 1
        fi
        re='^[0-9]+$'
        if ! echo "$2" | grep -qE "$re"; then
            echo "Error: line number must be a positive integer"
            exit 1
        fi
        n="$2"
        if [ "$n" -eq 1 ]; then
            echo "Error: line 1 is the # TODO list header and cannot be edited"
            exit 1
        fi
        total_lines=$(wc -l < "$TODO_FILE")
        if [ "$n" -lt 2 ] || [ "$n" -gt "$total_lines" ]; then
            echo "Error: line number out of range (2 to $total_lines)"
            exit 1
        fi
        shift 2
        new_text="$*"
        if [ -z "$new_text" ]; then
            echo "Error: new text cannot be empty"
            exit 1
        fi
        OLD_LINE=$(sed -n "${n}p" "$TODO_FILE")
        echo "Old text (line $n): $OLD_LINE"
        echo "New text (line $n): $new_text"
        read -p "Are you sure you want to replace this task? [y/N] " confirm
        if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
            tmp=$(mktemp)
            { head -n $((n-1)) "$TODO_FILE"; printf '%s\n' "$new_text"; tail -n +$((n+1)) "$TODO_FILE"; } > "$tmp" && mv "$tmp" "$TODO_FILE"
            echo "Edited task at line $n"
        else
            echo "Edit cancelled; task kept"
        fi
        ;;
    priority)
        if [ -z "$2" ] || [ -z "$3" ]; then
            echo "Usage: $0 priority <line_number> <high|medium|low>"
            exit 1
        fi
        re='^[0-9]+$'
        if ! echo "$2" | grep -qE "$re"; then
            echo "Error: line number must be a positive integer"
            exit 1
        fi
        n="$2"
        if [ "$n" -eq 1 ]; then
            echo "Error: line 1 is the # TODO list header and cannot be changed"
            exit 1
        fi
        total_lines=$(wc -l < "$TODO_FILE")
        if [ "$n" -lt 2 ] || [ "$n" -gt "$total_lines" ]; then
            echo "Error: line number out of range (2 to $total_lines)"
            exit 1
        fi
        case "$3" in
            high|medium|low) level="$3" ;;
            *)
                echo "Error: level must be high, medium, or low"
                exit 1
                ;;
        esac
        OLD_LINE=$(sed -n "${n}p" "$TODO_FILE")
        stripped="$OLD_LINE"
        for t in high medium low; do
            stripped=$(printf '%s\n' "$stripped" | sed -E "s/ @${t}([^[:alnum:]]|\$)/\1/g; s/^@${t}([^[:alnum:]]|\$)/\1/")
        done
        stripped=$(printf '%s\n' "$stripped" | sed -E 's/^[[:space:]]+//; s/[[:space:]]+$//')
        if [ -z "$stripped" ]; then
            new_line="@$level"
        else
            new_line="$stripped @$level"
        fi
        echo "Old text (line $n): $OLD_LINE"
        echo "New text (line $n): $new_line"
        read -p "Are you sure you want to change this priority? [y/N] " confirm
        if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
            tmp=$(mktemp)
            { head -n $((n-1)) "$TODO_FILE"; printf '%s\n' "$new_line"; tail -n +$((n+1)) "$TODO_FILE"; } > "$tmp" && mv "$tmp" "$TODO_FILE"
            echo "Priority set to @$level at line $n"
        else
            echo "Priority change cancelled; task kept"
        fi
        ;;
    sort)
        HEADER=$(head -1 "$TODO_FILE")
        if [ -z "$(tail -n +2 "$TODO_FILE" | grep -v '^$')" ]; then
            echo "No tasks to sort"
            exit 0
        fi
        tmpdir=$(mktemp -d)
        : > "$tmpdir/high"; : > "$tmpdir/med"; : > "$tmpdir/low"; : > "$tmpdir/none"
        tail -n +2 "$TODO_FILE" | while IFS= read -r task || [ -n "$task" ]; do
            [ -z "$task" ] && continue
            idx=$(get_priority_index "$task")
            case "$idx" in
                1) printf '%s\n' "$task" >> "$tmpdir/high" ;;
                2) printf '%s\n' "$task" >> "$tmpdir/med" ;;
                3) printf '%s\n' "$task" >> "$tmpdir/low" ;;
                *) printf '%s\n' "$task" >> "$tmpdir/none" ;;
            esac
        done
        echo "Preview new order:"
        printf '%s\n' "$HEADER"
        cat "$tmpdir/high" "$tmpdir/med" "$tmpdir/low" "$tmpdir/none"
        read -p "Apply this order? [y/N] " confirm
        if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
            tmp=$(mktemp)
            { printf '%s\n' "$HEADER"; cat "$tmpdir/high" "$tmpdir/med" "$tmpdir/low" "$tmpdir/none"; } > "$tmp" && mv "$tmp" "$TODO_FILE"
            echo "Sorted tasks by priority"
        else
            echo "Sort cancelled; file unchanged"
        fi
        rm -r "$tmpdir"
        ;;
    *)
        echo "Usage: $0 {add|list|done|search|show|top|stats|pstats|del|edit|priority|sort} [task]"
        echo "  add <task>           - Add a task (use @high/@medium/@low for priority)"
        echo "  list                 - List all tasks, sorted by priority"
        echo "  done <task>          - Mark task as done (remove it)"
        echo "  search <keyword>     - Case-insensitive keyword search"
        echo "  show <keyword>       - Show matching lines with line numbers"
        echo "  top                  - Show the highest-priority open task (without removing it)"
        echo "  stats                - Show statistics about tasks"
        echo "  pstats               - Count tasks by priority (@high/@medium/@low/untagged)"
        echo "  recent <N>           - Show last N added tasks (default 5)"
        echo "  del <line_number>    - Delete the nth line after confirmation"
        echo "  edit <n> <text>      - Replace the nth line's text after confirmation"
        echo "  priority <n> <level> - Set the nth task's tag to @high/@medium/@low after confirmation"
        echo "  sort                 - Reorder tasks by priority after confirmation"
        ;;
esac