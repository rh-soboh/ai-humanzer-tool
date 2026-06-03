"""FastAPI web server for the AI humanizer tool."""

import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from src.core.config import load_config
from src.core.orchestrator import Orchestrator
from src.core.scorer import score_text

_WEB_DIR = Path(__file__).resolve().parent
_TEMPLATES_DIR = _WEB_DIR / "templates"
_STATIC_DIR = _WEB_DIR / "static"

app = FastAPI(title="AI Humanizer", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))

_config = load_config()
_orchestrator = Orchestrator(_config)


class HumanizePayload(BaseModel):
    text: str
    tone: str = "professional"
    strength: int = 3
    engine: str | None = None
    no_llm: bool = False


class ScorePayload(BaseModel):
    text: str


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the main web UI."""
    return templates.TemplateResponse(request=request, name="index.html")


@app.post("/api/humanize")
async def api_humanize(payload: HumanizePayload):
    """Humanize text via API."""
    if not payload.text.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Text cannot be empty"},
        )

    result = _orchestrator.humanize(
        text=payload.text,
        tone=payload.tone,
        strength=payload.strength,
        engine=payload.engine,
        no_llm=payload.no_llm,
    )

    return {
        "humanized_text": result.humanized_text,
        "pre_score": {
            "overall": result.pre_score.overall_score,
            "label": result.pre_score.label,
            "breakdown": {
                "vocabulary_diversity": result.pre_score.vocabulary_diversity_score,
                "sentence_variance": result.pre_score.sentence_variance_score,
                "transition_density": result.pre_score.transition_density_score,
                "perplexity": result.pre_score.perplexity_score,
                "structure_uniformity": result.pre_score.structure_uniformity_score,
                "contraction_usage": result.pre_score.contraction_score,
                "first_person": result.pre_score.first_person_score,
                "pattern_penalty": result.pre_score.pattern_penalty,
            },
        },
        "post_score": {
            "overall": result.post_score.overall_score,
            "label": result.post_score.label,
            "breakdown": {
                "vocabulary_diversity": result.post_score.vocabulary_diversity_score,
                "sentence_variance": result.post_score.sentence_variance_score,
                "transition_density": result.post_score.transition_density_score,
                "perplexity": result.post_score.perplexity_score,
                "structure_uniformity": result.post_score.structure_uniformity_score,
                "contraction_usage": result.post_score.contraction_score,
                "first_person": result.post_score.first_person_score,
                "pattern_penalty": result.post_score.pattern_penalty,
            },
        },
        "engine_used": result.engine_used,
        "iterations": result.iterations,
        "stages": result.stages_applied,
        "success": result.success,
    }


@app.post("/api/score")
async def api_score(payload: ScorePayload):
    """Score text for AI-likeness without humanizing."""
    if not payload.text.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Text cannot be empty"},
        )

    result = score_text(payload.text)
    return {
        "overall": result.overall_score,
        "label": result.label,
        "is_likely_ai": result.is_likely_ai,
        "breakdown": {
            "vocabulary_diversity": result.vocabulary_diversity_score,
            "sentence_variance": result.sentence_variance_score,
            "transition_density": result.transition_density_score,
            "perplexity": result.perplexity_score,
            "structure_uniformity": result.structure_uniformity_score,
            "contraction_usage": result.contraction_score,
            "first_person": result.first_person_score,
            "pattern_penalty": result.pattern_penalty,
        },
    }


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    from src.engines.llm_engine import LLMEngine
    llm = LLMEngine(_config)
    backend = llm.get_available_backend()
    return {
        "status": "ok",
        "llm_available": llm.is_available(),
        "active_backend": backend.name if backend else "none",
    }


def run_server():
    """Entry point for the humanize-web command."""
    import uvicorn

    web_cfg = _config.get("web", {})
    host = web_cfg.get("host", "0.0.0.0")
    port = web_cfg.get("port", 8000)

    print(f"\n  AI Humanizer Web UI")
    print(f"  Running at: http://localhost:{port}")
    print(f"  Press Ctrl+C to stop\n")

    uvicorn.run(
        "src.web.app:app",
        host=host,
        port=port,
        reload=False,
    )


if __name__ == "__main__":
    run_server()
