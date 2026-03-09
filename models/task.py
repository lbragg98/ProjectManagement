from __future__ import annotations

from models.base import BaseEntity


class Task(BaseEntity):
    _id_counter = 1
    VALID_STATUSES = {"todo", "in_progress", "done"}

    def __init__(
        self,
        title: str,
        project_id: int,
        status: str = "todo",
        assigned_to: int | None = None,
        task_id: int | None = None,
    ) -> None:
        self.id = task_id if task_id is not None else self._next_id()
        self.title = title
        self.project_id = project_id
        self.status = status
        self.assigned_to = assigned_to

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        clean = value.strip() if value else ""
        if not clean:
            raise ValueError("Task title cannot be empty.")
        self._title = clean

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        clean = value.strip().lower() if value else ""
        if clean not in self.VALID_STATUSES:
            valid = ", ".join(sorted(self.VALID_STATUSES))
            raise ValueError(f"Status must be one of: {valid}.")
        self._status = clean

    def complete(self) -> None:
        self.status = "done"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "assigned_to": self.assigned_to,
            "project_id": self.project_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            title=data["title"],
            project_id=data["project_id"],
            status=data.get("status", "todo"),
            assigned_to=data.get("assigned_to"),
            task_id=data["id"],
        )

    def __repr__(self) -> str:
        return f"Task(id={self.id}, title='{self.title}', status='{self.status}', project_id={self.project_id})"
