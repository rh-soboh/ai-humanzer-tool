"""LLM engine coordinator - manages backend selection, fallback, and retry logic."""

import logging
from typing import Any

from src.core.config import load_config
from src.engines.base import HumanizeRequest, HumanizeResponse, HumanizerEngine
from src.engines.claude_backend import ClaudeBackend
from src.engines.ollama_backend import OllamaBackend

logger = logging.getLogger(__name__)


class LLMEngine(HumanizerEngine):
    """
    Coordinates LLM backends with fallback and retry logic.

    Tries primary engine first (Claude by default), falls back to secondary
    (Ollama), and gracefully degrades to rules-only if neither is available.
    """

    def __init__(self, config: dict[str, Any] | None = None):
        if config is None:
            config = load_config()

        engine_cfg = config.get("engine", {})
        self._primary_name = engine_cfg.get("primary", "claude")
        self._fallback_name = engine_cfg.get("fallback", "ollama")
        self._max_retries = engine_cfg.get("claude", {}).get("max_retries", 3)

        # Initialize backends
        claude_cfg = engine_cfg.get("claude", {})
        ollama_cfg = engine_cfg.get("ollama", {})

        self._backends: dict[str, HumanizerEngine] = {
            "claude": ClaudeBackend(
                model=claude_cfg.get("model", "claude-sonnet-4-20250514"),
                temperature=claude_cfg.get("temperature", 0.85),
            ),
            "ollama": OllamaBackend(
                model=ollama_cfg.get("model", "mistral"),
                host=ollama_cfg.get("host", "http://localhost:11434"),
            ),
        }

    @property
    def name(self) -> str:
        return "llm"

    def is_available(self) -> bool:
        """Returns True if at least one LLM backend is available."""
        return any(b.is_available() for b in self._backends.values())

    def get_available_backend(self, force_engine: str | None = None) -> HumanizerEngine | None:
        """Get the best available backend, respecting preference order."""
        if force_engine and force_engine in self._backends:
            backend = self._backends[force_engine]
            if backend.is_available():
                return backend
            return None

        # Try primary
        primary = self._backends.get(self._primary_name)
        if primary and primary.is_available():
            return primary

        # Try fallback
        fallback = self._backends.get(self._fallback_name)
        if fallback and fallback.is_available():
            return fallback

        # Try any available
        for backend in self._backends.values():
            if backend.is_available():
                return backend

        return None

    def humanize(
        self,
        request: HumanizeRequest,
        force_engine: str | None = None,
    ) -> HumanizeResponse:
        """
        Humanize text using the best available LLM backend.

        Includes retry logic: if the first attempt fails, retries with
        the same backend or falls back to the next available one.
        """
        backend = self.get_available_backend(force_engine)
        if backend is None:
            return HumanizeResponse(
                text=request.text,
                engine_used="none",
                success=False,
                error="No LLM backend available (neither Claude API nor Ollama)",
            )

        # Try with retries
        last_error = None
        for attempt in range(self._max_retries):
            response = backend.humanize(request)
            if response.success:
                return response
            last_error = response.error
            logger.info(
                f"LLM attempt {attempt + 1}/{self._max_retries} failed "
                f"with {backend.name}: {last_error}"
            )

            # On failure, try fallback backend
            if attempt == 0 and not force_engine:
                fallback = self._get_fallback(backend.name)
                if fallback and fallback.is_available():
                    logger.info(f"Switching to fallback engine: {fallback.name}")
                    backend = fallback

        return HumanizeResponse(
            text=request.text,
            engine_used=backend.name,
            success=False,
            error=f"All LLM attempts failed. Last error: {last_error}",
        )

    def _get_fallback(self, current_name: str) -> HumanizerEngine | None:
        """Get a fallback backend different from the current one."""
        for name, backend in self._backends.items():
            if name != current_name:
                return backend
        return None
