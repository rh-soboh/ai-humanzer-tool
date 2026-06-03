"""Orchestrator - coordinates the full humanization pipeline."""

import logging
from dataclasses import dataclass, field
from typing import Any

from src.core.analyzer import TextAnalysis, analyze_text
from src.core.config import load_config
from src.core.scorer import ScoreResult, score_from_analysis, score_text
from src.engines.base import HumanizeRequest, HumanizeResponse
from src.engines.llm_engine import LLMEngine
from src.engines.rule_engine import RuleEngine

logger = logging.getLogger(__name__)


@dataclass
class PipelineResult:
    """Full result of the humanization pipeline."""

    original_text: str
    humanized_text: str
    pre_score: ScoreResult
    post_score: ScoreResult
    engine_used: str
    iterations: int
    success: bool
    stages_applied: list[str] = field(default_factory=list)
    error: str | None = None

    @property
    def score_improvement(self) -> float:
        return self.pre_score.overall_score - self.post_score.overall_score


class Orchestrator:
    """
    Main pipeline coordinator.

    Runs the full multi-stage humanization pipeline:
    1. Analyze input text
    2. Pre-score for AI-likeness
    3. Apply rule-based transformations
    4. Apply LLM paraphrasing (if available)
    5. Post-score and iterate if needed
    """

    def __init__(self, config: dict[str, Any] | None = None):
        self._config = config or load_config()
        self._rule_engine = RuleEngine()
        self._llm_engine = LLMEngine(self._config)

        humanizer_cfg = self._config.get("humanizer", {})
        self._max_iterations = humanizer_cfg.get("max_iterations", 3)
        self._target_score = humanizer_cfg.get("target_score", 30)
        self._default_strength = humanizer_cfg.get("default_strength", 3)
        self._default_tone = humanizer_cfg.get("default_tone", "professional")

    def humanize(
        self,
        text: str,
        tone: str | None = None,
        strength: int | None = None,
        engine: str | None = None,
        no_llm: bool = False,
    ) -> PipelineResult:
        """
        Run the full humanization pipeline.

        Args:
            text: Input text to humanize.
            tone: Writing tone (academic/casual/professional/student).
            strength: Humanization aggressiveness 1-5.
            engine: Force a specific LLM engine (claude/ollama).
            no_llm: Skip LLM step entirely, rules only.

        Returns:
            PipelineResult with full details.
        """
        if not text or not text.strip():
            empty_score = score_text("")
            return PipelineResult(
                original_text=text,
                humanized_text=text,
                pre_score=empty_score,
                post_score=empty_score,
                engine_used="none",
                iterations=0,
                success=False,
                error="Empty input text",
            )

        tone = tone or self._default_tone
        strength = strength or self._default_strength
        stages_applied = []

        # Stage 1: Analyze
        analysis = analyze_text(text)
        logger.info(
            f"Analysis: {analysis.word_count} words, "
            f"{analysis.sentence_count} sentences, "
            f"AI patterns: {len(analysis.detected_ai_patterns)}"
        )

        # Stage 2: Pre-score
        pre_score = score_from_analysis(analysis, self._config)
        logger.info(f"Pre-score: {pre_score.overall_score} ({pre_score.label})")
        stages_applied.append("analyze")
        stages_applied.append("pre-score")

        # If already human-sounding, apply minimal changes
        if pre_score.overall_score < self._target_score:
            return PipelineResult(
                original_text=text,
                humanized_text=text,
                pre_score=pre_score,
                post_score=pre_score,
                engine_used="none",
                iterations=0,
                success=True,
                stages_applied=stages_applied,
            )

        # Stage 3: Rule-based transforms
        request = HumanizeRequest(
            text=text,
            tone=tone,
            strength=strength,
        )
        rule_result = self._rule_engine.humanize(request)
        current_text = rule_result.text
        stages_applied.append("rules")
        logger.info("Rule-based transforms applied")

        # If no_llm mode or LLM not available, return after rules
        if no_llm or (engine == "rules-only"):
            post_score = score_text(current_text)
            return PipelineResult(
                original_text=text,
                humanized_text=current_text,
                pre_score=pre_score,
                post_score=post_score,
                engine_used="rules-only",
                iterations=1,
                success=True,
                stages_applied=stages_applied,
            )

        # Stage 4 & 5: LLM paraphrasing with iteration
        best_text = current_text
        best_score = score_text(current_text)
        engine_used = "rules-only"
        iterations = 0

        for iteration in range(self._max_iterations):
            iterations += 1

            # Increase strength on retries
            iter_strength = min(5, strength + iteration)
            llm_request = HumanizeRequest(
                text=current_text,
                tone=tone,
                strength=iter_strength,
            )

            llm_response = self._llm_engine.humanize(llm_request, force_engine=engine)

            if not llm_response.success:
                logger.warning(f"LLM iteration {iteration + 1} failed: {llm_response.error}")
                break

            stages_applied.append(f"llm-{llm_response.engine_used}")
            engine_used = llm_response.engine_used
            current_text = llm_response.text

            # Post-score
            post_score = score_text(current_text)
            logger.info(
                f"Iteration {iteration + 1}: score {post_score.overall_score} "
                f"(target: {self._target_score})"
            )

            # Keep best result
            if post_score.overall_score < best_score.overall_score:
                best_text = current_text
                best_score = post_score

            # Check if target reached
            if post_score.overall_score <= self._target_score:
                logger.info(f"Target score reached at iteration {iteration + 1}")
                break

        stages_applied.append("post-score")

        return PipelineResult(
            original_text=text,
            humanized_text=best_text,
            pre_score=pre_score,
            post_score=best_score,
            engine_used=engine_used,
            iterations=iterations,
            success=True,
            stages_applied=stages_applied,
        )
