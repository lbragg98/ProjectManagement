from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, TypeVar


LOGGER = logging.getLogger(__name__)
T = TypeVar("T")


def ensure_data_dir(data_dir: Path) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)


def read_json(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8") as file:
            payload = json.load(file)
            return payload if isinstance(payload, list) else []
    except json.JSONDecodeError:
        LOGGER.warning("Malformed JSON in %s. Using empty collection.", path)
        return []
    except OSError:
        LOGGER.exception("Could not read %s. Using empty collection.", path)
        return []


def write_json(path: Path, data: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def load_entities(path: Path, model_cls: type[T]) -> list[T]:
    rows = read_json(path)
    entities = model_cls.collection_from_list(rows)
    model_cls.sync_counter(entities)
    return entities


def save_entities(path: Path, entities: list[Any]) -> None:
    write_json(path, [entity.to_dict() for entity in entities])
