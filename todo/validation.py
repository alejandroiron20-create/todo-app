"""Input, record, and store validation rules."""

from __future__ import annotations

from datetime import date
import re
from typing import Any

from todo.models import (
    DEFAULT_DESCRIPTION,
    DEFAULT_PRIORITY,
    DEFAULT_STATUS,
    MAX_DESCRIPTION_LENGTH,
    MAX_TITLE_LENGTH,
    Task,
    TaskStore,
    VALID_PRIORITIES,
    VALID_SORT_FIELDS,
    VALID_STATUSES,
)

_ASCII_INT_RE = re.compile(r"[0-9]+")
_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_REQUIRED_STORE_TASK_KEYS = frozenset(
    {"id", "title", "description", "priority", "due_date", "status"}
)


class ValidationError(ValueError):
    """Raised when task data, CLI option values, or stored data violate rules."""


def _is_strict_int(value: Any) -> bool:
    """Return True if value is an int and not a bool."""
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_choice(value: Any, allowed: tuple[str, ...], field_name: str) -> str:
    """Validate that value is a string belonging to an allowed set."""
    if not isinstance(value, str) or value not in allowed:
        options = ", ".join(allowed)
        raise ValidationError(f"Invalid {field_name}: must be one of {options}")
    return value


def _validate_calendar_date(value: Any, field_name: str) -> str:
    """Validate an exact YYYY-MM-DD real calendar date string."""
    if not isinstance(value, str) or not _DATE_RE.fullmatch(value):
        raise ValidationError(f"Invalid {field_name}: must be in YYYY-MM-DD format")
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ValidationError(
            f"Invalid {field_name}: '{value}' is not a valid calendar date"
        ) from exc
    return value


def validate_id(value: Any) -> int:
    """Validate a positive integer task id from CLI string or integer input."""
    if _is_strict_int(value):
        parsed = value
    elif isinstance(value, str) and _ASCII_INT_RE.fullmatch(value):
        parsed = int(value)
    else:
        raise ValidationError("Invalid id: must be a positive integer")

    if parsed <= 0:
        raise ValidationError("Invalid id: must be a positive integer")
    return parsed


def validate_title(value: Any) -> str:
    """Trim and validate a task title (1 to 100 characters)."""
    if not isinstance(value, str):
        raise ValidationError("Invalid title: must be a string")
    trimmed = value.strip()
    if not trimmed:
        raise ValidationError("Invalid title: title is required")
    if len(trimmed) > MAX_TITLE_LENGTH:
        raise ValidationError(
            f"Invalid title: must be at most {MAX_TITLE_LENGTH} characters"
        )
    return trimmed


def validate_description(value: Any) -> str:
    """Validate an optional task description (at most 500 characters)."""
    if not isinstance(value, str):
        raise ValidationError("Invalid description: must be a string")
    if len(value) > MAX_DESCRIPTION_LENGTH:
        raise ValidationError(
            f"Invalid description: must be at most {MAX_DESCRIPTION_LENGTH} characters"
        )
    return value


def validate_priority(value: Any) -> str:
    """Validate task priority ('low', 'medium', or 'high')."""
    return _validate_choice(value, VALID_PRIORITIES, "priority")


def validate_status(value: Any) -> str:
    """Validate task status ('pending' or 'completed')."""
    return _validate_choice(value, VALID_STATUSES, "status")


def validate_sort(value: Any) -> str:
    """Validate list --sort field ('id', 'priority', 'due', or 'status')."""
    return _validate_choice(value, VALID_SORT_FIELDS, "sort")


def validate_due_date(value: Any, *, allow_none_keyword: bool = False) -> str | None:
    """Validate a due_date (YYYY-MM-DD, None/null, or lowercase 'none' on edit)."""
    if value is None:
        return None
    if allow_none_keyword and value == "none":
        return None
    return _validate_calendar_date(value, "due_date")


def validate_due_by(value: Any) -> str:
    """Validate list --due-by date in YYYY-MM-DD format."""
    return _validate_calendar_date(value, "due-by")


def validate_import_record(record: Any) -> dict[str, Any]:
    """Validate and normalize a single task object from an import JSON list."""
    if not isinstance(record, dict):
        raise ValidationError("Invalid record: must be a JSON object")
    if "title" not in record:
        raise ValidationError("Invalid title: title is required")

    title = validate_title(record["title"])
    description = (
        validate_description(record["description"])
        if "description" in record
        else DEFAULT_DESCRIPTION
    )
    priority = (
        validate_priority(record["priority"])
        if "priority" in record
        else DEFAULT_PRIORITY
    )
    due_date = (
        validate_due_date(record["due_date"], allow_none_keyword=False)
        if "due_date" in record
        else None
    )
    status = (
        validate_status(record["status"]) if "status" in record else DEFAULT_STATUS
    )

    return {
        "title": title,
        "description": description,
        "priority": priority,
        "due_date": due_date,
        "status": status,
    }


def validate_stored_task(record: Any) -> Task:
    """Validate a persisted task object against all Section 3 rules."""
    if not isinstance(record, dict):
        raise ValidationError("Invalid stored task: must be a JSON object")

    missing = _REQUIRED_STORE_TASK_KEYS - record.keys()
    if missing:
        missing_list = ", ".join(sorted(missing))
        raise ValidationError(
            f"Invalid stored task: missing required field(s): {missing_list}"
        )

    raw_id = record["id"]
    if not _is_strict_int(raw_id) or raw_id <= 0:
        raise ValidationError("Invalid id: stored task id must be a positive integer")

    return Task(
        id=raw_id,
        title=validate_title(record["title"]),
        description=validate_description(record["description"]),
        priority=validate_priority(record["priority"]),
        due_date=validate_due_date(record["due_date"], allow_none_keyword=False),
        status=validate_status(record["status"]),
    )


def validate_store(data: Any) -> TaskStore:
    """Validate the persisted JSON store object and its invariants."""
    if not isinstance(data, dict):
        raise ValidationError("Invalid store: root JSON value must be an object")

    if "next_id" not in data or "tasks" not in data:
        raise ValidationError(
            "Invalid store: must contain 'next_id' and 'tasks' fields"
        )

    next_id = data["next_id"]
    if not _is_strict_int(next_id) or next_id < 1:
        raise ValidationError(
            "Invalid store: 'next_id' must be a positive integer"
        )

    raw_tasks = data["tasks"]
    if not isinstance(raw_tasks, list):
        raise ValidationError("Invalid store: 'tasks' must be a list")

    tasks: list[Task] = []
    seen_ids: set[int] = set()
    for item in raw_tasks:
        task = validate_stored_task(item)
        if task.id in seen_ids:
            raise ValidationError(f"Invalid store: duplicate task id {task.id}")
        seen_ids.add(task.id)
        tasks.append(task)

    if tasks:
        max_id = max(seen_ids)
        if next_id <= max_id:
            raise ValidationError(
                f"Invalid store: next_id ({next_id}) must be greater than max task id ({max_id})"
            )

    return TaskStore(next_id=next_id, tasks=tasks)


def validate_search(value):
    """Return the trimmed search text or raise if it is empty."""
    text = value.strip()
    if not text:
        raise ValidationError("Invalid search: search text cannot be empty")
    return text
