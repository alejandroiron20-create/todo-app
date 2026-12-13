"""Unit tests for domain models and validation rules (Step 1)."""

from __future__ import annotations

import pytest

from todo.models import Task, TaskStore
from todo.validation import (
    ValidationError,
    validate_description,
    validate_due_by,
    validate_due_date,
    validate_id,
    validate_import_record,
    validate_priority,
    validate_sort,
    validate_status,
    validate_store,
    validate_title,
)


def test_task_and_store_serialization() -> None:
    task = Task(id=1, title="Read paper")
    assert task.description == ""
    assert task.priority == "medium"
    assert task.due_date is None
    assert task.status == "pending"
    assert task.to_dict() == {
        "id": 1,
        "title": "Read paper",
        "description": "",
        "priority": "medium",
        "due_date": None,
        "status": "pending",
    }

    store = TaskStore(next_id=2, tasks=[task])
    assert store.to_dict() == {
        "next_id": 2,
        "tasks": [task.to_dict()],
    }


def test_default_empty_store_serialization() -> None:
    store = TaskStore()
    assert store.to_dict() == {"next_id": 1, "tasks": []}


@pytest.mark.parametrize("raw_id,expected", [(1, 1), ("1", 1), ("42", 42)])
def test_validate_id_valid(raw_id: object, expected: int) -> None:
    assert validate_id(raw_id) == expected


@pytest.mark.parametrize(
    "raw_id",
    ["abc", "0", "-1", 0, -1, 1.5, True, False, "", " 1 ", "1_0", None],
)
def test_validate_id_invalid(raw_id: object) -> None:
    with pytest.raises(ValidationError, match="id"):
        validate_id(raw_id)


def test_validate_title_valid() -> None:
    assert validate_title("Hand in HPI report") == "Hand in HPI report"
    assert validate_title("  Study for exam  ") == "Study for exam"
    assert validate_title("a" * 100) == "a" * 100
    assert validate_title("  " + ("b" * 100) + "  ") == "b" * 100


@pytest.mark.parametrize("raw_title", ["", "   ", "a" * 101, 123, None, True])
def test_validate_title_invalid(raw_title: object) -> None:
    with pytest.raises(ValidationError, match="title"):
        validate_title(raw_title)


def test_validate_title_empty_mentions_required() -> None:
    with pytest.raises(ValidationError, match="title is required"):
        validate_title("")


def test_validate_description_valid() -> None:
    assert validate_description("") == ""
    assert validate_description("  keep spaces  ") == "  keep spaces  "
    assert validate_description("d" * 500) == "d" * 500


@pytest.mark.parametrize("raw_desc", ["d" * 501, None, 123, True])
def test_validate_description_invalid(raw_desc: object) -> None:
    with pytest.raises(ValidationError, match="description"):
        validate_description(raw_desc)


@pytest.mark.parametrize("priority", ["low", "medium", "high"])
def test_validate_priority_valid(priority: str) -> None:
    assert validate_priority(priority) == priority


@pytest.mark.parametrize("priority", ["urgent", "HIGH", "3", "", None, 3, True])
def test_validate_priority_invalid(priority: object) -> None:
    with pytest.raises(ValidationError, match="priority"):
        validate_priority(priority)


@pytest.mark.parametrize("status", ["pending", "completed"])
def test_validate_status_valid(status: str) -> None:
    assert validate_status(status) == status


@pytest.mark.parametrize("status", ["done", "PENDING", "", None, 1, False])
def test_validate_status_invalid(status: object) -> None:
    with pytest.raises(ValidationError, match="status"):
        validate_status(status)


@pytest.mark.parametrize("sort_field", ["id", "priority", "due", "status"])
def test_validate_sort_valid(sort_field: str) -> None:
    assert validate_sort(sort_field) == sort_field


@pytest.mark.parametrize("sort_field", ["title", "PRIORITY", "", None, 1])
def test_validate_sort_invalid(sort_field: object) -> None:
    with pytest.raises(ValidationError, match="sort"):
        validate_sort(sort_field)


@pytest.mark.parametrize(
    "due_value,expected",
    [
        ("2026-12-31", "2026-12-31"),
        ("2024-02-29", "2024-02-29"),
        ("2020-01-01", "2020-01-01"),
        (None, None),
    ],
)
def test_validate_due_date_valid(due_value: str | None, expected: str | None) -> None:
    assert validate_due_date(due_value) == expected


def test_validate_due_date_none_keyword_only_on_edit() -> None:
    assert validate_due_date("none", allow_none_keyword=True) is None
    with pytest.raises(ValidationError, match="due_date"):
        validate_due_date("none", allow_none_keyword=False)
    for bad_case in ("None", "NONE"):
        with pytest.raises(ValidationError, match="due_date"):
            validate_due_date(bad_case, allow_none_keyword=True)


@pytest.mark.parametrize(
    "due_value",
    [
        "2026-31-12",
        "2026-02-30",
        "2025-02-29",
        "31/12/2026",
        "tomorrow",
        "2026-1-5",
        "",
        123,
        True,
    ],
)
def test_validate_due_date_invalid(due_value: object) -> None:
    with pytest.raises(ValidationError, match="due_date"):
        validate_due_date(due_value)


def test_validate_due_by() -> None:
    assert validate_due_by("2026-12-31") == "2026-12-31"
    for bad in ("none", None, "2026-02-30", "31/12/2026", 123):
        with pytest.raises(ValidationError, match="due-by"):
            validate_due_by(bad)


def test_validate_import_record_minimal_and_defaults() -> None:
    result = validate_import_record({"title": "  Study for exam  "})
    assert result == {
        "title": "Study for exam",
        "description": "",
        "priority": "medium",
        "due_date": None,
        "status": "pending",
    }


def test_validate_import_record_preserves_status_and_ignores_id_and_extra() -> None:
    result = validate_import_record(
        {
            "id": 999,
            "title": "Submit lab",
            "description": "Upload PDF",
            "priority": "high",
            "due_date": "2026-12-31",
            "status": "completed",
            "extra_field": "should be ignored",
        }
    )
    assert result == {
        "title": "Submit lab",
        "description": "Upload PDF",
        "priority": "high",
        "due_date": "2026-12-31",
        "status": "completed",
    }


@pytest.mark.parametrize(
    "record,match_field",
    [
        ("not an object", "record"),
        ([], "record"),
        (None, "record"),
        ({}, "title"),
        ({"title": "   "}, "title"),
        ({"title": 123}, "title"),
        ({"title": "Ok", "description": None}, "description"),
        ({"title": "Ok", "description": 42}, "description"),
        ({"title": "Ok", "priority": "urgent"}, "priority"),
        ({"title": "Ok", "priority": 3}, "priority"),
        ({"title": "Ok", "due_date": "2026-02-30"}, "due_date"),
        ({"title": "Ok", "due_date": "none"}, "due_date"),
        ({"title": "Ok", "due_date": 20261231}, "due_date"),
        ({"title": "Ok", "status": "done"}, "status"),
        ({"title": "Ok", "status": True}, "status"),
    ],
)
def test_validate_import_record_invalid(record: object, match_field: str) -> None:
    with pytest.raises(ValidationError, match=match_field):
        validate_import_record(record)


def test_validate_store_valid() -> None:
    empty_store = validate_store({"next_id": 1, "tasks": []})
    assert empty_store == TaskStore(next_id=1, tasks=[])

    populated = validate_store(
        {
            "next_id": 4,
            "tasks": [
                {
                    "id": 1,
                    "title": "Task 1",
                    "description": "",
                    "priority": "high",
                    "due_date": None,
                    "status": "pending",
                },
                {
                    "id": 3,
                    "title": "Task 3",
                    "description": "Done",
                    "priority": "low",
                    "due_date": "2026-12-31",
                    "status": "completed",
                },
            ],
        }
    )
    assert populated.next_id == 4
    assert [t.id for t in populated.tasks] == [1, 3]


@pytest.mark.parametrize(
    "payload",
    [
        [],
        "not an object",
        {},
        {"next_id": 1},
        {"tasks": []},
        {"next_id": 0, "tasks": []},
        {"next_id": True, "tasks": []},
        {"next_id": "1", "tasks": []},
        {"next_id": 1, "tasks": {}},
        {"next_id": 2, "tasks": ["not a task"]},
        {
            "next_id": 2,
            "tasks": [{"id": 1, "title": "Missing fields"}],
        },
        {
            "next_id": 2,
            "tasks": [
                {
                    "id": "1",
                    "title": "String id",
                    "description": "",
                    "priority": "medium",
                    "due_date": None,
                    "status": "pending",
                }
            ],
        },
        {
            "next_id": 2,
            "tasks": [
                {
                    "id": True,
                    "title": "Bool id",
                    "description": "",
                    "priority": "medium",
                    "due_date": None,
                    "status": "pending",
                }
            ],
        },
        {
            "next_id": 2,
            "tasks": [
                {
                    "id": 1,
                    "title": "Invalid priority",
                    "description": "",
                    "priority": "urgent",
                    "due_date": None,
                    "status": "pending",
                }
            ],
        },
        {
            "next_id": 5,
            "tasks": [
                {
                    "id": 2,
                    "title": "Dup A",
                    "description": "",
                    "priority": "low",
                    "due_date": None,
                    "status": "pending",
                },
                {
                    "id": 2,
                    "title": "Dup B",
                    "description": "",
                    "priority": "low",
                    "due_date": None,
                    "status": "pending",
                },
            ],
        },
        {
            "next_id": 3,
            "tasks": [
                {
                    "id": 3,
                    "title": "next_id equal to max id",
                    "description": "",
                    "priority": "low",
                    "due_date": None,
                    "status": "pending",
                }
            ],
        },
        {
            "next_id": 2,
            "tasks": [
                {
                    "id": 3,
                    "title": "next_id below max id",
                    "description": "",
                    "priority": "low",
                    "due_date": None,
                    "status": "pending",
                }
            ],
        },
    ],
)
def test_validate_store_invalid(payload: object) -> None:
    with pytest.raises(ValidationError):
        validate_store(payload)
