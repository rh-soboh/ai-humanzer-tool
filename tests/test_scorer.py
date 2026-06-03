"""Tests for the AI detection scorer."""

import pytest

from src.core.scorer import ScoreResult, score_text


class TestScoreText:
    def test_empty_text(self):
        result = score_text("")
        assert isinstance(result, ScoreResult)
        assert result.overall_score >= 0

    def test_ai_text_scores_high(self):
        ai_text = (
            "In today's rapidly evolving technological landscape, artificial intelligence "
            "has emerged as a transformative force. It is important to note that the "
            "implications extend far beyond automation. Moreover, the proliferation of "
            "AI-driven solutions has facilitated unprecedented advancements. Furthermore, "
            "these developments underscore the crucial role innovation plays. In conclusion, "
            "it is evident that artificial intelligence will continue to be a pivotal catalyst."
        )
        result = score_text(ai_text)
        assert result.overall_score >= 50
        assert result.is_likely_ai or result.is_borderline

    def test_human_text_scores_low(self):
        human_text = (
            "I've been thinking about this for a while and honestly? AI isn't going "
            "to replace writers. Not the good ones anyway. The thing people miss is "
            "that writing isn't just information delivery. It's personality. It's the "
            "weird tangent you go on. Can AI do that? Sort of. But it always feels smooth. "
            "Too polished. Like a hotel lobby."
        )
        result = score_text(human_text)
        assert result.overall_score < 60

    def test_score_result_label(self):
        result = score_text("Hello world.")
        assert result.label is not None
        assert len(result.label) > 0

    def test_pattern_penalty_increases_score(self):
        without_patterns = "Dogs are great pets because they are loyal and friendly."
        with_patterns = (
            "It is important to note that dogs are great pets. "
            "In today's fast-paced world, they provide comfort. "
            "Let's delve into why dogs are so popular."
        )
        score_clean = score_text(without_patterns)
        score_patterned = score_text(with_patterns)
        assert score_patterned.pattern_penalty > score_clean.pattern_penalty

    def test_contractions_reduce_score(self):
        no_contractions = "It is not clear why this does not work. They will not stop."
        with_contractions = "It's not clear why this doesn't work. They won't stop."
        score_formal = score_text(no_contractions)
        score_casual = score_text(with_contractions)
        assert score_casual.contraction_score <= score_formal.contraction_score


class TestScoreResultProperties:
    def test_is_likely_ai(self):
        result = ScoreResult(
            overall_score=75, vocabulary_diversity_score=0,
            sentence_variance_score=0, transition_density_score=0,
            perplexity_score=0, structure_uniformity_score=0,
            contraction_score=0, first_person_score=0,
            pattern_penalty=0, label="test",
        )
        assert result.is_likely_ai is True
        assert result.is_borderline is False

    def test_is_borderline(self):
        result = ScoreResult(
            overall_score=45, vocabulary_diversity_score=0,
            sentence_variance_score=0, transition_density_score=0,
            perplexity_score=0, structure_uniformity_score=0,
            contraction_score=0, first_person_score=0,
            pattern_penalty=0, label="test",
        )
        assert result.is_likely_ai is False
        assert result.is_borderline is True
