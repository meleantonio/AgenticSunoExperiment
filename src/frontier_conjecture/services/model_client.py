"""Model client: abstract interface and implementations (OpenAI, Anthropic, Google, etc.)."""

import os
from abc import ABC, abstractmethod
from enum import Enum
from typing import Any

import structlog

logger = structlog.get_logger(__name__)


class LLMProvider(str, Enum):
    """Supported LLM providers for completion and LaTeX-to-Lean conversion."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    STUB = "stub"


class ModelRole(str, Enum):
    """Routing: formal proof vs reasoning/decomposition."""

    FORMAL_PROOF = "formal_proof"
    REASONING = "reasoning"


class ModelClient(ABC):
    """Abstract client for LLM calls (proof script or reasoning)."""

    @abstractmethod
    def complete(
        self,
        prompt: str,
        *,
        max_tokens: int = 1024,
        stop: list[str] | None = None,
    ) -> str:
        """Return model completion for the given prompt."""
        ...


class OpenAIModelClient(ModelClient):
    """OpenAI-compatible API (OpenAI, vLLM, TGI). Optional budget cap."""

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str = "gpt-4o-mini",
        max_calls_per_run: int | None = None,
    ) -> None:
        self.base_url = base_url or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.model = model
        self._max_calls = max_calls_per_run or int(os.environ.get("MAX_API_CALLS_PER_RUN", "0") or "0")
        self._call_count = 0

    def complete(
        self,
        prompt: str,
        *,
        max_tokens: int = 1024,
        stop: list[str] | None = None,
    ) -> str:
        """Call chat completions and return content."""
        try:
            import httpx
        except ImportError:
            return ""
        url = f"{self.base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.0,
        }
        if stop:
            payload["stop"] = stop
        if self._max_calls > 0 and self._call_count >= self._max_calls:
            logger.warning("API budget exhausted", max_calls=self._max_calls)
            return ""
        try:
            self._call_count += 1
            with httpx.Client(timeout=60.0) as client:
                r = client.post(url, json=payload, headers=headers)
                r.raise_for_status()
                data = r.json()
                return data["choices"][0]["message"]["content"].strip()
        except Exception as e:
            logger.warning("OpenAI completion failed", error=str(e))
            return ""


class AnthropicModelClient(ModelClient):
    """Anthropic Claude API client."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str = "claude-sonnet-4-20250514",
        max_calls_per_run: int | None = None,
    ) -> None:
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.model = model
        self._max_calls = max_calls_per_run or int(os.environ.get("MAX_API_CALLS_PER_RUN", "0") or "0")
        self._call_count = 0

    def complete(
        self,
        prompt: str,
        *,
        max_tokens: int = 1024,
        stop: list[str] | None = None,
    ) -> str:
        """Call Anthropic Messages API and return content."""
        try:
            import httpx
        except ImportError:
            return ""
        if self._max_calls > 0 and self._call_count >= self._max_calls:
            logger.warning("API budget exhausted", max_calls=self._max_calls)
            return ""
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": min(max_tokens, 8192),
        }
        try:
            self._call_count += 1
            with httpx.Client(timeout=90.0) as client:
                r = client.post(url, json=payload, headers=headers)
                r.raise_for_status()
                data = r.json()
                content = data.get("content", [])
                if content and isinstance(content[0].get("text"), str):
                    return content[0]["text"].strip()
                return ""
        except Exception as e:
            logger.warning("Anthropic completion failed", error=str(e))
            return ""


class GoogleModelClient(ModelClient):
    """Google Gemini API client (generativelanguage.googleapis.com)."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str = "gemini-2.0-flash",
        max_calls_per_run: int | None = None,
    ) -> None:
        self.api_key = api_key or os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY", "")
        self.model = model
        self._max_calls = max_calls_per_run or int(os.environ.get("MAX_API_CALLS_PER_RUN", "0") or "0")
        self._call_count = 0

    def complete(
        self,
        prompt: str,
        *,
        max_tokens: int = 1024,
        stop: list[str] | None = None,
    ) -> str:
        """Call Gemini generateContent and return text."""
        try:
            import httpx
        except ImportError:
            return ""
        if self._max_calls > 0 and self._call_count >= self._max_calls:
            logger.warning("API budget exhausted", max_calls=self._max_calls)
            return ""
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        headers = {"Content-Type": "application/json"}
        params = {"key": self.api_key}
        payload: dict[str, Any] = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "maxOutputTokens": max_tokens,
                "temperature": 0.0,
            },
        }
        if stop:
            payload["generationConfig"]["stopSequences"] = stop
        try:
            self._call_count += 1
            with httpx.Client(timeout=90.0) as client:
                r = client.post(url, json=payload, headers=headers, params=params)
                r.raise_for_status()
                data = r.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts and isinstance(parts[0].get("text"), str):
                        return parts[0]["text"].strip()
                return ""
        except Exception as e:
            logger.warning("Google completion failed", error=str(e))
            return ""


class StubModelClient(ModelClient):
    """Stub that returns a fixed string (for tests / no API)."""

    def __init__(self, response: str = "sorry") -> None:
        self.response = response

    def complete(
        self,
        prompt: str,
        *,
        max_tokens: int = 1024,
        stop: list[str] | None = None,
    ) -> str:
        return self.response


def get_model_client_for_provider(
    provider: LLMProvider,
    *,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
    max_calls_per_run: int | None = None,
) -> ModelClient:
    """
    Return a ModelClient for the given provider and optional model/key overrides.
    Uses env vars when api_key or model are not passed.
    """
    if provider == LLMProvider.STUB:
        return StubModelClient(response="(stub: no API key configured)")
    if provider == LLMProvider.OPENAI:
        return OpenAIModelClient(
            base_url=base_url,
            api_key=api_key,
            model=model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
            max_calls_per_run=max_calls_per_run,
        )
    if provider == LLMProvider.ANTHROPIC:
        if not (api_key or os.environ.get("ANTHROPIC_API_KEY")):
            return StubModelClient(response="(stub: set ANTHROPIC_API_KEY)")
        return AnthropicModelClient(
            api_key=api_key,
            model=model or os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
            max_calls_per_run=max_calls_per_run,
        )
    if provider == LLMProvider.GOOGLE:
        if not (api_key or os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")):
            return StubModelClient(response="(stub: set GOOGLE_API_KEY or GEMINI_API_KEY)")
        return GoogleModelClient(
            api_key=api_key,
            model=model or os.environ.get("GOOGLE_MODEL", "gemini-2.0-flash"),
            max_calls_per_run=max_calls_per_run,
        )
    return StubModelClient()


def get_model_client(
    role: ModelRole,
    *,
    formal_proof_endpoint: str | None = None,
    reasoning_model: str = "gpt-4o-mini",
) -> ModelClient:
    """
    Model router: return client for the given role.
    Formal proof -> local/hosted prover endpoint; reasoning -> API with budget.
    """
    if role == ModelRole.FORMAL_PROOF:
        endpoint = formal_proof_endpoint or os.environ.get("FORMAL_PROOF_ENDPOINT")
        if endpoint:
            return OpenAIModelClient(base_url=endpoint, model=os.environ.get("FORMAL_PROOF_MODEL", "deepseek-prover"))
        return StubModelClient(response="sorry")
    if role == ModelRole.REASONING:
        if os.environ.get("OPENAI_API_KEY"):
            return OpenAIModelClient(model=reasoning_model)
        return StubModelClient(response="")
    return StubModelClient()
