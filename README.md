# Task Manager

A browser and command-line app for adding, listing, completing, and deleting personal tasks. It uses Python 3.11 or later and has no third-party dependencies.

## Run the web app

```sh
python3 web_app.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Add, complete, reopen, and delete tasks. Press Ctrl+C to stop the server. Use `--port` to pick a different port or `--db PATH` to select a different database.

## Command-line usage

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
