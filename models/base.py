from __future__ import annotations

from typing import Any, ClassVar


class Person:
    """Simple base class to demonstrate inheritance for users."""

    def __init__(self, name: str) -> None:
        self.name = name

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Name cannot be empty.")
        self._name = value.strip()


class BaseEntity:
    """Base entity with per-class ID counter helpers."""

    _id_counter: ClassVar[int] = 1

    @classmethod
    def _next_id(cls) -> int:
        next_id = cls._id_counter
        cls._id_counter += 1
        return next_id

    @classmethod
    def sync_counter(cls, entities: list["BaseEntity"]) -> None:
        if not entities:
            cls._id_counter = 1
            return
        cls._id_counter = max(entity.id for entity in entities) + 1

    @classmethod
    def collection_from_list(cls, items: list[dict[str, Any]]) -> list[Any]:
        return [cls.from_dict(item) for item in items]
