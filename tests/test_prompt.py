from prompt import load_prompt


def test_load_system_prompt():
    text = load_prompt("system")
    assert "软考" in text
    assert load_prompt("system") is load_prompt("system")


def test_missing_prompt_returns_empty():
    assert load_prompt("does-not-exist") == ""
