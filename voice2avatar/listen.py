"""Speech to text with faster-whisper on the CPU, so the GPU stays free for speaking."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from .engines import EngineError

MODEL = "small"


@lru_cache(maxsize=1)
def _model():
    try:
        from faster_whisper import WhisperModel
    except ImportError as error:
        raise EngineError("speech recognition is not installed: run `uv sync --extra listen`") from error
    return WhisperModel(MODEL, device="cpu", compute_type="int8")


def transcribe(audio: Path, language: str | None = None) -> tuple[str, str]:
    """The text and its language code. Silence gives an empty text."""
    segments, info = _model().transcribe(str(audio), language=language, beam_size=3, vad_filter=True)
    return " ".join(s.text.strip() for s in segments).strip(), info.language
