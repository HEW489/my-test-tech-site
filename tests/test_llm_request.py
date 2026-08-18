import json
import urllib.error
from io import BytesIO

from config import EndpointConfig, ModelConfig
from generator.llm import LLM, LLMError


class _DummyConfig:
    def __init__(self):
        self.model = ModelConfig()
        self.endpoint = EndpointConfig(
            url="https://api.openai.com/v1/chat/completions",
            api_key="test-key",
            timeout=1,
            max_retries=2,
        )


class _FakeResponse(BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_generate_parses_openai_response(monkeypatch):
    llm = LLM(_DummyConfig())
    payload = {
        "choices": [{"message": {"content": "hello"}}]
    }

    def fake_urlopen(req, timeout=None):
        assert timeout == 1
        assert req.full_url.endswith("/v1/chat/completions")
        return _FakeResponse(json.dumps(payload).encode("utf-8"))

    monkeypatch.setattr("generator.llm.urllib.request.urlopen", fake_urlopen)
    assert llm.generate("ping", system="you are a tutor") == "hello"


def test_generate_retries_then_succeeds(monkeypatch):
    llm = LLM(_DummyConfig())
    attempts = {"n": 0}

    def fake_urlopen(req, timeout=None):
        attempts["n"] += 1
        if attempts["n"] < 2:
            raise urllib.error.URLError("temporary")
        payload = {"choices": [{"message": {"content": "ok"}}]}
        return _FakeResponse(json.dumps(payload).encode("utf-8"))

    monkeypatch.setattr("generator.llm.urllib.request.urlopen", fake_urlopen)
    monkeypatch.setattr("generator.llm.time.sleep", lambda _delay: None)
    assert llm.generate("ping") == "ok"
    assert attempts["n"] == 2


def test_generate_raises_after_retries(monkeypatch):
    llm = LLM(_DummyConfig())

    def fake_urlopen(req, timeout=None):
        raise urllib.error.URLError("down")

    monkeypatch.setattr("generator.llm.urllib.request.urlopen", fake_urlopen)
    monkeypatch.setattr("generator.llm.time.sleep", lambda _delay: None)
    try:
        llm.generate("ping")
        assert False, "expected LLMError"
    except LLMError as exc:
        assert "failed" in str(exc)
