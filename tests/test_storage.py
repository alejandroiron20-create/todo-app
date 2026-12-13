"""Unit tests for JSON storage, export, and partial import (Step 2)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from todo.models import Task, TaskStore
from todo.storage import (
    DEFAULT_DATA_FILE,
    StorageError,
    export_tasks,
    import_tasks,
    load_store,
    resolve_data_file,
    save_store,
)


def test_resolve_data_file_defaults_when_unset_or_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("TODO_DATA_FILE", raising=False)
    assert resolve_data_file() == DEFAULT_DATA_FILE

    monkeypatch.setenv("TODO_DATA_FILE", "")
    assert resolve_data_file() == DEFAULT_DATA_FILE

    monkeypatch.setenv("TODO_DATA_FILE", "   ")
    assert resolve_data_file() == DEFAULT_DATA_FILE

    monkeypatch.setenv("TODO_DATA_FILE", "custom/tasks.json")
    assert resolve_data_file() == Path("custom/tasks.json")


def test_load_store_missing_file_returns_empty_without_creating_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_file = tmp_path / "nested" / "tasks.json"
    monkeypatch.setenv("TODO_DATA_FILE", str(data_file))

    store = load_store()

    assert store == TaskStore(next_id=1, tasks=[])
    assert not data_file.exists()
    assert not data_file.parent.exists()


def test_save_store_creates_parents_and_persists_across_loads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_file = tmp_path / "nested" / "dir" / "tasks.json"
    monkeypatch.setenv("TODO_DATA_FILE", str(data_file))

    store = TaskStore(
        next_id=3,
        tasks=[
            Task(id=1, title="First", priority="high", due_date="2026-12-31"),
            Task(
                id=2,
                title="Second",
                description="Details",
                priority="low",
                due_date=None,
                status="completed",
            ),
        ],
    )
    saved_path = save_store(store)

    assert saved_path == data_file
    assert data_file.is_file()

    reloaded = load_store()
    assert reloaded == store


@pytest.mark.parametrize(
    "raw_content",
    [
        "not json at all",
        "",
        json.dumps([1, 2, 3]),
        json.dumps({"next_id": 1}),
        json.dumps(
            {
                "next_id": 1,
                "tasks": [
                    {
                        "id": 1,
                        "title": "Bad next_id",
                        "description": "",
                        "priority": "medium",
                        "due_date": None,
                        "status": "pending",
                    }
                ],
            }
        ),
        json.dumps(
            {
                "next_id": 5,
                "tasks": [
                    {
                        "id": 1,
                        "title": "Dup 1",
                        "description": "",
                        "priority": "medium",
                        "due_date": None,
                        "status": "pending",
                    },
                    {
                        "id": 1,
                        "title": "Dup 2",
                        "description": "",
                        "priority": "medium",
                        "due_date": None,
                        "status": "pending",
                    },
                ],
            }
        ),
    ],
)
def test_load_store_damaged_file_raises_and_leaves_file_unmodified(
    tmp_path: Path, raw_content: str
) -> None:
    data_file = tmp_path / "tasks.json"
    data_file.write_text(raw_content, encoding="utf-8")

    with pytest.raises(StorageError):
        load_store(data_file)

    assert data_file.read_text(encoding="utf-8") == raw_content


def test_load_store_directory_raises_storage_error(tmp_path: Path) -> None:
    with pytest.raises(StorageError):
        load_store(tmp_path)


def test_export_writes_json_list_without_mutating_or_creating_data_file(
    tmp_path: Path,
) -> None:
    data_file = tmp_path / "data" / "tasks.json"
    export_file = tmp_path / "backup.json"

    count = export_tasks(export_file, data_file=data_file)

    assert count == 0
    assert json.loads(export_file.read_text(encoding="utf-8")) == []
    assert not data_file.exists()


def test_export_does_not_create_missing_parent_directories(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    export_file = tmp_path / "missing_dir" / "backup.json"

    with pytest.raises(StorageError, match="parent directory does not exist"):
        export_tasks(export_file, data_file=data_file)

    assert not export_file.parent.exists()


def test_export_to_directory_raises_storage_error(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    with pytest.raises(StorageError, match="directory"):
        export_tasks(tmp_path, data_file=data_file)


def test_export_to_data_file_itself_raises_without_modifying_store(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_file = tmp_path / "tasks.json"
    save_store(
        TaskStore(next_id=2, tasks=[Task(id=1, title="Keep store intact")]),
        data_file,
    )
    before = data_file.read_text(encoding="utf-8")

    # Explicit data_file path (including relative/equivalent form)
    relative_target = tmp_path / "." / "tasks.json"
    with pytest.raises(StorageError, match="data file"):
        export_tasks(relative_target, data_file=data_file)
    assert data_file.read_text(encoding="utf-8") == before

    # Via TODO_DATA_FILE environment variable
    monkeypatch.setenv("TODO_DATA_FILE", str(data_file))
    with pytest.raises(StorageError, match="data file"):
        export_tasks(data_file)
    assert data_file.read_text(encoding="utf-8") == before


def test_export_and_import_round_trip(tmp_path: Path) -> None:
    source_data = tmp_path / "source.json"
    backup_file = tmp_path / "backup.json"
    target_data = tmp_path / "target.json"

    original = TaskStore(
        next_id=10,
        tasks=[
            Task(
                id=4,
                title="Write report",
                description="Section 1",
                priority="high",
                due_date="2026-12-31",
                status="pending",
            ),
            Task(
                id=9,
                title="Submit lab",
                description="",
                priority="low",
                due_date=None,
                status="completed",
            ),
        ],
    )
    save_store(original, source_data)

    exported_count = export_tasks(backup_file, data_file=source_data)
    assert exported_count == 2

    result = import_tasks(backup_file, data_file=target_data)
    assert result.imported_count == 2
    assert result.rejected_count == 0
    assert result.errors == []

    imported_store = load_store(target_data)
    assert imported_store.next_id == 3
    assert [t.id for t in imported_store.tasks] == [1, 2]
    assert [
        (t.title, t.description, t.priority, t.due_date, t.status)
        for t in imported_store.tasks
    ] == [
        (t.title, t.description, t.priority, t.due_date, t.status)
        for t in original.tasks
    ]


def test_import_partial_with_valid_and_invalid_records(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    save_store(
        TaskStore(next_id=2, tasks=[Task(id=1, title="Existing task")]),
        data_file,
    )

    import_file = tmp_path / "import.json"
    import_file.write_text(
        json.dumps(
            [
                {
                    "id": 99,
                    "title": "  Valid task one  ",
                    "status": "completed",
                    "extra": "ignored",
                },
                {
                    "title": "Bad priority task",
                    "priority": "urgent",
                },
                {
                    "title": "Valid task two",
                    "due_date": "2026-11-15",
                    "priority": "high",
                },
            ]
        ),
        encoding="utf-8",
    )

    result = import_tasks(import_file, data_file=data_file)

    assert result.imported_count == 2
    assert result.rejected_count == 1
    assert len(result.errors) == 1
    assert result.errors[0].index == 2
    assert "priority" in result.errors[0].reason
    assert "Record 2:" in result.errors[0].format_message()

    updated = load_store(data_file)
    assert updated.next_id == 4
    assert [(t.id, t.title, t.status) for t in updated.tasks] == [
        (1, "Existing task", "pending"),
        (2, "Valid task one", "completed"),
        (3, "Valid task two", "pending"),
    ]


def test_import_zero_valid_records_does_not_create_data_file(tmp_path: Path) -> None:
    data_file = tmp_path / "sub" / "tasks.json"
    import_file = tmp_path / "import.json"
    import_file.write_text(
        json.dumps([{"title": "   "}, {"priority": "high"}]),
        encoding="utf-8",
    )

    result = import_tasks(import_file, data_file=data_file)

    assert result.imported_count == 0
    assert result.rejected_count == 2
    assert not data_file.exists()


@pytest.mark.parametrize(
    "setup_mode,content",
    [
        ("missing", ""),
        ("text", "not json"),
        ("text", ""),
        ("text", json.dumps({"title": "Object instead of list"})),
    ],
)
def test_import_invalid_or_missing_file_leaves_store_unmodified(
    tmp_path: Path, setup_mode: str, content: str
) -> None:
    data_file = tmp_path / "tasks.json"
    initial = TaskStore(next_id=2, tasks=[Task(id=1, title="Keep me")])
    save_store(initial, data_file)
    before = data_file.read_text(encoding="utf-8")

    import_file = tmp_path / "bad_import.json"
    if setup_mode == "text":
        import_file.write_text(content, encoding="utf-8")

    with pytest.raises(StorageError):
        import_tasks(import_file, data_file=data_file)

    assert data_file.read_text(encoding="utf-8") == before


def test_import_fails_when_existing_data_file_is_damaged(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    data_file.write_text("{corrupt", encoding="utf-8")

    import_file = tmp_path / "import.json"
    import_file.write_text(json.dumps([{"title": "Valid"}]), encoding="utf-8")

    with pytest.raises(StorageError):
        import_tasks(import_file, data_file=data_file)

    assert data_file.read_text(encoding="utf-8") == "{corrupt"
