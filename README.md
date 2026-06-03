# AI Humanizer Tool

Transform AI-generated text to sound naturally human-written. Runs locally with a CLI, Web UI, and dual LLM engine support (Claude API + Ollama offline fallback).

## Features

- **Multi-stage pipeline**: Analyze → Score → Rule transforms → LLM paraphrase → Re-score
- **Rule-based engine**: 200+ vocabulary replacements, sentence restructuring, burstiness injection, tone adjustment, AI pattern removal
- **Dual LLM support**: Claude API (primary) + Ollama local (offline fallback)
- **AI detection scoring**: Heuristic-based 0-100 score with detailed breakdown
- **CLI tool**: Full-featured command-line interface with piping support
- **Web UI**: Modern browser-based interface with real-time scoring
- **4 tone profiles**: Academic, Casual, Professional, Student
- **Adjustable strength**: 1-5 scale for humanization aggressiveness

## Quick Start

### Installation

```bash
cd ai-humanzer-tool
pip install -e .
```

### Download NLTK data (first time only)

```bash
python -c "import nltk; nltk.download('punkt_tab')"
```

### Set up your API key (optional, for Claude engine)

```bash
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

Or add it to your `.bashrc`/`.zshrc`. Without it, the tool falls back to Ollama or rules-only mode.

### CLI Usage

```bash
# Basic humanization
humanize "Your AI-generated text goes here"

# From a file with comparison scores
humanize -f essay.txt --compare

# Casual tone, high strength, rules only (no API calls)
humanize -t casual -s 5 --no-llm "Text to humanize"

# Score text without modifying it
humanize --score-only "Check if this sounds AI-generated"

# Output to file
humanize -f input.txt -o humanized.txt -t academic

# Pipe from stdin
cat my_essay.txt | humanize --compare
```

### Web UI

```bash
humanize-web
```

Then open http://localhost:8000 in your browser.

## CLI Reference

```
Usage: humanize [OPTIONS] [TEXT]

Options:
  -f, --file PATH          Input file to humanize
  -o, --output PATH        Output file (default: stdout)
  -t, --tone PROFILE       Tone: academic / casual / professional / student
  -s, --strength INTEGER   Humanization strength 1-5 (default: 3)
  -e, --engine ENGINE      Force engine: claude / ollama / rules-only
  --compare                Show before/after AI detection scores
  --no-llm                 Skip LLM step, rules only
  --score-only             Only score text, don't humanize
  --verbose                Show pipeline steps
  --config PATH            Custom config file
  -h, --help               Show help
```

## How It Works

### Pipeline Stages

1. **Analyze** — Compute text metrics (perplexity, burstiness, vocabulary diversity, AI patterns)
2. **Pre-Score** — Rate input 0-100 on AI-likeness scale
3. **Rule Transforms** — Apply deterministic transformations:
   - Replace AI-overused vocabulary (200+ word mappings)
   - Remove formulaic transition phrases
   - Vary sentence lengths and structure
   - Inject natural burstiness (short/long sentence mix)
   - Apply tone-specific adjustments (contractions, first person, etc.)
   - Remove AI fingerprint patterns
4. **LLM Paraphrase** — Send to Claude or Ollama for natural rewriting
5. **Post-Score & Iterate** — Re-score output; if still above threshold, retry with stronger prompt

### Scoring Metrics

| Metric | What it measures | AI-like | Human-like |
|--------|-----------------|---------|------------|
| Vocabulary Diversity | Unique words / total words | 0.4-0.5 | 0.55-0.7+ |
| Sentence Variance | Std deviation of sentence lengths | 3-6 | 8-15 |
| Transition Density | Overuse of "however", "furthermore" | High | Low |
| Perplexity | Word predictability | Low (predictable) | Higher |
| Structure Uniformity | Paragraph length consistency | Uniform | Varied |
| Contraction Ratio | Use of contractions | Low | High |
| First Person | "I", "we", "my" usage | Absent | Present |

## Configuration

Edit `config.yaml` to customize behavior:

```yaml
engine:
  primary: claude          # Primary LLM engine
  fallback: ollama         # Fallback if primary unavailable
  claude:
    model: claude-sonnet-4-20250514
    temperature: 0.85
    max_retries: 3
  ollama:
    model: mistral
    host: http://localhost:11434

humanizer:
  default_strength: 3      # Default strength (1-5)
  default_tone: professional
  max_iterations: 3        # Max LLM retry loops
  target_score: 30         # Stop when score drops below this

scorer:
  weights:                 # Adjust metric importance
    vocabulary_diversity: 0.15
    sentence_variance: 0.20
    transition_density: 0.15
    perplexity: 0.20
    structure_uniformity: 0.15
    contraction_ratio: 0.10
    first_person: 0.05

web:
  host: 0.0.0.0
  port: 8000
```

## Engine Modes

| Mode | Requires | Speed | Quality |
|------|----------|-------|---------|
| Claude API | `ANTHROPIC_API_KEY` | ~3-5s | Best |
| Ollama | Ollama running locally | ~5-10s | Good |
| Rules only | Nothing | Instant | Decent |

### Setting up Ollama (offline mode)

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull a model
ollama pull mistral

# The humanizer auto-detects Ollama when running
humanize --engine ollama "Your text"
```

## Web API

When running the web server, these endpoints are available:

### POST /api/humanize

```json
{
  "text": "Your AI text here",
  "tone": "professional",
  "strength": 3,
  "engine": null,
  "no_llm": false
}
```

### POST /api/score

```json
{
  "text": "Text to score"
}
```

### GET /api/health

Returns LLM availability status.

## Development

### Run tests

```bash
pip install pytest
pytest tests/ -v
```

### Project structure

```
src/
├── cli.py                 # CLI entry point
├── web/                   # FastAPI web server + UI
├── core/
│   ├── orchestrator.py    # Pipeline coordinator
│   ├── analyzer.py        # Text analysis
│   ├── scorer.py          # AI detection scoring
│   └── config.py          # Config loader
├── engines/
│   ├── rule_engine.py     # Rule-based transforms
│   ├── llm_engine.py      # LLM coordinator
│   ├── claude_backend.py  # Claude API
│   └── ollama_backend.py  # Ollama local
├── rules/
│   ├── vocabulary.py      # Word replacements
│   ├── sentence_structure.py
│   ├── burstiness.py      # Length variation
│   ├── tone.py            # Tone adjustments
│   └── patterns.py        # AI pattern removal
└── utils/
    ├── text_utils.py      # Text helpers
    └── metrics.py         # Readability metrics
```

## License

MIT
