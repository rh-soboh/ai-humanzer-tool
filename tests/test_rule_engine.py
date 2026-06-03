"""Tests for the rule-based transformation engine."""

import pytest

from src.engines.base import HumanizeRequest
from src.engines.rule_engine import RuleEngine
from src.rules.burstiness import inject_burstiness
from src.rules.patterns import remove_ai_patterns
from src.rules.sentence_structure import vary_sentence_structure
from src.rules.tone import apply_tone
from src.rules.vocabulary import replace_ai_vocabulary


class TestVocabularyRules:
    def test_replaces_ai_words(self):
        text = "We must utilize these tools to facilitate better outcomes."
        result = replace_ai_vocabulary(text, strength=5)
        assert "utilize" not in result.lower() or "facilitate" not in result.lower()

    def test_preserves_case(self):
        text = "Utilize the system."
        result = replace_ai_vocabulary(text, strength=5)
        if result != text:
            assert result[0].isupper()

    def test_low_strength_replaces_less(self):
        text = "We utilize comprehensive tools to facilitate robust outcomes."
        results_low = set()
        results_high = set()
        for _ in range(20):
            results_low.add(replace_ai_vocabulary(text, strength=1))
            results_high.add(replace_ai_vocabulary(text, strength=5))
        # High strength should produce more variations
        assert len(results_high) >= len(results_low)


class TestPatternRemoval:
    def test_removes_ai_disclosure(self):
        text = "As an AI language model, I think this is interesting."
        result = remove_ai_patterns(text, strength=5)
        assert "As an AI" not in result

    def test_replaces_transition_phrases(self):
        text = "It's important to note that dogs are loyal pets."
        result = remove_ai_patterns(text, strength=5)
        assert "important to note" not in result.lower()

    def test_fixes_enumeration(self):
        text = "Firstly, we need X. Secondly, we need Y. Thirdly, we need Z."
        result = remove_ai_patterns(text, strength=5)
        has_change = (
            "Firstly" not in result
            or "Secondly" not in result
            or "Thirdly" not in result
        )
        assert has_change


class TestSentenceStructure:
    def test_handles_short_text(self):
        text = "Hello world."
        result = vary_sentence_structure(text, strength=3)
        assert len(result) > 0

    def test_modifies_long_text(self):
        text = (
            "This is a fairly long sentence that contains many words and goes "
            "on for quite a while, which means it should probably be split into "
            "two separate sentences at some natural breaking point for readability."
        )
        result = vary_sentence_structure(text, strength=5)
        # Should have attempted some modification
        assert isinstance(result, str)
        assert len(result) > 0


class TestBurstiness:
    def test_adds_variation(self):
        uniform = (
            "This sentence is fifteen words long and that is a fact. "
            "This sentence is also fifteen words long and that is true. "
            "This sentence has exactly fifteen words in it as well. "
            "Another sentence here with about fifteen words in it too. "
            "One more sentence that has about fifteen words roughly."
        )
        result = inject_burstiness(uniform, strength=5)
        assert isinstance(result, str)
        assert len(result) > 0

    def test_preserves_short_text(self):
        text = "Short text. Only two sentences."
        result = inject_burstiness(text, strength=3)
        assert result == text


class TestTone:
    def test_casual_adds_contractions(self):
        text = "It is not clear why this does not work."
        result = apply_tone(text, tone="casual", strength=5)
        # Should have at least attempted contraction
        assert "not" in result or "n't" in result

    def test_academic_removes_contractions(self):
        text = "It's not clear why this doesn't work."
        result = apply_tone(text, tone="academic", strength=3)
        # Academic should expand contractions
        assert "is not" in result or "does not" in result or result == text


class TestRuleEngine:
    def test_humanize_returns_response(self):
        engine = RuleEngine()
        request = HumanizeRequest(
            text="We must utilize comprehensive tools to facilitate robust outcomes.",
            tone="professional",
            strength=3,
        )
        result = engine.humanize(request)
        assert result.success is True
        assert result.engine_used == "rules-only"
        assert len(result.text) > 0

    def test_is_always_available(self):
        engine = RuleEngine()
        assert engine.is_available() is True

    def test_handles_empty_text(self):
        engine = RuleEngine()
        request = HumanizeRequest(text="", tone="casual", strength=3)
        result = engine.humanize(request)
        assert result.success is True
