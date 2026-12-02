"""A local command-line task manager backed by SQLite."""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path


def connect(path):
    db = sqlite3.connect(path.expanduser())
    try:
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
            )
        """)
    except sqlite3.Error:
        db.close()
        raise
    return db


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--db", type=Path, default=Path.home() / ".task-manager.sqlite3",
        help="database path (default: ~/.task-manager.sqlite3)",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="add a task")
    add.add_argument("title")
    commands.add_parser("list", help="list all tasks")
    for name, help_text in [("done", "complete a task"), ("delete", "delete a task")]:
        commands.add_parser(name, help=help_text).add_argument("id", type=int)
    args = parser.parse_args(argv)
    if args.command == "add" and not args.title.strip():
        parser.error("task title must not be blank")

    try:
        with closing(connect(args.db)) as db, db:
            if args.command == "add":
                cursor = db.execute(
                    "INSERT INTO tasks (title) VALUES (?)", (args.title.strip(),)
                )
                message = f"Added task {cursor.lastrowid}."
            elif args.command == "list":
                rows = db.execute("SELECT id, title, done FROM tasks ORDER BY id")
                message = "\n".join(
                    f"{task_id} [{'x' if done else ' '}] {title}"
                    for task_id, title, done in rows
                ) or "No tasks yet."
            else:
                statement = (
                    "UPDATE tasks SET done = 1 WHERE id = ?"
                    if args.command == "done" else "DELETE FROM tasks WHERE id = ?"
                )
                if db.execute(statement, (args.id,)).rowcount == 0:
                    parser.exit(1, f"Task {args.id} was not found.\n")
                verb = "Completed" if args.command == "done" else "Deleted"
                message = f"{verb} task {args.id}."
    except sqlite3.Error as error:
        parser.exit(1, f"Database error: {error}\n")
    print(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
