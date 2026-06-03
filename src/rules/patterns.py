"""AI pattern detection and removal - eliminate telltale AI writing fingerprints."""

import json
import random
import re
from pathlib import Path

from src.utils.text_utils import tokenize_sentences

_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
_TRANSITION_PHRASES: dict[str, list[str]] | None = None


def _load_transitions() -> dict[str, list[str]]:
    global _TRANSITION_PHRASES
    if _TRANSITION_PHRASES is None:
        path = _DATA_DIR / "transition_phrases.json"
        with open(path) as f:
            _TRANSITION_PHRASES = json.load(f)
    return _TRANSITION_PHRASES


def remove_ai_patterns(text: str, strength: int = 3) -> str:
    """
    Detect and remove/replace common AI writing patterns.

    Targets:
    - Formulaic introductions and conclusions
    - "As an AI" type disclosures
    - Excessive hedging
    - Robotic enumeration (firstly, secondly, thirdly)
    - Overused transition phrases
    """
    text = _remove_ai_disclosures(text)
    text = _replace_transition_phrases(text, strength)
    text = _fix_enumeration(text, strength)
    text = _remove_hedging(text, strength)
    text = _fix_repetitive_starts(text, strength)
    return text


def _remove_ai_disclosures(text: str) -> str:
    """Remove phrases that reveal AI authorship."""
    patterns = [
        r"As an AI(?:\s+language model)?,?\s*",
        r"I don't have personal (?:experience|opinions|feelings),?\s*(?:but\s*)?",
        r"I'm (?:just )?an AI,?\s*(?:so\s*)?",
        r"As a language model,?\s*",
        r"I was trained (?:to|on)\s*.*?,?\s*(?:but\s*)?",
    ]
    for pattern in patterns:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE)
    text = re.sub(r'^\s*,\s*', '', text)
    text = re.sub(r'  +', ' ', text)
    return text.strip()


def _normalize_apostrophes(s: str) -> str:
    """Normalize curly/smart apostrophes to straight ones."""
    return s.replace("\u2019", "'").replace("\u2018", "'")


def _replace_transition_phrases(text: str, strength: int) -> str:
    """Replace overused AI transition phrases with natural alternatives."""
    transitions = _load_transitions()
    probability = min(0.9, strength * 0.2)

    text_normalized = _normalize_apostrophes(text.lower())

    for phrase, alternatives in transitions.items():
        phrase_normalized = _normalize_apostrophes(phrase.lower())
        if phrase_normalized in text_normalized:
            if random.random() > probability:
                continue
            replacement = random.choice(alternatives)
            # Build pattern that matches both apostrophe variants
            escaped = re.escape(phrase)
            escaped = escaped.replace(re.escape("\u2019"), "['\u2019]")
            escaped = escaped.replace(re.escape("'"), "['\u2019]")
            pattern = re.compile(escaped, re.IGNORECASE)
            text = pattern.sub(replacement, text, count=1)

    # Clean up any resulting double spaces or leading commas
    text = re.sub(r'  +', ' ', text)
    text = re.sub(r'\.\s*,', '.', text)
    text = re.sub(r'^\s*,\s*', '', text, flags=re.MULTILINE)
    return text


def _fix_enumeration(text: str, strength: int) -> str:
    """Break formulaic firstly/secondly/thirdly patterns."""
    if strength < 2:
        return text

    enum_replacements = {
        r'\bFirstly\b': ["First off", "To start", "One thing is", "For one"],
        r'\bSecondly\b': ["Also", "Then there's", "Another thing", "On top of that"],
        r'\bThirdly\b': ["And", "Plus", "Then", "Also worth noting"],
        r'\bFourthly\b': ["And finally", "Last thing", "Oh and", "Also"],
        r'\bLastly\b': ["And finally", "One last thing", "To wrap up"],
        r'\bFinally\b': ["And last", "One more thing", "To round it out"],
    }

    for pattern, alternatives in enum_replacements.items():
        if re.search(pattern, text):
            replacement = random.choice(alternatives)
            text = re.sub(pattern, replacement, text, count=1)

    return text


def _remove_hedging(text: str, strength: int) -> str:
    """Remove excessive hedging and qualifiers that AI overuses."""
    if strength < 2:
        return text

    hedges = [
        r"It is important to (?:note|understand|recognize) that\s*",
        r"It should be noted that\s*",
        r"It is worth (?:mentioning|noting|pointing out) that\s*",
        r"One must (?:consider|acknowledge|recognize) that\s*",
        r"It cannot be (?:overstated|denied) that\s*",
        r"It goes without saying that\s*",
        r"Needless to say,?\s*",
    ]

    for pattern in hedges:
        if random.random() < strength * 0.18:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                after = text[match.end():]
                if after:
                    after = after[0].upper() + after[1:]
                text = text[:match.start()] + after

    text = re.sub(r'  +', ' ', text)
    return text


def _fix_repetitive_starts(text: str, strength: int) -> str:
    """Fix sentences that all start the same way."""
    if strength < 3:
        return text

    sentences = tokenize_sentences(text)
    if len(sentences) < 4:
        return text

    # Detect repeated starts
    starts = [s.split()[0].lower() if s.split() else "" for s in sentences]
    start_counts: dict[str, int] = {}
    for s in starts:
        start_counts[s] = start_counts.get(s, 0) + 1

    # Find over-represented starters
    threshold = max(2, len(sentences) * 0.3)
    overused = {s for s, c in start_counts.items() if c > threshold}

    if not overused:
        return text

    # Rewrite some sentences with different starters
    alt_starters = [
        "What's interesting is", "The thing about this is",
        "In practice,", "Looking at it differently,",
        "One angle on this:", "Worth considering:",
    ]

    result = []
    fixed_count = 0
    for i, sentence in enumerate(sentences):
        first_word = sentence.split()[0].lower() if sentence.split() else ""
        if first_word in overused and fixed_count < 2 and i > 0:
            starter = random.choice(alt_starters)
            rest = sentence[0].lower() + sentence[1:]
            result.append(f"{starter} {rest}")
            fixed_count += 1
        else:
            result.append(sentence)

    return " ".join(result)
