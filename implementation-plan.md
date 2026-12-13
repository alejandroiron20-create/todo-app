# Implementation Plan: To-do list (command line)

This plan implements the specification in `requirements.md` using Python 3.12, `argparse`, local JSON persistence, and `pytest`, without modifying the requirements.

## 1. Responsibilities

- **Domain model (`todo/models.py`)**: Defines the `Task` entity (`id`, `title`, `description`, `priority`, `due_date`, `status`) and the persisted store structure (`next_id` and list of tasks)[cite: 4].
- **Validation (`todo/validation.py`)**: Validates and normalizes `title` (trimmed, 1–100 chars), `description` (optional, max 500 chars), `priority` (`low`, `medium`, `high`), `due_date` (optional or `none` on edit; valid calendar date in `YYYY-MM-DD` format), `status` (`pending`, `completed`), task `id` values, and imported/stored JSON data[cite: 4]. Produces clear error messages naming the invalid field or condition and never mutates stored data on validation failure[cite: 4].
- **Persistence & JSON import/export (`todo/storage.py`)**: Resolves the storage file from `TODO_DATA_FILE` or defaults to `data/tasks.json`[cite: 4]. Reads the store, creates parent directories/file when saving the first task, writes updates immediately after mutations, exports task lists to a target path, and imports records partially while reporting rejected items and reasons[cite: 4]. Detects missing/corrupt/invalid-format files without altering existing data[cite: 4].
- **Application service (`todo/service.py`)**: Implements use cases for creating (`add`), editing (`edit`), completing (`complete`), listing (`list`), filtering (`--status`, `--priority`, `--due-by`), sorting (`id`, `priority`, `due`, `status`), exporting (`export`), and importing (`import`) tasks[cite: 4].
- **CLI entry point (`todo/cli.py` and `todo/__main__.py`)**: Parses subcommands and options with `argparse`, formats table output or `No tasks.`, prints errors to standard error, and returns exit codes `0`, `1`, or `2`[cite: 4].

## 2. Interfaces and Dependencies

### Interfaces
- **CLI interface (`python -m todo <subcommand> [options]`)**:
  - `add --title T [--description D] [--priority P] [--due YYYY-MM-DD]` -> prints created task `id`, exit code `0`[cite: 4].
  - `edit ID [--title ...] [--description ...] [--priority ...] [--due ...]` -> updates only provided fields (supporting `--due none` to clear due date), exit code `0`[cite: 4].
  - `complete ID` -> marks task as `completed`, reports if already `completed`, exit code `0`[cite: 4].
  - `list [--status ...] [--priority ...] [--due-by YYYY-MM-DD] [--sort {id,priority,due,status}]` -> prints table (`ID`, `STATUS`, `PRIORITY`, `DUE`, `TITLE`) or `No tasks.`, exit code `0`[cite: 4].
  - `export PATH` -> writes JSON list of tasks to `PATH`, exit code `0`[cite: 4].
  - `import PATH` -> validates each item in JSON list, assigns new IDs to valid items, reports rejected items/reasons, prints imported and rejected counts, exit code `0`[cite: 4].
- **Error and exit contract**:
  - Application errors (invalid data, missing task ID, damaged/unreadable/non-writable file or invalid import JSON structure): error message on stderr and exit code `1`[cite: 4].
  - CLI usage errors (`argparse` errors such as missing `--title` or unknown flags): usage message on stderr and exit code `2`[cite: 4].

### Dependencies
- **Python 3.12 standard library**: `argparse`, `dataclasses`, `datetime`, `json`, `os`, `pathlib`, `sys`, `typing`.
- **Test runner**: `pytest` for unit and CLI integration tests[cite: 4].
- **Out of scope**: No external web/database frameworks or background daemons (see Section 8 of `requirements.md`)[cite: 4].

## 3. Ordered Implementation Steps

### Step 1: Domain model and field/record validation
- **Covers**: R2, R3, R11 (field/record rules in Section 3 and Section 5)[cite: 4].
- **Work**: Create `todo/models.py` and `todo/validation.py` with rules for trimmed `title` length (1–100), `description` length (<= 500), `priority` (`low`, `medium`, `high`), `due_date` (`YYYY-MM-DD` real calendar date or `none` on edit), `status`, and import record validation[cite: 4].
- **Verification**: Unit tests in `pytest` covering valid/invalid values from Section 5 and acceptance cases A2, A3, and part of A10[cite: 4].

### Step 2: JSON storage, error handling, export, and partial import
- **Covers**: R9, R10, R11, R12[cite: 4].
- **Work**: Create `todo/storage.py` supporting `TODO_DATA_FILE` and default `data/tasks.json`, lazy creation on first write, rejection/non-modification on damaged data files, export to `PATH`, and partial import with per-item error reporting and summary counts[cite: 4].
- **Verification**: `pytest` tests using temporary paths/`TODO_DATA_FILE` verifying persistence across invocations (A8), export/import round-trip (A9), partial import with mixed valid/invalid records (A10), and damaged/non-JSON files (A11)[cite: 4].

### Step 3: Task operations, filtering, and sorting
- **Covers**: R1, R3, R4, R5, R6, R7, R8[cite: 4].
- **Work**: Create `todo/service.py` implementing task creation with monotonic non-reused IDs (`pending` default), partial edits, idempotent completion message, combined `AND` filtering (`--status`, `--priority`, `--due-by` excluding tasks without due date), and sorting (`id`, `priority` order `high`/`medium`/`low`, `due` nearest first with undated tasks last, `status`, tie-breaking by `id`)[cite: 4]. Handle missing IDs with `Error: task ID does not exist`[cite: 4].
- **Verification**: `pytest` tests covering A1, A4, A5, A6, and A7, plus tie-breaking and boundary cases[cite: 4].

### Step 4: CLI wiring and exit codes
- **Covers**: R1–R12 and CLI contract in Section 2[cite: 4].
- **Work**: Create `todo/cli.py` and `todo/__main__.py` using `argparse` subcommands, table output (`ID`, `STATUS`, `PRIORITY`, `DUE`, `TITLE`) or `No tasks.`, stderr error output, and exit codes `0`, `1`, and `2`[cite: 4].
- **Verification**: End-to-end `pytest` tests invoking `python -m todo` via subprocess, including A12 (`add` without `--title` exiting with code `2`)[cite: 4].

### Step 5: Test suite review and Docker readiness
- **Covers**: Test execution (`pytest`) and preparation for packaging/verification in Docker[cite: 1, 4].
- **Work**: Verify full `pytest` suite passes cleanly and ensure file paths (`TODO_DATA_FILE` / `data/tasks.json`) work cleanly inside a container[cite: 4].
- **Verification**: Run `pytest` and smoke-check CLI commands from the project root.

## 4. SOLID Principles and Course Design Rationale

This CLI tool is small, so design choices stay lightweight and proportional to avoid over-engineering.

### Single Responsibility Principle (SRP)
- **Problem**: Putting argument parsing, validation, JSON file I/O, and task business rules in one module makes changes risky and tests hard to isolate[cite: 1, 5].
- **Participants**: `cli.py` (CLI I/O), `validation.py` (rules/validation), `storage.py` (JSON persistence/import/export), `service.py` (task workflows/filtering/sorting), `models.py` (data structures)[cite: 4, 5].
- **Benefit**: Each module has one clear reason to change and can be tested independently[cite: 1, 5].
- **Simpler alternative**: A single `todo.py` script with helper functions. Acceptable for tiny scripts, but separating storage and validation keeps `service.py` and `pytest` tests much cleaner[cite: 1].

### Dependency Inversion Principle (DIP)
- **Problem**: If `service.py` hardcodes file paths or `json` calls directly, testing business logic or swapping storage implementations becomes coupled to disk details[cite: 1, 5].
- **Participants**: `service.py` (high-level operations) and `storage.py` (low-level JSON persistence)[cite: 4, 5].
- **Benefit**: High-level task logic does not depend on low-level file-path mechanics, allowing `TODO_DATA_FILE` or temporary test stores to be passed cleanly[cite: 4, 5].
- **Simpler alternative**: Direct module calls to `storage.py` with `TODO_DATA_FILE` environment lookup; avoids heavy abstract class hierarchies that are unnecessary here[cite: 1].

### Supporting Clean Code Practices from Class
- **Make Invalid States Impossible**: Validate inputs and dates before persisting so invalid priorities, malformed/non-calendar dates, or blank titles are rejected without corrupting state[cite: 4, 5].
- **Avoid Side Effects in Queries/Sorting**: Keep filtering and sorting pure over task collections, isolating file writes to explicit mutations (`add`, `edit`, `complete`, `import`, `export`)[cite: 4, 5].
- **Keep It Simple Stupid (KISS) & Avoid Unnecessary Complexity**: Avoid design patterns such as abstract factories, event buses, or multi-layer ORM abstractions that add boilerplate without helping a single-user JSON CLI[cite: 1, 4, 5]. If the agent introduces over-engineered patterns or duplicates validation/sorting logic, flag and simplify it during review[cite: 1, 5].