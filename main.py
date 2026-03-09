from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

from models import Project, Task, User
from utils.storage import ensure_data_dir, load_entities, save_entities


DEFAULT_DATA_DIR = Path(__file__).resolve().parent / "data"


class Repository:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        ensure_data_dir(data_dir)
        self.user_path = data_dir / "users.json"
        self.project_path = data_dir / "projects.json"
        self.task_path = data_dir / "tasks.json"
        self.users: list[User] = load_entities(self.user_path, User)
        self.projects: list[Project] = load_entities(self.project_path, Project)
        self.tasks: list[Task] = load_entities(self.task_path, Task)

    def persist(self) -> None:
        save_entities(self.user_path, self.users)
        save_entities(self.project_path, self.projects)
        save_entities(self.task_path, self.tasks)

    @staticmethod
    def _find_by_id(items: Iterable, item_id: int):
        return next((item for item in items if item.id == item_id), None)

    def get_user(self, user_id: int) -> User | None:
        return self._find_by_id(self.users, user_id)

    def get_project(self, project_id: int) -> Project | None:
        return self._find_by_id(self.projects, project_id)

    def get_task(self, task_id: int) -> Task | None:
        return self._find_by_id(self.tasks, task_id)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="User, project, and task management CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_user = subparsers.add_parser("add-user", help="Create a user")
    add_user.add_argument("--name", required=True)
    add_user.add_argument("--email", required=True)

    subparsers.add_parser("list-users", help="List users")

    update_user = subparsers.add_parser("update-user", help="Update user fields")
    update_user.add_argument("--user-id", type=int, required=True)
    update_user.add_argument("--name")
    update_user.add_argument("--email")

    add_project = subparsers.add_parser("add-project", help="Create a project")
    add_project.add_argument("--user-id", type=int, required=True)
    add_project.add_argument("--title", required=True)
    add_project.add_argument("--description", required=True)
    add_project.add_argument("--due-date", required=True)

    list_projects = subparsers.add_parser("list-projects", help="List projects")
    list_projects.add_argument("--user-id", type=int)

    update_project = subparsers.add_parser("update-project", help="Update project fields")
    update_project.add_argument("--project-id", type=int, required=True)
    update_project.add_argument("--title")
    update_project.add_argument("--description")
    update_project.add_argument("--due-date")
    update_project.add_argument("--user-id", type=int)

    add_task = subparsers.add_parser("add-task", help="Create a task")
    add_task.add_argument("--project-id", type=int, required=True)
    add_task.add_argument("--title", required=True)
    add_task.add_argument("--status", default="todo", choices=sorted(Task.VALID_STATUSES))
    add_task.add_argument("--assigned-to", type=int)

    list_tasks = subparsers.add_parser("list-tasks", help="List tasks")
    list_tasks.add_argument("--project-id", type=int)

    update_task = subparsers.add_parser("update-task", help="Update task fields")
    update_task.add_argument("--task-id", type=int, required=True)
    update_task.add_argument("--title")
    update_task.add_argument("--status", choices=sorted(Task.VALID_STATUSES))
    update_task.add_argument("--assigned-to", type=int)

    complete_task = subparsers.add_parser("complete-task", help="Mark task complete")
    complete_task.add_argument("--task-id", type=int, required=True)

    return parser


def _render_table(headers: list[str], rows: list[list[str]], stdout=None) -> None:
    output = stdout if stdout is not None else None
    lines = [" | ".join(headers), "-" * 40]
    lines.extend(" | ".join(row) for row in rows)
    text = "\n".join(lines)
    if output is None:
        print(text)
    else:
        output.write(text + "\n")


def _write(msg: str, stdout=None) -> None:
    if stdout is None:
        print(msg)
        return
    stdout.write(msg + "\n")


def run_cli(argv: list[str] | None = None, data_dir: Path = DEFAULT_DATA_DIR, stdout=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    repo = Repository(data_dir)

    try:
        if args.command == "add-user":
            user = User(name=args.name, email=args.email)
            repo.users.append(user)
            repo.persist()
            _write(f"Created {user}", stdout=stdout)
            return 0

        if args.command == "list-users":
            rows = [[str(u.id), u.name, u.email, str(len(u.project_ids))] for u in repo.users]
            _render_table(["ID", "Name", "Email", "Projects"], rows, stdout=stdout)
            return 0

        if args.command == "update-user":
            user = repo.get_user(args.user_id)
            if user is None:
                _write(f"User {args.user_id} not found.", stdout=stdout)
                return 1
            if args.name is not None:
                user.name = args.name
            if args.email is not None:
                user.email = args.email
            repo.persist()
            _write(f"Updated {user}", stdout=stdout)
            return 0

        if args.command == "add-project":
            user = repo.get_user(args.user_id)
            if user is None:
                _write(f"User {args.user_id} not found.", stdout=stdout)
                return 1
            project = Project(
                title=args.title,
                description=args.description,
                due_date=args.due_date,
                user_id=args.user_id,
            )
            repo.projects.append(project)
            user.add_project(project.id)
            repo.persist()
            _write(f"Created {project}", stdout=stdout)
            return 0

        if args.command == "list-projects":
            projects = repo.projects
            if args.user_id is not None:
                projects = [p for p in projects if p.user_id == args.user_id]
            rows = [[str(p.id), p.title, p.due_date, str(p.user_id), str(len(p.task_ids))] for p in projects]
            _render_table(["ID", "Title", "Due Date", "User ID", "Tasks"], rows, stdout=stdout)
            return 0

        if args.command == "update-project":
            project = repo.get_project(args.project_id)
            if project is None:
                _write(f"Project {args.project_id} not found.", stdout=stdout)
                return 1

            if args.user_id is not None:
                new_user = repo.get_user(args.user_id)
                if new_user is None:
                    _write(f"User {args.user_id} not found.", stdout=stdout)
                    return 1
                if project.user_id != args.user_id:
                    previous_user = repo.get_user(project.user_id)
                    if previous_user and project.id in previous_user.project_ids:
                        previous_user.project_ids.remove(project.id)
                    new_user.add_project(project.id)
                    project.user_id = args.user_id

            if args.title is not None:
                project.title = args.title
            if args.description is not None:
                project.description = args.description
            if args.due_date is not None:
                project.due_date = args.due_date
            repo.persist()
            _write(f"Updated {project}", stdout=stdout)
            return 0

        if args.command == "add-task":
            project = repo.get_project(args.project_id)
            if project is None:
                _write(f"Project {args.project_id} not found.", stdout=stdout)
                return 1
            if args.assigned_to is not None and repo.get_user(args.assigned_to) is None:
                _write(f"Assigned user {args.assigned_to} not found.", stdout=stdout)
                return 1
            task = Task(
                title=args.title,
                status=args.status,
                assigned_to=args.assigned_to,
                project_id=args.project_id,
            )
            repo.tasks.append(task)
            project.add_task(task.id)
            repo.persist()
            _write(f"Created {task}", stdout=stdout)
            return 0

        if args.command == "list-tasks":
            tasks = repo.tasks
            if args.project_id is not None:
                tasks = [t for t in tasks if t.project_id == args.project_id]
            rows = [[str(t.id), t.title, t.status, str(t.project_id), str(t.assigned_to)] for t in tasks]
            _render_table(["ID", "Title", "Status", "Project ID", "Assigned To"], rows, stdout=stdout)
            return 0

        if args.command == "update-task":
            task = repo.get_task(args.task_id)
            if task is None:
                _write(f"Task {args.task_id} not found.", stdout=stdout)
                return 1
            if args.title is not None:
                task.title = args.title
            if args.status is not None:
                task.status = args.status
            if args.assigned_to is not None:
                if repo.get_user(args.assigned_to) is None:
                    _write(f"Assigned user {args.assigned_to} not found.", stdout=stdout)
                    return 1
                task.assigned_to = args.assigned_to
            repo.persist()
            _write(f"Updated {task}", stdout=stdout)
            return 0

        if args.command == "complete-task":
            task = repo.get_task(args.task_id)
            if task is None:
                _write(f"Task {args.task_id} not found.", stdout=stdout)
                return 1
            task.complete()
            repo.persist()
            _write(f"Completed {task}", stdout=stdout)
            return 0
    except ValueError as exc:
        _write(f"Validation error: {exc}", stdout=stdout)
        return 1

    _write("Unknown command.", stdout=stdout)
    return 1


def main() -> int:
    return run_cli()


if __name__ == "__main__":
    raise SystemExit(main())
