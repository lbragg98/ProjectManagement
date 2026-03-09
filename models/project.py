from __future__ import annotations

from datetime import datetime

from models.base import BaseEntity


class Project(BaseEntity):
    _id_counter = 1

    def __init__(
        self,
        title: str,
        description: str,
        due_date: str,
        user_id: int,
        project_id: int | None = None,
        task_ids: list[int] | None = None,
    ) -> None:
        self.id = project_id if project_id is not None else self._next_id()
        self.title = title
        self.description = description
        self.due_date = due_date
        self.user_id = user_id
        self.task_ids = task_ids or []

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        clean = value.strip() if value else ""
        if not clean:
            raise ValueError("Project title cannot be empty.")
        self._title = clean

    @property
    def due_date(self) -> str:
        return self._due_date

    @due_date.setter
    def due_date(self, value: str) -> None:
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("due_date must use YYYY-MM-DD format.") from exc
        self._due_date = value

    def add_task(self, task_id: int) -> None:
        if task_id not in self.task_ids:
            self.task_ids.append(task_id)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "user_id": self.user_id,
            "task_ids": self.task_ids,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        return cls(
            title=data["title"],
            description=data["description"],
            due_date=data["due_date"],
            user_id=data["user_id"],
            project_id=data["id"],
            task_ids=data.get("task_ids", []),
        )

    def __repr__(self) -> str:
        return f"Project(id={self.id}, title='{self.title}', due_date='{self.due_date}', user_id={self.user_id})"
