import json
import logging
import time
import urllib.error
import urllib.request
from typing import Dict, Iterable, List, Optional

logger = logging.getLogger(__name__)

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class LLMError(RuntimeError):
    """Raised when an LLM HTTP request fails after retries."""


def resolve_chat_url(endpoint_url: str, provider: str) -> str:
    url = (endpoint_url or "").rstrip("/")
    if provider == "ollama":
        if not url:
            return "http://localhost:11434/api/chat"
        if url.endswith("/api/chat"):
            return url
        return f"{url}/api/chat"
    if not url:
        return "https://api.openai.com/v1/chat/completions"
    if url.endswith("/chat/completions"):
        return url
    return f"{url}/chat/completions"


class LLM:
    def __init__(self, config):
        self.provider = config.model.provider
        self.model = config.model.name
        self.temperature = config.model.temperature
        self.max_tokens = config.model.max_tokens
        self.api_key = config.endpoint.api_key
        self.timeout = getattr(config.endpoint, "timeout", 60)
        self.max_retries = getattr(config.endpoint, "max_retries", 3)
        self.chat_url = resolve_chat_url(config.endpoint.url, self.provider)

    def _headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _payload(self, messages: List[dict], stream: bool) -> dict:
        if self.provider == "ollama":
            return {
                "model": self.model,
                "messages": messages,
                "stream": stream,
                "options": {
                    "temperature": self.temperature,
                    "num_ctx": self.max_tokens,
                },
            }
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if stream:
            data["stream"] = True
        return data

    def _messages(self, prompt: str, system: Optional[str] = None) -> List[dict]:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return messages

    def _open(self, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self.chat_url, data=body, headers=self._headers())
        last_error = None
        attempts = self.max_retries + 1
        for attempt in range(attempts):
            try:
                return urllib.request.urlopen(req, timeout=self.timeout)
            except urllib.error.HTTPError as exc:
                last_error = exc
                retryable = exc.code in RETRYABLE_STATUS
                if not retryable or attempt >= attempts - 1:
                    raise LLMError(f"LLM HTTP {exc.code}: {exc.reason}") from exc
            except urllib.error.URLError as exc:
                last_error = exc
                if attempt >= attempts - 1:
                    raise LLMError(f"LLM request failed: {exc.reason}") from exc
            delay = 2 ** attempt
            logger.warning(
                "LLM request failed (attempt %s/%s), retrying in %ss: %s",
                attempt + 1,
                attempts,
                delay,
                last_error,
            )
            time.sleep(delay)
        raise LLMError(f"LLM request failed: {last_error}")

    def generate(self, prompt: str, system: Optional[str] = None) -> str:
        payload = self._payload(self._messages(prompt, system), stream=False)
        with self._open(payload) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        if self.provider == "ollama":
            return result["message"]["content"]
        return result["choices"][0]["message"]["content"]

    def stream(self, prompt: str, system: Optional[str] = None) -> Iterable[str]:
        payload = self._payload(self._messages(prompt, system), stream=True)
        with self._open(payload) as resp:
            if self.provider == "ollama":
                yield from self._iter_ollama_stream(resp)
            else:
                yield from self._iter_openai_stream(resp)

    @staticmethod
    def _iter_ollama_stream(resp) -> Iterable[str]:
        for raw in resp:
            line = raw.decode("utf-8").strip()
            if not line:
                continue
            try:
                chunk = json.loads(line)
            except json.JSONDecodeError:
                continue
            content = chunk.get("message", {}).get("content", "")
            if content:
                yield content
            if chunk.get("done"):
                break

    @staticmethod
    def _iter_openai_stream(resp) -> Iterable[str]:
        for raw in resp:
            line = raw.decode("utf-8").strip()
            if not line.startswith("data: "):
                continue
            data = line[6:]
            if data == "[DONE]":
                break
            try:
                chunk = json.loads(data)
            except json.JSONDecodeError:
                continue
            choices = chunk.get("choices") or [{}]
            content = choices[0].get("delta", {}).get("content", "")
            if content:
                yield content
