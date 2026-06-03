"""Rule-based humanization engine - applies deterministic transformations."""

from src.engines.base import HumanizeRequest, HumanizeResponse, HumanizerEngine
from src.rules.burstiness import inject_burstiness
from src.rules.patterns import remove_ai_patterns
from src.rules.sentence_structure import vary_sentence_structure
from src.rules.tone import apply_tone
from src.rules.vocabulary import replace_ai_vocabulary


class RuleEngine(HumanizerEngine):
    """Applies rule-based transformations without any LLM calls."""

    @property
    def name(self) -> str:
        return "rules-only"

    def is_available(self) -> bool:
        return True

    def humanize(self, request: HumanizeRequest) -> HumanizeResponse:
        """Apply the full rule-based transformation pipeline."""
        try:
            text = request.text

            # Stage 1: Remove AI patterns and transition phrases
            text = remove_ai_patterns(text, strength=request.strength)

            # Stage 2: Replace AI vocabulary
            text = replace_ai_vocabulary(text, strength=request.strength)

            # Stage 3: Vary sentence structure
            text = vary_sentence_structure(text, strength=request.strength)

            # Stage 4: Inject burstiness (sentence length variation)
            text = inject_burstiness(text, strength=request.strength)

            # Stage 5: Apply tone adjustments
            text = apply_tone(text, tone=request.tone, strength=request.strength)

            return HumanizeResponse(
                text=text.strip(),
                engine_used=self.name,
                success=True,
            )
        except Exception as e:
            return HumanizeResponse(
                text=request.text,
                engine_used=self.name,
                success=False,
                error=str(e),
            )
