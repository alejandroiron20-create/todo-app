# Requirements: To-do list (command line)

## 1. Target user
A university student who wants to keep track of assignments, deadlines and priorities from the terminal, with no account and no internet connection. One user per data file.

## 2. Interface, language and tests
- **Interface:** command line (CLI) with subcommands, using `argparse`.
- **Language:** Python 3.12.
- **Run command:** `python -m todo <subcommand> [options]`
- **Test command:** `pytest`
- **Exit codes:** `0` on success, `1` on an application error (invalid data or option values, missing task, damaged file, non-writable export path), and `2` on incorrect CLI syntax (handled by `argparse`, for example a missing required option, unknown flag, unknown subcommand, or wrong number of arguments). `argparse` only enforces CLI syntax; all argument and option values (`id`, `priority`, `status`, `sort`, dates, `title`, `description`) are validated by application validation (`validation.py`) and exit with code `1` on failure. Error messages are written to the error output (`stderr`).
- **Required deliverables:** In addition to the `todo` package and `pytest` test suite, the repository must include a `Dockerfile` and a `README.md`.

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

- **R1 – Create a task.** `add --title T [--description D] [--priority P] [--due YYYY-MM-DD]` creates a `pending` task with a new `id` and prints only its `id` to `stdout`. (`none` is not valid for `add --due`.)
- **R2 – Validate data on create and edit.** Any value that breaks the rules in section 3 is rejected with a message on `stderr` naming the wrong field and exits with code `1`. If there is an error, nothing is saved.
- **R3 – Edit a task.** `edit ID [--title ...] [--description ...] [--priority ...] [--due ...]` changes only the fields given and prints a brief confirmation to `stdout`. To remove the due date, use `--due none` (exact lowercase `none` only). Calling `edit ID` with no field options is an application error (exit code `1`). Error checking order on `edit`: (1) `id` format, (2) task existence, (3) presence of at least one option and validation of provided fields. The same validations as in R2 apply.
- **R4 – Complete a task.** `complete ID` sets the status to `completed` and prints a brief confirmation to `stdout`. If it was already completed, the program says so on `stdout` and exits with code `0`. Error checking order on `complete`: (1) `id` format, (2) task existence.
- **R5 – List tasks.** `list` prints all tasks in a table with the columns `ID`, `STATUS`, `PRIORITY`, `DUE` and `TITLE`. A task without a due date displays `-` in the `DUE` column. The exact spacing and alignment of the table are not specified. If there are no tasks (including when active filters match no tasks), it prints `No tasks.`.
- **R6 – Filter.** `list` accepts `--status`, `--priority` and `--due-by YYYY-MM-DD` (tasks whose due date is on or before that date; tasks without a due date are excluded). Filters are combined with AND. Invalid filter values are rejected by application validation with exit code `1` and an error message naming the field on `stderr`. If no tasks match the filters, `list` prints `No tasks.`.
- **R7 – Sort.** `list --sort {id,priority,due,status}`. Default: `id`. Priority order: `high`, `medium`, `low`. When sorting by `due`, the nearest date comes first and tasks without a date go last. Status order: `pending` before `completed`. Ties are broken by `id`. Invalid `--sort` values are rejected by application validation with exit code `1`.
- **R8 – Missing task.** `edit` or `complete` with a syntactically valid `id` that does not exist prints `Error: task <id> does not exist` to `stderr` and exits with code `1`.
- **R9 – Local persistence.** Every operation that changes data (`add`, `edit`, `complete`, `import`) is saved immediately to a JSON file. The path comes from the environment variable `TODO_DATA_FILE`, or defaults to `data/tasks.json` when `TODO_DATA_FILE` is unset or empty. If the data file does not exist, the store is treated as empty (`{"next_id": 1, "tasks": []}`) with no error; parent directories and the file are created only when the first task is saved.
- **R10 – Export.** `export PATH` is a read-only operation (not a data store mutation) that writes all tasks as a JSON list (`[...]`) to `PATH`. It does not create missing parent directories; if the target directory does not exist or the path is not writable, it prints an error to `stderr` and exits with code `1`.
- **R11 – Import.** `import PATH` reads a JSON file with a list of task objects. Each item must be a JSON object: only `title` is required (and is trimmed of leading and trailing spaces before validation); optional fields default to Section 3 values (`description`: `""`, `priority`: `"medium"`, `due_date`: `null`, `status`: `"pending"`); valid `status` values (`pending` or `completed`) are preserved; `id` in the file is ignored and a new sequential `id` is assigned; unknown extra fields are ignored; values with wrong JSON types (or breaking Section 3 rules) are rejected (`due_date` may be `null` or a valid `YYYY-MM-DD` string). Valid records are added; invalid ones are skipped and the program reports which ones and why to `stderr`. Importing is partial: one invalid record never prevents the valid ones from being imported. At the end the program prints the number of tasks imported and rejected to `stdout` and exits with code `0` (including when 0 records are imported).
- **R12 – Damaged or missing files.** If the file to import does not exist, or if the data file (when it exists) or the file to import is not valid JSON or does not have the expected format, a clear error is shown on `stderr`, the program exits with code `1`, and no existing data is modified. When loading an existing data file, all Section 3 rules and types for every stored task, uniqueness of task `id` values, and `next_id` being strictly greater than the maximum existing task `id` (or `>= 1` when `tasks` is empty) are validated.

- **R13 – Search.** `list --search TEXT` shows the tasks whose title or description contains the text, ignoring case. It is combined with the other filters with AND. An empty text is an error (exit code `1`).

## 5. Valid and invalid inputs

| Field | Valid | Invalid |
|---|---|---|
| `title` | `Hand in HPI report`, `  Study for exam  ` (stored as `Study for exam`), a text of 100 characters | `""`, `"   "`, a text of 101 characters |
| `priority` | `low`, `medium`, `high` | `urgent`, `HIGH`, `3`, empty |
| `due_date` | `2026-12-31`, `2024-02-29`, a past date (`none` only on `edit --due`) | `2026-31-12`, `2026-02-30`, `31/12/2026`, `tomorrow`, `none` on `add --due`, `None` / `NONE` |
| `description` | empty, a text of 500 characters | a text of 501 characters |
| `id` (in `edit` and `complete`) | a positive integer that exists | `abc`, `0`, `-1`, an integer that does not exist |
| `sort` (in `list --sort`) | `id`, `priority`, `due`, `status` | `title`, `PRIORITY`, empty |
| File to import | a JSON list with valid task objects (only `title` required; extra fields ignored) | a non-existent file, an empty file, text that is not JSON, an object instead of a list, items with wrong types |

## 6. Acceptance examples

- **A1 (R1).** With empty data, running `add --title "Hand in HPI report" --priority high --due 2026-12-31` creates the task with `id` 1 and status `pending`, and prints `1`. Then `list` shows a row for task 1 that contains `pending`, `high`, `2026-12-31` and `Hand in HPI report`.
- **A2 (R2).** `add --title ""` exits with code `1`, says the title is required, and `list` still prints `No tasks.`.
- **A3 (R2).** `add --title "Test" --due 2026-02-30` exits with code `1` and creates no task.
- **A4 (R3).** With task 1 from A1, `edit 1 --priority low` changes only the priority; the title and the date stay the same.
- **A5 (R4).** `complete 1` sets task 1 to `completed`. Running it again says it was already completed and exits with code `0`.
- **A6 (R6, R7).** With three tasks (id 1 `high` with no date, id 2 `low` with date 2026-01-10, id 3 `high` with date 2026-01-05), `list --priority high --sort due` shows task 3 first and then task 1.
- **A7 (R8).** `complete 99` prints `Error: task 99 does not exist` to `stderr` and exits with code `1`.
- **A8 (R9).** After creating a task and closing the program, running `list` in a new process still shows the task.
- **A9 (R10, R11).** Exporting to `backup.json` and then importing that file into an empty installation produces the same tasks (the `id` values may change).
- **A10 (R11).** Importing a file with 3 records, of which 1 has an invalid priority, imports 2, rejects 1, states which one and why on `stderr`, prints the imported and rejected counts on `stdout`, and exits with code `0`.
- **A11 (R12).** If `data/tasks.json` contains text that is not JSON, `list` shows an error and the file is left unmodified.
- **A12 (exit codes).** `add` without `--title` exits with code `2` and prints a usage message.

- **A13 (R13).** `list --search python` shows a task titled `Study Python` and hides tasks that do not mention it.

## 7. Persistence and packaging
A local JSON file (default `data/tasks.json`) holding `{"next_id": 1, "tasks": []}` (where `next_id` starts at `1` and each task object contains `id`, `title`, `description`, `priority`, `due_date`, and `status`, with `due_date` as `null` when absent). The path can be changed with the environment variable `TODO_DATA_FILE` (falling back to `data/tasks.json` if unset or empty), so that it can be mounted as a volume when running in Docker.

A `Dockerfile` and `README.md` (documenting installation, CLI usage, running `pytest`, and running in Docker with `TODO_DATA_FILE`) are mandatory deliverables.

## 8. Scope exclusions
- Graphical or web interface.
- User accounts, passwords or several simultaneous users.
- Deleting tasks (not included in this version).
- Reminders, notifications, recurring tasks or subtasks.
- Synchronisation with the cloud or with other applications.
- Importing or exporting formats other than JSON.
- Concurrent access by several processes to the same data file.