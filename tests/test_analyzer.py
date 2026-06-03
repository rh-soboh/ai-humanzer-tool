"""Tests for the text analyzer module."""

import pytest

from src.core.analyzer import TextAnalysis, analyze_text


class TestAnalyzeText:
    def test_empty_text(self):
        result = analyze_text("")
        assert result.word_count == 0
        assert result.sentence_count == 0

    def test_basic_metrics(self):
        text = "This is a simple test. It has two sentences."
        result = analyze_text(text)
        assert result.word_count > 0
        assert result.sentence_count == 2
        assert result.paragraph_count == 1

    def test_ai_text_has_high_pattern_count(self):
        ai_text = (
            "In today's rapidly evolving technological landscape, it is important "
            "to note that artificial intelligence plays a crucial role in modern society. "
            "Furthermore, the comprehensive nature of these systems facilitates "
            "unprecedented advancements. In conclusion, we must leverage these "
            "cutting-edge technologies."
        )
        result = analyze_text(ai_text)
        assert result.ai_word_count > 0
        assert len(result.detected_ai_patterns) > 0

    def test_human_text_has_lower_ai_density(self):
        human_text = (
            "I've been thinking about this for a while. AI tools are cool, "
            "but they're not going to replace good writing. The thing is, "
            "writing has personality. It's messy and weird sometimes. "
            "And that's what makes it human."
        )
        result = analyze_text(human_text)
        assert result.contraction_ratio > 0
        assert result.first_person_ratio > 0

    def test_vocabulary_diversity(self):
        repetitive = "the the the the the dog dog dog cat cat"
        diverse = "elephants roamed freely across the vast golden savannah yesterday"
        result_rep = analyze_text(repetitive)
        result_div = analyze_text(diverse)
        assert result_div.vocabulary_diversity > result_rep.vocabulary_diversity

    def test_sentence_length_std(self):
        uniform = "This is a medium sentence. This is another medium one. Here is yet another one."
        varied = "Short. This one is a much longer sentence with several additional words in it. Yep."
        result_uni = analyze_text(uniform)
        result_var = analyze_text(varied)
        assert result_var.sentence_length_std > result_uni.sentence_length_std

    def test_detects_transition_patterns(self):
        text = "It's important to note that this matters. Let's delve into the details."
        result = analyze_text(text)
        patterns = result.detected_ai_patterns
        assert any("hedging_opener" in p for p in patterns) or any("dive_pattern" in p for p in patterns)

    def test_passive_voice_detection(self):
        passive = "The ball was thrown by the boy. The cake was eaten."
        active = "The boy threw the ball. She ate the cake."
        result_pass = analyze_text(passive)
        result_act = analyze_text(active)
        assert result_pass.passive_voice_ratio > result_act.passive_voice_ratio


class TestTextAnalysisDataclass:
    def test_defaults(self):
        analysis = TextAnalysis()
        assert analysis.word_count == 0
        assert analysis.detected_ai_patterns == []
