"""Run the task manager in a browser using the same database as the CLI."""

import argparse
import html
import re
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from task_manager import connect

PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Task Manager</title>
<style>
* { box-sizing: border-box; }
body { margin: 0; background: #f1f5f9; color: #172435; font: 1rem/1.55 system-ui, sans-serif; }
main { max-width: 46rem; margin: 8vh auto; padding: 1.25rem; }
h1 { font-size: clamp(2rem, 7vw, 3.25rem); letter-spacing: -.055em; margin: 0; }
p { margin: .3rem 0 1.6rem; color: #46576c; }
.panel { background: white; border: 1px solid #dbe3ec; padding: 1rem; border-radius: 1rem; }
label { display: block; font-weight: 650; margin-bottom: .4rem; }
.entry { display: flex; gap: .5rem; }
input, button { font: inherit; border: 1px solid #a1b1c4; border-radius: .5rem; padding: .55rem .75rem; }
input { width: 100%; min-width: 0; }
button { cursor: pointer; color: #203b58; background: #fff; }
.primary { background: #174a7d; color: white; border-color: #174a7d; white-space: nowrap; }
h2 { margin: 1.6rem 0 .65rem; font-size: 1.19rem; }
ul { list-style: none; margin: 0; padding: 0; }
li { display: flex; flex-wrap: wrap; align-items: center; gap: .5rem; padding: .8rem 0; }
li + li { border-top: 1px solid #dbe3ec; }
li span { flex: 1 1 10rem; overflow-wrap: anywhere; }
.done { color: #46576c; text-decoration: line-through; }
</style>
<main>
<h1>Task Manager</h1>
<p>{progress}</p>
<section class="panel" aria-label="Task list">
<form action="/add" method="post">
<label for="title">New task</label>
<div class="entry"><input id="title" name="title" required maxlength="160"
placeholder="What needs doing?"><button class="primary">Add task</button></div>
</form>
<h2>Your tasks</h2>
{tasks}
</section>
</main>
</html>
"""


def render(tasks):
    completed = sum(done for _, _, done in tasks)
    items = []
    for task_id, title, done in tasks:
        action = "Reopen" if done else "Complete"
        label = html.escape(title, quote=True)
        style = ' class="done"' if done else ""
        items.append(
            f'<li><span{style}>{label}</span>'
            f'<form method="post" action="/toggle/{task_id}">'
            f'<button aria-label="{action} {label}">{action}</button></form>'
            f'<form method="post" action="/delete/{task_id}">'
            f'<button aria-label="Delete {label}">Delete</button></form></li>'
        )
    return PAGE.replace("{progress}", f"{completed} of {len(tasks)} completed").replace(
        "{tasks}", "<ul>" + "".join(items) + "</ul>" if items else "<p>No tasks yet.</p>"
    )


class TaskHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        with closing(connect(self.server.database)) as db:
            page = render(db.execute("SELECT id, title, done FROM tasks ORDER BY id").fetchall())
        payload = page.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_POST(self):
        # Ordinary form submissions from other websites carry a foreign Origin.
        allowed = f"http://127.0.0.1:{self.server.server_port}"
        if self.headers.get("Origin") != allowed:
            self.send_error(403)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 <= length <= 4096:
                raise ValueError
            form = parse_qs(self.rfile.read(length).decode())
        except (ValueError, UnicodeError):
            self.send_error(400)
            return

        route = re.fullmatch(r"/(toggle|delete)/([1-9][0-9]{0,17})", self.path)
        with closing(connect(self.server.database)) as db, db:
            if self.path == "/add":
                title = form.get("title", [""])[0].strip()
                if not 1 <= len(title) <= 160:
                    self.send_error(400, "Enter a title up to 160 characters.")
                    return
                db.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
            elif route:
                action, task_id = route.groups()
                statement = (
                    "UPDATE tasks SET done = 1 - done WHERE id = ?"
                    if action == "toggle" else "DELETE FROM tasks WHERE id = ?"
                )
                db.execute(statement, (int(task_id),))
            else:
                self.send_error(404)
                return
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path.home() / ".task-manager.sqlite3")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), TaskHandler) as server:
        server.database = args.db
        print(f"Open http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
