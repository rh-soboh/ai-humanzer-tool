"""Ollama local LLM backend for offline humanization."""

import logging

from src.engines.base import HumanizeRequest, HumanizeResponse, HumanizerEngine

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are a text rewriter. Rewrite the given text so it sounds naturally human-written. Preserve all meaning and facts exactly.

Key rules:
- Use contractions (don't, won't, it's)
- Vary sentence lengths — mix short and long
- Avoid AI words: "delve", "moreover", "crucial", "comprehensive", "landscape", "utilize"
- Be direct and natural
- Use first person where appropriate
- Don't start sentences the same way
- Output ONLY the rewritten text, nothing else

Tone: {tone}
Rewriting strength: {strength}/5"""


class OllamaBackend(HumanizerEngine):
    """Uses a locally-running Ollama instance for text humanization."""

    def __init__(self, model: str = "mistral", host: str = "http://localhost:11434"):
        self._model = model
        self._host = host
        self._client = None

    @property
    def name(self) -> str:
        return "ollama"

    def is_available(self) -> bool:
        try:
            import ollama
            client = ollama.Client(host=self._host)
            client.list()
            return True
        except Exception:
            return False

    def _get_client(self):
        if self._client is None:
            import ollama
            self._client = ollama.Client(host=self._host)
        return self._client

    def humanize(self, request: HumanizeRequest) -> HumanizeResponse:
        """Send text to local Ollama for humanization."""
        if not self.is_available():
            return HumanizeResponse(
                text=request.text,
                engine_used=self.name,
                success=False,
                error="Ollama not available (not running or ollama package missing)",
            )

        system_prompt = _SYSTEM_PROMPT.format(
            tone=request.tone,
            strength=request.strength,
        )

        user_prompt = f"Rewrite this text to sound human-written:\n\n{request.text}"

        try:
            client = self._get_client()
            response = client.chat(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                options={"temperature": 0.85, "num_predict": len(request.text) * 2},
            )

            output_text = response["message"]["content"].strip()

            # Clean up common Ollama quirks (sometimes adds preamble)
            output_text = _clean_ollama_output(output_text, request.text)

            return HumanizeResponse(
                text=output_text,
                engine_used=self.name,
                success=True,
            )

        except Exception as e:
            logger.warning(f"Ollama call failed: {e}")
            return HumanizeResponse(
                text=request.text,
                engine_used=self.name,
                success=False,
                error=str(e),
            )


def _clean_ollama_output(output: str, original: str) -> str:
    """Remove common artifacts from Ollama responses."""
    lines = output.split('\n')

    # Remove common preamble lines
    skip_prefixes = [
        "here's", "here is", "sure", "of course", "certainly",
        "rewritten", "the rewritten", "below is",
    ]
    while lines and any(lines[0].lower().startswith(p) for p in skip_prefixes):
        lines.pop(0)

    # Remove trailing lines that are meta-commentary
    skip_suffixes = [
        "i hope", "let me know", "feel free", "is there anything",
    ]
    while lines and any(lines[-1].lower().startswith(p) for p in skip_suffixes):
        lines.pop()

    result = '\n'.join(lines).strip()

    # If output is empty or way too short, return original
    if len(result) < len(original) * 0.3:
        return original

    return result
