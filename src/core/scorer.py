"""AI detection scorer - produces a 0-100 score (0=human, 100=AI)."""

from dataclasses import dataclass

from src.core.analyzer import TextAnalysis, analyze_text
from src.core.config import load_config


@dataclass
class ScoreResult:
    """Detailed scoring breakdown."""

    overall_score: float
    vocabulary_diversity_score: float
    sentence_variance_score: float
    transition_density_score: float
    perplexity_score: float
    structure_uniformity_score: float
    contraction_score: float
    first_person_score: float
    pattern_penalty: float
    label: str

    @property
    def is_likely_ai(self) -> bool:
        return self.overall_score >= 60

    @property
    def is_borderline(self) -> bool:
        return 30 <= self.overall_score < 60


def score_text(text: str, config: dict | None = None) -> ScoreResult:
    """Score text for AI-likeness. Returns ScoreResult with 0-100 overall score."""
    analysis = analyze_text(text)
    return score_from_analysis(analysis, config)


def score_from_analysis(analysis: TextAnalysis, config: dict | None = None) -> ScoreResult:
    """Score from a pre-computed TextAnalysis."""
    if config is None:
        config = load_config()

    weights = config.get("scorer", {}).get("weights", {})
    w_vocab = weights.get("vocabulary_diversity", 0.15)
    w_sent = weights.get("sentence_variance", 0.20)
    w_trans = weights.get("transition_density", 0.15)
    w_perp = weights.get("perplexity", 0.20)
    w_struct = weights.get("structure_uniformity", 0.15)
    w_contr = weights.get("contraction_ratio", 0.10)
    w_fp = weights.get("first_person", 0.05)

    # --- Individual scores (each 0-100, higher = more AI-like) ---

    # Vocabulary diversity: AI tends to have lower diversity (0.4-0.5)
    # Human text typically 0.55-0.75
    vd = analysis.vocabulary_diversity
    if vd >= 0.65:
        vocab_score = 10.0
    elif vd >= 0.55:
        vocab_score = 30.0 + (0.55 - vd) * 200
    elif vd >= 0.45:
        vocab_score = 50.0 + (0.55 - vd) * 300
    else:
        vocab_score = 80.0 + (0.45 - vd) * 200
    vocab_score = _clamp(vocab_score)

    # Sentence length variance: AI has low std (3-6), humans higher (8-15)
    sl_std = analysis.sentence_length_std
    if sl_std >= 12:
        sent_score = 5.0
    elif sl_std >= 8:
        sent_score = 20.0
    elif sl_std >= 5:
        sent_score = 50.0 + (8 - sl_std) * 10
    else:
        sent_score = 75.0 + (5 - sl_std) * 5
    sent_score = _clamp(sent_score)

    # Transition word density: AI uses more (> 0.03 is suspicious)
    td = analysis.transition_word_density
    if td <= 0.01:
        trans_score = 10.0
    elif td <= 0.02:
        trans_score = 30.0
    elif td <= 0.04:
        trans_score = 50.0 + (td - 0.02) * 1500
    else:
        trans_score = 80.0 + (td - 0.04) * 500
    trans_score = _clamp(trans_score)

    # Perplexity: lower = more predictable = more AI-like
    pp = analysis.perplexity_score
    perp_score = max(0.0, 100.0 - pp)
    perp_score = _clamp(perp_score)

    # Structure uniformity: high uniformity = AI-like
    su = analysis.paragraph_length_uniformity
    struct_score = su * 100.0
    struct_score = _clamp(struct_score)

    # Contraction ratio: lower = more AI-like (AI avoids contractions)
    cr = analysis.contraction_ratio
    if cr >= 0.5:
        contr_score = 10.0
    elif cr >= 0.3:
        contr_score = 30.0
    elif cr >= 0.1:
        contr_score = 55.0
    else:
        contr_score = 80.0
    contr_score = _clamp(contr_score)

    # First person: AI avoids first person
    fp = analysis.first_person_ratio
    if fp >= 0.03:
        fp_score = 10.0
    elif fp >= 0.015:
        fp_score = 30.0
    elif fp >= 0.005:
        fp_score = 55.0
    else:
        fp_score = 80.0
    fp_score = _clamp(fp_score)

    # Pattern penalty: each detected pattern adds to the score
    pattern_count = len(analysis.detected_ai_patterns)
    pattern_penalty = min(25.0, pattern_count * 5.0)

    # Weighted composite
    weighted = (
        vocab_score * w_vocab
        + sent_score * w_sent
        + trans_score * w_trans
        + perp_score * w_perp
        + struct_score * w_struct
        + contr_score * w_contr
        + fp_score * w_fp
    )

    overall = _clamp(weighted + pattern_penalty)

    # Label
    if overall >= 75:
        label = "Very likely AI-generated"
    elif overall >= 60:
        label = "Likely AI-generated"
    elif overall >= 40:
        label = "Borderline - could be either"
    elif overall >= 25:
        label = "Likely human-written"
    else:
        label = "Very likely human-written"

    return ScoreResult(
        overall_score=round(overall, 1),
        vocabulary_diversity_score=round(vocab_score, 1),
        sentence_variance_score=round(sent_score, 1),
        transition_density_score=round(trans_score, 1),
        perplexity_score=round(perp_score, 1),
        structure_uniformity_score=round(struct_score, 1),
        contraction_score=round(contr_score, 1),
        first_person_score=round(fp_score, 1),
        pattern_penalty=round(pattern_penalty, 1),
        label=label,
    )


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))
