"""Write speech to a WAV file while it is being made."""

from __future__ import annotations

import os
import wave
from collections.abc import Iterable
from pathlib import Path


def save_wav(path: Path, chunks: Iterable[bytes], sample_rate: int) -> float:
    """Write mono 16-bit PCM and return the length in seconds. A failed run leaves no half-written file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(path.name + ".part")
    size = 0
    try:
        with wave.open(str(part), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sample_rate)
            for chunk in chunks:
                w.writeframes(chunk)
                size += len(chunk)
        if not size:
            raise ValueError("there is nothing to say")
        os.replace(part, path)
    finally:
        part.unlink(missing_ok=True)
    return size / 2 / sample_rate
