"""JSON-based save/load manager (no engine object serialization)."""

import json
import os
from typing import Any, Dict


class SaveManager:
    def __init__(self, filepath: str):
        self.filepath = filepath

    def save(self, data: Dict[str, Any]) -> bool:
        try:
            with open(self.filepath, "w", encoding="utf-8") as fh:
                json.dump(data, fh, indent=2)
            return True
        except OSError as exc:
            print(f"[SaveManager] Failed to save {self.filepath}: {exc}")
            return False

    def load(self) -> Dict[str, Any]:
        if not os.path.exists(self.filepath):
            return {}
        try:
            with open(self.filepath, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"[SaveManager] Failed to load {self.filepath}: {exc}")
            return {}
