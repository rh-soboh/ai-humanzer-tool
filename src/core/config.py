import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

load_dotenv()

_DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent.parent / "config.yaml"


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    path = Path(config_path) if config_path else _DEFAULT_CONFIG_PATH
    if not path.exists():
        return _defaults()
    with open(path) as f:
        cfg = yaml.safe_load(f) or {}
    return _merge(_defaults(), cfg)


def _defaults() -> dict[str, Any]:
    return {
        "engine": {
            "primary": "claude",
            "fallback": "ollama",
            "claude": {
                "model": "claude-sonnet-4-20250514",
                "temperature": 0.85,
                "max_retries": 3,
            },
            "ollama": {
                "model": "mistral",
                "host": os.getenv("OLLAMA_HOST", "http://localhost:11434"),
            },
        },
        "humanizer": {
            "default_strength": 3,
            "default_tone": "professional",
            "max_iterations": 3,
            "target_score": 30,
        },
        "scorer": {
            "weights": {
                "vocabulary_diversity": 0.15,
                "sentence_variance": 0.20,
                "transition_density": 0.15,
                "perplexity": 0.20,
                "structure_uniformity": 0.15,
                "contraction_ratio": 0.10,
                "first_person": 0.05,
            }
        },
        "web": {
            "host": "0.0.0.0",
            "port": 8000,
        },
    }


def _merge(base: dict, override: dict) -> dict:
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _merge(result[key], value)
        else:
            result[key] = value
    return result
