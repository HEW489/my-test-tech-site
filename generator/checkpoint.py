import json
from pathlib import Path


class Checkpoint:
    """Persist generation progress so a crash can resume without redoing finished chapters."""

    def __init__(self, config):
        self.enabled = config.checkpoint.enabled
        self.directory = Path(config.checkpoint.directory)
        self.state_path = self.directory / "state.json"

    def _read(self) -> dict:
        if not self.state_path.exists():
            return {}
        try:
            return json.loads(self.state_path.read_text(encoding="utf-8")) or {}
        except (json.JSONDecodeError, OSError):
            return {}

    def _write(self, state: dict) -> None:
        if not self.enabled:
            return
        self.directory.mkdir(parents=True, exist_ok=True)
        tmp_path = self.state_path.with_suffix(".json.tmp")
        tmp_path.write_text(
            json.dumps(state, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        tmp_path.replace(self.state_path)

    def save(self, current_chapter: int = 0, current_task: str = "", chapters=None) -> None:
        state = self._read()
        state["chapter"] = current_chapter
        state["task"] = current_task
        if chapters is not None:
            state["chapters"] = chapters
        self._write(state)

    def resume(self) -> dict:
        if not self.enabled:
            return {"chapter": 0}
        state = self._read()
        state.setdefault("chapter", 0)
        return state

    def add_progress(self, chapter_index: int, preview: str) -> None:
        state = self._read()
        progress = state.setdefault("progress", [])
        progress.append({"index": chapter_index, "preview": preview})
        self._write(state)
