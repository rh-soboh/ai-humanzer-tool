"""Sentence structure transformation rules - vary length and construction."""

import random
import re

from src.utils.text_utils import tokenize_sentences, tokenize_words


def vary_sentence_structure(text: str, strength: int = 3) -> str:
    """
    Restructure sentences for more natural variation.

    - Split overly long sentences
    - Occasionally merge short consecutive sentences
    - Move clause positions for variety
    """
    sentences = tokenize_sentences(text)
    if len(sentences) < 2:
        return text

    result = []
    i = 0
    while i < len(sentences):
        sentence = sentences[i]
        words = tokenize_words(sentence)
        word_count = len(words)

        # Split long sentences (> 30 words)
        if word_count > 30 and strength >= 2:
            split = _try_split_sentence(sentence)
            if split:
                result.extend(split)
                i += 1
                continue

        # Merge short consecutive sentences (< 8 words each)
        if (
            word_count < 8
            and i + 1 < len(sentences)
            and len(tokenize_words(sentences[i + 1])) < 8
            and random.random() < strength * 0.15
        ):
            merged = _merge_sentences(sentence, sentences[i + 1])
            result.append(merged)
            i += 2
            continue

        # Occasionally reorder clauses
        if strength >= 3 and random.random() < 0.15:
            reordered = _reorder_clauses(sentence)
            result.append(reordered)
        else:
            result.append(sentence)

        i += 1

    return " ".join(result)


def _try_split_sentence(sentence: str) -> list[str] | None:
    """Try to split a long sentence at a natural break point."""
    split_patterns = [
        r',\s*(which|who|that|where|when)\s+',
        r',\s*(and|but|so|yet)\s+',
        r';\s*',
        r',\s*(?=\w+ing\s)',
    ]

    for pattern in split_patterns:
        match = re.search(pattern, sentence)
        if match and match.start() > 15:
            first = sentence[:match.start()].strip()
            second = sentence[match.end():].strip()

            if not first.endswith('.'):
                first += '.'
            if second:
                second = second[0].upper() + second[1:]
                if not second.endswith(('.', '!', '?')):
                    second += '.'
                return [first, second]
    return None


def _merge_sentences(sent1: str, sent2: str) -> str:
    """Merge two short sentences into one."""
    connectors = [" and ", " — ", ", plus ", ", and "]
    connector = random.choice(connectors)

    sent1 = sent1.rstrip('.!?')
    sent2_lower = sent2[0].lower() + sent2[1:] if sent2 else sent2
    sent2_lower = sent2_lower.rstrip('.!?')

    return f"{sent1}{connector}{sent2_lower}."


def _reorder_clauses(sentence: str) -> str:
    """Move a subordinate clause to a different position."""
    # Pattern: "Because X, Y" -> "Y because X"
    match = re.match(
        r'^(Because|Since|Although|While|When|If)\s+(.+?),\s+(.+)$',
        sentence,
        re.IGNORECASE,
    )
    if match:
        connector = match.group(1).lower()
        clause = match.group(2)
        main = match.group(3).rstrip('.!?')
        return f"{main[0].upper()}{main[1:]} {connector} {clause}."

    # Pattern: "X, however, Y" -> "However, X Y"
    match = re.search(r',\s*(however|therefore|thus|meanwhile)\s*,\s*', sentence, re.IGNORECASE)
    if match:
        word = match.group(1)
        before = sentence[:match.start()].strip().rstrip('.!?')
        after = sentence[match.end():].strip().rstrip('.!?')
        return f"{before}. {word.capitalize()}, {after}."

    return sentence
