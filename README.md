# Task Manager

A command-line tool for adding, listing, completing, and deleting personal tasks. It uses Python 3.11 or later and has no third-party dependencies.

## Usage

Run these commands from the repository directory. The example assumes a fresh database.

```sh
python3 task_manager.py add "Write the project README"
python3 task_manager.py list
python3 task_manager.py done 1
python3 task_manager.py delete 1
```

Use the ID shown by `list` when completing or deleting a task. Completed tasks stay visible until deleted.

Tasks are saved in `~/.task-manager.sqlite3`. To use another database, put `--db PATH` before the subcommand.

## Tests

```sh
python3 -m unittest -v
```

The tests use temporary databases and leave your personal task list untouched.
