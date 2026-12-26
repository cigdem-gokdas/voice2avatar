"""The contract every speech engine follows, so the CLI and the web page never depend on one model."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class EngineError(RuntimeError):
    """The engine cannot run on this machine as it is set up now."""


@dataclass(frozen=True)
class Reference:
    """The voice to speak with: a clean recording and, for closer cloning, its exact transcript."""

    audio: Path
    transcript: str | None = None


class SpeechEngine(Protocol):
    sample_rate: int

    def stream(self, text: str, voice: Reference, seed: int | None = None) -> Iterator[bytes]:
        """Speak `text` as chunks of mono 16-bit little-endian PCM."""
        ...
