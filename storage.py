from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JsonStorage:
    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.file_path.exists():
            self.write([])

    def read(self) -> list[dict[str, Any]]:
        with self.file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def write(self, payload: list[dict[str, Any]]) -> None:
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)
