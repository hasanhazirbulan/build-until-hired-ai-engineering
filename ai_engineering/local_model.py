"""Bounded, local-only structured inference shared by Days 10 and 12."""
import json
from urllib.error import URLError
from urllib.request import Request, urlopen


class ModelUnavailable(RuntimeError):
    """The configured local inference backend could not complete."""


class OllamaJSON:
    def __init__(self, model: str):
        if not model.strip():
            raise ValueError("Choose a model name.")
        self.model = model

    def __call__(self, system: str, data: dict, schema: dict) -> str:
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": json.dumps(data, ensure_ascii=False)}],
            "format": schema, "stream": False,
            "options": {"temperature": 0, "num_predict": 1500},
        }
        request = Request("http://127.0.0.1:11434/api/chat",
                          data=json.dumps(payload).encode(),
                          headers={"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=90) as response:
                envelope = json.loads(response.read(1_000_001))
            raw = envelope["message"]["content"]
        except (URLError, TimeoutError, ValueError, KeyError, TypeError) as exc:
            raise ModelUnavailable("Local Ollama request failed; check model and server.") from exc
        if not isinstance(raw, str) or len(raw) > 50_000:
            raise ModelUnavailable("Invalid or oversized model response.")
        return raw
