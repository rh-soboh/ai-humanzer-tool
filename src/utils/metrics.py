import math
import statistics

from src.utils.text_utils import (
    count_syllables,
    sentence_lengths,
    tokenize_sentences,
    tokenize_words,
)


def flesch_reading_ease(text: str) -> float:
    """Calculate Flesch Reading Ease score (0-100, higher=easier)."""
    sentences = tokenize_sentences(text)
    words = tokenize_words(text)
    if not sentences or not words:
        return 0.0
    total_syllables = sum(count_syllables(w) for w in words)
    asl = len(words) / len(sentences)
    asw = total_syllables / len(words)
    return 206.835 - (1.015 * asl) - (84.6 * asw)


def sentence_length_variance(text: str) -> float:
    """Calculate standard deviation of sentence lengths."""
    sentences = tokenize_sentences(text)
    lengths = sentence_lengths(sentences)
    if len(lengths) < 2:
        return 0.0
    return statistics.stdev(lengths)


def avg_sentence_length(text: str) -> float:
    """Calculate average sentence length in words."""
    sentences = tokenize_sentences(text)
    lengths = sentence_lengths(sentences)
    if not lengths:
        return 0.0
    return statistics.mean(lengths)


def paragraph_length_variance(text: str) -> float:
    """Calculate variance in paragraph lengths (sentence count per paragraph)."""
    from src.utils.text_utils import paragraph_split
    paragraphs = paragraph_split(text)
    if len(paragraphs) < 2:
        return 0.0
    lengths = [len(tokenize_sentences(p)) for p in paragraphs]
    return statistics.stdev(lengths) if len(lengths) > 1 else 0.0


def lexical_density(text: str) -> float:
    """Ratio of content words to total words (rough estimate)."""
    function_words = {
        "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "shall", "can", "need", "dare", "ought",
        "used", "to", "of", "in", "for", "on", "with", "at", "by", "from",
        "as", "into", "through", "during", "before", "after", "above",
        "below", "between", "out", "off", "over", "under", "again",
        "further", "then", "once", "and", "but", "or", "nor", "not", "so",
        "yet", "both", "either", "neither", "each", "every", "all", "any",
        "few", "more", "most", "other", "some", "such", "no", "only", "own",
        "same", "than", "too", "very", "just", "because", "if", "when",
        "where", "how", "what", "which", "who", "whom", "this", "that",
        "these", "those", "it", "its", "he", "she", "they", "them", "his",
        "her", "their", "my", "your", "our",
    }
    words = tokenize_words(text)
    if not words:
        return 0.0
    content = [w for w in words if w not in function_words]
    return len(content) / len(words)


def perplexity_proxy(words: list[str]) -> float:
    """
    Estimate text predictability using bigram frequency ratio.
    Lower values = more predictable (more AI-like).
    """
    if len(words) < 3:
        return 50.0

    bigrams = [(words[i], words[i + 1]) for i in range(len(words) - 1)]
    unique_bigrams = set(bigrams)
    bigram_diversity = len(unique_bigrams) / len(bigrams) if bigrams else 0

    unique_ratio = len(set(words)) / len(words)
    score = (bigram_diversity * 60) + (unique_ratio * 40)
    return min(100.0, max(0.0, score))
