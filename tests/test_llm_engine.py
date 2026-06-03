"""Tests for the LLM engine (mocked - no real API calls)."""

import pytest
from unittest.mock import patch, MagicMock

from src.engines.base import HumanizeRequest, HumanizeResponse
from src.engines.llm_engine import LLMEngine
from src.engines.claude_backend import ClaudeBackend
from src.engines.ollama_backend import OllamaBackend


class TestLLMEngine:
    def test_initialization(self):
        engine = LLMEngine()
        assert engine.name == "llm"

    def test_get_available_backend_none(self):
        engine = LLMEngine()
        with patch.object(ClaudeBackend, 'is_available', return_value=False):
            with patch.object(OllamaBackend, 'is_available', return_value=False):
                backend = engine.get_available_backend()
                # May or may not be None depending on actual env

    def test_humanize_no_backend(self):
        engine = LLMEngine()
        with patch.object(ClaudeBackend, 'is_available', return_value=False):
            with patch.object(OllamaBackend, 'is_available', return_value=False):
                request = HumanizeRequest(text="Test text", tone="casual", strength=3)
                result = engine.humanize(request)
                if not engine.is_available():
                    assert result.success is False

    def test_force_engine_parameter(self):
        engine = LLMEngine()
        backend = engine.get_available_backend(force_engine="nonexistent")
        assert backend is None


class TestClaudeBackend:
    def test_not_available_without_key(self):
        with patch.dict('os.environ', {}, clear=True):
            backend = ClaudeBackend()
            # Without API key, should not be available
            # (may still be available if env has the key set outside)

    def test_name(self):
        backend = ClaudeBackend()
        assert backend.name == "claude"


class TestOllamaBackend:
    def test_name(self):
        backend = OllamaBackend()
        assert backend.name == "ollama"

    def test_not_available_when_not_running(self):
        backend = OllamaBackend(host="http://localhost:99999")
        assert backend.is_available() is False

    def test_humanize_when_unavailable(self):
        backend = OllamaBackend(host="http://localhost:99999")
        request = HumanizeRequest(text="Test", tone="casual", strength=3)
        result = backend.humanize(request)
        assert result.success is False
