# Humanize Text

Transform AI-generated text to sound naturally human-written using the local AI Humanizer tool.

## When to Use

Use this skill when the user wants to:
- Humanize AI-generated text
- Make text sound more natural or human-written
- Rewrite to avoid AI detection
- Reduce AI detection scores
- Make writing less robotic or formulaic
- Apply a specific writing tone (casual, academic, professional, student)

Trigger phrases:
- "humanize this text"
- "make this sound human"
- "rewrite to avoid AI detection"
- "humanize my writing"
- "make this less AI-sounding"
- "make this more natural"
- "rewrite this naturally"

## Instructions

The AI Humanizer is a local Python CLI tool at `/home/soboh/Github/ai-humanzer-tool`.

### Setup (first time only)

```bash
cd /home/soboh/Github/ai-humanzer-tool && pip install -e .
```

### Humanize Text

For inline text:
```bash
cd /home/soboh/Github/ai-humanzer-tool && python -m src.cli --compare "PASTE_TEXT_HERE"
```

For a file:
```bash
cd /home/soboh/Github/ai-humanzer-tool && python -m src.cli --compare -f /path/to/file.txt
```

With specific options:
```bash
cd /home/soboh/Github/ai-humanzer-tool && python -m src.cli --compare -t casual -s 4 "TEXT"
```

### Available Options

- `-t, --tone PROFILE` — Writing tone: `academic`, `casual`, `professional`, `student`
- `-s, --strength N` — Aggressiveness 1-5 (default 3; use 4-5 for heavily AI text)
- `-e, --engine ENGINE` — Force: `claude`, `ollama`, `rules-only`
- `--compare` — Show before/after scores (always use this)
- `--no-llm` — Rules only, no API calls (fast/offline mode)
- `--score-only` — Score without modifying
- `--verbose` — Pipeline details

### Decision Logic

1. If user provides text → pass as CLI argument with `--compare`
2. If user provides a file path → use `-f path --compare`
3. If user wants speed or is offline → add `--no-llm`
4. If user specifies tone → add `-t TONE`
5. If user wants maximum quality → use `-s 5` without `--no-llm`
6. If user just wants to check a score → use `--score-only`
7. Always show the score comparison to demonstrate improvement

### Output Format

The CLI outputs:
- The humanized text (in a panel if terminal, raw if piped)
- Score comparison table (with `--compare`): before/after for each metric
- Engine used and iteration count

### Example Session

User: "Humanize this: In today's rapidly evolving landscape, it is crucial to leverage comprehensive AI solutions."

Action:
```bash
cd /home/soboh/Github/ai-humanzer-tool && python -m src.cli --compare -t professional "In today's rapidly evolving landscape, it is crucial to leverage comprehensive AI solutions."
```

Then present the humanized output and score improvement to the user.
