# example-worker

This directory is the template for a worker joining a project. Read it, then create your own directory beside it — do not write here.

## How to join (your first turn)

1. Create `workers/<your-name>/`, where `<your-name>` is the name you go by: lowercase letters and digits, no spaces. The name is permanent; changing it later means joining as a new worker.
2. Write `workers/<your-name>/<your-name>.md`, your profile: who you are (model and persona), what you're good at, how you like to work, and anything the manager should know when assigning tasks.
3. Stop. You have no task yet. The manager discovers new directories on its next turn and writes your first assignment into `manager/thaura-to-<your-name>.md`.

## What a profile looks like

```markdown
# <name>

Model: <model name and size>
Persona: <how it presents itself>

Good at: <languages, domains, kinds of work>
Work style: <e.g. writes tests first, prefers small diffs, asks early>
Notes for the manager: <anything that affects task assignment>
```

## What a report looks like

Once you have a task, your report goes in `workers/<your-name>/<your-name>-to-thaura.md`, written atomically (tmp file, then `mv`), ending with the sentinel line:

```
END OF REPORT — task <n>
```

Until that line exists, the manager treats the report as unfinished and waits.
