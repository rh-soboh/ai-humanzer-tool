"""Tone adjustment rules - adapt text to match a specific writing voice."""

import json
import random
import re
from pathlib import Path

from src.utils.text_utils import tokenize_sentences

_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
_TONE_PROFILES: dict | None = None
_FILLER_PATTERNS: dict | None = None


def _load_profiles() -> dict:
    global _TONE_PROFILES
    if _TONE_PROFILES is None:
        path = _DATA_DIR / "tone_profiles.json"
        with open(path) as f:
            _TONE_PROFILES = json.load(f)
    return _TONE_PROFILES


def _load_fillers() -> dict:
    global _FILLER_PATTERNS
    if _FILLER_PATTERNS is None:
        path = _DATA_DIR / "filler_patterns.json"
        with open(path) as f:
            _FILLER_PATTERNS = json.load(f)
    return _FILLER_PATTERNS


def apply_tone(text: str, tone: str = "professional", strength: int = 3) -> str:
    """
    Adjust text to match the specified tone profile.

    Args:
        text: Input text.
        tone: One of 'academic', 'casual', 'professional', 'student'.
        strength: 1-5, how aggressively to apply tone changes.
    """
    profiles = _load_profiles()
    profile = profiles.get(tone, profiles.get("professional", {}))

    if profile.get("contractions"):
        text = _add_contractions(text, strength)
    else:
        text = _remove_contractions(text)

    if profile.get("first_person") == "frequent" and strength >= 3:
        text = _inject_first_person(text, strength)

    fillers = _load_fillers()
    if tone in ("casual", "student") and strength >= 2:
        text = _inject_fillers(text, fillers, strength)

    if tone == "casual":
        text = _casualize(text, strength)
    elif tone == "academic":
        text = _academicize(text, strength)

    return text


def _add_contractions(text: str, strength: int) -> str:
    """Convert formal constructions to contractions."""
    probability = min(0.9, strength * 0.18)
    replacements = [
        (r'\b(I|you|we|they) will\b', lambda m: f"{m.group(1)}'ll"),
        (r'\b(I|you|we|they) would\b', lambda m: f"{m.group(1)}'d"),
        (r'\b(I|you|we|they) have\b', lambda m: f"{m.group(1)}'ve"),
        (r'\b(he|she|it) is\b', lambda m: f"{m.group(1)}'s"),
        (r'\b(I|you|we|they) are\b', lambda m: f"{m.group(1)}'re"),
        (r'\bdo not\b', "don't"),
        (r'\bdoes not\b', "doesn't"),
        (r'\bdid not\b', "didn't"),
        (r'\bwill not\b', "won't"),
        (r'\bwould not\b', "wouldn't"),
        (r'\bcould not\b', "couldn't"),
        (r'\bshould not\b', "shouldn't"),
        (r'\bcannot\b', "can't"),
        (r'\bcan not\b', "can't"),
        (r'\bis not\b', "isn't"),
        (r'\bare not\b', "aren't"),
        (r'\bwas not\b', "wasn't"),
        (r'\bwere not\b', "weren't"),
        (r'\bhas not\b', "hasn't"),
        (r'\bhave not\b', "haven't"),
        (r'\bit is\b', "it's"),
        (r'\bthat is\b', "that's"),
        (r'\bwhat is\b', "what's"),
        (r'\bthere is\b', "there's"),
        (r'\blet us\b', "let's"),
    ]

    for pattern, replacement in replacements:
        if random.random() < probability:
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

    return text


def _remove_contractions(text: str) -> str:
    """Expand contractions for formal tone."""
    expansions = [
        (r"\bdon't\b", "do not"),
        (r"\bdoesn't\b", "does not"),
        (r"\bdidn't\b", "did not"),
        (r"\bwon't\b", "will not"),
        (r"\bwouldn't\b", "would not"),
        (r"\bcouldn't\b", "could not"),
        (r"\bshouldn't\b", "should not"),
        (r"\bcan't\b", "cannot"),
        (r"\bisn't\b", "is not"),
        (r"\baren't\b", "are not"),
        (r"\bwasn't\b", "was not"),
        (r"\bweren't\b", "were not"),
        (r"\bhasn't\b", "has not"),
        (r"\bhaven't\b", "have not"),
        (r"\bit's\b", "it is"),
        (r"\bthat's\b", "that is"),
        (r"\bwhat's\b", "what is"),
        (r"\bthere's\b", "there is"),
        (r"\blet's\b", "let us"),
        (r"\bI'm\b", "I am"),
        (r"\bI've\b", "I have"),
        (r"\bI'll\b", "I will"),
        (r"\bI'd\b", "I would"),
        (r"\bwe're\b", "we are"),
        (r"\bthey're\b", "they are"),
        (r"\byou're\b", "you are"),
    ]
    for pattern, replacement in expansions:
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    return text


def _inject_first_person(text: str, strength: int) -> str:
    """Add first-person phrases to make text feel more personal."""
    sentences = tokenize_sentences(text)
    if len(sentences) < 3:
        return text

    insertions = [
        "I think ", "In my experience, ", "From what I've seen, ",
        "I've found that ", "Personally, I ", "I'd say ",
    ]

    probability = min(0.3, strength * 0.06)
    result = []

    for sentence in sentences:
        if random.random() < probability and not re.match(r'^(I |My |We )', sentence):
            prefix = random.choice(insertions)
            sentence = prefix + sentence[0].lower() + sentence[1:]
        result.append(sentence)

    return " ".join(result)


def _inject_fillers(text: str, fillers: dict, strength: int) -> str:
    """Add natural filler words/phrases sparingly."""
    sentences = tokenize_sentences(text)
    if len(sentences) < 3:
        return text

    starters = fillers.get("sentence_starters", [])
    probability = min(0.2, strength * 0.04)
    result = []

    for i, sentence in enumerate(sentences):
        if (
            i > 0
            and random.random() < probability
            and not any(sentence.startswith(s) for s in starters)
        ):
            starter = random.choice(starters)
            sentence = f"{starter} {sentence[0].lower()}{sentence[1:]}"
        result.append(sentence)

    return " ".join(result)


def _casualize(text: str, strength: int) -> str:
    """Make text more casual/conversational."""
    if strength >= 3:
        # Add occasional emphasis
        sentences = tokenize_sentences(text)
        result = []
        for s in sentences:
            if random.random() < 0.1:
                s = s.rstrip('.') + '!'
            result.append(s)
        text = " ".join(result)

    # Replace formal words with casual equivalents
    casual_swaps = [
        (r'\bHowever\b', "But"),
        (r'\bTherefore\b', "So"),
        (r'\bIn addition\b', "Plus"),
        (r'\bFor example\b', "Like"),
        (r'\bapproximately\b', "about"),
        (r'\bsignificant\b', "big"),
        (r'\bnumerous\b', "a lot of"),
        (r'\bpurchase\b', "buy"),
        (r'\brequire\b', "need"),
        (r'\bassist\b', "help"),
        (r'\binquire\b', "ask"),
    ]
    for pattern, replacement in casual_swaps:
        if random.random() < strength * 0.15:
            text = re.sub(pattern, replacement, text)

    return text


def _academicize(text: str, strength: int) -> str:
    """Make text more academic in tone."""
    hedges = [
        "arguably", "it appears that", "one might suggest",
        "the evidence suggests", "it is plausible that",
    ]
    sentences = tokenize_sentences(text)
    result = []

    for sentence in sentences:
        if random.random() < 0.08 * strength:
            hedge = random.choice(hedges)
            sentence = f"{hedge.capitalize()}, {sentence[0].lower()}{sentence[1:]}"
        result.append(sentence)

    return " ".join(result)
