"""Claude API backend for LLM-based humanization."""

import os
import logging

from src.engines.base import HumanizeRequest, HumanizeResponse, HumanizerEngine

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are a text rewriter. Your ONLY job is to rewrite the given text so it sounds like a real human wrote it, while preserving the exact same meaning and information.

Rules you MUST follow:
1. PRESERVE all facts, data, arguments, and meaning exactly.
2. Write like a real person — use contractions, vary your sentence lengths, throw in the occasional short sentence or fragment.
3. Avoid AI-telltale patterns: no "delve", "moreover", "it's important to note", "in conclusion", "comprehensive", "crucial", "landscape", "realm".
4. Mix up sentence lengths. Some short. Some longer with multiple clauses that flow together naturally.
5. Use first person ("I think", "I've found") when it fits the tone.
6. Don't start every sentence the same way. Mix it up.
7. Be direct. Cut filler. Say things plainly.
8. Output ONLY the rewritten text. No explanations, no preamble, no "Here's the rewritten version:".

Tone: {tone}
Strength: {strength}/5 (higher = more aggressive rewriting, lower = more conservative)"""


class ClaudeBackend(HumanizerEngine):
    """Uses the Anthropic Claude API for high-quality text humanization."""

    def __init__(self, model: str = "claude-sonnet-4-20250514", temperature: float = 0.85):
        self._model = model
        self._temperature = temperature
        self._client = None

    @property
    def name(self) -> str:
        return "claude"

    def is_available(self) -> bool:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return False
        try:
            import anthropic  # noqa: F401
            return True
        except ImportError:
            return False

    def _get_client(self):
        if self._client is None:
            import anthropic
            self._client = anthropic.Anthropic()
        return self._client

    def humanize(self, request: HumanizeRequest) -> HumanizeResponse:
        """Send text to Claude for humanization."""
        if not self.is_available():
            return HumanizeResponse(
                text=request.text,
                engine_used=self.name,
                success=False,
                error="Claude API not available (missing key or anthropic package)",
            )

        system_prompt = _SYSTEM_PROMPT.format(
            tone=request.tone,
            strength=request.strength,
        )

        user_prompt = f"Rewrite this text to sound human-written:\n\n{request.text}"

        try:
            client = self._get_client()
            response = client.messages.create(
                model=self._model,
                max_tokens=len(request.text) * 2 + 500,
                temperature=self._temperature,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
            )

            output_text = response.content[0].text.strip()
            tokens_used = (
                response.usage.input_tokens + response.usage.output_tokens
            )

            return HumanizeResponse(
                text=output_text,
                engine_used=self.name,
                success=True,
                tokens_used=tokens_used,
            )

        except Exception as e:
            logger.warning(f"Claude API call failed: {e}")
            return HumanizeResponse(
                text=request.text,
                engine_used=self.name,
                success=False,
                error=str(e),
            )
