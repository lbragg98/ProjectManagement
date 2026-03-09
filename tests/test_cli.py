import io
import os
import shutil
import unittest
from pathlib import Path

from main import run_cli
from models import Project, Task, User


class CLITests(unittest.TestCase):
    def setUp(self) -> None:
        User._id_counter = 1
        Project._id_counter = 1
        Task._id_counter = 1
        root = Path(__file__).resolve().parents[1] / ".tmp_test_data"
        root.mkdir(exist_ok=True)
        self.data_dir = root / f"run_{os.getpid()}_{id(self)}"
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def run_cmd(self, args: list[str]) -> tuple[int, str]:
        out = io.StringIO()
        code = run_cli(args, data_dir=self.data_dir, stdout=out)
        return code, out.getvalue()

    def test_add_user_and_list_users(self) -> None:
        code, output = self.run_cmd(["add-user", "--name", "Avery", "--email", "avery@example.com"])
        self.assertEqual(code, 0)
        self.assertIn("Created User", output)

        code, output = self.run_cmd(["list-users"])
        self.assertEqual(code, 0)
        self.assertIn("Avery", output)

    def test_add_project_requires_existing_user(self) -> None:
        code, output = self.run_cmd(
            ["add-project", "--user-id", "99", "--title", "API", "--description", "Build", "--due-date", "2026-06-01"]
        )
        self.assertEqual(code, 1)
        self.assertIn("not found", output)

    def test_update_user_and_project(self) -> None:
        self.run_cmd(["add-user", "--name", "Casey", "--email", "casey@example.com"])
        self.run_cmd(["add-user", "--name", "Riley", "--email", "riley@example.com"])
        self.run_cmd(
            ["add-project", "--user-id", "1", "--title", "Docs", "--description", "Write docs", "--due-date", "2026-07-15"]
        )

        code, output = self.run_cmd(["update-user", "--user-id", "1", "--email", "new-casey@example.com"])
        self.assertEqual(code, 0)
        self.assertIn("Updated User", output)

        code, output = self.run_cmd(["update-project", "--project-id", "1", "--user-id", "2", "--title", "Updated Docs"])
        self.assertEqual(code, 0)
        self.assertIn("Updated Project", output)

    def test_add_task_update_and_complete(self) -> None:
        self.run_cmd(["add-user", "--name", "Jordan", "--email", "jordan@example.com"])
        self.run_cmd(
            ["add-project", "--user-id", "1", "--title", "CLI", "--description", "Course final", "--due-date", "2026-06-20"]
        )
        code, output = self.run_cmd(["add-task", "--project-id", "1", "--title", "Write parser", "--assigned-to", "1"])
        self.assertEqual(code, 0)
        self.assertIn("Created Task", output)

        code, output = self.run_cmd(["update-task", "--task-id", "1", "--status", "in_progress"])
        self.assertEqual(code, 0)
        self.assertIn("Updated Task", output)

        code, output = self.run_cmd(["complete-task", "--task-id", "1"])
        self.assertEqual(code, 0)
        self.assertIn("Completed Task", output)

        code, output = self.run_cmd(["list-tasks", "--project-id", "1"])
        self.assertEqual(code, 0)
        self.assertIn("done", output)


if __name__ == "__main__":
    unittest.main()
