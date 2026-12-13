"""Unit tests for the application service layer (Step 3)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from todo.service import (
    TaskNotFoundError,
    add_task,
    complete_task,
    edit_task,
    export_tasks,
    import_tasks,
    list_tasks,
)
from todo.storage import load_store
from todo.validation import ValidationError


def test_add_task_creates_pending_task_with_monotonic_ids(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"

    first = add_task(
        "  Hand in HPI report  ",
        priority="high",
        due_date="2026-12-31",
        data_file=data_file,
    )
    second = add_task("Buy notebook", description="A4", data_file=data_file)

    assert first.id == 1
    assert first.title == "Hand in HPI report"
    assert first.status == "pending"
    assert first.priority == "high"
    assert first.due_date == "2026-12-31"

    assert second.id == 2
    assert second.description == "A4"
    assert second.priority == "medium"
    assert second.due_date is None

    store = load_store(data_file)
    assert store.next_id == 3
    assert [t.id for t in store.tasks] == [1, 2]


@pytest.mark.parametrize(
    "kwargs,match_field",
    [
        ({"title": ""}, "title"),
        ({"title": "Test", "due_date": "2026-02-30"}, "due_date"),
        ({"title": "Test", "due_date": "none"}, "due_date"),
        ({"title": "Test", "priority": "urgent"}, "priority"),
        ({"title": "Test", "description": "x" * 501}, "description"),
    ],
)
def test_add_task_invalid_does_not_persist(
    tmp_path: Path, kwargs: dict[str, str], match_field: str
) -> None:
    data_file = tmp_path / "tasks.json"

    with pytest.raises(ValidationError, match=match_field):
        add_task(data_file=data_file, **kwargs)

    assert not data_file.exists()
    assert list_tasks(data_file=data_file) == []


def test_edit_task_partial_update_and_clear_due_date(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    add_task(
        "Hand in HPI report",
        description="Initial",
        priority="high",
        due_date="2026-12-31",
        data_file=data_file,
    )

    updated = edit_task("1", priority="low", data_file=data_file)
    assert updated.title == "Hand in HPI report"
    assert updated.description == "Initial"
    assert updated.priority == "low"
    assert updated.due_date == "2026-12-31"

    cleared = edit_task(1, due_date="none", data_file=data_file)
    assert cleared.due_date is None

    reloaded = list_tasks(data_file=data_file)
    assert len(reloaded) == 1
    assert reloaded[0].due_date is None
    assert reloaded[0].priority == "low"


def test_edit_task_error_precedence_and_atomicity(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    add_task("Original", priority="high", due_date="2026-12-31", data_file=data_file)

    # 1. Invalid id format beats missing id, no options, and invalid fields
    with pytest.raises(ValidationError, match="id"):
        edit_task("abc", priority="urgent", data_file=data_file)
    with pytest.raises(ValidationError, match="id"):
        edit_task("0", data_file=data_file)

    # 2. Non-existent id beats no options and invalid fields
    with pytest.raises(TaskNotFoundError, match=r"^Error: task 99 does not exist$"):
        edit_task("99", data_file=data_file)
    with pytest.raises(TaskNotFoundError, match=r"^Error: task 99 does not exist$"):
        edit_task("99", priority="urgent", data_file=data_file)

    # 3. Existing id with no options fails
    with pytest.raises(ValidationError, match="at least one"):
        edit_task("1", data_file=data_file)

    # 4. Existing id with uppercase None or invalid field fails without partial save
    with pytest.raises(ValidationError, match="due_date"):
        edit_task("1", title="Changed", due_date="None", data_file=data_file)
    with pytest.raises(ValidationError, match="priority"):
        edit_task("1", title="Changed", priority="urgent", data_file=data_file)

    persisted = list_tasks(data_file=data_file)[0]
    assert persisted.title == "Original"
    assert persisted.priority == "high"
    assert persisted.due_date == "2026-12-31"


def test_complete_task_idempotent_and_errors(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    add_task("Finish homework", data_file=data_file)

    first_res = complete_task("1", data_file=data_file)
    assert first_res.already_completed is False
    assert first_res.task.status == "completed"

    second_res = complete_task(1, data_file=data_file)
    assert second_res.already_completed is True
    assert second_res.task.status == "completed"

    with pytest.raises(ValidationError, match="id"):
        complete_task("abc", data_file=data_file)

    with pytest.raises(TaskNotFoundError, match=r"^Error: task 99 does not exist$"):
        complete_task("99", data_file=data_file)


def test_list_tasks_filtering_and_sorting_acceptance_a6(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    add_task("Task 1", priority="high", due_date=None, data_file=data_file)
    add_task("Task 2", priority="low", due_date="2026-01-10", data_file=data_file)
    add_task("Task 3", priority="high", due_date="2026-01-05", data_file=data_file)

    # A6: high priority sorted by due -> task 3 first, then task 1
    a6_result = list_tasks(priority="high", sort_by="due", data_file=data_file)
    assert [t.id for t in a6_result] == [3, 1]


def test_list_tasks_filters_combined_with_and_and_due_by(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    add_task("No date", priority="high", due_date=None, data_file=data_file)
    add_task("On cutoff", priority="high", due_date="2026-05-10", data_file=data_file)
    add_task("After cutoff", priority="high", due_date="2026-05-11", data_file=data_file)
    add_task("Done early", priority="high", due_date="2026-05-01", data_file=data_file)
    complete_task(4, data_file=data_file)

    filtered = list_tasks(
        status="pending",
        priority="high",
        due_by="2026-05-10",
        data_file=data_file,
    )
    assert [t.id for t in filtered] == [2]

    empty = list_tasks(status="completed", priority="low", data_file=data_file)
    assert empty == []


def test_list_tasks_sorting_orders_and_id_tie_breaking(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    add_task("T1", priority="low", due_date="2026-03-01", data_file=data_file)
    add_task("T2", priority="high", due_date=None, data_file=data_file)
    add_task("T3", priority="medium", due_date="2026-02-01", data_file=data_file)
    add_task("T4", priority="high", due_date="2026-02-01", data_file=data_file)
    add_task("T5", priority="medium", due_date=None, data_file=data_file)
    complete_task(1, data_file=data_file)
    complete_task(3, data_file=data_file)

    # Default sort: id
    assert [t.id for t in list_tasks(data_file=data_file)] == [1, 2, 3, 4, 5]

    # Priority sort: high (2, 4), medium (3, 5), low (1)
    assert [t.id for t in list_tasks(sort_by="priority", data_file=data_file)] == [
        2,
        4,
        3,
        5,
        1,
    ]

    # Due sort: 2026-02-01 (3, 4), 2026-03-01 (1), undated (2, 5)
    assert [t.id for t in list_tasks(sort_by="due", data_file=data_file)] == [
        3,
        4,
        1,
        2,
        5,
    ]

    # Status sort: pending (2, 4, 5) before completed (1, 3)
    assert [t.id for t in list_tasks(sort_by="status", data_file=data_file)] == [
        2,
        4,
        5,
        1,
        3,
    ]


@pytest.mark.parametrize(
    "kwargs,match_field",
    [
        ({"status": "done"}, "status"),
        ({"priority": "urgent"}, "priority"),
        ({"due_by": "2026-02-30"}, "due-by"),
        ({"sort_by": "title"}, "sort"),
    ],
)
def test_list_tasks_invalid_filter_or_sort_raises(
    tmp_path: Path, kwargs: dict[str, str], match_field: str
) -> None:
    data_file = tmp_path / "tasks.json"
    with pytest.raises(ValidationError, match=match_field):
        list_tasks(data_file=data_file, **kwargs)


def test_service_export_and_import_delegation(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    export_file = tmp_path / "backup.json"
    import_file = tmp_path / "import.json"

    add_task("Export me", priority="high", data_file=data_file)
    assert export_tasks(export_file, data_file=data_file) == 1

    import_file.write_text(
        json.dumps([{"title": "Imported"}, {"title": "Bad", "priority": "nope"}]),
        encoding="utf-8",
    )
    res = import_tasks(import_file, data_file=data_file)
    assert res.imported_count == 1
    assert res.rejected_count == 1
    assert [t.title for t in list_tasks(data_file=data_file)] == [
        "Export me",
        "Imported",
    ]
