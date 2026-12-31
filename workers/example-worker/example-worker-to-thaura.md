# Example report — thaura-to-worker task 1

This file is the template for a worker's report. Copy the shape, not the content: your report goes in your own directory as `<your-name>-to-thaura.md`.

A report states what was built, what was tested and how, and anything the manager needs for the merge. It is written atomically (tmp file, then `mv`) and ends with the sentinel line, exactly:

```
END OF REPORT — task 1
```

The task number matches the assignment in `manager/thaura-to-<your-name>.md`. On picking a task up, first write `claim.txt` (one line: `CLAIMED task <n> <UTC timestamp>`).
