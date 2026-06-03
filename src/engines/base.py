"""Abstract base class for humanization engines."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class HumanizeRequest:
    """Request to humanize text."""

    text: str
    tone: str = "professional"
    strength: int = 3
    preserve_meaning: bool = True


@dataclass
class HumanizeResponse:
    """Response from a humanization engine."""

    text: str
    engine_used: str
    success: bool = True
    error: str | None = None
    tokens_used: int = 0


class HumanizerEngine(ABC):
    """Abstract interface for all humanization engines."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Engine identifier."""
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """Check if this engine is currently usable."""
        ...

    @abstractmethod
    def humanize(self, request: HumanizeRequest) -> HumanizeResponse:
        """Transform text to sound more human."""
        ...
