# Implementation Plan: To-do list (command line)

This plan implements the specification in `requirements.md` using Python 3.12, `argparse`, local JSON persistence, and `pytest`, without modifying the requirements.

## 1. Responsibilities

- **Domain model (`todo/models.py`)**: Defines the `Task` entity (`id`, `title`, `description`, `priority`, `due_date`, `status`) and the persisted store structure (`{"next_id": 1, "tasks": []}`).
- **Validation (`todo/validation.py`)**: Validates and normalizes all application inputs and values: `title` (trimmed, 1–100 chars), `description` (optional, max 500 chars), `priority` (`low`, `medium`, `high`), `due_date` (optional, or exact lowercase `none` on `edit --due` only; valid calendar date in `YYYY-MM-DD` format), `status` (`pending`, `completed`), `sort` (`id`, `priority`, `due`, `status`), `--due-by` dates, task `id` values (positive integers), imported task records (requiring `title`, trimming `title`, preserving valid `status`, defaulting omitted optional fields, ignoring `id` and extra fields, rejecting invalid types), and loaded store invariants (all Section 3 task rules/types, unique task `id` values, and `next_id` strictly greater than the maximum existing task `id`, or `>= 1` when `tasks` is empty). Produces clear error messages on `stderr` naming the invalid field or condition and never mutates stored data on validation failure.
- **Persistence & JSON import/export (`todo/storage.py`)**: Resolves the storage file from `TODO_DATA_FILE`, falling back to `data/tasks.json` when unset or empty. Treats a non-existent data file as an empty store (`{"next_id": 1, "tasks": []}`), creates parent directories/file only when saving the first task, writes updates immediately after mutations (`add`, `edit`, `complete`, `import`), validates the full store when loading an existing data file without altering it on failure, exports task lists to a target `PATH` without creating missing parent directories, and imports records partially while reporting rejected items and reasons to `stderr`. Detects missing import files and corrupt/invalid-format JSON files without altering existing data.
- **Application service (`todo/service.py`)**: Implements use cases for creating (`add`), editing (`edit`, enforcing error precedence: `id` format -> task existence -> presence of at least one edit option and field validation), completing (`complete`, enforcing `id` format -> task existence), listing (`list`), filtering (`--status`, `--priority`, `--due-by`), sorting (`id`, `priority` order `high`/`medium`/`low`, `due` nearest first with undated tasks last, `status` with `pending` before `completed`, ties broken by `id`), exporting (`export`, non-mutating), and importing (`import`) tasks.
- **CLI entry point (`todo/cli.py` and `todo/__main__.py`)**: Uses `argparse` strictly for CLI syntax (subcommands, flags, required options, argument counts -> exit code `2`), passing option and argument values as raw strings to `validation.py` (exit code `1` on invalid values). Formats table output (`-` for empty `DUE`, `No tasks.` when empty or when filters match no tasks), prints task `id` on `add`, brief confirmations on `edit`/`complete`, import counts on `stdout`, errors and import rejections on `stderr`, and returns exit codes `0`, `1`, or `2`.
- **Container & documentation (`Dockerfile`, `README.md`)**: Packages the CLI for Docker execution with `TODO_DATA_FILE` volume support and documents CLI usage, tests, and Docker commands.

## 2. Interfaces and Dependencies

### Interfaces
- **CLI interface (`python -m todo <subcommand> [options]`)**:
  - `add --title T [--description D] [--priority P] [--due YYYY-MM-DD]` -> prints only the created task `id` to `stdout`, exit code `0` (`--due none` is rejected).
  - `edit ID [--title ...] [--description ...] [--priority ...] [--due ...]` -> updates only provided fields (supporting exact lowercase `--due none` to clear due date; requires at least one field option) and prints a brief confirmation to `stdout`, exit code `0`.
  - `complete ID` -> marks task as `completed` and prints a brief confirmation (or notices if already `completed`) to `stdout`, exit code `0`.
  - `list [--status ...] [--priority ...] [--due-by YYYY-MM-DD] [--sort ...]` -> prints table (`ID`, `STATUS`, `PRIORITY`, `DUE`, `TITLE`, showing `-` when `due_date` is absent) or `No tasks.` (also when filters match nothing), exit code `0`.
  - `export PATH` -> non-mutating operation that writes JSON list of tasks to `PATH` without creating parent directories, exit code `0`.
  - `import PATH` -> validates each object in JSON list (only `title` required and trimmed; `status` preserved if valid; `id` and extra fields ignored; wrong JSON types rejected), assigns new IDs to valid items, writes rejected items/reasons to `stderr`, prints imported and rejected counts to `stdout`, exit code `0` (even when 0 records are imported).
- **Error and exit contract**:
  - Application errors (invalid field/option/filter/sort values, `edit` with no options, missing task ID printing `Error: task <id> does not exist`, missing import file, damaged/unreadable data or import file, invalid store invariants, or non-writable export path/missing parent directory): error message on `stderr` and exit code `1`.
  - CLI syntax errors (`argparse` syntax errors such as missing `--title`, unknown flags, unknown subcommands, or wrong argument count): usage message on `stderr` and exit code `2`.

### Dependencies
- **Python 3.12 standard library**: `argparse`, `dataclasses`, `datetime`, `json`, `os`, `pathlib`, `sys`, `typing`.
- **Test runner**: `pytest` for unit and CLI integration tests.
- **Containerization & docs**: `Dockerfile` and `README.md` (mandatory deliverables).
- **Out of scope**: No external web/database frameworks or background daemons (see Section 8 of `requirements.md`).

## 3. Ordered Implementation Steps

### Step 1: Domain model and field/record validation
- **Covers**: R2, R3, R6, R7, R11, R12 (field/record/store rules in Sections 3, 5, and 7).
- **Work**: Create `todo/models.py` and `todo/validation.py` with rules for `id` (positive integer), trimmed `title` length (1–100), `description` length (<= 500), `priority` (`low`, `medium`, `high`), `due_date` (`YYYY-MM-DD` real calendar date, or exact lowercase `none` on `edit --due` only), `status` (`pending`, `completed`), `sort` (`id`, `priority`, `due`, `status`), `--due-by`, import record validation (JSON object, `title` required/trimmed, `status` preserved, `id` and extra fields ignored, wrong JSON types rejected), and full store validation (`next_id`, `tasks`, unique IDs, `next_id > max(id)`).
- **Verification**: Unit tests in `pytest` covering valid/invalid values from Section 5 and acceptance cases A2, A3, and part of A10.

### Step 2: JSON storage, error handling, export, and partial import
- **Covers**: R9, R10, R11, R12.
- **Work**: Create `todo/storage.py` supporting `TODO_DATA_FILE` (falling back to `data/tasks.json` when unset or empty), treating a missing data file as `{"next_id": 1, "tasks": []}`, lazy creation of parent directories and file on first write, full store validation and non-modification on damaged data files, non-mutating export to `PATH` without creating parent directories, and partial import with per-item `stderr` error reporting and `stdout` summary counts.
- **Verification**: `pytest` tests using temporary paths/`TODO_DATA_FILE` verifying missing-file empty behavior, persistence across invocations (A8), export/import round-trip (A9), non-existent export parent directory failure, partial import with mixed valid/invalid records (A10), and damaged/non-JSON/invalid-invariant data and import files (A11).

### Step 3: Task operations, filtering, and sorting
- **Covers**: R1, R3, R4, R5, R6, R7, R8.
- **Work**: Create `todo/service.py` implementing task creation with monotonic non-reused IDs (`pending` default), partial edits (rejecting `edit` with no options; enforcing error order: `id` format -> task existence -> fields), idempotent completion (enforcing error order: `id` format -> task existence), combined `AND` filtering (`--status`, `--priority`, `--due-by` excluding tasks without due date), and sorting (`id`, `priority` order `high`/`medium`/`low`, `due` nearest first with undated tasks last, `status` with `pending` before `completed`, tie-breaking by `id`). Handle missing IDs with `Error: task <id> does not exist`.
- **Verification**: `pytest` tests covering A1, A4, A5, A6, and A7, plus `edit` error precedence, tie-breaking, and boundary cases.

### Step 4: CLI wiring and exit codes
- **Covers**: R1–R12 and CLI contract in Section 2.
- **Work**: Create `todo/cli.py` and `todo/__main__.py` using `argparse` strictly for CLI syntax (no `choices` or `type=int` rejecting values with code `2`), delegating all value validation to `validation.py` (exit code `1`), formatting table output (`ID`, `STATUS`, `PRIORITY`, `DUE` with `-` when absent, `TITLE`) or `No tasks.` (including empty filter results), printing `id` on `add` and brief confirmations on `edit`/`complete`, `stderr` error/rejection output, and exit codes `0`, `1`, and `2`.
- **Verification**: End-to-end `pytest` tests invoking `python -m todo` via subprocess, including A12 (`add` without `--title` exiting with code `2`) and invalid value cases exiting with code `1`.

### Step 5: Test suite review, Dockerfile, and README
- **Covers**: Test execution (`pytest`), mandatory `Dockerfile` and `README.md`, and Docker verification.
- **Work**: Create `Dockerfile` and update `README.md` (usage, `pytest`, Docker run with `TODO_DATA_FILE` volume). Verify full `pytest` suite passes cleanly and ensure file paths (`TODO_DATA_FILE` / `data/tasks.json`) work cleanly inside a container.
- **Verification**: Run `pytest`, smoke-check CLI commands from the project root, and verify Docker build/run.

### Step 6 (added later): Text search (extra requirement)
- **Covers**: R13 and acceptance example A13.
- **Work**: Add `list --search TEXT` on its own branch, `feature/search`. `validation.py` checks the text (an empty text is an error, exit code `1`), `service.py` keeps the tasks whose title or description contains it, ignoring case, combined with the other filters with AND, and `cli.py` adds the option. Done by hand after the agent's quota ran out (see `evidence/06-quota-limit.md` and `evidence/08-search.md`).
- **Verification**: New CLI test (164 tests in total), A13 run by hand and in Docker, released in `v1.1.0`.

## 4. SOLID Principles and Course Design Rationale

This CLI tool is small, so design choices stay lightweight and proportional to avoid over-engineering.

### Single Responsibility Principle (SRP)
- **Problem**: Putting argument parsing, validation, JSON file I/O, and task business rules in one module makes changes risky and tests hard to isolate.
- **Participants**: `cli.py` (CLI I/O and syntax parsing), `validation.py` (rules/validation), `storage.py` (JSON persistence/import/export), `service.py` (task workflows/filtering/sorting), `models.py` (data structures).
- **Benefit**: Each module has one clear reason to change and can be tested independently.
- **Simpler alternative**: A single `todo.py` script with helper functions. Acceptable for tiny scripts, but separating storage and validation keeps `service.py` and `pytest` tests much cleaner.

### Dependency Inversion Principle (DIP)
- **Problem**: If `service.py` hardcodes file paths or `json` calls directly, testing business logic or swapping storage implementations becomes coupled to disk details.
- **Participants**: `service.py` (high-level operations) and `storage.py` (low-level JSON persistence).
- **Benefit**: High-level task logic does not depend on low-level file-path mechanics, allowing `TODO_DATA_FILE` or temporary test stores to be passed cleanly.
- **Simpler alternative**: Direct module calls to `storage.py` with `TODO_DATA_FILE` environment lookup; avoids heavy abstract class hierarchies that are unnecessary here.

### Supporting Clean Code Practices from Class
- **Make Invalid States Impossible**: Validate inputs, dates, and loaded stores before acting or persisting so invalid priorities, malformed/non-calendar dates, blank titles, duplicate IDs, or inconsistent `next_id` values are rejected without corrupting state.
- **Avoid Side Effects in Queries/Sorting**: Keep filtering, sorting, and `export` free of store mutations, isolating data-file writes to explicit store mutations (`add`, `edit`, `complete`, `import`).
- **Keep It Simple Stupid (KISS) & Avoid Unnecessary Complexity**: Avoid design patterns such as abstract factories, event buses, or multi-layer ORM abstractions that add boilerplate without helping a single-user JSON CLI. If the agent introduces over-engineered patterns or duplicates validation/sorting logic, flag and simplify it during review.