"""Vocabulary transformation rules - replace AI-overused words with natural alternatives."""

import json
import random
import re
from pathlib import Path

_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
_AI_WORDS: dict[str, list[str]] | None = None


def _load_ai_words() -> dict[str, list[str]]:
    global _AI_WORDS
    if _AI_WORDS is None:
        path = _DATA_DIR / "ai_words.json"
        with open(path) as f:
            _AI_WORDS = json.load(f)
    return _AI_WORDS


def replace_ai_vocabulary(text: str, strength: int = 3) -> str:
    """
    Replace AI-overused words with natural alternatives.

    Args:
        text: Input text to transform.
        strength: 1-5, controls how aggressively to replace (5 = replace all matches).

    Returns:
        Transformed text with vocabulary replacements.
    """
    ai_words = _load_ai_words()
    replacement_probability = min(1.0, strength * 0.2)

    for word, alternatives in ai_words.items():
        if not alternatives:
            continue
        pattern = re.compile(r'\b' + re.escape(word) + r'\b', re.IGNORECASE)
        matches = list(pattern.finditer(text))

        for match in reversed(matches):
            if random.random() > replacement_probability:
                continue

            original = match.group()
            replacement = random.choice(alternatives)

            if not replacement:
                text = text[:match.start()] + text[match.end():]
                text = re.sub(r'  +', ' ', text)
                continue

            if original[0].isupper():
                replacement = replacement[0].upper() + replacement[1:]

            text = text[:match.start()] + replacement + text[match.end():]

    text = re.sub(r'  +', ' ', text)
    return text
