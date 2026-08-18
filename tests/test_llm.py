from generator.llm import resolve_chat_url


def test_openai_url_keeps_v1():
    url = resolve_chat_url(
        "https://api.openai.com/v1/chat/completions",
        "openai",
    )
    assert url == "https://api.openai.com/v1/chat/completions"


def test_openai_url_appends_chat_completions():
    url = resolve_chat_url("https://api.openai.com/v1", "openai")
    assert url == "https://api.openai.com/v1/chat/completions"


def test_openai_default_url():
    assert resolve_chat_url("", "openai") == "https://api.openai.com/v1/chat/completions"


def test_ollama_url():
    assert resolve_chat_url("http://localhost:11434", "ollama") == "http://localhost:11434/api/chat"
    assert resolve_chat_url("http://localhost:11434/api/chat", "ollama") == "http://localhost:11434/api/chat"
