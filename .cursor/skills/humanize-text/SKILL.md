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

## How to Use

The AI Humanizer is a local Python tool located at the workspace root. Run it via the CLI.

### Prerequisites

Ensure the tool is installed:
```bash
cd /home/soboh/Github/ai-humanzer-tool
pip install -e .
```

### Basic Usage

For text provided directly:
```bash
cd /home/soboh/Github/ai-humanzer-tool
python -m src.cli "TEXT_TO_HUMANIZE"
```

For text from a file:
```bash
cd /home/soboh/Github/ai-humanzer-tool
python -m src.cli -f /path/to/input.txt -o /path/to/output.txt
```

### Options

| Flag | Description |
|------|-------------|
| `-t, --tone` | Tone profile: `academic`, `casual`, `professional`, `student` |
| `-s, --strength` | Humanization aggressiveness: `1`-`5` (default: 3) |
| `-e, --engine` | Force engine: `claude`, `ollama`, `rules-only` |
| `--compare` | Show before/after AI detection scores |
| `--no-llm` | Skip LLM step, use rules only (fast, offline) |
| `--score-only` | Only score text without humanizing |
| `--verbose` | Show pipeline details |

### Examples

Humanize with comparison scores:
```bash
python -m src.cli --compare "In today's rapidly evolving landscape, it is crucial to note that AI has facilitated unprecedented advancements."
```

Casual tone, high strength:
```bash
python -m src.cli -t casual -s 5 "The comprehensive platform leverages cutting-edge technology."
```

Score text only (no modification):
```bash
python -m src.cli --score-only "Your text here"
```

Rules-only mode (no API calls):
```bash
python -m src.cli --no-llm "Text to humanize without LLM"
```

### Workflow

1. If the user provides text directly, run the CLI with the text as an argument.
2. If the user wants to humanize file contents, use the `-f` flag.
3. Always use `--compare` so the user can see the score improvement.
4. Default to `--no-llm` for speed unless the user asks for maximum quality.
5. Show the user both the humanized output and the score change.
6. If the user specifies a tone, pass it with `-t`.

### Web UI

For interactive use, start the web server:
```bash
cd /home/soboh/Github/ai-humanzer-tool
python -m src.web.app
```
Then open http://localhost:8000 in the browser.
