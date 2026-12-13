"""Application service layer for task operations, filtering, and sorting."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from todo.models import (
    DEFAULT_DESCRIPTION,
    DEFAULT_PRIORITY,
    DEFAULT_SORT,
    Task,
)
from todo.storage import (
    ImportResult,
    export_tasks as storage_export_tasks,
    import_tasks as storage_import_tasks,
    load_store,
    save_store,
)
from todo.validation import (
    ValidationError,
    validate_description,
    validate_due_by,
    validate_due_date,
    validate_id,
    validate_priority,
    validate_search,
    validate_sort,
    validate_status,
    validate_title,
)

_PRIORITY_RANK: dict[str, int] = {"high": 0, "medium": 1, "low": 2}
_STATUS_RANK: dict[str, int] = {"pending": 0, "completed": 1}

_SORT_KEY_FUNCS: dict[str, Callable[[Task], tuple[Any, ...]]] = {
    "id": lambda task: (task.id,),
    "priority": lambda task: (_PRIORITY_RANK[task.priority], task.id),
    "due": lambda task: (task.due_date is None, task.due_date or "", task.id),
    "status": lambda task: (_STATUS_RANK[task.status], task.id),
}


class TaskNotFoundError(LookupError):
    """Raised when a requested task id does not exist in the store."""

    def __init__(self, task_id: int) -> None:
        self.task_id = task_id
        super().__init__(f"Error: task {task_id} does not exist")


@dataclass(frozen=True)
class CompleteResult:
    """Result of completing a task."""

    task: Task
    already_completed: bool


def _find_task_by_id(tasks: Sequence[Task], task_id: int) -> Task:
    """Return the task matching task_id or raise TaskNotFoundError."""
    for task in tasks:
        if task.id == task_id:
            return task
    raise TaskNotFoundError(task_id)


def filter_tasks(
    tasks: Sequence[Task],
    *,
    status: str | None = None,
    priority: str | None = None,
    due_by: str | None = None,
    search: str | None = None,
) -> list[Task]:
    """Return tasks matching all provided filter criteria (combined with AND)."""
    needle = search.casefold() if search is not None else None
    return [
        task
        for task in tasks
        if (status is None or task.status == status)
        and (priority is None or task.priority == priority)
        and (
            due_by is None
            or (task.due_date is not None and task.due_date <= due_by)
        )
        and (
            needle is None
            or needle in task.title.casefold()
            or needle in task.description.casefold()
        )
    ]


def sort_tasks(tasks: Sequence[Task], sort_by: str = DEFAULT_SORT) -> list[Task]:
    """Return a sorted copy of tasks according to the validated sort criterion."""
    key_fn = _SORT_KEY_FUNCS[sort_by]
    return sorted(tasks, key=key_fn)


def add_task(
    title: Any,
    *,
    description: Any = None,
    priority: Any = None,
    due_date: Any = None,
    data_file: str | Path | None = None,
) -> Task:
    """Validate inputs, create a new pending task with a unique id, and save."""
    validated_title = validate_title(title)
    validated_description = (
        validate_description(description)
        if description is not None
        else DEFAULT_DESCRIPTION
    )
    validated_priority = (
        validate_priority(priority) if priority is not None else DEFAULT_PRIORITY
    )
    validated_due_date = (
        validate_due_date(due_date, allow_none_keyword=False)
        if due_date is not None
        else None
    )

    store = load_store(data_file)
    task = Task(
        id=store.next_id,
        title=validated_title,
        description=validated_description,
        priority=validated_priority,
        due_date=validated_due_date,
    )
    store.tasks.append(task)
    store.next_id += 1
    save_store(store, data_file)
    return task


def edit_task(
    task_id: Any,
    *,
    title: Any = None,
    description: Any = None,
    priority: Any = None,
    due_date: Any = None,
    data_file: str | Path | None = None,
) -> Task:
    """Update provided fields on an existing task in strict error order."""
    parsed_id = validate_id(task_id)
    store = load_store(data_file)
    task = _find_task_by_id(store.tasks, parsed_id)

    if (
        title is None
        and description is None
        and priority is None
        and due_date is None
    ):
        raise ValidationError(
            "Invalid edit: at least one field option must be provided"
        )

    updates: dict[str, Any] = {}
    if title is not None:
        updates["title"] = validate_title(title)
    if description is not None:
        updates["description"] = validate_description(description)
    if priority is not None:
        updates["priority"] = validate_priority(priority)
    if due_date is not None:
        updates["due_date"] = validate_due_date(due_date, allow_none_keyword=True)

    for field_name, new_value in updates.items():
        setattr(task, field_name, new_value)

    save_store(store, data_file)
    return task


def complete_task(
    task_id: Any, *, data_file: str | Path | None = None
) -> CompleteResult:
    """Mark a task as completed in strict error order (id format -> existence)."""
    parsed_id = validate_id(task_id)
    store = load_store(data_file)
    task = _find_task_by_id(store.tasks, parsed_id)

    if task.status == "completed":
        return CompleteResult(task=task, already_completed=True)

    task.status = "completed"
    save_store(store, data_file)
    return CompleteResult(task=task, already_completed=False)


def list_tasks(
    *,
    status: Any = None,
    priority: Any = None,
    due_by: Any = None,
    sort_by: Any = None,
    search: Any = None,
    data_file: str | Path | None = None,
) -> list[Task]:
    """Load, filter, and sort tasks without mutating stored data."""
    validated_status = validate_status(status) if status is not None else None
    validated_priority = (
        validate_priority(priority) if priority is not None else None
    )
    validated_due_by = validate_due_by(due_by) if due_by is not None else None
    validated_search = validate_search(search) if search is not None else None
    validated_sort = (
        validate_sort(sort_by) if sort_by is not None else DEFAULT_SORT
    )

    store = load_store(data_file)
    filtered = filter_tasks(
        store.tasks,
        status=validated_status,
        priority=validated_priority,
        due_by=validated_due_by,
        search=validated_search,
    )
    return sort_tasks(filtered, validated_sort)


def export_tasks(
    export_path: str | Path, *, data_file: str | Path | None = None
) -> int:
    """Export all tasks to a JSON list file without mutating the store."""
    return storage_export_tasks(export_path, data_file=data_file)


def import_tasks(
    import_path: str | Path, *, data_file: str | Path | None = None
) -> ImportResult:
    """Import tasks partially from a JSON list file into the store."""
    return storage_import_tasks(import_path, data_file=data_file)
