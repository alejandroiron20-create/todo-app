"""Domain models and constants for the to-do application."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

VALID_PRIORITIES: tuple[str, ...] = ("low", "medium", "high")
VALID_STATUSES: tuple[str, ...] = ("pending", "completed")
VALID_SORT_FIELDS: tuple[str, ...] = ("id", "priority", "due", "status")

DEFAULT_DESCRIPTION: str = ""
DEFAULT_PRIORITY: str = "medium"
DEFAULT_STATUS: str = "pending"
DEFAULT_SORT: str = "id"

MAX_TITLE_LENGTH: int = 100
MAX_DESCRIPTION_LENGTH: int = 500


@dataclass
class Task:
    """Represents a single to-do task."""

    id: int
    title: str
    description: str = DEFAULT_DESCRIPTION
    priority: str = DEFAULT_PRIORITY
    due_date: str | None = None
    status: str = DEFAULT_STATUS

    def to_dict(self) -> dict[str, Any]:
        """Serialize the task to a JSON-compatible dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority,
            "due_date": self.due_date,
            "status": self.status,
        }


@dataclass
class TaskStore:
    """Represents the persisted collection of tasks and next ID counter."""

    next_id: int = 1
    tasks: list[Task] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Serialize the task store to the persisted JSON object structure."""
        return {
            "next_id": self.next_id,
            "tasks": [task.to_dict() for task in self.tasks],
        }
