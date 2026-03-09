from __future__ import annotations

from models.base import BaseEntity, Person


class User(Person, BaseEntity):
    _id_counter = 1

    def __init__(self, name: str, email: str, user_id: int | None = None, project_ids: list[int] | None = None) -> None:
        Person.__init__(self, name=name)
        self.id = user_id if user_id is not None else self._next_id()
        self.email = email
        self.project_ids = project_ids or []

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        clean = value.strip() if value else ""
        if "@" not in clean or "." not in clean:
            raise ValueError("Email must be valid.")
        self._email = clean.lower()

    def add_project(self, project_id: int) -> None:
        if project_id not in self.project_ids:
            self.project_ids.append(project_id)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "project_ids": self.project_ids,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            name=data["name"],
            email=data["email"],
            user_id=data["id"],
            project_ids=data.get("project_ids", []),
        )

    def __repr__(self) -> str:
        return f"User(id={self.id}, name='{self.name}', email='{self.email}')"
