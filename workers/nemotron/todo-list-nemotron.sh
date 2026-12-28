#!/bin/bash
# Simple TODO list utility with priority support
TODO_FILE="todo-list-nemotron-todos.txt"

PRIORITY_ORDER="high medium low"

if [ ! -f "$TODO_FILE" ]; then
    echo "# TODO list" > "$TODO_FILE"
fi

get_priority_index() {
    local task="$1"
    local idx=1
    for p in $PRIORITY_ORDER; do
        if echo "$task" | grep -q "@$p"; then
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
    search)
        if [ -z "$2" ]; then
            echo "Usage: $0 search <keyword>"
            exit 1
        fi
        echo "Search results for '$2':"
        grep -i "$2" "$TODO_FILE" | grep -v "^#" | grep -v "^$"
        ;;
    del)
        if [ -z "$2" ]; then
            echo "Usage: $0 del <line_number>"
            exit 1
        fi
        # Validate that n is a positive integer
        re='^[0-9]+$'
        if ! [[ "$2" =~ $re ]]; then
            echo "Error: line number must be a positive integer"
            exit 1
        fi
        n="$2"
        total_lines=$(wc -l < "$TODO_FILE")
        # Check if n is within valid range (1 to total_lines)
        if ! [[ "$n" -ge 1 && "$n" -le "$total_lines" ]]; then
            echo "Error: line number out of range (1 to $total_lines)"
            exit 1
        fi
        # Show the task to be deleted and ask for confirmation
        TASK_LINE=$(sed -n "${n}p" "$TODO_FILE")
        echo "Task to delete (line $n): $TASK_LINE"
        read -p "Are you sure you want to delete this task? [y/N] " confirm
        if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
            # Delete the nth line using sed
            sed -i "${n}d" "$TODO_FILE"
            echo "Deleted task at line $n"
        else
            echo "Deletion cancelled; task kept"
        fi
        ;;
    *)
        echo "Usage: $0 {add|list|done|stats|search|recent|del} [task|keyword|line_number]"
        echo "  add <task>           - Add a task (use @high/@medium/@low for priority)"
        echo "  list                 - List all tasks, sorted by priority"
        echo "  done <task>          - Mark task as done (remove it)"
        echo "  stats                - Show statistics about tasks"
        echo "  search <keyword>     - Search tasks by keyword"
        echo "  recent <N>           - Show last N added tasks (default 5)"
        echo "  del <line_number>    - Delete the nth line after confirmation"
        ;;
esac