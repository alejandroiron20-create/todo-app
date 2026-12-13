"""End-to-end CLI tests invoking `python -m todo` via subprocess (Step 4)."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def run_cli(
    *args: str,
    data_file: Path | None = None,
    cwd: Path | None = None,
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run `python -m todo <args>` in a subprocess and capture outputs."""
    env = os.environ.copy()
    existing_pythonpath = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = (
        f"{PROJECT_ROOT}{os.pathsep}{existing_pythonpath}"
        if existing_pythonpath
        else str(PROJECT_ROOT)
    )
    if data_file is not None:
        env["TODO_DATA_FILE"] = str(data_file)
    else:
        env.pop("TODO_DATA_FILE", None)

    if extra_env:
        env.update(extra_env)

    return subprocess.run(
        [sys.executable, "-m", "todo", *args],
        cwd=cwd or PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_a1_and_a8_add_list_and_persistence_across_processes(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"

    add_res = run_cli(
        "add",
        "--title",
        "Hand in HPI report",
        "--priority",
        "high",
        "--due",
        "2026-12-31",
        data_file=data_file,
    )
    assert add_res.returncode == 0
    assert add_res.stdout.strip() == "1"
    assert add_res.stderr == ""

    list_res = run_cli("list", data_file=data_file)
    assert list_res.returncode == 0
    assert list_res.stderr == ""
    lines = list_res.stdout.strip().splitlines()
    assert len(lines) == 2
    assert all(col in lines[0] for col in ("ID", "STATUS", "PRIORITY", "DUE", "TITLE"))
    for expected in ("1", "pending", "high", "2026-12-31", "Hand in HPI report"):
        assert expected in lines[1]


def test_a2_and_a3_add_validation_errors_exit_1_and_save_nothing(
    tmp_path: Path,
) -> None:
    data_file = tmp_path / "tasks.json"

    empty_title = run_cli("add", "--title", "", data_file=data_file)
    assert empty_title.returncode == 1
    assert empty_title.stdout == ""
    assert "title is required" in empty_title.stderr

    bad_due = run_cli(
        "add", "--title", "Test", "--due", "2026-02-30", data_file=data_file
    )
    assert bad_due.returncode == 1
    assert "due_date" in bad_due.stderr

    none_due_on_add = run_cli(
        "add", "--title", "Test", "--due", "none", data_file=data_file
    )
    assert none_due_on_add.returncode == 1
    assert "due_date" in none_due_on_add.stderr

    list_res = run_cli("list", data_file=data_file)
    assert list_res.returncode == 0
    assert list_res.stdout.strip() == "No tasks."
    assert not data_file.exists()


def test_a4_edit_partial_clear_due_and_error_cases(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    run_cli(
        "add",
        "--title",
        "Hand in HPI report",
        "--priority",
        "high",
        "--due",
        "2026-12-31",
        data_file=data_file,
    )

    edit_res = run_cli("edit", "1", "--priority", "low", data_file=data_file)
    assert edit_res.returncode == 0
    assert edit_res.stdout.strip() != ""
    assert edit_res.stderr == ""

    list_res = run_cli("list", data_file=data_file)
    assert "low" in list_res.stdout
    assert "2026-12-31" in list_res.stdout
    assert "Hand in HPI report" in list_res.stdout

    # Clear due date with lowercase --due none; table displays '-'
    clear_res = run_cli("edit", "1", "--due", "none", data_file=data_file)
    assert clear_res.returncode == 0
    list_after_clear = run_cli("list", data_file=data_file)
    row = list_after_clear.stdout.strip().splitlines()[1]
    assert " - " in f" {row} "

    # Uppercase None is rejected with exit code 1
    bad_none = run_cli("edit", "1", "--due", "None", data_file=data_file)
    assert bad_none.returncode == 1

    # edit with no field options exits with code 1
    no_opts = run_cli("edit", "1", data_file=data_file)
    assert no_opts.returncode == 1

    # invalid id format exits with code 1 (not 2)
    bad_id = run_cli("edit", "abc", "--priority", "high", data_file=data_file)
    assert bad_id.returncode == 1
    assert "id" in bad_id.stderr

    # missing task id exits with code 1 and exact message
    missing_id = run_cli("edit", "99", "--priority", "high", data_file=data_file)
    assert missing_id.returncode == 1
    assert missing_id.stderr.strip() == "Error: task 99 does not exist"


def test_a5_and_a7_complete_idempotent_and_errors(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    run_cli("add", "--title", "Finish lab", data_file=data_file)

    first = run_cli("complete", "1", data_file=data_file)
    assert first.returncode == 0
    assert first.stdout.strip() != ""
    assert first.stderr == ""

    second = run_cli("complete", "1", data_file=data_file)
    assert second.returncode == 0
    assert "already completed" in second.stdout.lower()
    assert second.stderr == ""

    missing = run_cli("complete", "99", data_file=data_file)
    assert missing.returncode == 1
    assert missing.stdout == ""
    assert missing.stderr.strip() == "Error: task 99 does not exist"

    invalid = run_cli("complete", "abc", data_file=data_file)
    assert invalid.returncode == 1
    assert "id" in invalid.stderr


def test_a6_list_filter_sort_and_empty_filter_output(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    run_cli("add", "--title", "Task one", "--priority", "high", data_file=data_file)
    run_cli(
        "add",
        "--title",
        "Task two",
        "--priority",
        "low",
        "--due",
        "2026-01-10",
        data_file=data_file,
    )
    run_cli(
        "add",
        "--title",
        "Task three",
        "--priority",
        "high",
        "--due",
        "2026-01-05",
        data_file=data_file,
    )

    res = run_cli(
        "list", "--priority", "high", "--sort", "due", data_file=data_file
    )
    assert res.returncode == 0
    rows = res.stdout.strip().splitlines()[1:]
    assert len(rows) == 2
    assert "Task three" in rows[0]
    assert "Task one" in rows[1]

    # Empty filter result prints "No tasks."
    no_match = run_cli("list", "--status", "completed", data_file=data_file)
    assert no_match.returncode == 0
    assert no_match.stdout.strip() == "No tasks."

    # --sort status puts pending before completed
    run_cli("complete", "1", data_file=data_file)
    by_status = run_cli("list", "--sort", "status", data_file=data_file)
    assert by_status.returncode == 0
    status_rows = by_status.stdout.strip().splitlines()[1:]
    assert "pending" in status_rows[0]
    assert "pending" in status_rows[1]
    assert "completed" in status_rows[2]


@pytest.mark.parametrize(
    "args,field_hint",
    [
        (("add", "--title", "Test", "--priority", "urgent"), "priority"),
        (("add", "--title", "Test", "--priority", "HIGH"), "priority"),
        (("list", "--status", "done"), "status"),
        (("list", "--priority", "urgent"), "priority"),
        (("list", "--due-by", "2026-02-30"), "due-by"),
        (("list", "--sort", "title"), "sort"),
    ],
)
def test_invalid_option_values_exit_with_code_1_not_2(
    tmp_path: Path, args: tuple[str, ...], field_hint: str
) -> None:
    data_file = tmp_path / "tasks.json"
    res = run_cli(*args, data_file=data_file)
    assert res.returncode == 1
    assert field_hint in res.stderr


def test_a9_and_a10_export_and_import_cli(tmp_path: Path) -> None:
    source_data = tmp_path / "source.json"
    target_data = tmp_path / "target.json"
    backup_file = tmp_path / "backup.json"

    run_cli(
        "add",
        "--title",
        "Assignment",
        "--priority",
        "high",
        "--due",
        "2026-12-31",
        data_file=source_data,
    )
    run_cli("add", "--title", "Done task", data_file=source_data)
    run_cli("complete", "2", data_file=source_data)

    exp_res = run_cli("export", str(backup_file), data_file=source_data)
    assert exp_res.returncode == 0
    assert exp_res.stderr == ""

    imp_res = run_cli("import", str(backup_file), data_file=target_data)
    assert imp_res.returncode == 0
    assert imp_res.stderr == ""
    assert "2" in imp_res.stdout and "0" in imp_res.stdout

    listed = run_cli("list", data_file=target_data)
    assert "Assignment" in listed.stdout
    assert "Done task" in listed.stdout
    assert "completed" in listed.stdout

    # A10: partial import reports rejected item on stderr, counts on stdout, exits 0
    partial_file = tmp_path / "partial.json"
    partial_file.write_text(
        json.dumps(
            [
                {"title": "Valid 1"},
                {"title": "Bad prio", "priority": "urgent"},
                {"title": "Valid 2"},
            ]
        ),
        encoding="utf-8",
    )
    partial_res = run_cli("import", str(partial_file), data_file=tmp_path / "p.json")
    assert partial_res.returncode == 0
    assert "Record 2" in partial_res.stderr
    assert "priority" in partial_res.stderr
    assert "2" in partial_res.stdout and "1" in partial_res.stdout

    # Export to missing parent directory or data file itself exits with code 1
    bad_export = run_cli(
        "export", str(tmp_path / "no_dir" / "out.json"), data_file=source_data
    )
    assert bad_export.returncode == 1
    assert bad_export.stderr.strip() != ""

    overwrite_self = run_cli("export", str(source_data), data_file=source_data)
    assert overwrite_self.returncode == 1
    assert overwrite_self.stderr.strip() != ""


def test_a11_damaged_data_file_exits_1_and_stays_unmodified(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    default_file = data_dir / "tasks.json"
    default_file.write_text("not valid json", encoding="utf-8")

    # Empty TODO_DATA_FILE falls back to data/tasks.json in cwd
    res = run_cli("list", cwd=tmp_path, extra_env={"TODO_DATA_FILE": ""})
    assert res.returncode == 1
    assert res.stdout == ""
    assert res.stderr.strip() != ""
    assert default_file.read_text(encoding="utf-8") == "not valid json"


@pytest.mark.parametrize(
    "args",
    [
        (),
        ("add",),
        ("unknowncmd",),
        ("list", "--unknown-flag"),
    ],
)
def test_a12_cli_syntax_errors_exit_with_code_2(
    tmp_path: Path, args: tuple[str, ...]
) -> None:
    data_file = tmp_path / "tasks.json"
    res = run_cli(*args, data_file=data_file)
    assert res.returncode == 2
    assert res.stdout == ""
    assert "usage:" in res.stderr.lower()


def test_a13_search_title_and_description(tmp_path: Path) -> None:
    data_file = tmp_path / "tasks.json"
    run_cli("add", "--title", "Study Python", "--priority", "high", data_file=data_file)
    run_cli("add", "--title", "Buy bread", "--description", "near the PYTHON lab",
            "--priority", "low", data_file=data_file)
    run_cli("add", "--title", "Other", data_file=data_file)

    found = run_cli("list", "--search", "python", data_file=data_file).stdout
    assert "Study Python" in found and "Buy bread" in found
    assert "Other" not in found

    both = run_cli("list", "--search", "python", "--priority", "low",
                   data_file=data_file).stdout
    assert "Buy bread" in both and "Study Python" not in both

    none = run_cli("list", "--search", "zzz", data_file=data_file)
    assert none.stdout.strip() == "No tasks."

    empty = run_cli("list", "--search", "   ", data_file=data_file)
    assert empty.returncode == 1
    assert "search" in empty.stderr
