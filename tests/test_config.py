import os

from config import load_config


def test_load_config_defaults(tmp_path):
    config_file = tmp_path / "config.yaml"
    config_file.write_text("book:\n  title: 测试教材\n", encoding="utf-8")
    cfg = load_config(config_file)
    assert cfg.book.title == "测试教材"
    assert cfg.endpoint.timeout == 60
    assert cfg.endpoint.max_retries == 3


def test_api_key_from_env(tmp_path, monkeypatch):
    config_file = tmp_path / "config.yaml"
    config_file.write_text("endpoint:\n  api_key: file-key\n", encoding="utf-8")
    monkeypatch.setenv("OPENAI_API_KEY", "env-key")
    cfg = load_config(config_file)
    assert cfg.endpoint.api_key == "env-key"
    monkeypatch.delenv("OPENAI_API_KEY")
    os.environ.pop("LLM_API_KEY", None)
    cfg = load_config(config_file)
    assert cfg.endpoint.api_key == "file-key"
