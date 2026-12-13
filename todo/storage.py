"""Local JSON persistence, export, and partial import operations."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
import json
import os
from pathlib import Path
import tempfile
from typing import Any

from todo.models import Task, TaskStore
from todo.validation import ValidationError, validate_import_record, validate_store

DEFAULT_DATA_FILE = Path("data/tasks.json")
TODO_DATA_FILE_ENV = "TODO_DATA_FILE"


class StorageError(Exception):
    """Raised when reading, writing, importing, or exporting files fails."""


@dataclass(frozen=True)
class ImportErrorItem:
    """Represents a single rejected record during JSON import."""

    index: int
    reason: str

    def format_message(self) -> str:
        """Return a human-readable description of the rejected record."""
        return f"Record {self.index}: {self.reason}"


@dataclass(frozen=True)
class ImportResult:
    """Summary of a partial JSON import operation."""

    imported_count: int
    rejected_count: int
    errors: list[ImportErrorItem]


def resolve_data_file(data_file: str | Path | None = None) -> Path:
    """Resolve the data file path from argument, TODO_DATA_FILE, or default."""
    if isinstance(data_file, Path):
        return data_file

    raw_path = (
        data_file
        if data_file is not None
        else os.environ.get(TODO_DATA_FILE_ENV, "")
    )
    cleaned = raw_path.strip()
    return Path(cleaned) if cleaned else DEFAULT_DATA_FILE


def _is_same_path(first: Path, second: Path) -> bool:
    """Return True if two paths resolve to the same filesystem location."""
    try:
        return first.resolve() == second.resolve()
    except OSError:
        return os.path.normcase(os.path.abspath(first)) == os.path.normcase(
            os.path.abspath(second)
        )


def _read_json_file(path: Path, label: str, *, missing_is_error: bool) -> Any:
    """Read and decode a JSON file, raising StorageError on invalid state."""
    if not path.exists():
        if missing_is_error:
            raise StorageError(f"{label} does not exist: '{path}'")
        return None
    if path.is_dir():
        raise StorageError(f"Invalid {label.lower()} '{path}': path is a directory")

    try:
        raw_text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise StorageError(f"Cannot read {label.lower()} '{path}': {exc}") from exc

    try:
        return json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise StorageError(
            f"Invalid {label.lower()} '{path}': not valid JSON"
        ) from exc


def _write_json_atomic(path: Path, payload: Any) -> None:
    """Atomically write JSON payload to path without leaving partial files."""
    serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temp_path = Path(handle.name)
            handle.write(serialized)
        os.replace(temp_path, path)
    except OSError as exc:
        if temp_path is not None and temp_path.exists():
            try:
                temp_path.unlink()
            except OSError:
                pass
        raise StorageError(f"Cannot write file '{path}': {exc}") from exc


def load_store(data_file: str | Path | None = None) -> TaskStore:
    """Load and validate the persisted TaskStore, returning empty if missing."""
    path = resolve_data_file(data_file)
    raw_data = _read_json_file(path, "Data file", missing_is_error=False)
    if raw_data is None:
        return TaskStore()

    try:
        return validate_store(raw_data)
    except ValidationError as exc:
        raise StorageError(f"Invalid data file '{path}': {exc}") from exc


def save_store(store: TaskStore, data_file: str | Path | None = None) -> Path:
    """Persist the TaskStore to disk, creating parent directories if needed."""
    path = resolve_data_file(data_file)
    if path.exists() and path.is_dir():
        raise StorageError(f"Cannot write data file '{path}': path is a directory")

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise StorageError(
            f"Cannot create directory for data file '{path}': {exc}"
        ) from exc

    _write_json_atomic(path, store.to_dict())
    return path


def save_export(
    export_path: str | Path,
    tasks: Sequence[Task],
    data_file: str | Path | None = None,
) -> Path:
    """Write tasks as a JSON list to export_path without creating directories."""
    target = Path(export_path)
    if _is_same_path(target, resolve_data_file(data_file)):
        raise StorageError(
            f"Cannot export to '{target}': cannot overwrite the data file"
        )
    if not target.parent.is_dir():
        raise StorageError(
            f"Cannot export to '{target}': parent directory does not exist"
        )
    if target.exists() and target.is_dir():
        raise StorageError(f"Cannot export to '{target}': path is a directory")

    _write_json_atomic(target, [task.to_dict() for task in tasks])
    return target


def export_tasks(
    export_path: str | Path, data_file: str | Path | None = None
) -> int:
    """Export all stored tasks to export_path without mutating the data store."""
    store = load_store(data_file)
    save_export(export_path, store.tasks, data_file=data_file)
    return len(store.tasks)


def import_tasks(
    import_path: str | Path, data_file: str | Path | None = None
) -> ImportResult:
    """Partially import tasks from a JSON list file into the task store."""
    src = Path(import_path)
    raw_items = _read_json_file(src, "Import file", missing_is_error=True)
    if not isinstance(raw_items, list):
        raise StorageError(
            f"Invalid import file '{src}': expected a JSON list of tasks"
        )

    store = load_store(data_file)
    imported_count = 0
    errors: list[ImportErrorItem] = []

    for index, raw_item in enumerate(raw_items, start=1):
        try:
            normalized = validate_import_record(raw_item)
        except ValidationError as exc:
            errors.append(ImportErrorItem(index=index, reason=str(exc)))
            continue

        task = Task(
            id=store.next_id,
            title=normalized["title"],
            description=normalized["description"],
            priority=normalized["priority"],
            due_date=normalized["due_date"],
            status=normalized["status"],
        )
        store.tasks.append(task)
        store.next_id += 1
        imported_count += 1

    if imported_count > 0:
        save_store(store, data_file)

    return ImportResult(
        imported_count=imported_count,
        rejected_count=len(errors),
        errors=errors,
    )
