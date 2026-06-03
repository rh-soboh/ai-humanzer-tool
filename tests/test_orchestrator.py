"""Tests for the orchestrator pipeline."""

import pytest

from src.core.orchestrator import Orchestrator, PipelineResult


class TestOrchestrator:
    def setup_method(self):
        self.orchestrator = Orchestrator()

    def test_empty_text(self):
        result = self.orchestrator.humanize("")
        assert result.success is False
        assert result.error == "Empty input text"

    def test_already_human_text(self):
        text = (
            "I've been thinking about this for a while. Honestly, AI tools "
            "are cool but they're not magic. The thing is, good writing has "
            "personality. It's messy sometimes. And that's okay."
        )
        result = self.orchestrator.humanize(text)
        assert result.success is True

    def test_rules_only_mode(self):
        text = (
            "It is important to note that artificial intelligence has facilitated "
            "unprecedented advancements in the realm of technology. Furthermore, "
            "these comprehensive solutions leverage cutting-edge innovations."
        )
        result = self.orchestrator.humanize(text, no_llm=True)
        assert result.success is True
        assert result.engine_used == "rules-only"
        assert "rules" in result.stages_applied

    def test_score_improvement_with_rules(self):
        ai_text = (
            "In today's rapidly evolving landscape, it is crucial to understand "
            "the multifaceted implications. Moreover, the comprehensive nature of "
            "these solutions facilitates unprecedented growth. Furthermore, leveraging "
            "cutting-edge technologies is paramount for success. In conclusion, "
            "organizations must navigate these complexities strategically."
        )
        result = self.orchestrator.humanize(ai_text, no_llm=True, strength=5)
        assert result.success is True
        # Rules should reduce the AI score
        assert result.post_score.overall_score <= result.pre_score.overall_score

    def test_tone_parameter(self):
        text = (
            "It is important to note that this technology is comprehensive "
            "and facilitates robust outcomes in the realm of innovation."
        )
        result = self.orchestrator.humanize(text, tone="casual", no_llm=True)
        assert result.success is True

    def test_strength_parameter(self):
        text = "We must utilize these tools to facilitate better outcomes."
        result_low = self.orchestrator.humanize(text, strength=1, no_llm=True)
        result_high = self.orchestrator.humanize(text, strength=5, no_llm=True)
        assert result_low.success is True
        assert result_high.success is True

    def test_pipeline_result_properties(self):
        text = (
            "Moreover, the comprehensive platform leverages cutting-edge AI "
            "to facilitate unprecedented advancements in the realm of technology."
        )
        result = self.orchestrator.humanize(text, no_llm=True)
        assert isinstance(result.score_improvement, float)
        assert result.original_text == text
        assert result.humanized_text != "" or result.original_text != ""
