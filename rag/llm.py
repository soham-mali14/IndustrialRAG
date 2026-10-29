"""
Phase 6 - LLM Integration

This module keeps LLM generation separate from the Phase 5 retrieval layer.
The default provider is Ollama, but the interface is intentionally small so
another local or remote provider can be added later without changing the RAG
pipeline contract.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from typing import Any, Dict, Optional
from urllib import error, request


@dataclass
class LLMResponse:
    """Normalized response returned by an LLM provider."""
    text: str
    model: str
    provider: str


class LLMError(RuntimeError):
    """Raised when the LLM provider cannot generate a response."""


class OllamaLLM:
    """Minimal Ollama HTTP client using Python's standard library."""

    def __init__(
        self,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: Optional[float] = None,
    ) -> None:
        self.model = model or os.getenv("OLLAMA_MODEL", "llama3.2")
        self.base_url = (base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
        self.timeout = float(timeout or os.getenv("OLLAMA_TIMEOUT", "120"))

    def generate(self, prompt: str) -> LLMResponse:
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        payload = json.dumps({
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }).encode("utf-8")

        req = request.Request(
            f"{self.base_url}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with request.urlopen(req, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except error.URLError as exc:
            raise LLMError(
                f"Could not connect to Ollama at {self.base_url}. "
                "Make sure Ollama is running and the selected model is installed."
            ) from exc
        except TimeoutError as exc:
            raise LLMError("The LLM request timed out.") from exc
        except json.JSONDecodeError as exc:
            raise LLMError("Ollama returned an invalid JSON response.") from exc

        text = str(data.get("response", "")).strip()
        if not text:
            raise LLMError("Ollama returned an empty response.")

        return LLMResponse(text=text, model=self.model, provider="ollama")


class MockLLM:
    """Deterministic LLM substitute for tests and offline development."""

    def __init__(self, response: str = "Mock LLM response.") -> None:
        self.response = response

    def generate(self, prompt: str) -> LLMResponse:
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")
        return LLMResponse(
            text=self.response,
            model="mock",
            provider="mock",
        )
