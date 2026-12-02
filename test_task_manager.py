"""Exercise the CLI against a temporary database."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TaskManagerTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.database = Path(directory) / "tasks.sqlite3"

    def run_cli(self, *args, check=True):
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("task_manager.py")),
             "--db", str(self.database), *args],
            capture_output=True, text=True, check=check,
        )

    def test_task_lifecycle(self):
        self.assertIn("No tasks yet.", self.run_cli("list").stdout)
        self.assertIn("Added task 1.", self.run_cli("add", "Write tests").stdout)
        self.assertIn("1 [ ] Write tests", self.run_cli("list").stdout)
        self.run_cli("done", "1")
        self.assertIn("1 [x] Write tests", self.run_cli("list").stdout)
        self.run_cli("delete", "1")
        self.assertIn("No tasks yet.", self.run_cli("list").stdout)

    def test_invalid_requests(self):
        blank = self.run_cli("add", "  ", check=False)
        self.assertEqual(blank.returncode, 2)
        self.assertIn("must not be blank", blank.stderr)
        missing = self.run_cli("done", "99", check=False)
        self.assertEqual(missing.returncode, 1)
        self.assertIn("Task 99 was not found", missing.stderr)
