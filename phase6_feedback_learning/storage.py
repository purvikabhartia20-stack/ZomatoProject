import json
import uuid
from pathlib import Path
from typing import Dict, List


class FeedbackStorage:
    def __init__(self, data_dir: str = "data") -> None:
        self.data_path = Path(data_dir)
        self.data_path.mkdir(parents=True, exist_ok=True)
        self.implicit_file = self.data_path / "implicit_feedback.jsonl"
        self.explicit_file = self.data_path / "explicit_feedback.jsonl"

    def _append_jsonl(self, path: Path, payload: Dict) -> str:
        event_id = str(uuid.uuid4())
        row = {"event_id": event_id, **payload}
        with open(path, "a", encoding="utf-8") as fp:
            fp.write(json.dumps(row, default=str) + "\n")
        return event_id

    def save_implicit(self, payload: Dict) -> str:
        return self._append_jsonl(self.implicit_file, payload)

    def save_explicit(self, payload: Dict) -> str:
        return self._append_jsonl(self.explicit_file, payload)

    def _read_jsonl(self, path: Path) -> List[Dict]:
        if not path.exists():
            return []
        rows: List[Dict] = []
        with open(path, "r", encoding="utf-8") as fp:
            for line in fp:
                line = line.strip()
                if not line:
                    continue
                rows.append(json.loads(line))
        return rows

    def read_implicit(self) -> List[Dict]:
        return self._read_jsonl(self.implicit_file)

    def read_explicit(self) -> List[Dict]:
        return self._read_jsonl(self.explicit_file)
