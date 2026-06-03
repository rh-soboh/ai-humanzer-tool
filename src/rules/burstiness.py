"""Burstiness rules - vary sentence lengths to mimic human writing patterns."""

import random
import re
import statistics

from src.utils.text_utils import tokenize_sentences, tokenize_words


def inject_burstiness(text: str, strength: int = 3) -> str:
    """
    Modify text to have more natural sentence length variation.

    Human writing has high 'burstiness' - a mix of short punchy sentences
    and longer complex ones. AI tends to produce uniform medium-length sentences.
    """
    sentences = tokenize_sentences(text)
    if len(sentences) < 3:
        return text

    lengths = [len(tokenize_words(s)) for s in sentences]
    current_std = statistics.stdev(lengths) if len(lengths) > 1 else 0

    # If already bursty enough, minimal changes
    if current_std > 10:
        return text

    result = list(sentences)
    modifications = max(1, int(len(sentences) * strength * 0.08))

    for _ in range(modifications):
        if not result:
            break

        action = random.choice(["shorten", "fragment", "lengthen", "question"])

        if action == "shorten" and len(result) > 2:
            idx = _find_medium_sentence(result)
            if idx is not None:
                result[idx] = _shorten_sentence(result[idx])

        elif action == "fragment" and strength >= 3:
            idx = random.randint(0, len(result) - 1)
            fragment = _create_fragment(result[idx])
            if fragment:
                result.insert(idx + 1, fragment)

        elif action == "lengthen" and len(result) > 3:
            idx = _find_short_sentence(result)
            if idx is not None and idx + 1 < len(result):
                short = result[idx].rstrip('.!?')
                nxt = result[idx + 1]
                nxt_lower = nxt[0].lower() + nxt[1:] if nxt else nxt
                connector = random.choice([
                    " — and ", " — ", ", which means ", ", so ",
                ])
                result[idx] = f"{short}{connector}{nxt_lower}"
                result.pop(idx + 1)

        elif action == "question" and strength >= 2:
            idx = random.randint(0, len(result) - 1)
            question = _make_rhetorical_question(result[idx])
            if question:
                result.insert(idx, question)

    return " ".join(result)


def _find_medium_sentence(sentences: list[str]) -> int | None:
    """Find a sentence between 15-25 words (typical AI-uniform length)."""
    candidates = []
    for i, s in enumerate(sentences):
        wc = len(tokenize_words(s))
        if 15 <= wc <= 25:
            candidates.append(i)
    return random.choice(candidates) if candidates else None


def _find_short_sentence(sentences: list[str]) -> int | None:
    """Find a sentence under 8 words."""
    candidates = [i for i, s in enumerate(sentences) if len(tokenize_words(s)) < 8]
    return random.choice(candidates) if candidates else None


def _shorten_sentence(sentence: str) -> str:
    """Truncate a sentence to its core meaning."""
    # Remove trailing clauses after comma or dash
    for pattern in [r',\s*(?:which|and|but|although).*$', r'\s*—.*$']:
        shortened = re.sub(pattern, '.', sentence)
        if shortened != sentence and len(tokenize_words(shortened)) >= 4:
            return shortened
    # Just take first clause
    parts = re.split(r'[,;]', sentence)
    if len(parts) > 1:
        core = parts[0].strip()
        if not core.endswith(('.', '!', '?')):
            core += '.'
        return core
    return sentence


def _create_fragment(sentence: str) -> str | None:
    """Create a short emphatic fragment related to the sentence."""
    fragments = [
        "Big difference.",
        "Not ideal.",
        "Worth thinking about.",
        "Simple as that.",
        "No question.",
        "Huge.",
        "Not great.",
        "A real problem.",
        "That matters.",
        "Every time.",
        "Without fail.",
        "True story.",
    ]
    if random.random() < 0.4:
        return random.choice(fragments)
    return None


def _make_rhetorical_question(sentence: str) -> str | None:
    """Generate a rhetorical question that leads into the next sentence."""
    questions = [
        "But why does this matter?",
        "So what does this mean?",
        "The real question is — why?",
        "But here's the thing.",
        "Sound familiar?",
        "Why is that?",
        "What's the catch?",
    ]
    if random.random() < 0.3:
        return random.choice(questions)
    return None
