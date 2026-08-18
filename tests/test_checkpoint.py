import json
from pathlib import Path

from generator.checkpoint import Checkpoint


class _Cfg:
    def __init__(self, directory: Path, enabled: bool = True):
        self.checkpoint = type(
            "CheckpointCfg",
            (),
            {"enabled": enabled, "directory": str(directory), "interval": 10},
        )()


def test_checkpoint_roundtrip(tmp_path: Path):
    ckpt = Checkpoint(_Cfg(tmp_path / "ckpt"))
    chapters = [{"title": "操作系统", "content": "进程与线程"}]
    ckpt.save(current_chapter=1, current_task="Finished chapter 1", chapters=chapters)
    ckpt.add_progress(0, "进程与线程")

    state = ckpt.resume()
    assert state["chapter"] == 1
    assert state["task"] == "Finished chapter 1"
    assert state["chapters"][0]["title"] == "操作系统"
    assert state["progress"][0]["index"] == 0
    assert json.loads((tmp_path / "ckpt" / "state.json").read_text(encoding="utf-8"))["chapter"] == 1


def test_checkpoint_disabled(tmp_path: Path):
    ckpt = Checkpoint(_Cfg(tmp_path / "ckpt", enabled=False))
    ckpt.save(current_chapter=2, current_task="skip", chapters=[])
    assert ckpt.resume() == {"chapter": 0}
    assert not (tmp_path / "ckpt" / "state.json").exists()
