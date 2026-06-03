"""Text analyzer - computes features used by the scorer and humanizer pipeline."""

import json
import re
import statistics
from dataclasses import dataclass, field
from pathlib import Path

from src.utils.text_utils import (
    count_contractions,
    detect_first_person,
    find_passive_voice,
    paragraph_split,
    sentence_lengths,
    tokenize_sentences,
    tokenize_words,
    type_token_ratio,
)
from src.utils.metrics import (
    perplexity_proxy,
    sentence_length_variance,
)

_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"


@dataclass
class TextAnalysis:
    """Results of analyzing a text for AI-likeness."""

    word_count: int = 0
    sentence_count: int = 0
    paragraph_count: int = 0
    avg_sentence_length: float = 0.0
    sentence_length_std: float = 0.0
    vocabulary_diversity: float = 0.0
    perplexity_score: float = 0.0
    transition_word_density: float = 0.0
    ai_word_count: int = 0
    ai_word_density: float = 0.0
    contraction_ratio: float = 0.0
    first_person_ratio: float = 0.0
    passive_voice_ratio: float = 0.0
    paragraph_length_uniformity: float = 0.0
    adverb_density: float = 0.0
    detected_ai_patterns: list[str] = field(default_factory=list)


_TRANSITION_WORDS = {
    "however", "furthermore", "moreover", "additionally", "consequently",
    "nevertheless", "nonetheless", "subsequently", "therefore", "thus",
    "hence", "accordingly", "meanwhile", "conversely", "alternatively",
    "specifically", "particularly", "notably", "significantly",
    "importantly", "essentially", "fundamentally", "primarily",
    "ultimately", "inevitably", "undoubtedly", "undeniably",
}

_ADVERB_SUFFIXES = ("ly",)


def _load_ai_words() -> dict[str, list[str]]:
    path = _DATA_DIR / "ai_words.json"
    if path.exists():
        with open(path) as f:
            return json.load(f)
    return {}


def _load_transition_phrases() -> dict[str, list[str]]:
    path = _DATA_DIR / "transition_phrases.json"
    if path.exists():
        with open(path) as f:
            return json.load(f)
    return {}


_AI_WORDS: dict[str, list[str]] = {}
_TRANSITION_PHRASES: dict[str, list[str]] = {}


def _get_ai_words() -> dict[str, list[str]]:
    global _AI_WORDS
    if not _AI_WORDS:
        _AI_WORDS = _load_ai_words()
    return _AI_WORDS


def _get_transition_phrases() -> dict[str, list[str]]:
    global _TRANSITION_PHRASES
    if not _TRANSITION_PHRASES:
        _TRANSITION_PHRASES = _load_transition_phrases()
    return _TRANSITION_PHRASES


def analyze_text(text: str) -> TextAnalysis:
    """Run full analysis on input text and return structured results."""
    if not text or not text.strip():
        return TextAnalysis()

    sentences = tokenize_sentences(text)
    words = tokenize_words(text)
    paragraphs = paragraph_split(text)

    analysis = TextAnalysis()
    analysis.word_count = len(words)
    analysis.sentence_count = len(sentences)
    analysis.paragraph_count = len(paragraphs)

    # Sentence length stats
    s_lengths = sentence_lengths(sentences)
    if s_lengths:
        analysis.avg_sentence_length = statistics.mean(s_lengths)
        analysis.sentence_length_std = (
            statistics.stdev(s_lengths) if len(s_lengths) > 1 else 0.0
        )

    # Vocabulary diversity
    analysis.vocabulary_diversity = type_token_ratio(words)

    # Perplexity proxy
    analysis.perplexity_score = perplexity_proxy(words)

    # Transition word density
    transition_count = sum(1 for w in words if w in _TRANSITION_WORDS)
    analysis.transition_word_density = (
        transition_count / len(words) if words else 0.0
    )

    # AI word detection
    ai_words = _get_ai_words()
    ai_word_set = set(ai_words.keys())
    ai_hits = sum(1 for w in words if w in ai_word_set)
    analysis.ai_word_count = ai_hits
    analysis.ai_word_density = ai_hits / len(words) if words else 0.0

    # Contraction ratio
    contraction_count = count_contractions(text)
    analysis.contraction_ratio = (
        contraction_count / len(sentences) if sentences else 0.0
    )

    # First person usage
    fp_count = detect_first_person(text)
    analysis.first_person_ratio = fp_count / len(words) if words else 0.0

    # Passive voice ratio
    passive_indices = find_passive_voice(sentences)
    analysis.passive_voice_ratio = (
        len(passive_indices) / len(sentences) if sentences else 0.0
    )

    # Paragraph length uniformity (lower std = more uniform = more AI-like)
    if len(paragraphs) > 1:
        para_lengths = [len(tokenize_sentences(p)) for p in paragraphs]
        para_std = statistics.stdev(para_lengths) if len(para_lengths) > 1 else 0.0
        analysis.paragraph_length_uniformity = max(0.0, 1.0 - (para_std / 3.0))
    else:
        analysis.paragraph_length_uniformity = 0.5

    # Adverb density
    adverbs = [w for w in words if w.endswith("ly") and len(w) > 4]
    analysis.adverb_density = len(adverbs) / len(words) if words else 0.0

    # Pattern detection
    analysis.detected_ai_patterns = _detect_patterns(text)

    return analysis


def _detect_patterns(text: str) -> list[str]:
    """Detect common AI writing patterns in text."""
    patterns_found = []

    # Check for AI-specific phrasing
    ai_phrases = [
        (r"\bAs an AI\b", "as_an_ai"),
        (r"\bI don't have personal\b", "no_personal_experience"),
        (r"\bIn today's (?:fast-paced|rapidly|ever-changing)\b", "cliche_intro"),
        (r"\bIt(?:'s| is) (?:important|worth|crucial) to (?:note|mention|understand)\b", "hedging_opener"),
        (r"\bFirstly\b.*\bSecondly\b", "enumeration_pattern"),
        (r"\bIn conclusion\b", "formulaic_conclusion"),
        (r"\bLet's (?:delve|dive|explore)\b", "dive_pattern"),
        (r"\bplays a (?:crucial|vital|important|key) role\b", "plays_role_cliche"),
        (r"\bIn the realm of\b", "realm_of_pattern"),
        (r"\bIt is (?:evident|apparent|noteworthy)\b", "impersonal_assertion"),
    ]

    for pattern, name in ai_phrases:
        if re.search(pattern, text, re.IGNORECASE):
            patterns_found.append(name)

    # Check for transition phrase matches
    transition_phrases = _get_transition_phrases()
    text_lower = text.lower()
    for phrase in transition_phrases:
        if phrase.lower() in text_lower:
            patterns_found.append(f"transition:{phrase[:30]}")

    # Check for uniform sentence structure
    sentences = tokenize_sentences(text)
    if len(sentences) >= 4:
        starts = [s.split()[0].lower() if s.split() else "" for s in sentences]
        start_counter = {}
        for s in starts:
            start_counter[s] = start_counter.get(s, 0) + 1
        max_repeat = max(start_counter.values()) if start_counter else 0
        if max_repeat / len(sentences) > 0.4:
            patterns_found.append("repetitive_sentence_starts")

    return patterns_found
