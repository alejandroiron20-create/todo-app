# Requirements: To-do list (command line)

## 1. Target user
A university student who wants to keep track of assignments, deadlines and priorities from the terminal, with no account and no internet connection. One user per data file.

## 2. Interface, language and tests
- **Interface:** command line (CLI) with subcommands, using `argparse`.
- **Language:** Python 3.12.
- **Run command:** `python -m todo <subcommand> [options]`
- **Test command:** `pytest`
- **Exit codes:** `0` on success, `1` on an application error (invalid data, missing task, damaged file), and `2` on incorrect usage of the command line (handled by `argparse`, for example a missing required option). Error messages are written to the error output.

## 3. Data model
A task has:

| Field | Rule |
|---|---|
| `id` | Positive integer, assigned automatically, unique and never reused |
| `title` | Required. Between 1 and 100 characters after trimming leading and trailing spaces |
| `description` | Optional. At most 500 characters. Empty by default |
| `priority` | `low`, `medium` or `high`. Default: `medium` |
| `due_date` | Optional. Format `YYYY-MM-DD` and a real calendar date. A past date is allowed |
| `status` | `pending` or `completed`. A new task is `pending` |

## 4. Functional requirements

- **R1 – Create a task.** `add --title T [--description D] [--priority P] [--due YYYY-MM-DD]` creates a `pending` task with a new `id` and prints its `id`.
- **R2 – Validate data on create and edit.** Any value that breaks the rules in section 3 is rejected with a message naming the wrong field. If there is an error, nothing is saved.
- **R3 – Edit a task.** `edit ID [--title ...] [--description ...] [--priority ...] [--due ...]` changes only the fields given. To remove the due date, use `--due none`. The same validations as in R2 apply.
- **R4 – Complete a task.** `complete ID` sets the status to `completed`. If it was already completed, the program says so and this is not an error.
- **R5 – List tasks.** `list` prints all tasks in a table with the columns `ID`, `STATUS`, `PRIORITY`, `DUE` and `TITLE`. The exact spacing and alignment of the table are not specified. If there are no tasks, it prints `No tasks.`.
- **R6 – Filter.** `list` accepts `--status`, `--priority` and `--due-by YYYY-MM-DD` (tasks whose due date is on or before that date; tasks without a due date are excluded). Filters are combined with AND.
- **R7 – Sort.** `list --sort {id,priority,due,status}`. Default: `id`. Priority order: `high`, `medium`, `low`. When sorting by `due`, the nearest date comes first and tasks without a date go last. Ties are broken by `id`.
- **R8 – Missing task.** `edit` or `complete` with an `id` that does not exist prints `Error: task ID does not exist` and exits with code `1`.
- **R9 – Local persistence.** Every operation that changes data is saved immediately to a JSON file. The path comes from the environment variable `TODO_DATA_FILE`, or defaults to `data/tasks.json`. If the file does not exist, it is created when the first task is saved.
- **R10 – Export.** `export PATH` writes all tasks to a JSON file containing the list of tasks. If the path is not writable, it prints an error and exits with code `1`.
- **R11 – Import.** `import PATH` reads a JSON file with a list of tasks. Each record is validated with the rules in section 3 (the `id` in the file is ignored and a new one is assigned). Valid records are added; invalid ones are skipped and the program reports which ones and why. Importing is partial: one invalid record never prevents the valid ones from being imported. At the end the program prints the number of tasks imported and rejected.
- **R12 – Damaged files.** If the data file or the file to import does not exist, is not valid JSON or does not have the expected format, a clear error is shown and no existing data is modified.

## 5. Valid and invalid inputs

| Field | Valid | Invalid |
|---|---|---|
| `title` | `Hand in HPI report`, `  Study for exam  ` (stored as `Study for exam`), a text of 100 characters | `""`, `"   "`, a text of 101 characters |
| `priority` | `low`, `medium`, `high` | `urgent`, `HIGH`, `3`, empty |
| `due_date` | `2026-12-31`, `2024-02-29`, a past date | `2026-31-12`, `2026-02-30`, `31/12/2026`, `tomorrow` |
| `description` | empty, a text of 500 characters | a text of 501 characters |
| `id` (in `edit` and `complete`) | an integer that exists | `abc`, `0`, `-1`, an integer that does not exist |
| File to import | a JSON list with valid tasks | an empty file, text that is not JSON, an object instead of a list |

## 6. Acceptance examples

- **A1 (R1).** With empty data, running `add --title "Hand in HPI report" --priority high --due 2026-12-31` creates the task with `id` 1 and status `pending`. Then `list` shows a row for task 1 that contains `pending`, `high`, `2026-12-31` and `Hand in HPI report`.
- **A2 (R2).** `add --title ""` exits with code `1`, says the title is required, and `list` still prints `No tasks.`.
- **A3 (R2).** `add --title "Test" --due 2026-02-30` exits with code `1` and creates no task.
- **A4 (R3).** With task 1 from A1, `edit 1 --priority low` changes only the priority; the title and the date stay the same.
- **A5 (R4).** `complete 1` sets task 1 to `completed`. Running it again says it was already completed and exits with code `0`.
- **A6 (R6, R7).** With three tasks (id 1 `high` with no date, id 2 `low` with date 2026-01-10, id 3 `high` with date 2026-01-05), `list --priority high --sort due` shows task 3 first and then task 1.
- **A7 (R8).** `complete 99` prints `Error: task 99 does not exist` and exits with code `1`.
- **A8 (R9).** After creating a task and closing the program, running `list` in a new process still shows the task.
- **A9 (R10, R11).** Exporting to `backup.json` and then importing that file into an empty installation produces the same tasks (the `id` values may change).
- **A10 (R11).** Importing a file with 3 records, of which 1 has an invalid priority, imports 2, rejects 1 and states which one and why.
- **A11 (R12).** If `data/tasks.json` contains text that is not JSON, `list` shows an error and the file is left unmodified.
- **A12 (exit codes).** `add` without `--title` exits with code `2` and prints a usage message.

## 7. Persistence
A local JSON file (default `data/tasks.json`) holding the list of tasks and the next available `id`. The path can be changed with the environment variable `TODO_DATA_FILE`, so that it can be mounted as a volume when running in Docker.

## 8. Scope exclusions
- Graphical or web interface.
- User accounts, passwords or several simultaneous users.
- Deleting tasks (not included in this version).
- Reminders, notifications, recurring tasks or subtasks.
- Synchronisation with the cloud or with other applications.
- Importing or exporting formats other than JSON.
- Concurrent access by several processes to the same data file.