import re
from collections import Counter


def tokenize_sentences(text: str) -> list[str]:
    """Split text into sentences using regex-based rules."""
    text = text.strip()
    if not text:
        return []
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
    return [s.strip() for s in sentences if s.strip()]


def tokenize_words(text: str) -> list[str]:
    """Split text into words, stripping punctuation."""
    return re.findall(r"\b[a-zA-Z']+\b", text.lower())


def count_syllables(word: str) -> int:
    """Estimate syllable count for a word."""
    word = word.lower().strip()
    if not word:
        return 0
    if len(word) <= 3:
        return 1
    word = re.sub(r'(?:[^laeiouy]es|ed|[^laeiouy]e)$', '', word)
    word = re.sub(r'^y', '', word)
    matches = re.findall(r'[aeiouy]{1,2}', word)
    return max(1, len(matches))


def get_word_frequencies(words: list[str]) -> Counter:
    """Return word frequency counter."""
    return Counter(words)


def type_token_ratio(words: list[str]) -> float:
    """Calculate vocabulary diversity (unique words / total words)."""
    if not words:
        return 0.0
    return len(set(words)) / len(words)


def sentence_lengths(sentences: list[str]) -> list[int]:
    """Return list of word counts per sentence."""
    return [len(tokenize_words(s)) for s in sentences]


def paragraph_split(text: str) -> list[str]:
    """Split text into paragraphs."""
    paragraphs = re.split(r'\n\s*\n', text.strip())
    return [p.strip() for p in paragraphs if p.strip()]


def count_contractions(text: str) -> int:
    """Count contractions in text."""
    pattern = r"\b\w+'\w+\b"
    return len(re.findall(pattern, text))


def find_passive_voice(sentences: list[str]) -> list[int]:
    """Return indices of sentences likely using passive voice."""
    passive_pattern = re.compile(
        r'\b(is|are|was|were|been|being|be)\s+(\w+ed|(\w+en))\b',
        re.IGNORECASE,
    )
    indices = []
    for i, sentence in enumerate(sentences):
        if passive_pattern.search(sentence):
            indices.append(i)
    return indices


def detect_first_person(text: str) -> int:
    """Count first-person pronoun usage."""
    pattern = r'\b(I|me|my|mine|myself|we|us|our|ours|ourselves)\b'
    return len(re.findall(pattern, text))
