"""Command-line interface for the to-do list application."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import sys

from todo.models import Task
from todo.service import (
    TaskNotFoundError,
    add_task,
    complete_task,
    edit_task,
    export_tasks,
    import_tasks,
    list_tasks,
)
from todo.storage import StorageError
from todo.validation import ValidationError


def _build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser handling syntax only."""
    parser = argparse.ArgumentParser(
        prog="python -m todo",
        description="Manage tasks, deadlines, and priorities from the terminal.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Create a new task.")
    add_parser.add_argument("--title", required=True, help="Task title (1-100 chars).")
    add_parser.add_argument(
        "--description", default=None, help="Optional description (max 500 chars)."
    )
    add_parser.add_argument(
        "--priority", default=None, help="Priority: low, medium, or high."
    )
    add_parser.add_argument(
        "--due", default=None, help="Optional due date in YYYY-MM-DD format."
    )

    edit_parser = subparsers.add_parser("edit", help="Edit an existing task.")
    edit_parser.add_argument("id", help="Task ID.")
    edit_parser.add_argument("--title", default=None, help="Updated task title.")
    edit_parser.add_argument(
        "--description", default=None, help="Updated task description."
    )
    edit_parser.add_argument(
        "--priority", default=None, help="Updated priority: low, medium, or high."
    )
    edit_parser.add_argument(
        "--due",
        default=None,
        help="Updated due date (YYYY-MM-DD) or 'none' to clear.",
    )

    complete_parser = subparsers.add_parser(
        "complete", help="Mark a task as completed."
    )
    complete_parser.add_argument("id", help="Task ID.")

    list_parser = subparsers.add_parser("list", help="List tasks.")
    list_parser.add_argument(
        "--status", default=None, help="Filter by status: pending or completed."
    )
    list_parser.add_argument(
        "--priority", default=None, help="Filter by priority: low, medium, or high."
    )
    list_parser.add_argument(
        "--due-by",
        dest="due_by",
        default=None,
        help="Filter tasks due on or before YYYY-MM-DD.",
    )
    list_parser.add_argument(
        "--search",
        default=None,
        help="Show tasks whose title or description contains this text.",
    )
    list_parser.add_argument(
        "--sort",
        default=None,
        help="Sort order: id, priority, due, or status.",
    )

    export_parser = subparsers.add_parser(
        "export", help="Export tasks to a JSON file."
    )
    export_parser.add_argument("path", help="Destination JSON file path.")

    import_parser = subparsers.add_parser(
        "import", help="Import tasks from a JSON file."
    )
    import_parser.add_argument("path", help="Source JSON file path.")

    return parser


def _format_tasks_table(tasks: Sequence[Task]) -> str:
    """Format tasks into an aligned text table."""
    headers = ("ID", "STATUS", "PRIORITY", "DUE", "TITLE")
    rows = [
        (
            str(task.id),
            task.status,
            task.priority,
            task.due_date if task.due_date is not None else "-",
            task.title,
        )
        for task in tasks
    ]

    widths = [
        max(len(headers[col]), *(len(row[col]) for row in rows))
        for col in range(4)
    ]

    def format_row(values: tuple[str, str, str, str, str]) -> str:
        return (
            f"{values[0]:<{widths[0]}}  "
            f"{values[1]:<{widths[1]}}  "
            f"{values[2]:<{widths[2]}}  "
            f"{values[3]:<{widths[3]}}  "
            f"{values[4]}"
        )

    lines = [format_row(headers)]
    lines.extend(format_row(row) for row in rows)
    return "\n".join(lines)


def _dispatch(args: argparse.Namespace) -> None:
    """Execute the parsed subcommand against the application service."""
    if args.command == "add":
        task = add_task(
            args.title,
            description=args.description,
            priority=args.priority,
            due_date=args.due,
        )
        print(task.id)
        return

    if args.command == "edit":
        task = edit_task(
            args.id,
            title=args.title,
            description=args.description,
            priority=args.priority,
            due_date=args.due,
        )
        print(f"Task {task.id} updated.")
        return

    if args.command == "complete":
        result = complete_task(args.id)
        if result.already_completed:
            print(f"Task {result.task.id} was already completed.")
        else:
            print(f"Task {result.task.id} marked as completed.")
        return

    if args.command == "list":
        tasks = list_tasks(
            status=args.status,
            priority=args.priority,
            due_by=args.due_by,
            sort_by=args.sort,
            search=args.search,
        )
        if not tasks:
            print("No tasks.")
        else:
            print(_format_tasks_table(tasks))
        return

    if args.command == "export":
        count = export_tasks(args.path)
        print(f"Exported {count} task(s) to {args.path}.")
        return

    if args.command == "import":
        result = import_tasks(args.path)
        for err in result.errors:
            print(err.format_message(), file=sys.stderr)
        print(
            f"Imported: {result.imported_count}, Rejected: {result.rejected_count}."
        )
        return


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point returning exit code 0, 1, or 2."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        _dispatch(args)
    except (ValidationError, StorageError, TaskNotFoundError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

    return 0
